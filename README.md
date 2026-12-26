# Where do visitors stop before they buy?

An online store pays for visits, and most of them end without an order. This project finds the step where the store loses more visitors than it should, and what to try there.

> **All data here is synthetic.** It comes from a simulated store, not from any company. The problems were put in the data on purpose, so the results show the method and not a real improvement.

**[Open the report](https://mohamed171999.github.io/ecommerce-cro-analysis/)**

## The questions and the answers

| Part | Question | Answer for this store |
|---|---|---|
| **1. The path to the order** | At which step do we lose more visitors than we should? | The checkout on phones: 42% of started checkouts end in an order, against 65% on desktop |
| **2. Interest in each product** | Which products get views but few carts? | 3 of 40 products get 17% of all views, and 4% of those views end in the cart. For a typical product it is 13% |

**What to try first:** fix one thing in the phone checkout and show it to half of the phone visitors. To see a rise from 42% to 47%, the test needs about 3 weeks.

## How to read the funnel

The lowest rate is not always the problem. Only 14% of product visits on phones reach the cart, but on desktop it is 15%, so this is how people shop in this store. The checkout is different: the same store and the same products give 42% on one device and 65% on the other.

## Method

- **Rates.** Each step is compared with the step before it, on the same device. Both numbers come from web analytics.
- **Days with a missing step.** On 3 days the checkout event was not recorded on phones, and the store seemed to have more purchases than checkouts. These days are left out.
- **Weak product.** It has more views than the median product, and is added to the cart less than half as often.
- **Test length.** The number of checkouts needed to see a rise of 5 points, with 5% significance and 80% power.

## Limits

- The gap between phone and desktop is not all lost sales. People may look on a phone and buy on a computer.
- The numbers show where the problem is, not why. Recordings, a survey or a test are needed for that.
- Views and orders of a product are not linked visit by visit, so they compare products and are not an exact conversion rate.
- No test has been run yet. The report only plans it.

## Files

| Folder | What is in it |
|---|---|
| [`data/`](data) | Two clean tables, exported from the [data warehouse project](https://github.com/Mohamed171999/ecommerce-etl-data-warehouse) |
| [`sql/`](sql) | One query for each part |
| [`docs/`](docs) | The report page |

## Run it

Python is enough, there is nothing to install:

```
python build_report.py
```

Tests: `pip install -r requirements-dev.txt`, then `python -m pytest`.

The code was written with AI assistance.
