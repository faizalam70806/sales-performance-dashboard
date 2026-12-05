-- SQLite 3. All region/category attributes remain on the fact record.
-- A generated record_id identifies source-row order, not a verified order/invoice ID.
PRAGMA foreign_keys=ON;
CREATE TABLE sales (
 record_id INTEGER PRIMARY KEY,
 date TEXT NOT NULL CHECK(date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
 region TEXT NOT NULL,
 sales_rep TEXT NOT NULL,
 product_id TEXT NOT NULL,
 category TEXT NOT NULL,
 units_sold INTEGER NOT NULL CHECK(units_sold >= 0),
 unit_price REAL NOT NULL CHECK(unit_price >= 0),
 revenue REAL NOT NULL CHECK(revenue >= 0),
 target REAL NOT NULL CHECK(target >= 0),
 discount_pct REAL NOT NULL CHECK(discount_pct BETWEEN 0 AND 100)
);
CREATE INDEX ix_sales_date ON sales(date);
CREATE INDEX ix_sales_region_category ON sales(region,category);
CREATE INDEX ix_sales_rep ON sales(sales_rep);
CREATE VIEW region_performance AS
 SELECT region, COUNT(*) AS records, SUM(units_sold) AS units_sold,
 ROUND(SUM(revenue),2) AS revenue, ROUND(SUM(target),2) AS target,
 ROUND(SUM(revenue)-SUM(target),2) AS variance,
 100.0*SUM(revenue)/NULLIF(SUM(target),0) AS attainment_pct
 FROM sales GROUP BY region;
CREATE VIEW monthly_performance AS
 SELECT substr(date,1,7) AS month, COUNT(DISTINCT date) AS observed_days,
 ROUND(SUM(revenue),2) AS revenue, ROUND(SUM(target),2) AS target,
 100.0*SUM(revenue)/NULLIF(SUM(target),0) AS attainment_pct
 FROM sales GROUP BY substr(date,1,7);
