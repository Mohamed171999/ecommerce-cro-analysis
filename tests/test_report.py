"""The report: calculated again without SQL, and its rules tried on small examples."""

import csv
import json
import sys
from pathlib import Path
from statistics import NormalDist, median

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE))
from build_report import compare, load, read_report  # noqa: E402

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


def test_checkout_test_matches_the_data():
    report = read_report(load())
    assert [found["variant"] for found in report["checkout_test"]] == ["A", "B"]
    for found in report["checkout_test"]:
        group = [row for row in rows("checkout_test") if row["variant"] == found["variant"]]
        bought = [row for row in group if row["ordered"] == "1"]
        back = [row for row in bought if row["returned"] == "1"]
        assert (found["visitors"], found["orders"], found["returned"]) == (len(group), len(bought), len(back))
        assert found["kept"] == len(bought) - len(back)
        for name, method in (("cod", "COD"), ("prepaid", "PREPAID")):
            assert found[f"{name}_orders"] == sum(row["payment_method"] == method for row in bought)
            assert found[f"{name}_returned"] == sum(row["payment_method"] == method for row in back)


def test_checkout_test_data_is_sound():
    visitors = rows("checkout_test")
    assert len({row["visitor_id"] for row in visitors}) == len(visitors)
    assert len({row["date"] for row in visitors}) == 21
    # Half and half: a very uneven split means that the visitors were not sent at random.
    in_a = sum(row["variant"] == "A" for row in visitors)
    assert abs(in_a - len(visitors) / 2) < 3 * (len(visitors) / 4) ** 0.5


def test_compare_on_a_known_example():
    # 100 of 1,000 against 130 of 1,000, worked out by hand: z = 0.03 / 0.014263 = 2.103.
    found = compare(100, 1000, 130, 1000)
    assert (found["difference"], found["low"], found["high"]) == (3.0, 0.21, 5.79)
    assert abs(found["p_value"] - 2 * (1 - NormalDist().cdf(2.1034))) < 0.0002
    assert compare(100, 1000, 100, 1000)["p_value"] == 1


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
