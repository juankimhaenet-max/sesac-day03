import csv
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location("aitimes", Path(__file__).with_name("aitimes.py"))
app = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(app)


def article(number):
    return {"idxno": str(number), "title": "%EC%A0%9C%EB%AA%A9+&apos;AI&apos;",
            "user_name": "홍길동+기자", "pub_date": "2026-12-03", "viewTime": "15:15",
            "body": "저장하면 안 되는 본문", "summary": "저장하면 안 되는 요약"}


class CollectionTests(unittest.TestCase):
    def test_four_columns_and_date(self):
        row = app.article_row(article(1))
        self.assertEqual(list(row), app.COLUMNS)
        self.assertEqual(row["제목"], "제목 'AI'")
        self.assertEqual(row["기자"], "홍길동 기자")
        self.assertEqual(row["날짜"], "2026-12-03 15:15")
        self.assertEqual(row["링크"], "https://www.aitimes.com/news/articleView.html?idxno=1")

    def test_interruption_resume_dedup_and_completed_run(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            calls = []

            def fetch(page, total):
                calls.append(page)
                if page == 3 and len(calls) == 3:
                    raise KeyboardInterrupt
                rows = [article((page - 1) * 20 + i + 1) for i in range(20)]
                if page == 2:
                    rows[0] = article(20)  # 1쪽 끝과 2쪽 앞의 중복 링크
                return [app.article_row(row) for row in rows]

            with patch.object(app, "fetch_total", return_value=1000), patch.object(app, "fetch_page", side_effect=fetch):
                with self.assertRaises(KeyboardInterrupt):
                    app.collect(root)
                state = json.loads((root / app.STATE_NAME).read_text(encoding="utf-8"))
                self.assertEqual(list(state["pages"]), ["1", "2"])
                # 체크포인트 기록 직후 CSV 저장 전 중단된 상황도 복구
                (root / app.CSV_NAME).write_text("미완성 CSV", encoding="utf-8")
                calls.clear()
                app.collect(root)
                self.assertEqual(calls, list(range(3, 11)))
            with patch.object(app, "fetch_page", side_effect=AssertionError("완료 후 네트워크 요청")), patch.object(app, "fetch_total", side_effect=AssertionError("완료 후 목록 요청")):
                app.collect(root)
            csv_path = root / app.CSV_NAME
            self.assertTrue(csv_path.read_bytes().startswith(b"\xef\xbb\xbf"))
            with csv_path.open(encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                rows = list(reader)
                self.assertEqual(reader.fieldnames, app.COLUMNS)
            self.assertEqual(len(rows), 199)
            self.assertEqual(len({r["링크"] for r in rows}), 199)
            for path in [csv_path, root / app.STATE_NAME]:
                self.assertNotIn("저장하면 안 되는", path.read_text(encoding="utf-8-sig"))

    def test_bad_page_not_marked_complete(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(app, "fetch_total", return_value=1000), patch.object(app, "fetch_page", side_effect=ValueError("응답 오류")):
                with self.assertRaises(ValueError):
                    app.collect(Path(folder))
            state = json.loads((Path(folder) / app.STATE_NAME).read_text(encoding="utf-8"))
            self.assertEqual(state["pages"], {})

    def test_one_second_request_interval(self):
        app._last_request = None
        response = unittest.mock.MagicMock()
        response.__enter__.return_value.read.return_value = b"ok"
        with patch.object(app, "urlopen", return_value=response), patch.object(app.time, "monotonic", side_effect=[10.0, 10.2, 11.0]), patch.object(app.time, "sleep") as sleep:
            app.request_text("https://www.aitimes.com/first")
            app.request_text("https://www.aitimes.com/second")
            sleep.assert_called_once()
            self.assertAlmostEqual(sleep.call_args.args[0], 0.8)
        app._last_request = None


if __name__ == "__main__":
    unittest.main()
