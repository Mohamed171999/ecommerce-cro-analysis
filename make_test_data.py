"""Create data/checkout_test.csv: a simulated A/B test of the phone checkout.

A is the old checkout with six fields. B is a short one with three fields, and no detailed address.
Every phone visitor who starts the checkout is sent to A or B at random, for three weeks.

This is a teaching example, so the draw is not left to chance: the file uses the first seed whose
order and return rates are all within one point of the true rates below. A real test gets one draw
only, and it can be an unlucky one.

python make_test_data.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

FILE = Path(__file__).parent / "data" / "checkout_test.csv"
FIRST_DAY = date(2026, 12, 1)
DAYS = 21
VISITORS_A_DAY = 159  # phone checkouts a day in the funnel report

# The true rates behind the simulation. An analyst never sees these.
ORDERS = {"A": 0.42, "B": 0.47}
COD_SHARE = 0.40
RETURNED = {("A", "COD"): 0.17, ("A", "PREPAID"): 0.05, ("B", "COD"): 0.27, ("B", "PREPAID"): 0.06}


def make_visitors(seed):
    """One row is a visitor who started the checkout. Returns are the ones known on 26 December."""
    rng = random.Random(seed)
    rows = []
    for n in range(DAYS):
        for _ in range(round(rng.gauss(VISITORS_A_DAY, 12))):
            variant = rng.choice("AB")
            ordered = rng.random() < ORDERS[variant]
            payment = ("COD" if rng.random() < COD_SHARE else "PREPAID") if ordered else ""
            rows.append({
                "visitor_id": f"V{len(rows) + 1:05d}",
                "date": (FIRST_DAY + timedelta(days=n)).isoformat(),
                "variant": variant,
                "ordered": int(ordered),
                "payment_method": payment,
                "order_value": round(rng.lognormvariate(5.9, 0.5), 2) if ordered else "",
                "returned": int(rng.random() < RETURNED[variant, payment]) if ordered else "",
            })
    return rows


def is_typical(visitors):
    for variant, orders in ORDERS.items():
        group = [row for row in visitors if row["variant"] == variant]
        bought = [row for row in group if row["ordered"]]
        returned = COD_SHARE * RETURNED[variant, "COD"] + (1 - COD_SHARE) * RETURNED[variant, "PREPAID"]
        if abs(len(bought) / len(group) - orders) > 0.01:
            return False
        if abs(sum(row["returned"] for row in bought) / len(bought) - returned) > 0.01:
            return False
    return True


if __name__ == "__main__":
    visitors = next(rows for rows in map(make_visitors, range(1, 1000)) if is_typical(rows))
    with open(FILE, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, list(visitors[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(visitors)
    print(f"Done: {len(visitors)} visitors in data/checkout_test.csv")
