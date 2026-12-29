# AccuKnox AI Security Engineer Trainee | Assessment

Prepared with ChatGPT assistance as a study implementation. Previous-work examples are separate and identified by their existing repository links. The candidate provided revised recruiter instructions permitting AI models; AI assistance is disclosed here. The candidate will review and independently record the explanation.

## Contents

| Assignment | Deliverable |
|---|---|
| 1.1 Books API → SQLite | [Source](assignment1/books/fetch_books.py) · [Schema](assignment1/books/schema.sql) · [Live result](examples/books-live.txt) |
| 1.2 Student scores API, mean and chart | [REST server](assignment1/scores/serve_scores.py) · [Client](assignment1/scores/analyze_scores.py) · [Chart](examples/scores.png) |
| 1.3 CSV → SQLite | [Importer](assignment1/csv_import/import_users.py) · [Input](assignment1/csv_import/users.csv) · [Schema](assignment1/csv_import/schema.sql) |
| 1.4–1.5 Previous Python/database code | [Source-reviewed links](assignment1/portfolio-code.md) |
| 2.1 Self-assessment | [Ratings](assignment2/self-assessment.md) |
| 2.2 LLM chatbot | [Architecture and security](assignment2/chatbot-architecture.md) |
| 2.3 Vector databases | [Comparison and recommendation](assignment2/vector-databases.md) |
| 3 Existing project | [SOC lab and challenges](assignment3/existing-project.md) |

## Setup

Python 3.10+ recommended; validation performed on Python 3.12.16. From the repository root:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
```

SQLite, CSV processing, HTTP client and HTTP server use Python's standard library. Matplotlib is the only direct third-party dependency. No paid API key needed.

## Assignment 1: run

### Books (live API)

```bash
python -m assignment1.books.fetch_books --query "subject:computer_security" --limit 5
# Repeat to verify duplicate handling.
```

Uses [Open Library Search API](https://openlibrary.org/dev/docs/api/search) and creates output/books.sqlite3. Uses first publication year (work-level); author and year can be unknown. A repeat with the same returned work keys inserts no duplicates.

### Student scores (local synthetic REST API)

No official student API supplied. Start server in terminal 1, run client in terminal 2.

```bash
python -m assignment1.scores.serve_scores
```

```bash
python -m assignment1.scores.analyze_scores
```

Stop server with Ctrl+C. Dataset explicitly synthetic; endpoint listens only on localhost. Average = 80/100 across five students. The client writes output/scores.png.

![Synthetic student scores and mean](examples/scores.png)

### CSV import

```bash
python -m assignment1.csv_import.import_users
# Run again to verify email deduplication.
```

The sample includes 3 valid unique addresses, 1 duplicate and 3 rejected lines. Writes output/users.sqlite3; messages show counts and rejected line numbers without printing invalid data. Use --csv and --db to supply alternate paths.

## Validation

```bash
python -m unittest discover -s tests -v
```

12 automated tests passed including actual loopback HTTP, invalid responses, chart PNG generation, missing fields, duplicate import, invalid scores and parameterized SQL. See [actual test log](examples/test-results.txt), [books first run](examples/books-live.txt), [books rerun](examples/books-rerun.txt), [scores](examples/scores-output.txt), [CSV first run](examples/csv-import.txt) and [CSV rerun](examples/csv-rerun.txt). The public API live run is separate from deterministic tests.

## Additional notes

- [Assumptions and limitations](docs/assumptions.md)
- [Submission checklist](docs/submission-checklist.md)
- The private study walkthrough is maintained separately and ignored by Git.

Both historical code examples are public and source-reviewed: [XSSense Python evaluator](https://github.com/kumarmk23/XSSense/blob/22f08e47ca63f2b763233564018c2e318b96cd8e/contextxss/core/evaluator.py) and [CipherWatch SQLAlchemy schema](https://github.com/kumarmk23/CipherWatch/blob/f744302ba5b4d15c2191de6988177e3c058fe284/backend/models.py). No prior project source is copied here. The candidate is responsible for review, any required video, résumé attachment and submission.
