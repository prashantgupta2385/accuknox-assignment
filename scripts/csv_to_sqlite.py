"""
Assignment 1.3 - CSV Data Import to a Database

Reads user records (name, email) from a CSV file and inserts them into a
local SQLite database.

Assumption: CSV has a header row with columns "name" and "email". A sample
file is generated on first run if none exists, so the script is runnable
standalone.
"""

import csv
import os
import sqlite3

CSV_PATH = "assignment/data/users.csv"
DB_PATH = "assignment/data/users.db"


def ensure_sample_csv() -> None:
    if os.path.exists(CSV_PATH):
        return

    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "email"])
        writer.writerows([
            ["Prashant Gupta", "prashant@example.com"],
            ["Asha Rao", "asha@example.com"],
        ])


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)
    conn.commit()


def import_csv(conn: sqlite3.Connection, csv_path: str) -> int:
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        rows = [(row["name"], row["email"]) for row in reader]

    conn.executemany(
        "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
        rows
    )
    conn.commit()
    return len(rows)


def main():
    ensure_sample_csv()

    conn = sqlite3.connect(DB_PATH)
    init_db(conn)

    count = import_csv(conn, CSV_PATH)
    print(f"Imported {count} rows")

    for row in conn.execute("SELECT name, email FROM users"):
        print(row)

    conn.close()


if __name__ == "__main__":
    main()
