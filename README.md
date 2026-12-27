# Where do visitors stop before they buy?

An online store pays for visits, and most of them end without an order. This project finds the step where the store loses more visitors than it should, and tests a fix for it.

> **All data here is synthetic.** It comes from a simulated store, not from any company. The problems were put in the data on purpose, so the results show the method and not a real improvement.

**[Open the report](https://mohamed171999.github.io/ecommerce-cro-analysis/)**

[![Share of visits that go on to the next step, phone and desktop](docs/funnel.png)](https://mohamed171999.github.io/ecommerce-cro-analysis/)

## The questions and the answers

| Part | Question | Answer for this store |
|---|---|---|
| **1. The path to the order** | At which step do we lose more visitors than we should? | The checkout on phones: 42% of started checkouts end in an order, against 65% on desktop |
| **2. Interest in each product** | Which products get views but few carts? | 3 of 40 products get 17% of all views, and 4% of those views end in the cart. For a typical product it is 13% |
| **3. A test of the fix** | Should the store move everyone to a shorter phone checkout? | Not yet. It brought 6 more orders per 100 visitors, but only 3 more were kept, and that gain can still be zero |

**What to do next:** put the detailed address back in the short checkout, keep the other fields out, and test again. Judge it by the orders that are kept.

## How to read the test

[![Orders kept and returned per 100 visitors, old and new checkout](docs/checkout-test.png)](https://mohamed171999.github.io/ecommerce-cro-analysis/)

| | Old page | New page | Difference | 95% range | p-value |
|---|---|---|---|---|---|
| Visitors who ordered | 41.1% | 47.0% | +5.9 | +2.5 to +9.3 | below 0.001 |
| Orders returned | 10.6% | 14.9% | +4.2 | +0.8 to +7.6 | 0.016 |
| Visitors with an order that was kept | 36.7% | 40.0% | +3.3 | 0.0 to +6.6 | 0.051 |

Looking at orders only, the new page wins. But more of its orders came back, mostly cash on delivery, and a returned order costs money without a sale. A likely reason is the missing address. The test cannot prove it, so the next test changes only that.

## How to read the funnel

The lowest rate is not always the problem. Only 14% of product visits on phones reach the cart, but on desktop it is 15%, so this is how people shop in this store. The checkout is different: the same store and the same products give 42% on one device and 65% on the other.

## Method

- **Rates.** Each step is compared with the step before it, on the same device. Both numbers come from web analytics.
- **Days with a missing step.** On 3 days the checkout event was not recorded on phones, and the store seemed to have more purchases than checkouts. These days are left out.
- **Weak product.** It has more views than the median product, and is added to the cart less than half as often.
- **Test length.** The number of checkouts needed to see a rise of 5 points, with 5% significance and 80% power.
- **Test result.** A two-proportion z-test and a 95% confidence interval for each rate. Visitors were split at random, and the two groups are almost the same size (1,669 and 1,662).

## Limits

- The gap between phone and desktop is not all lost sales. People may look on a phone and buy on a computer.
- The numbers show where the problem is, not why. Recordings, a survey or a test are needed for that.
- Views and orders of a product are not linked visit by visit, so they compare products and are not an exact conversion rate.
- The test is simulated, and its data was picked to be close to the rates set in [`make_test_data.py`](make_test_data.py). A real test gives one result, and it can be an unlucky one.
- Returns are the ones known on 26 December, so some of the last orders may still come back.
- The test was long enough for a rise of 5 points in orders. Kept orders rose less, so they need a longer test.

## Files

| Folder | What is in it |
|---|---|
| [`data/`](data) | Two clean tables, exported from the [data warehouse project](https://github.com/Mohamed171999/ecommerce-etl-data-warehouse), and the visitors of the test |
| [`sql/`](sql) | One query for each part |
| [`docs/`](docs) | The report page |

## Run it

Python is enough, there is nothing to install:

```
python build_report.py
```

Tests: `pip install -r requirements-dev.txt`, then `python -m pytest`.

The code was written with AI assistance.
