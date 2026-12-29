import json
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from assignment1.http_json import get_json
from assignment1.books.fetch_books import parse_books, store_books, run
from assignment1.csv_import.import_users import import_users, valid_email
from assignment1.scores.analyze_scores import parse_scores, analyze
from assignment1.scores.serve_scores import make_server

ROOT = Path(__file__).resolve().parents[1]


class BooksTests(unittest.TestCase):
    def test_missing_duplicate_and_invalid_records(self):
        payload = {"docs": [
            {"key": "/works/test1", "title": "Example A", "author_name": ["A", "B"], "first_publish_year": 2001},
            {"key": "/works/test1", "title": "Duplicate"},
            {"key": "/works/test2", "title": "Example B"},
            {"key": "/works/test3", "title": ""},
        ]}
        records, skipped = parse_books(payload)
        self.assertEqual(skipped, 1)
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "books.sqlite3"
            inserted, rows = store_books(db, records)
            self.assertEqual(inserted, 2)
            self.assertEqual(rows, [("Example A", "A, B", 2001), ("Example B", None, None)])
            self.assertEqual(store_books(db, records)[0], 0)

    def test_invalid_api_shape(self):
        with self.assertRaises(ValueError):
            parse_books({"docs": None})

    @patch("assignment1.books.fetch_books.get_json", return_value={"docs": []})
    def test_empty_api_response(self, client):
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(run("demo", 2, Path(td)/"books.sqlite3"), (0, []))
            self.assertIn("limit=2", client.call_args.args[0])

    @patch("assignment1.http_json.urlopen")
    def test_http_error(self, client):
        client.side_effect = HTTPError("https://example.com", 503, "Unavailable", {}, None)
        with self.assertRaisesRegex(ValueError, "503"):
            get_json("https://example.com")

    @patch("assignment1.http_json.urlopen")
    def test_invalid_json(self, client):
        import io
        client.return_value.__enter__.return_value = io.BytesIO(b"not json")
        with self.assertRaisesRegex(ValueError, "not valid JSON"):
            get_json("https://example.com")


class ScoresTests(unittest.TestCase):
    def test_real_loopback_http_and_chart(self):
        with make_server(0) as server, tempfile.TemporaryDirectory() as td:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/api/scores"
                chart = Path(td)/"chart.png"
                self.assertEqual(analyze(url, chart), 80)
                self.assertEqual(chart.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                with self.assertRaisesRegex(ValueError, "404"):
                    get_json(url + "/missing")
            finally:
                server.shutdown()
                thread.join()

    def test_invalid_scores(self):
        for score in [-1, 101, True, "92", float("nan")]:
            with self.subTest(score=score), self.assertRaises(ValueError):
                parse_scores({"students": [{"student_id": "S1", "score": score}]})

    def test_duplicate_and_empty(self):
        for rows in [[], [{"student_id": "S1", "score": 1}, {"student_id": "S1", "score": 2}]]:
            with self.assertRaises(ValueError):
                parse_scores({"students": rows})


class CSVTests(unittest.TestCase):
    def test_sample_and_rerun(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td)/"users.sqlite3"
            csv_path = ROOT/"assignment1/csv_import/users.csv"
            inserted, duplicates, errors, rows = import_users(csv_path, db)
            self.assertEqual((inserted, duplicates, len(errors), len(rows)), (3, 1, 3, 3))
            self.assertIn(("Sample O'Neil", "three@example.org"), rows)
            self.assertEqual(import_users(csv_path, db)[:2], (0, 4))

    def test_parameterized_sql(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td)/"users.sqlite3"
            source = Path(td)/"test.csv"
            source.write_text("name,email\nRobert'); DROP TABLE users;--,safe@example.com\n")
            inserted, _, _, rows = import_users(source, db)
            self.assertEqual(inserted, 1)
            self.assertIn("DROP TABLE", rows[0][0])
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT count(*) FROM users").fetchone()[0], 1)

    def test_bad_schema(self):
        with tempfile.TemporaryDirectory() as td:
            source = Path(td)/"bad.csv"
            source.write_text("wrong,header\n1,2\n")
            with self.assertRaisesRegex(ValueError, "header"):
                import_users(source, Path(td)/"users.sqlite3")

    def test_email_validation(self):
        for email in ["no-at", "x@host", "x..y@example.com", "@example.com", "x@-example.com"]:
            self.assertFalse(valid_email(email))
        self.assertTrue(valid_email("a+b@example.org"))


if __name__ == "__main__":
    unittest.main()
