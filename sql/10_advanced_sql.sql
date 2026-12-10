USE nexora_analytics;


-- ============================================================
-- SECTION 10: ADVANCED SQL ANALYSIS
-- ============================================================


-- a. CTE-BASED MONTHLY SALES ANALYSIS
-- ************************************
-- Uses Common Table Expressions (CTEs) to build a clean
-- monthly sales analysis.


WITH monthly_sales AS (

    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS sales_month,

        COUNT(DISTINCT o.order_id) AS orders,

        COUNT(DISTINCT o.customer_id) AS customers,

        SUM(oi.quantity) AS units_sold,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        DATE_FORMAT(o.order_date, '%Y-%m')
)

SELECT
    sales_month,
    orders,
    customers,
    units_sold,

    ROUND(
        revenue,
        2
    ) AS revenue,

    ROUND(
        revenue /
        NULLIF(orders, 0),
        2
    ) AS average_order_value

FROM monthly_sales

ORDER BY
    sales_month;



-- b. MONTH-OVER-MONTH GROWTH USING LAG()
-- ***************************************


WITH monthly_sales AS (

    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS sales_month,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        DATE_FORMAT(o.order_date, '%Y-%m')
),

monthly_comparison AS (

    SELECT
        sales_month,
        revenue,

        LAG(revenue) OVER (
            ORDER BY sales_month
        ) AS previous_month_revenue

    FROM monthly_sales
)

SELECT
    sales_month,

    ROUND(
        revenue,
        2
    ) AS revenue,

    ROUND(
        previous_month_revenue,
        2
    ) AS previous_month_revenue,

    ROUND(
        revenue - previous_month_revenue,
        2
    ) AS revenue_change,

    ROUND(
        (
            revenue - previous_month_revenue
        )
        /
        NULLIF(previous_month_revenue, 0) * 100,
        2
    ) AS mom_growth_pct

FROM monthly_comparison

ORDER BY
    sales_month;



-- c. LEAD() FOR FUTURE MONTH COMPARISON
-- **************************************


WITH monthly_sales AS (

    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS sales_month,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        DATE_FORMAT(o.order_date, '%Y-%m')
),

future_comparison AS (

    SELECT
        sales_month,
        revenue,

        LEAD(revenue) OVER (
            ORDER BY sales_month
        ) AS next_month_revenue

    FROM monthly_sales
)

SELECT
    sales_month,

    ROUND(
        revenue,
        2
    ) AS current_month_revenue,

    ROUND(
        next_month_revenue,
        2
    ) AS next_month_revenue,

    ROUND(
        next_month_revenue - revenue,
        2
    ) AS future_revenue_change,

    ROUND(
        (
            next_month_revenue - revenue
        )
        /
        NULLIF(revenue, 0) * 100,
        2
    ) AS next_month_growth_pct

FROM future_comparison

ORDER BY
    sales_month;



-- d. RUNNING REVENUE TOTAL
-- ************************


WITH monthly_sales AS (

    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS sales_month,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        DATE_FORMAT(o.order_date, '%Y-%m')
)

SELECT
    sales_month,

    ROUND(
        revenue,
        2
    ) AS monthly_revenue,

    ROUND(
        SUM(revenue) OVER (
            ORDER BY sales_month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ),
        2
    ) AS cumulative_revenue

FROM monthly_sales

ORDER BY
    sales_month;



-- e. PRODUCT RANKING WITH DENSE_RANK()
-- ************************************


WITH product_sales AS (

    SELECT
        p.product_id,
        p.product_name,
        p.category,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    JOIN products p
        ON oi.product_id = p.product_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        p.product_id,
        p.product_name,
        p.category
)

SELECT
    product_id,
    product_name,
    category,

    ROUND(
        revenue,
        2
    ) AS revenue,

    DENSE_RANK() OVER (
        PARTITION BY category
        ORDER BY revenue DESC
    ) AS category_revenue_rank

FROM product_sales

ORDER BY
    category,
    category_revenue_rank;



-- f. TOP 3 PRODUCTS WITHIN EACH CATEGORY
-- ***************************************


WITH product_sales AS (

    SELECT
        p.product_id,
        p.product_name,
        p.category,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    JOIN products p
        ON oi.product_id = p.product_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        p.product_id,
        p.product_name,
        p.category
),

ranked_products AS (

    SELECT
        product_id,
        product_name,
        category,
        revenue,

        ROW_NUMBER() OVER (
            PARTITION BY category
            ORDER BY revenue DESC
        ) AS product_rank

    FROM product_sales
)

SELECT
    product_id,
    product_name,
    category,

    ROUND(
        revenue,
        2
    ) AS revenue,

    product_rank

FROM ranked_products

WHERE product_rank <= 3

ORDER BY
    category,
    product_rank;



-- g. PARETO ANALYSIS OF PRODUCTS
-- ******************************


WITH product_sales AS (

    SELECT
        p.product_id,
        p.product_name,
        p.category,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    JOIN products p
        ON oi.product_id = p.product_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        p.product_id,
        p.product_name,
        p.category
),

pareto AS (

    SELECT
        product_id,
        product_name,
        category,
        revenue,

        SUM(revenue) OVER (
            ORDER BY revenue DESC
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS cumulative_revenue,

        SUM(revenue) OVER () AS total_revenue

    FROM product_sales
)

SELECT
    product_id,
    product_name,
    category,

    ROUND(
        revenue,
        2
    ) AS revenue,

    ROUND(
        cumulative_revenue,
        2
    ) AS cumulative_revenue,

    ROUND(
        cumulative_revenue /
        NULLIF(total_revenue, 0) * 100,
        2
    ) AS cumulative_revenue_pct,

    CASE
        WHEN cumulative_revenue /
             NULLIF(total_revenue, 0) <= 0.80
        THEN 'Top 80% Revenue Contributors'
        ELSE 'Remaining Products'
    END AS pareto_group

FROM pareto

ORDER BY
    revenue DESC;



-- h. CONDITIONAL AGGREGATION
-- **************************
-- Compares completed, cancelled and pending orders


SELECT
    COUNT(DISTINCT o.order_id) AS total_orders,

    COUNT(
        DISTINCT CASE
            WHEN o.order_status = 'Completed'
            THEN o.order_id
        END
    ) AS completed_orders,

    COUNT(
        DISTINCT CASE
            WHEN o.order_status = 'Cancelled'
            THEN o.order_id
        END
    ) AS cancelled_orders,

    COUNT(
        DISTINCT CASE
            WHEN o.order_status = 'Pending'
            THEN o.order_id
        END
    ) AS pending_orders,

    ROUND(
        COUNT(
            DISTINCT CASE
                WHEN o.order_status = 'Completed'
                THEN o.order_id
            END
        )
        /
        NULLIF(COUNT(DISTINCT o.order_id), 0) * 100,
        2
    ) AS completed_order_pct,

    ROUND(
        COUNT(
            DISTINCT CASE
                WHEN o.order_status = 'Cancelled'
                THEN o.order_id
            END
        )
        /
        NULLIF(COUNT(DISTINCT o.order_id), 0) * 100,
        2
    ) AS cancelled_order_pct,

    ROUND(
        COUNT(
            DISTINCT CASE
                WHEN o.order_status = 'Pending'
                THEN o.order_id
            END
        )
        /
        NULLIF(COUNT(DISTINCT o.order_id), 0) * 100,
        2
    ) AS pending_order_pct

FROM orders o;



-- i. YEARLY PERFORMANCE RANKING
-- *****************************
-- Ranks years based on revenue and compares each year
-- against the previous year.


WITH yearly_sales AS (

    SELECT
        YEAR(o.order_date) AS sales_year,

        COUNT(DISTINCT o.order_id) AS orders,

        COUNT(DISTINCT o.customer_id) AS customers,

        SUM(oi.quantity) AS units_sold,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue,

        SUM(
            oi.quantity * oi.cost_per_unit
        ) AS product_cost

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        YEAR(o.order_date)
),

yearly_analysis AS (

    SELECT
        sales_year,
        orders,
        customers,
        units_sold,
        revenue,
        product_cost,

        LAG(revenue) OVER (
            ORDER BY sales_year
        ) AS previous_year_revenue,

        DENSE_RANK() OVER (
            ORDER BY revenue DESC
        ) AS revenue_rank

    FROM yearly_sales
)

SELECT
    sales_year,
    orders,
    customers,
    units_sold,

    ROUND(
        revenue,
        2
    ) AS revenue,

    ROUND(
        product_cost,
        2
    ) AS product_cost,

    ROUND(
        revenue - product_cost,
        2
    ) AS gross_profit,

    ROUND(
        (
            revenue - product_cost
        )
        /
        NULLIF(revenue, 0) * 100,
        2
    ) AS gross_margin_pct,

    ROUND(
        previous_year_revenue,
        2
    ) AS previous_year_revenue,

    ROUND(
        (
            revenue - previous_year_revenue
        )
        /
        NULLIF(previous_year_revenue, 0) * 100,
        2
    ) AS yoy_growth_pct,

    revenue_rank

FROM yearly_analysis

ORDER BY
    sales_year;



-- j. CUSTOMER REVENUE RANKING
-- ***************************
-- Ranks customers according to lifetime revenue and identifies
-- their cumulative contribution to total customer revenue.


WITH customer_sales AS (

    SELECT
        o.customer_id,

        COUNT(DISTINCT o.order_id) AS completed_orders,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        o.customer_id
),

customer_ranking AS (

    SELECT
        customer_id,
        completed_orders,
        revenue,

        DENSE_RANK() OVER (
            ORDER BY revenue DESC
        ) AS revenue_rank,

        SUM(revenue) OVER (
            ORDER BY revenue DESC
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS cumulative_revenue,

        SUM(revenue) OVER () AS total_revenue

    FROM customer_sales
)

SELECT
    customer_id,
    completed_orders,

    ROUND(
        revenue,
        2
    ) AS lifetime_revenue,

    revenue_rank,

    ROUND(
        cumulative_revenue,
        2
    ) AS cumulative_revenue,

    ROUND(
        cumulative_revenue /
        NULLIF(total_revenue, 0) * 100,
        2
    ) AS cumulative_revenue_pct

FROM customer_ranking

ORDER BY
    revenue_rank;



-- k. CUSTOMER VALUE SEGMENTATION USING NTILE()
-- *********************************************
-- Divides customers into five equal groups based on lifetime revenue.


WITH customer_sales AS (

    SELECT
        o.customer_id,

        COUNT(DISTINCT o.order_id) AS completed_orders,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        o.customer_id
),

customer_segments AS (

    SELECT
        customer_id,
        completed_orders,
        revenue,

        NTILE(5) OVER (
            ORDER BY revenue
        ) AS revenue_quintile

    FROM customer_sales
)

SELECT
    revenue_quintile,

    COUNT(*) AS customers,

    ROUND(
        MIN(revenue),
        2
    ) AS minimum_revenue,

    ROUND(
        MAX(revenue),
        2
    ) AS maximum_revenue,

    ROUND(
        AVG(revenue),
        2
    ) AS average_revenue,

    ROUND(
        AVG(completed_orders),
        2
    ) AS average_orders

FROM customer_segments

GROUP BY
    revenue_quintile

ORDER BY
    revenue_quintile;



-- l. CONDITIONAL CUSTOMER SEGMENT ANALYSIS
-- ****************************************


WITH customer_sales AS (

    SELECT
        o.customer_id,

        COUNT(DISTINCT o.order_id) AS completed_orders,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        o.customer_id
)

SELECT

    CASE

        WHEN completed_orders >= 10
             AND revenue >= 100000
            THEN 'High Value Frequent'

        WHEN completed_orders >= 5
             AND revenue >= 50000
            THEN 'High Value'

        WHEN completed_orders >= 3
            THEN 'Regular'

        WHEN completed_orders = 2
            THEN 'Repeat'

        ELSE 'One-Time'

    END AS customer_segment,

    COUNT(*) AS customers,

    ROUND(
        AVG(completed_orders),
        2
    ) AS average_orders,

    ROUND(
        AVG(revenue),
        2
    ) AS average_customer_revenue,

    ROUND(
        SUM(revenue),
        2
    ) AS total_segment_revenue

FROM customer_sales

GROUP BY

    CASE

        WHEN completed_orders >= 10
             AND revenue >= 100000
            THEN 'High Value Frequent'

        WHEN completed_orders >= 5
             AND revenue >= 50000
            THEN 'High Value'

        WHEN completed_orders >= 3
            THEN 'Regular'

        WHEN completed_orders = 2
            THEN 'Repeat'

        ELSE 'One-Time'

    END

ORDER BY
    total_segment_revenue DESC;