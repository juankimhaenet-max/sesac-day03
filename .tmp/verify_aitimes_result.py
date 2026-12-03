import ast
import csv
from datetime import datetime
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
folder = root / "collect"
path = folder / "news_aitimes.csv"
assert path.read_bytes().startswith(b"\xef\xbb\xbf")
with path.open(encoding="utf-8-sig", newline="") as stream:
    reader = csv.DictReader(stream)
    rows = list(reader)
    assert reader.fieldnames == ["제목", "날짜", "기자", "링크"]
assert len(rows) == 200
assert len({row["링크"] for row in rows}) == 200
for row in rows:
    assert set(row) == {"제목", "날짜", "기자", "링크"}
    assert all(row.values())
    datetime.strptime(row["날짜"], "%Y-%m-%d %H:%M")
    assert row["링크"].startswith("https://www.aitimes.com/news/articleView.html?idxno=")
state = json.loads((folder / ".aitimes-progress.json").read_text(encoding="utf-8"))
assert set(state["pages"]) == {str(i) for i in range(1, 11)}
assert all(len(items) == 20 for items in state["pages"].values())
assert all(set(row) == {"제목", "날짜", "기자", "링크"} for items in state["pages"].values() for row in items)
assert rows[0]["제목"] == "오픈AI, 자체 AI 칩 '할라페뇨' 첫 상용 배치 추진...300MW 규모"
assert rows[0]["기자"] == "박찬 기자"
assert rows[0]["날짜"] == "2026-12-03 15:15"
tree = ast.parse((folder / "aitimes.py").read_text(encoding="utf-8"))
for node in ast.walk(tree):
    if isinstance(node, ast.Import):
        assert all(alias.name.split(".")[0] in sys.stdlib_module_names for alias in node.names)
    elif isinstance(node, ast.ImportFrom):
        assert node.module.split(".")[0] in sys.stdlib_module_names
print("PASS: 10 pages x 20 articles; 200 unique links; exactly four columns; UTF-8 BOM; dates; browser first article match; standard library only")
