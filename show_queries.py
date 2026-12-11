"""Print the results of the three queries in database/queries.sql."""
from contextlib import closing
from pathlib import Path

from app.db import connect

# The file holds three statements separated by semicolons.
text = (Path(__file__).parent / "database" / "queries.sql").read_text(encoding="utf-8")
# Drop comment lines first, because comments may contain semicolons.
sql = "\n".join(line for line in text.splitlines() if not line.startswith("--"))
queries = [part for part in sql.split(";") if part.strip()]

with closing(connect()) as db:
    for letter, query in zip("ABC", queries):
        print(f"\nQUERY {letter}")
        for row in db.execute(query):
            print(dict(row))
