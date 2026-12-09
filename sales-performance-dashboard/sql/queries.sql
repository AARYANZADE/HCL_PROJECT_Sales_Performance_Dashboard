-- Core analytical SQL queries used for reporting and verification

-- 1. Monthly Revenue, Profit, and Margin
SELECT
    month,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) * 100.0 / NULLIF(SUM(revenue), 0), 2) AS margin_pct
FROM sales
GROUP BY month
ORDER BY month;

-- 2. Regional Performance Summary
SELECT
    region,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(target), 2) AS target,
    ROUND(SUM(revenue) * 100.0 / NULLIF(SUM(target), 0), 2) AS target_attainment_pct
FROM sales
GROUP BY region
ORDER BY revenue DESC;

-- 3. Top 10 Products by Revenue
SELECT
    product_name,
    category,
    SUM(quantity) AS units_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit
FROM sales
GROUP BY product_name, category
ORDER BY revenue DESC
LIMIT 10;
