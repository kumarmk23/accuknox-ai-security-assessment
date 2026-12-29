"""Validate a CSV and insert valid users with parameterized SQL."""
import argparse
import csv
import re
import sqlite3
import sys
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")
EMAIL = re.compile(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+")


def valid_email(email):
    local, _, _ = email.partition("@")
    return (len(email) <= 254 and len(local) <= 64 and not local.startswith(".")
            and not local.endswith(".") and ".." not in local and bool(EMAIL.fullmatch(email)))


def import_users(csv_path, db):
    valid = []
    errors = []
    with open(csv_path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames != ["name", "email"]:
            raise ValueError("CSV header must be name,email")
        for row in reader:
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()
            if None in row or row.get("email") is None:
                errors.append(f"Line {reader.line_num}: expected two columns")
            elif not name or not valid_email(email):
                errors.append(f"Line {reader.line_num}: missing name or invalid email")
            else:
                valid.append((name, email))
    with sqlite3.connect(db) as conn:
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        before = conn.total_changes
        conn.executemany("INSERT INTO users(name,email) VALUES (?,?) ON CONFLICT(email) DO NOTHING", valid)
        inserted = conn.total_changes - before
        rows = conn.execute("SELECT name,email FROM users ORDER BY id").fetchall()
    return inserted, len(valid)-inserted, errors, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=Path(__file__).with_name("users.csv"))
    parser.add_argument("--db", type=Path, default=Path("output/users.sqlite3"))
    args = parser.parse_args()
    try:
        args.db.parent.mkdir(parents=True, exist_ok=True)
        inserted, duplicates, errors, rows = import_users(args.csv, args.db)
        for error in errors:
            print(error, file=sys.stderr)
        print(f"Inserted: {inserted}; duplicates: {duplicates}; rejected: {len(errors)}; total stored: {len(rows)}")
        for name, email in rows:
            print(f"{name} | {email}")
    except (ValueError, OSError, sqlite3.Error, csv.Error) as exc:
        print(f"CSV import error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
