-- Visits that reached each step. Days with a step that was not recorded are left out and counted.
SELECT device,
       SUM(visits)    FILTER (WHERE is_complete = 1) AS visits,
       SUM(viewed)    FILTER (WHERE is_complete = 1) AS viewed,
       SUM(added)     FILTER (WHERE is_complete = 1) AS added,
       SUM(checkout)  FILTER (WHERE is_complete = 1) AS checkout,
       SUM(purchased) FILTER (WHERE is_complete = 1) AS purchased,
       COUNT(*)       FILTER (WHERE is_complete = 1) AS days,
       COUNT(*)       FILTER (WHERE is_complete = 0) AS broken_days
FROM web_funnel
GROUP BY device
ORDER BY visits DESC;
