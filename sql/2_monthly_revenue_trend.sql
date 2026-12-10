use nexora_analytics;

-- =========================================================
-- 2.Monthly Revenue Trend
-- =========================================================



-- a. MONTHLY REVENUE + ORDERS + UNITS + AOV
-- ******************************************

WITH monthly_sales AS (
    SELECT
        YEAR(o.order_date) AS year,
        MONTH(o.order_date) AS month,

        COUNT(DISTINCT o.order_id) AS completed_orders,

        COUNT(DISTINCT o.customer_id) AS purchasing_customers,

        SUM(oi.quantity) AS units_sold,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        YEAR(o.order_date),
        MONTH(o.order_date)
),

monthly_analysis AS (
    SELECT
        year,
        month,
        completed_orders,
        purchasing_customers,
        units_sold,
        revenue,

        revenue / NULLIF(completed_orders, 0)
            AS average_order_value,

        LAG(revenue) OVER (
            ORDER BY year, month
        ) AS previous_month_revenue

    FROM monthly_sales
)

SELECT
    year,
    month,

    completed_orders,
    purchasing_customers,
    units_sold,

    ROUND(revenue, 2) AS revenue,

    ROUND(average_order_value, 2)
        AS average_order_value,

    ROUND(
        (
            revenue - previous_month_revenue
        )
        / NULLIF(previous_month_revenue, 0)
        * 100,
        2
    ) AS month_over_month_growth_pct

FROM monthly_analysis

ORDER BY
    year,
    month;


-- b. YEAR-OVER-YEAR REVENUE GROWTH
-- *********************************

WITH yearly_sales AS (

    SELECT
        YEAR(o.order_date) AS year,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY YEAR(o.order_date)
),

yearly_analysis AS (

    SELECT
        year,
        revenue,

        LAG(revenue) OVER (
            ORDER BY year
        ) AS previous_year_revenue

    FROM yearly_sales
)

SELECT
    year,

    ROUND(revenue, 2)
        AS revenue,

    ROUND(previous_year_revenue, 2)
        AS previous_year_revenue,

    ROUND(
        (
            revenue - previous_year_revenue
        )
        / NULLIF(previous_year_revenue, 0)
        * 100,
        2
    ) AS yoy_growth_pct

FROM yearly_analysis

ORDER BY year;


-- c. ORDER STATUS ANALYSIS
-- *************************

SELECT
    order_status,

    COUNT(*) AS order_count,

    ROUND(
        COUNT(*) /
        (SELECT COUNT(*) FROM orders)
        * 100,
        2
    ) AS percentage_of_all_orders

FROM orders

GROUP BY order_status

ORDER BY order_count DESC;



-- d. YEARLY SALES PERFORMANCE
-- ****************************

SELECT
    YEAR(o.order_date) AS year,

    COUNT(DISTINCT CASE
        WHEN o.order_status = 'Completed'
        THEN o.order_id
    END) AS completed_orders,

    COUNT(DISTINCT CASE
        WHEN o.order_status = 'Cancelled'
        THEN o.order_id
    END) AS cancelled_orders,

    COUNT(DISTINCT CASE
        WHEN o.order_status = 'Pending'
        THEN o.order_id
    END) AS pending_orders,

    SUM(
        CASE
            WHEN o.order_status = 'Completed'
            THEN oi.quantity
            ELSE 0
        END
    ) AS units_sold,

    ROUND(
        SUM(
            CASE
                WHEN o.order_status = 'Completed'
                THEN oi.quantity * oi.unit_price *
                     (1 - oi.discount_pct)
                ELSE 0
            END
        ),
        2
    ) AS revenue

FROM orders o

LEFT JOIN order_items oi
    ON o.order_id = oi.order_id

GROUP BY YEAR(o.order_date)

ORDER BY year;