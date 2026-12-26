-- Interest from web analytics next to real orders, for each product.
WITH products AS (
    SELECT product_id, MIN(product_name) AS name, SUM(views) AS views, SUM(added_to_cart) AS added, SUM(orders) AS orders,
           100.0 * SUM(added_to_cart) / SUM(views) AS cart_percent
    FROM product_interest
    GROUP BY product_id
    HAVING SUM(views) > 0
),
ranked AS (
    SELECT views, cart_percent, COUNT(*) OVER () AS total,
           ROW_NUMBER() OVER (ORDER BY views) AS views_rank, ROW_NUMBER() OVER (ORDER BY cart_percent) AS cart_rank
    FROM products
),
typical AS (
    -- The median: the product in the middle, or the average of the two in the middle.
    SELECT AVG(views)        FILTER (WHERE views_rank IN ((total + 1) / 2, (total + 2) / 2)) AS views,
           AVG(cart_percent) FILTER (WHERE cart_rank  IN ((total + 1) / 2, (total + 2) / 2)) AS cart_percent
    FROM ranked
)
SELECT p.*, t.cart_percent AS typical_percent,
       -- Seen more than most products, and added to the cart less than half as often.
       p.views > t.views AND p.cart_percent < t.cart_percent / 2 AS is_weak
FROM products p
CROSS JOIN typical t
ORDER BY p.views DESC, p.product_id;
