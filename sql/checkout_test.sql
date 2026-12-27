-- One row for each checkout page: who saw it, who ordered, and which orders came back.
SELECT variant,
       COUNT(*)                                                              AS visitors,
       MIN(date)                                                             AS first_day,
       MAX(date)                                                             AS last_day,
       COUNT(*) FILTER (WHERE ordered = 1)                                   AS orders,
       COUNT(*) FILTER (WHERE returned = 1)                                  AS returned,
       COUNT(*) FILTER (WHERE ordered = 1 AND returned = 0)                  AS kept,
       COUNT(*) FILTER (WHERE payment_method = 'COD')                        AS cod_orders,
       COUNT(*) FILTER (WHERE payment_method = 'COD' AND returned = 1)       AS cod_returned,
       COUNT(*) FILTER (WHERE payment_method = 'PREPAID')                    AS prepaid_orders,
       COUNT(*) FILTER (WHERE payment_method = 'PREPAID' AND returned = 1)   AS prepaid_returned,
       AVG(order_value) FILTER (WHERE ordered = 1)                           AS average_order
FROM checkout_test
GROUP BY variant
ORDER BY variant;
