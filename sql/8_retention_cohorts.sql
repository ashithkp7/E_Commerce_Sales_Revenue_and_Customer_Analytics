USE nexora_analytics;


-- ============================================================
-- SECTION 8: CUSTOMER RETENTION & COHORTS
-- ============================================================


-- a. FIRST PURCHASE MONTH
-- ************************
-- Identifies each customer's first completed purchase month.

WITH first_purchase AS (
    SELECT
        o.customer_id,
        MIN(o.order_date) AS first_purchase_date
    FROM orders o
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id
)

SELECT
    customer_id,
    first_purchase_date,
    DATE_FORMAT(first_purchase_date, '%Y-%m') AS first_purchase_month
FROM first_purchase
ORDER BY first_purchase_date;



-- b. NEW VS REPEAT CUSTOMERS
-- ***************************
-- Classifies customers based on their completed purchase count.

WITH customer_orders AS (
    SELECT
        o.customer_id,
        COUNT(DISTINCT o.order_id) AS completed_orders
    FROM orders o
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id
)


SELECT
    CASE
        WHEN completed_orders = 1
            THEN 'New Customer'
        ELSE 'Repeat Customer'
    END AS customer_type,

    COUNT(*) AS customers,

    ROUND(
        COUNT(*) /
        SUM(COUNT(*)) OVER () * 100,
        2
    ) AS customer_share_pct,

    ROUND(
        AVG(completed_orders),
        2
    ) AS average_completed_orders

FROM customer_orders

GROUP BY
    CASE
        WHEN completed_orders = 1
            THEN 'New Customer'
        ELSE 'Repeat Customer'
    END

ORDER BY
    customers DESC;



-- c. MONTHLY REPEAT PURCHASE RATE
-- ********************************
-- Measures how many customers in each month had already purchased before that month.

WITH monthly_customer_orders AS (

    SELECT DISTINCT
        DATE_FORMAT(o.order_date, '%Y-%m') AS order_month,
        o.customer_id
    FROM orders o
    WHERE o.order_status = 'Completed'
),

customer_first_month AS (

    SELECT
        customer_id,
        MIN(order_month) AS first_purchase_month
    FROM monthly_customer_orders
    GROUP BY customer_id
)

SELECT
    m.order_month,

    COUNT(*) AS active_customers,

    SUM(
        CASE
            WHEN m.order_month > c.first_purchase_month
                THEN 1
            ELSE 0
        END
    ) AS repeat_customers,

    SUM(
        CASE
            WHEN m.order_month = c.first_purchase_month
                THEN 1
            ELSE 0
        END
    ) AS new_customers,

    ROUND(
        SUM(
            CASE
                WHEN m.order_month > c.first_purchase_month
                    THEN 1
                ELSE 0
            END
        )
        /
        NULLIF(COUNT(*), 0) * 100,
        2
    ) AS repeat_customer_rate_pct

FROM monthly_customer_orders m

JOIN customer_first_month c
    ON m.customer_id = c.customer_id

GROUP BY
    m.order_month

ORDER BY
    m.order_month;



-- d. COHORT CUSTOMER RETENTION
-- *****************************
-- Groups customers by the month of their first purchase and tracks how many remain active in later months.

WITH customer_orders AS (

    SELECT DISTINCT
        o.customer_id,
        DATE_FORMAT(o.order_date, '%Y-%m-01') AS order_month
    FROM orders o
    WHERE o.order_status = 'Completed'
),

customer_cohort AS (

    SELECT
        customer_id,
        MIN(order_month) AS cohort_month
    FROM customer_orders
    GROUP BY customer_id
),

cohort_activity AS (

    SELECT
        c.cohort_month,
        o.order_month,
        COUNT(DISTINCT o.customer_id) AS active_customers
    FROM customer_cohort c

    JOIN customer_orders o
        ON c.customer_id = o.customer_id

    GROUP BY
        c.cohort_month,
        o.order_month
)

SELECT
    cohort_month,
    order_month,

    TIMESTAMPDIFF(
        MONTH,
        cohort_month,
        order_month
    ) AS month_number,

    active_customers

FROM cohort_activity

ORDER BY
    cohort_month,
    order_month;



-- e. COHORT RETENTION PERCENTAGE
-- *******************************
-- Converts cohort activity into retention percentages.

WITH customer_orders AS (

    SELECT DISTINCT
        o.customer_id,
        DATE_FORMAT(o.order_date, '%Y-%m-01') AS order_month
    FROM orders o
    WHERE o.order_status = 'Completed'
),

customer_cohort AS (

    SELECT
        customer_id,
        MIN(order_month) AS cohort_month
    FROM customer_orders
    GROUP BY customer_id
),

cohort_activity AS (

    SELECT
        c.cohort_month,
        o.order_month,
        COUNT(DISTINCT o.customer_id) AS active_customers
    FROM customer_cohort c

    JOIN customer_orders o
        ON c.customer_id = o.customer_id
       AND o.order_month >= c.cohort_month

    GROUP BY
        c.cohort_month,
        o.order_month
),

cohort_size AS (

    SELECT
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_customers
    FROM customer_cohort
    GROUP BY cohort_month
)

SELECT
    ca.cohort_month,
    ca.order_month,

    TIMESTAMPDIFF(
        MONTH,
        ca.cohort_month,
        ca.order_month
    ) AS month_number,

    cs.cohort_customers,

    ca.active_customers,

    ROUND(
        ca.active_customers /
        NULLIF(cs.cohort_customers, 0) * 100,
        2
    ) AS retention_pct

FROM cohort_activity ca

JOIN cohort_size cs
    ON ca.cohort_month = cs.cohort_month

ORDER BY
    ca.cohort_month,
    ca.order_month;



-- f. CUSTOMER LIFETIME BEHAVIOR
-- *****************************
-- Measures the long-term purchasing behavior of customers.

WITH customer_lifetime AS (

    SELECT
        o.customer_id,

        COUNT(DISTINCT o.order_id) AS completed_orders,

        MIN(o.order_date) AS first_purchase_date,

        MAX(o.order_date) AS last_purchase_date,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS lifetime_revenue,

        SUM(oi.quantity) AS lifetime_units

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        o.customer_id
)

SELECT
    customer_id,

    completed_orders,

    first_purchase_date,

    last_purchase_date,

    DATEDIFF(
        last_purchase_date,
        first_purchase_date
    ) AS customer_lifetime_days,

    lifetime_units,

    ROUND(
        lifetime_revenue,
        2
    ) AS lifetime_revenue,

    ROUND(
        lifetime_revenue /
        NULLIF(completed_orders, 0),
        2
    ) AS revenue_per_order

FROM customer_lifetime

ORDER BY
    lifetime_revenue DESC;



-- g. CUSTOMER RETENTION SUMMARY
-- ******************************
-- Provides an overall retention snapshot for the business.

WITH customer_orders AS (

    SELECT
        o.customer_id,
        COUNT(DISTINCT o.order_id) AS completed_orders,

        MIN(o.order_date) AS first_purchase_date,

        MAX(o.order_date) AS last_purchase_date

    FROM orders o

    WHERE o.order_status = 'Completed'

    GROUP BY
        o.customer_id
)

SELECT

    COUNT(*) AS purchasing_customers,

    SUM(
        CASE
            WHEN completed_orders = 1
                THEN 1
            ELSE 0
        END
    ) AS one_time_customers,

    SUM(
        CASE
            WHEN completed_orders > 1
                THEN 1
            ELSE 0
        END
    ) AS repeat_customers,

    ROUND(
        SUM(
            CASE
                WHEN completed_orders > 1
                    THEN 1
                ELSE 0
            END
        )
        /
        NULLIF(COUNT(*), 0) * 100,
        2
    ) AS repeat_customer_rate_pct,

    ROUND(
        AVG(completed_orders),
        2
    ) AS average_orders_per_customer,

    ROUND(
        AVG(
            DATEDIFF(
                last_purchase_date,
                first_purchase_date
            )
        ),
        2
    ) AS average_customer_lifetime_days

FROM customer_orders;