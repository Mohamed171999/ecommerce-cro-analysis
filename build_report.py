"""Run the queries in sql/ on the files in data/, and write the numbers for docs/index.html.

python build_report.py        (nothing to install)
"""

import csv
import json
import sqlite3
from math import erfc, sqrt
from pathlib import Path

HERE = Path(__file__).parent
QUERIES = ["funnel", "products", "checkout_test"]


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


def compare(old, old_total, new, new_total):
    """The difference between two rates in points, its 95% interval, and the p-value (two-proportion z-test)."""
    a, b = old / old_total, new / new_total
    error = sqrt(a * (1 - a) / old_total + b * (1 - b) / new_total)
    both = (old + new) / (old_total + new_total)
    z = (b - a) / sqrt(both * (1 - both) * (1 / old_total + 1 / new_total))
    return {
        "difference": round(100 * (b - a), 2),
        "low": round(100 * (b - a - 1.96 * error), 2),
        "high": round(100 * (b - a + 1.96 * error), 2),
        "p_value": round(erfc(abs(z) / sqrt(2)), 4),
    }


def read_report(connection):
    first_day, last_day = connection.execute("SELECT MIN(date), MAX(date) FROM web_funnel").fetchone()
    report = {"first_day": first_day, "last_day": last_day}
    for name in QUERIES:
        rows = connection.execute((HERE / "sql" / f"{name}.sql").read_text(encoding="utf-8"))
        report[name] = [{key: round(row[key], 1) if isinstance(row[key], float) else row[key] for key in row.keys()}
                        for row in rows]
    old, new = report["checkout_test"]
    report["test_differences"] = {
        name: compare(old[part], old[total], new[part], new[total])
        for name, part, total in [
            ("orders", "orders", "visitors"),
            ("returned", "returned", "orders"),
            ("cod_returned", "cod_returned", "cod_orders"),
            ("prepaid_returned", "prepaid_returned", "prepaid_orders"),
            ("kept", "kept", "visitors"),
        ]
    }
    return report


if __name__ == "__main__":
    report = read_report(load())
    (HERE / "docs" / "data.js").write_text(
        f"const REPORT = {json.dumps(report, indent=1)};\n", encoding="utf-8", newline="\n")
    print("Done: docs/data.js")
