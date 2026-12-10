use nexora_analytics;

-- =========================================================
-- 3. Customer Analysis
-- =========================================================



-- a. NEW VS REPEAT CUSTOMERS
-- ***************************

WITH customer_orders AS (
    SELECT
        o.customer_id,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM orders o
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id
)

SELECT
    CASE
        WHEN order_count = 1 THEN 'New / One-time Customer'
        ELSE 'Repeat Customer'
    END AS customer_type,

    COUNT(*) AS customer_count,

    ROUND(
        COUNT(*) /
        (SELECT COUNT(*) FROM customer_orders)
        * 100,
        2
    ) AS percentage_of_customers

FROM customer_orders

GROUP BY
    CASE
        WHEN order_count = 1 THEN 'New / One-time Customer'
        ELSE 'Repeat Customer'
    END

ORDER BY customer_count DESC;



-- b. CUSTOMER PURCHASE FREQUENCY
-- *******************************

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS total_orders
    FROM orders
    WHERE order_status = 'Completed'
    GROUP BY customer_id
)

SELECT
    total_orders AS purchase_frequency,
    COUNT(*) AS customer_count
FROM customer_orders
GROUP BY total_orders
ORDER BY total_orders;



-- c. CUSTOMER REVENUE
-- ********************

WITH customer_revenue AS (
    SELECT
        o.customer_id,

        COUNT(DISTINCT o.order_id) AS total_orders,

        SUM(oi.quantity) AS total_units,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY o.customer_id
)

SELECT
    customer_id,
    total_orders,
    total_units,
    ROUND(revenue, 2) AS revenue

FROM customer_revenue

ORDER BY revenue DESC;



-- d. AVERAGE CUSTOMER VALUE
-- **************************

WITH customer_revenue AS (
    SELECT
        o.customer_id,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY o.customer_id
)

SELECT
    COUNT(*) AS purchasing_customers,

    ROUND(
        SUM(revenue),
        2
    ) AS total_customer_revenue,

    ROUND(
        AVG(revenue),
        2
    ) AS average_customer_value,

    ROUND(
        MIN(revenue),
        2
    ) AS minimum_customer_value,

    ROUND(
        MAX(revenue),
        2
    ) AS maximum_customer_value,

    ROUND(
        SUM(revenue) /
        NULLIF(COUNT(*), 0),
        2
    ) AS revenue_per_customer

FROM customer_revenue;



-- e. INACTIVE CUSTOMERS
-- Customers who have not completed an order in the
-- last 180 days of the dataset
-- *********************************

WITH last_customer_order AS (

    SELECT
        customer_id,
        MAX(order_date) AS last_order_date
    FROM orders
    WHERE order_status = 'Completed'
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS inactive_customers,

    ROUND(
        COUNT(*) /
        (SELECT COUNT(*) FROM customers)
        * 100,
        2
    ) AS percentage_of_all_customers

FROM customers c

LEFT JOIN last_customer_order l
    ON c.customer_id = l.customer_id

WHERE
    l.last_order_date IS NULL
    OR l.last_order_date < (
        SELECT MAX(order_date)
        FROM orders
    ) - INTERVAL 180 DAY;



-- f. CUSTOMER VALUE DISTRIBUTION
-- *********************************

WITH customer_revenue AS (

    SELECT
        o.customer_id,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY o.customer_id
)

SELECT
    CASE
        WHEN revenue < 10000 THEN 'Under ₹10K'
        WHEN revenue < 25000 THEN '₹10K - ₹25K'
        WHEN revenue < 50000 THEN '₹25K - ₹50K'
        WHEN revenue < 100000 THEN '₹50K - ₹1L'
        ELSE 'Above ₹1L'
    END AS customer_value_segment,

    COUNT(*) AS customer_count,

    ROUND(
        SUM(revenue),
        2
    ) AS segment_revenue,

    ROUND(
        AVG(revenue),
        2
    ) AS average_customer_value

FROM customer_revenue

GROUP BY
    CASE
        WHEN revenue < 10000 THEN 'Under ₹10K'
        WHEN revenue < 25000 THEN '₹10K - ₹25K'
        WHEN revenue < 50000 THEN '₹25K - ₹50K'
        WHEN revenue < 100000 THEN '₹50K - ₹1L'
        ELSE 'Above ₹1L'
    END

ORDER BY
    MIN(revenue);