# AccuKnox Assignment — Prashant Gupta

Response to the AccuKnox AI Security Engineer Trainee assignment.

## Contents

- `AccuKnox_Assignment_Prashant_Gupta.md` — full write-up (Assignments 1–3)
- `scripts/` — the three Assignment 1 scripts, each runnable standalone
- `data/` — generated on first run (SQLite DBs, sample CSV, chart PNG), not committed

## Running

```bash
python assignment/scripts/books_api_to_sqlite.py
python assignment/scripts/csv_to_sqlite.py
python assignment/scripts/scores_chart.py
```

`scores_chart.py` needs `matplotlib`; the other two only need `requests` (already in `requirements.txt`).

## APIs used

No exact API/dataset was specified, so these are real public ones I picked:

- **Books:** [Open Library Search API](https://openlibrary.org/developers/api#search) — free, no key, returns real `title` / `author_name` / `first_publish_year`.
- **Scores:** [JSONPlaceholder](https://jsonplaceholder.typicode.com/) `/users` — standard test API, scores derived deterministically per user id so results stay reproducible without being hardcoded.

## Note

Assignment 3's linked project is the RAG application at the repo root (`app/`) — separate from this `assignment/` folder, which only holds the Assignment 1 scripts and this write-up.
