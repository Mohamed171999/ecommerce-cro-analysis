"""Run the queries in sql/ on the files in data/, and write the numbers for docs/index.html.

python build_report.py        (nothing to install)
"""

import csv
import json
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
QUERIES = ["funnel", "products"]


def load(folder=HERE / "data"):
    """Put each CSV file in a table with the same name."""
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    for file in sorted(folder.glob("*.csv")):
        with open(file, encoding="utf-8", newline="") as lines:
            header, *rows = csv.reader(lines)
        # NUMERIC keeps numbers as numbers and leaves text as text.
        connection.execute(f"CREATE TABLE {file.stem} ({', '.join(f'{name} NUMERIC' for name in header)})")
        connection.executemany(f"INSERT INTO {file.stem} VALUES ({', '.join('?' * len(header))})", rows)
    return connection


def read_report(connection):
    first_day, last_day = connection.execute("SELECT MIN(date), MAX(date) FROM web_funnel").fetchone()
    report = {"first_day": first_day, "last_day": last_day}
    for name in QUERIES:
        rows = connection.execute((HERE / "sql" / f"{name}.sql").read_text(encoding="utf-8"))
        report[name] = [{key: round(row[key], 1) if isinstance(row[key], float) else row[key] for key in row.keys()}
                        for row in rows]
    return report


if __name__ == "__main__":
    report = read_report(load())
    (HERE / "docs" / "data.js").write_text(
        f"const REPORT = {json.dumps(report, indent=1)};\n", encoding="utf-8", newline="\n")
    print("Done: docs/data.js")
