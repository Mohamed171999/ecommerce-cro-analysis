"""The report: calculated again without SQL, and its rules tried on small examples."""

import csv
import json
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE))
from build_report import load, read_report  # noqa: E402

STEPS = ["visits", "viewed", "added", "checkout", "purchased"]


def rows(name):
    with open(HERE / "data" / f"{name}.csv", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_funnel_matches_the_data():
    for found in read_report(load())["funnel"]:
        days = [row for row in rows("web_funnel") if row["device"] == found["device"]]
        # Calculated here from the steps themselves, not from is_complete.
        good = [row for row in days if all(int(row[a]) >= int(row[b]) for a, b in zip(STEPS, STEPS[1:]))]
        assert (found["days"], found["broken_days"]) == (len(good), len(days) - len(good))
        assert [found[step] for step in STEPS] == [sum(int(row[step]) for row in good) for step in STEPS]


def test_products_match_the_data():
    totals = {}
    for row in rows("product_interest"):
        item = totals.setdefault(row["product_id"], [0, 0, 0])
        for i, column in enumerate(("views", "added_to_cart", "orders")):
            item[i] += int(row[column])
    typical_views = median(views for views, _, _ in totals.values())
    typical_rate = median(added / views for views, added, _ in totals.values())
    found = read_report(load())["products"]
    assert len(found) == len(totals)
    for product in found:
        views, added, orders = totals[product["product_id"]]
        assert (product["views"], product["added"], product["orders"]) == (views, added, orders)
        assert bool(product["is_weak"]) == (views > typical_views and added / views < typical_rate / 2)
        assert product["typical_percent"] == round(100 * typical_rate, 1)


def test_a_day_with_a_missing_step_does_not_change_the_rates():
    database = load()
    before = read_report(database)["funnel"]
    database.execute("INSERT INTO web_funnel VALUES ('2026-11-15', 'mobile', 4000, 2500, 340, 18, 72, 0)")
    after = read_report(database)["funnel"]
    assert [row["checkout"] for row in after] == [row["checkout"] for row in before]
    assert after[0]["broken_days"] == before[0]["broken_days"] + 1


def test_published_report_is_up_to_date():
    published = (HERE / "docs" / "data.js").read_text(encoding="utf-8")
    assert json.loads(published.removeprefix("const REPORT = ").rstrip().rstrip(";")) == read_report(load())
