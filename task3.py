import csv
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

data = Path(__file__).with_name("users.csv")
db = Path(__file__).with_name("users.db")


def main():
    try:
        with data.open(newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            users = []
            for row in reader:
                users.append((row["name"], row["email"]))

        with closing(
            sqlite3.connect(db.as_uri() + "?mode=rw", uri=True)
        ) as connection:
            with connection:
                for user in users:
                    connection.execute("""
                        INSERT INTO users (name, email)
                        VALUES (?, ?)
                        ON CONFLICT(email) DO UPDATE SET name = excluded.name
                    """, user)

        print(f"Saved {len(users)} users to {db.name}.")
    except (OSError, csv.Error, KeyError, sqlite3.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
