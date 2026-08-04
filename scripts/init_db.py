"""Create a fresh local ResumeX Tracker SQLite database from schema.sql."""

from pathlib import Path
import sqlite3


ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "resumex.db"
SCHEMA = ROOT / "schema.sql"


def main() -> None:
    if DATABASE.exists():
        raise SystemExit(
            f"Refusing to overwrite existing database: {DATABASE}\n"
            "Move or delete it explicitly, then run this command again."
        )

    with sqlite3.connect(DATABASE) as connection:
        connection.executescript(SCHEMA.read_text(encoding="utf-8"))

    print(f"Created {DATABASE}")


if __name__ == "__main__":
    main()
