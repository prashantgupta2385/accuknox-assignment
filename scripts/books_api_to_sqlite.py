"""
Assignment 1.1 - API Data Retrieval and Storage

Fetches a list of books from a public REST API, stores them in a local
SQLite database, and prints the stored rows.

Assumption: using the Open Library "search" API (no key required) since no
specific API was named. Any JSON API returning title/author/year would slot
into the same fetch -> normalize -> insert flow.
"""

import sqlite3

import requests

API_URL = "https://openlibrary.org/search.json"
DB_PATH = "assignment/data/books.db"


def fetch_books(query: str, limit: int = 10) -> list[dict]:
    response = requests.get(API_URL, params={"q": query, "limit": limit}, timeout=10)
    response.raise_for_status()
    docs = response.json().get("docs", [])

    books = []
    for doc in docs:
        books.append({
            "title": doc.get("title", "Unknown"),
            "author": ", ".join(doc.get("author_name", []) or ["Unknown"]),
            "publication_year": doc.get("first_publish_year")
        })
    return books


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            publication_year INTEGER
        )
    """)
    conn.commit()


def store_books(conn: sqlite3.Connection, books: list[dict]) -> None:
    conn.executemany(
        "INSERT INTO books (title, author, publication_year) VALUES (:title, :author, :publication_year)",
        books
    )
    conn.commit()


def display_books(conn: sqlite3.Connection) -> None:
    rows = conn.execute("SELECT title, author, publication_year FROM books").fetchall()
    for title, author, year in rows:
        print(f"{title} | {author} | {year}")


def main():
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)

    books = fetch_books(query="python programming", limit=10)
    store_books(conn, books)
    display_books(conn)

    conn.close()


if __name__ == "__main__":
    main()
