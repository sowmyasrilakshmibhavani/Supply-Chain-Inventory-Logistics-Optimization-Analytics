
-- =====================================================
-- PROJECT 5: SUPPLY CHAIN, INVENTORY & LOGISTICS
-- OPTIMIZATION ANALYTICS
-- Database: supply_chain_analytics
-- Table: public.supply_chain
-- =====================================================


-- 1. TABLE OVERVIEW
SELECT COUNT(*) AS total_records
FROM public.supply_chain;

SELECT *
FROM public.supply_chain
LIMIT 10;


-- 2. OVERALL BUSINESS KPIs
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    COUNT(DISTINCT product_card_id) AS total_products,
    SUM(order_item_quantity) AS total_units_sold,
    ROUND(SUM(sales_per_customer)::numeric, 2) AS total_sales,
    ROUND(SUM(order_profit_per_order)::numeric, 2) AS total_profit,
    ROUND(AVG(days_for_shipping_real)::numeric, 2)
        AS average_shipping_days
FROM public.supply_chain;


-- 3. SALES AND PROFITABILITY
SELECT
    market,
    ROUND(SUM(sales_per_customer)::numeric, 2) AS total_sales,
    ROUND(SUM(order_profit_per_order)::numeric, 2) AS total_profit
FROM public.supply_chain
GROUP BY market
ORDER BY total_sales DESC;


-- 4. ORDER ANALYSIS
SELECT
    type AS order_type,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(order_item_quantity) AS units_sold
FROM public.supply_chain
GROUP BY type
ORDER BY total_orders DESC;


-- 5. CUSTOMER SEGMENTATION
SELECT
    customer_segment,
    COUNT(DISTINCT customer_id) AS total_customers,
    COUNT(DISTINCT order_id) AS total_orders
FROM public.supply_chain
GROUP BY customer_segment
ORDER BY total_customers DESC;


-- 6. PRODUCT AND CATEGORY PERFORMANCE
SELECT
    category_name,
    SUM(order_item_quantity) AS units_sold,
    ROUND(SUM(order_item_total)::numeric, 2) AS item_revenue,
    ROUND(SUM(order_profit_per_order)::numeric, 2) AS total_profit
FROM public.supply_chain
GROUP BY category_name
ORDER BY item_revenue DESC;


-- TOP 10 PRODUCTS
SELECT
    product_name,
    SUM(order_item_quantity) AS units_sold,
    ROUND(SUM(order_item_total)::numeric, 2) AS item_revenue
FROM public.supply_chain
GROUP BY product_name
ORDER BY units_sold DESC
LIMIT 10;


-- 7. DEMAND ANALYSIS
SELECT
    category_name,
    SUM(order_item_quantity) AS total_demand
FROM public.supply_chain
GROUP BY category_name
ORDER BY total_demand DESC;


-- 8. SHIPPING AND DELIVERY PERFORMANCE
SELECT
    shipping_mode,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(AVG(days_for_shipping_real)::numeric, 2)
        AS actual_shipping_days,
    ROUND(AVG(days_for_shipment_scheduled)::numeric, 2)
        AS scheduled_shipping_days
FROM public.supply_chain
GROUP BY shipping_mode
ORDER BY actual_shipping_days;


-- DELIVERY STATUS
SELECT
    delivery_status,
    COUNT(DISTINCT order_id) AS total_orders
FROM public.supply_chain
GROUP BY delivery_status
ORDER BY total_orders DESC;


-- 9. LATE DELIVERY RISK
SELECT
    late_delivery_risk,
    COUNT(DISTINCT order_id) AS total_orders
FROM public.supply_chain
GROUP BY late_delivery_risk
ORDER BY late_delivery_risk;


-- 10. GEOGRAPHICAL ANALYSIS
SELECT
    customer_country,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(order_item_total)::numeric, 2) AS total_revenue
FROM public.supply_chain
GROUP BY customer_country
ORDER BY total_revenue DESC
LIMIT 10;


-- TOP 10 STATES
SELECT
    customer_state,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(order_item_total)::numeric, 2) AS total_revenue
FROM public.supply_chain
GROUP BY customer_state
ORDER BY total_revenue DESC
LIMIT 10;


-- 11. REGIONAL ANALYSIS
SELECT
    order_region,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(order_item_total)::numeric, 2) AS total_revenue
FROM public.supply_chain
GROUP BY order_region
ORDER BY total_revenue DESC;


-- 12. MONTHLY SALES TREND
SELECT
    DATE_TRUNC(
        'month',
        TO_TIMESTAMP(order_date_dateorders, 'YYYY-MM-DD HH24:MI:SS')
    ) AS sales_month,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(order_item_total)::numeric, 2) AS monthly_revenue
FROM public.supply_chain
GROUP BY sales_month
ORDER BY sales_month;


-- 13. DEPARTMENT PERFORMANCE
SELECT
    department_name,
    SUM(order_item_quantity) AS units_sold,
    ROUND(SUM(order_item_total)::numeric, 2) AS total_revenue
FROM public.supply_chain
GROUP BY department_name
ORDER BY total_revenue DESC;


-- 14. PROFIT BY CATEGORY
SELECT
    category_name,
    ROUND(AVG(order_profit_per_order)::numeric, 2)
        AS average_profit_per_record
FROM public.supply_chain
GROUP BY category_name
ORDER BY average_profit_per_record DESC;


-- 15. SHIPPING DELAY ANALYSIS
SELECT
    shipping_mode,
    COUNT(*) AS total_records,
    SUM(
        CASE
            WHEN days_for_shipping_real >
                 days_for_shipment_scheduled THEN 1
            ELSE 0
        END
    ) AS delayed_records
FROM public.supply_chain
GROUP BY shipping_mode
ORDER BY delayed_records DESC;


-- 16. CUSTOMER COUNTRY PERFORMANCE
SELECT
    customer_country,
    COUNT(DISTINCT customer_id) AS customers,
    COUNT(DISTINCT order_id) AS orders
FROM public.supply_chain
GROUP BY customer_country
ORDER BY orders DESC;


-- 17. ORDER TYPE ANALYSIS

SELECT
    type AS order_type,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(order_item_quantity) AS total_units_sold,
    ROUND(SUM(order_item_total)::numeric, 2) AS total_revenue
FROM public.supply_chain
GROUP BY type
ORDER BY total_orders DESC;

-- 18. ORDER QUANTITY ANALYSIS
SELECT
    order_item_quantity,
    COUNT(*) AS record_count
FROM public.supply_chain
GROUP BY order_item_quantity
ORDER BY order_item_quantity;


-- 19. CUSTOMER SEGMENT PROFITABILITY
SELECT
    customer_segment,
    ROUND(SUM(order_profit_per_order)::numeric, 2) AS total_profit
FROM public.supply_chain
GROUP BY customer_segment
ORDER BY total_profit DESC;


-- 20. FINAL DELIVERY PERFORMANCE SUMMARY
SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE late_delivery_risk = 1
    ) AS late_risk_records,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE late_delivery_risk = 1
        ) / NULLIF(COUNT(*), 0), 2
    ) AS late_risk_percentage
FROM public.supply_chain;
SELECT COUNT(*) AS total_records
FROM public.supply_chain;
