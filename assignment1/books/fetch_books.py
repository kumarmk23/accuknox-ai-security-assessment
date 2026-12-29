"""Retrieve Open Library work metadata and persist it idempotently."""
import argparse
import sqlite3
import sys
from pathlib import Path
from urllib.parse import urlencode
from assignment1.http_json import get_json

SCHEMA = Path(__file__).with_name("schema.sql")
ENDPOINT = "https://openlibrary.org/search.json"


def parse_books(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("docs"), list):
        raise ValueError("Expected API object containing a docs array")
    records = []
    skipped = 0
    for item in payload["docs"]:
        if not isinstance(item, dict):
            skipped += 1
            continue
        key, title = item.get("key"), item.get("title")
        if not isinstance(key, str) or not key.strip() or not isinstance(title, str) or not title.strip():
            skipped += 1
            continue
        authors = item.get("author_name")
        author = ", ".join(a.strip() for a in authors if isinstance(a, str) and a.strip()) if isinstance(authors, list) else ""
        year = item.get("first_publish_year")
        if type(year) is not int:
            year = None
        records.append((key.strip(), title.strip(), author or None, year))
    return records, skipped


def store_books(db, records):
    with sqlite3.connect(db) as conn:
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        before = conn.total_changes
        conn.executemany(
            "INSERT INTO books(work_key,title,author,publication_year) VALUES (?,?,?,?) "
            "ON CONFLICT(work_key) DO NOTHING", records
        )
        inserted = conn.total_changes - before
        rows = conn.execute("SELECT title,author,publication_year FROM books ORDER BY title,work_key").fetchall()
    return inserted, rows


def run(query, limit, db):
    url = ENDPOINT + "?" + urlencode({"q": query, "limit": limit,
        "fields": "key,title,author_name,first_publish_year"})
    records, skipped = parse_books(get_json(url))
    inserted, rows = store_books(db, records)
    print(f"Received: {len(records)+skipped}; invalid: {skipped}; inserted: {inserted}; duplicates: {len(records)-inserted}")
    print("Title | Author | First publication year")
    for title, author, year in rows:
        print(f"{title} | {author or 'Unknown'} | {year if year is not None else 'Unknown'}")
    return inserted, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="subject:computer_security")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--db", type=Path, default=Path("output/books.sqlite3"))
    args = parser.parse_args()
    if not 1 <= args.limit <= 100 or not args.query.strip():
        parser.error("limit must be 1–100 and query must not be empty")
    try:
        args.db.parent.mkdir(parents=True, exist_ok=True)
        run(args.query, args.limit, args.db)
    except (ValueError, OSError, sqlite3.Error) as exc:
        print(f"Books error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
