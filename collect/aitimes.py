"""AI타임스 목록 1~10쪽 수집. 실행: uv run python collect/aitimes.py"""

import csv
from datetime import datetime
from html import unescape
import json
from pathlib import Path
import re
import sys
import time
from urllib.parse import unquote_plus, urlencode
from urllib.request import Request, urlopen


LIST_URL = "https://www.aitimes.com/news/articleList.html?view_type=sm"
API_URL = "https://www.aitimes.com/news/ajaxArticlePaging.php"
CSV_NAME = "news_aitimes.csv"
STATE_NAME = ".aitimes-progress.json"
COLUMNS = ["제목", "날짜", "기자", "링크"]
MAX_PAGES = 10
PER_PAGE = 20
_last_request = None


def request_text(url):
    """직전 응답이 끝난 시점부터 다음 요청까지 최소 1초 대기합니다."""
    global _last_request
    if _last_request is not None:
        time.sleep(max(0, 1 - (time.monotonic() - _last_request)))
    request = Request(url, headers={"User-Agent": "Mozilla/5.0", "Referer": LIST_URL})
    try:
        with urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8-sig")
    finally:
        _last_request = time.monotonic()


def fetch_total():
    # 목록 HTML은 전체 건수 확인에만 사용하며 파일로 저장하지 않습니다.
    match = re.search(r"params\['total'\]\s*=\s*['\"](\d+)['\"]", request_text(LIST_URL))
    if not match or int(match[1]) < PER_PAGE * MAX_PAGES:
        raise ValueError("전체 기사 수를 확인할 수 없습니다. 목록 화면 구조를 확인해 주세요.")
    return int(match[1])


def article_row(article):
    idxno = str(article["idxno"])
    if not idxno.isdigit():
        raise ValueError("기사 번호 형식이 올바르지 않습니다.")
    title = unescape(unquote_plus(article["title"])).strip()
    reporter = unescape(unquote_plus(article["user_name"])).strip()
    stamp = f"{article['pub_date'][:10]} {article['viewTime'][:5]}"
    stamp = datetime.strptime(stamp, "%Y-%m-%d %H:%M").strftime("%Y-%m-%d %H:%M")
    if not title or not reporter:
        raise ValueError("제목 또는 기자가 비어 있습니다.")
    # 본문, 요약, 이메일 등 나머지 필드는 저장하지 않습니다.
    return dict(zip(COLUMNS, [title, stamp, reporter,
                             f"https://www.aitimes.com/news/articleView.html?idxno={idxno}"]))


def fetch_page(page, total):
    if not 1 <= page <= MAX_PAGES:
        raise ValueError("수집 범위는 1~10쪽입니다.")
    query = urlencode({"total": total, "list_per_page": PER_PAGE, "page_per_page": 10,
                       "page": page, "view_type": "sm", "box_idxno": 0})
    result = json.loads(request_text(f"{API_URL}?{query}"))
    articles = result.get("data")
    if result.get("result") != "success" or not isinstance(articles, list):
        raise ValueError(f"{page}쪽 목록 응답이 정상적이지 않습니다.")
    if len(articles) != PER_PAGE:
        raise ValueError(f"{page}쪽에서 {PER_PAGE}건을 예상했으나 {len(articles)}건을 받았습니다.")
    return [article_row(article) for article in articles]


def write_state(path, state):
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def unique_rows(state):
    rows, seen = [], set()
    for page in sorted(state["pages"], key=int):
        for row in state["pages"][page]:
            if row["링크"] not in seen:
                rows.append(row)
                seen.add(row["링크"])
    return rows


def write_csv(path, state):
    temporary = path.with_suffix(".csv.tmp")
    rows = unique_rows(state)
    with temporary.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)
    return len(rows)


def load_state(path):
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("version") != 1 or not isinstance(state.get("total"), int):
        raise ValueError("진행 파일 형식이 올바르지 않습니다.")
    pages = state.get("pages")
    if not isinstance(pages, dict) or set(pages) != {str(p) for p in range(1, len(pages) + 1)} or len(pages) > MAX_PAGES:
        raise ValueError("진행 파일의 완료 쪽 번호가 올바르지 않습니다.")
    for rows in pages.values():
        if len(rows) != PER_PAGE or any(set(row) != set(COLUMNS) for row in rows):
            raise ValueError("진행 파일의 기사 칸 또는 건수가 올바르지 않습니다.")
    return state


def collect(folder=None):
    folder = Path(folder) if folder is not None else Path(__file__).resolve().parent
    state_path, csv_path = folder / STATE_NAME, folder / CSV_NAME
    if state_path.exists():
        state = load_state(state_path)
    else:
        if csv_path.exists():
            raise ValueError("CSV는 있지만 진행 파일이 없습니다. 기존 CSV를 보관한 후 두 파일을 정리해 다시 실행해 주세요.")
        state = {"version": 1, "total": fetch_total(), "pages": {}}
        write_state(state_path, state)
    write_csv(csv_path, state)  # 직전 실행이 CSV 저장 중 멈췄어도 복구합니다.
    for page in range(1, MAX_PAGES + 1):
        if str(page) in state["pages"]:
            print(f"[{page:02d}/10] 이미 완료한 쪽: 건너뜀")
            continue
        rows = fetch_page(page, state["total"])
        state["pages"][str(page)] = rows
        write_state(state_path, state)
        count = write_csv(csv_path, state)
        print(f"[{page:02d}/10] 목록 {len(rows)}건 확인 / 중복 제외 누적 {count}건 저장")
    rows = unique_rows(state)
    print(f"완료: 목록 10쪽 / 저장 {len(rows)}건 / 중복 링크 0건 / 본문·요약 저장 없음")
    print(f"저장 파일: {csv_path}")
    if rows:
        first = rows[0]
        print(f"첫 기사: {first['제목']} | {first['날짜']} | {first['기자']}")
    return rows


def main():
    try:
        collect()
    except KeyboardInterrupt:
        print("\n중단했습니다. 같은 명령으로 다시 실행하면 완료한 쪽 다음부터 이어집니다.")
        return 130
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"오류: {error}\n완료한 쪽은 보존했습니다. 원인을 확인한 후 같은 명령으로 다시 실행해 주세요.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
