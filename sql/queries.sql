-- Execute with sqlite3 sql/sales.db < sql/queries.sql, or any SQLite browser.
-- CU = unspecified currency units. Targets assumed additive at record level.
-- 1. KPI totals. Aggregate ratios AFTER summing; do not average row ratios.
SELECT COUNT(*) AS records, ROUND(SUM(revenue),2) AS revenue_cu,
 ROUND(SUM(target),2) AS target_cu, SUM(units_sold) AS units,
 ROUND(SUM(revenue)-SUM(target),2) AS variance_cu,
 100.0*SUM(revenue)/NULLIF(SUM(target),0) AS attainment_pct,
 AVG(discount_pct) AS average_discount_pct,
 SUM(discount_pct*revenue)/NULLIF(SUM(revenue),0) AS revenue_weighted_discount_pct
FROM sales;
-- 2. Regional attainment.
SELECT * FROM region_performance ORDER BY revenue DESC;
-- 3. Monthly comparison; April has only nine observed days.
SELECT *, revenue/observed_days AS revenue_per_observed_day
FROM monthly_performance ORDER BY month;
-- 4. Record-level category mix; products are NOT mapped to one category.
SELECT category, ROUND(SUM(revenue),2) AS revenue_cu,
 100.0*SUM(revenue)/(SELECT SUM(revenue) FROM sales) AS revenue_share_pct
FROM sales GROUP BY category ORDER BY revenue_cu DESC;
-- 5. Representative performance, with sample size and quantity context.
SELECT sales_rep, COUNT(*) AS records, SUM(units_sold) AS units,
 ROUND(SUM(revenue),2) AS revenue_cu, ROUND(SUM(target),2) AS target_cu,
 100.0*SUM(revenue)/NULLIF(SUM(target),0) AS attainment_pct
FROM sales GROUP BY sales_rep ORDER BY revenue_cu DESC;
-- 6. Drill-down example: region -> category -> product. Change the literal.
SELECT region, category, product_id, ROUND(SUM(revenue),2) AS revenue_cu,
 SUM(units_sold) AS units FROM sales
WHERE region='East' GROUP BY region,category,product_id ORDER BY revenue_cu DESC;
-- 7. Independent arithmetic check; expected mismatch_count=0.
SELECT COUNT(*) AS mismatch_count FROM sales
WHERE ABS(revenue-units_sold*unit_price)>0.005;
-- 8. Master-data warnings; expected 49 products and 20 representatives.
SELECT product_id, COUNT(DISTINCT category) AS category_count
FROM sales GROUP BY product_id HAVING COUNT(DISTINCT category)>1;
SELECT sales_rep, COUNT(DISTINCT region) AS region_count
FROM sales GROUP BY sales_rep HAVING COUNT(DISTINCT region)>1;
-- 9. Weak duplicate signal only: without an order key, do not delete automatically.
SELECT date,region,sales_rep,product_id,category,units_sold,unit_price,revenue,target,discount_pct,COUNT(*) AS copies
FROM sales GROUP BY date,region,sales_rep,product_id,category,units_sold,unit_price,revenue,target,discount_pct
HAVING COUNT(*)>1;
