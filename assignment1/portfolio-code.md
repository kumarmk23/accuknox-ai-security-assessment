# Previous portfolio code (Assignments 1.4 and 1.5)

Source review: 29 December 2026. Existing projects are distinct from this AI-assisted study implementation. Selection reflects accessible code reviewed, not absolute complexity or independent authorship of every line.

## 1.4 — Public Python example

**XSSense — [contextxss/core/evaluator.py](https://github.com/kumarmk23/XSSense/blob/22f08e47ca63f2b763233564018c2e318b96cd8e/contextxss/core/evaluator.py)**

The source includes a bounded thread pool, duplicate-work elimination, context-dependent response evaluation and stopping on a high-confidence heuristic. It is a substantive Python engineering example and is accessible without authenticating to GitHub. The heuristic does not prove browser execution; the project was source-reviewed, not run or benchmarked for this assessment.

## 1.5 — Public relational database example

**CipherWatch — [backend/models.py](https://github.com/kumarmk23/CipherWatch/blob/f744302ba5b4d15c2191de6988177e3c058fe284/backend/models.py)**

The SQLAlchemy schema defines four tables (users, log files, threats and IP reputation), with primary keys, unique constraints and foreign-key declarations linking users to uploaded logs and threats to log files. SQLite connections request write-ahead logging (WAL) and NORMAL synchronous mode. The user model hashes passwords with bcrypt.

Supporting implementation: [backend/parser.py](https://github.com/kumarmk23/CipherWatch/blob/f744302ba5b4d15c2191de6988177e3c058fe284/backend/parser.py) batches threat inserts and IP-reputation lookups, commits progress and final status, and attempts rollback on errors. [backend/routes/dashboard.py](https://github.com/kumarmk23/CipherWatch/blob/f744302ba5b4d15c2191de6988177e3c058fe284/backend/routes/dashboard.py) uses grouped SQLAlchemy queries for dashboard summaries.

This is the strongest relational database example among the accessible source reviewed. The repository was made public by the candidate, and the pinned source links were checked without authentication. No source was copied into this assessment. This is a source review rather than a runtime benchmark or security audit: WAL does not eliminate all locking, and declaring foreign keys alone does not prove SQLite enforcement. The parser uses multiple commits, so a rollback cannot undo earlier committed batches.

The existing project uses default development credentials in its setup script; it must not be treated as production-ready. Source inspection confirms implementation exists, not sole authorship or measured performance.
