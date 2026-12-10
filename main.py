import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from urllib.request import urlopen

db = Path(__file__).with_name("books.db")


def fetch_books():
    url = (
        "https://openlibrary.org/search.json?q=python&limit=10"
        "&fields=key,title,author_name,first_publish_year"
    )
    with urlopen(url, timeout=20) as response:
        data = json.load(response)

    books = []
    for book in data["docs"]:
        authors = ", ".join(book.get("author_name") or ["Unknown"])
        year = book.get("first_publish_year")
        books.append((book["key"], book["title"], authors, year))
    return books


def save_books(connection, books):
    with connection:
        for book in books:
            connection.execute("""
                INSERT INTO books (id, title, author, publication_year)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    author = excluded.author,
                    publication_year = excluded.publication_year
            """, book)


def display_books(connection):
    books = connection.execute("""
        SELECT title, author, publication_year
        FROM books
        ORDER BY title COLLATE NOCASE, id
    """).fetchall()

    if not books:
        print("No saved books.")
        return

    print("\nSaved books:")
    for number, (title, author, year) in enumerate(books, start=1):
        print(f"\n{number}. {title}")
        print(f"   Author: {author}")
        print(f"   Publication year: {year if year is not None else 'Unknown'}")


def main():
    try:
        books = fetch_books()
        with closing(
            sqlite3.connect(db.as_uri() + "?mode=rw", uri=True)
        ) as connection:
            save_books(connection, books)
            print(f"Saved {len(books)} books to {db.name}.")
            display_books(connection)
    except (OSError, ValueError, KeyError, sqlite3.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
