"""
Initialise and verify the Wiremit Task 1 SQLite database.

Run from the project root:
    python init_db.py

The script creates database/wiremit.db and loads the SQL files.
It refuses to overwrite an existing database, so existing work
is not silently deleted. To rebuild from scratch, delete the
database/wiremit.db file and run this script again.
"""

from pathlib import Path
import os
import sqlite3
import sys

ROOT = Path(__file__).resolve().parent
DATABASE_DIR = ROOT / "database"
# Docker and tests can move the database with DATABASE_PATH.
DB_PATH = Path(os.getenv("DATABASE_PATH") or DATABASE_DIR / "wiremit.db")


def run_sql_file(connection, file_path):
    """Read and execute one SQL script."""
    sql_text = file_path.read_text(encoding="utf-8")
    connection.executescript(sql_text)


def main():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # --if-missing: a restart keeps the existing data and succeeds.
    if DB_PATH.exists() and "--if-missing" in sys.argv:
        print("Database already exists, keeping it.")
        return

    if DB_PATH.exists():
        print(f"Database already exists: {DB_PATH}")
        print("To rebuild it, close database connections, delete this file,")
        print("then run: python init_db.py")
        sys.exit(1)

    connection = sqlite3.connect(DB_PATH)

    try:
        # SQLite foreign keys must be enabled on each connection.
        connection.execute("PRAGMA foreign_keys = ON")

        run_sql_file(connection, DATABASE_DIR / "schema.sql")
        run_sql_file(connection, DATABASE_DIR / "sample_data.sql")

        # Confirm that SQLite is enforcing foreign keys.
        foreign_keys_enabled = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]
        assert foreign_keys_enabled == 1, "Foreign keys are not enabled"

        # Verify the required sample record counts.
        expected_counts = {
            "customers": 3,
            "recipients": 4,
            "transfers": 10,
        }

        for table, expected in expected_counts.items():
            actual = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]
            assert actual == expected, (
                f"{table}: expected {expected}, found {actual}"
            )
            print(f"PASS: {table} contains {actual} records")

        # Verify the required Query A result count.
        pending_old = connection.execute("""
            SELECT COUNT(*)
            FROM transfers
            WHERE status = 'PENDING'
              AND created_at < strftime(
                  '%Y-%m-%dT%H:%M:%fZ', 'now', '-1 hour'
              )
        """).fetchone()[0]
        assert pending_old == 2, (
            f"Expected 2 old pending transfers, found {pending_old}"
        )
        print("PASS: Query A sample result contains 2 records")

        # Verify that one customer has never sent a transfer.
        never_sent = connection.execute("""
            SELECT COUNT(*)
            FROM customers AS c
            WHERE NOT EXISTS (
                SELECT 1 FROM transfers AS t
                WHERE t.customer_id = c.id
            )
        """).fetchone()[0]
        assert never_sent == 1, (
            f"Expected 1 customer without transfers, found {never_sent}"
        )
        print("PASS: Query C sample result contains 1 record")

        connection.commit()
        print("\nSUCCESS: Database created and verified.")
        print(f"Database location: {DB_PATH}")

    except Exception:
        connection.rollback()
        # Remove the incomplete database so the setup can be retried.
        connection.close()
        if DB_PATH.exists():
            DB_PATH.unlink()
        raise
    finally:
        try:
            connection.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
