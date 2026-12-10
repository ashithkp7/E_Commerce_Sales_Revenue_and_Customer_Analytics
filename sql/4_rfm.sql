USE nexora_analytics;

-- =========================================================
-- 4. RFM Analysis
-- =========================================================



-- a. CUSTOMER RFM VALUES
-- ***********************

WITH customer_rfm AS (

    SELECT
        o.customer_id,

        DATEDIFF(
            (SELECT MAX(order_date)
             FROM orders
             WHERE order_status = 'Completed'),
            MAX(o.order_date)
        ) AS recency,

        COUNT(DISTINCT o.order_id) AS frequency,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS monetary

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY o.customer_id
)

SELECT
    customer_id,
    recency,
    frequency,
    ROUND(monetary, 2) AS monetary

FROM customer_rfm

ORDER BY monetary DESC;



-- b. RFM SCORES
-- **************

WITH customer_rfm AS (

    SELECT
        o.customer_id,

        DATEDIFF(
            (SELECT MAX(order_date)
             FROM orders
             WHERE order_status = 'Completed'),
            MAX(o.order_date)
        ) AS recency,

        COUNT(DISTINCT o.order_id) AS frequency,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS monetary

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY o.customer_id
),

rfm_ranked AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,

        ROW_NUMBER() OVER (
            ORDER BY recency DESC, customer_id
        ) AS recency_row,

        ROW_NUMBER() OVER (
            ORDER BY frequency ASC, customer_id
        ) AS frequency_row,

        ROW_NUMBER() OVER (
            ORDER BY monetary ASC, customer_id
        ) AS monetary_row,

        COUNT(*) OVER () AS total_customers

    FROM customer_rfm
),

rfm_scores AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,

        FLOOR(
            (recency_row - 1) * 5.0 / total_customers
        ) + 1 AS recency_score,

        FLOOR(
            (frequency_row - 1) * 5.0 / total_customers
        ) + 1 AS frequency_score,

        FLOOR(
            (monetary_row - 1) * 5.0 / total_customers
        ) + 1 AS monetary_score

    FROM rfm_ranked
)

SELECT
    customer_id,
    recency,
    frequency,
    ROUND(monetary, 2) AS monetary,

    recency_score,
    frequency_score,
    monetary_score,

    CONCAT(
        recency_score,
        frequency_score,
        monetary_score
    ) AS rfm_score

FROM rfm_scores

ORDER BY
    recency_score DESC,
    frequency_score DESC,
    monetary_score DESC;



-- c. CUSTOMER SEGMENTATION
-- **************************

WITH customer_rfm AS (

    SELECT
        o.customer_id,

        DATEDIFF(
            (SELECT MAX(order_date)
             FROM orders
             WHERE order_status = 'Completed'),
            MAX(o.order_date)
        ) AS recency,

        COUNT(DISTINCT o.order_id) AS frequency,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS monetary

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY o.customer_id
),

rfm_ranked AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,

        ROW_NUMBER() OVER (
            ORDER BY recency DESC, customer_id
        ) AS recency_row,

        ROW_NUMBER() OVER (
            ORDER BY frequency ASC, customer_id
        ) AS frequency_row,

        ROW_NUMBER() OVER (
            ORDER BY monetary ASC, customer_id
        ) AS monetary_row,

        COUNT(*) OVER () AS total_customers

    FROM customer_rfm
),

rfm_scores AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,

        FLOOR(
            (recency_row - 1) * 5.0 / total_customers
        ) + 1 AS recency_score,

        FLOOR(
            (frequency_row - 1) * 5.0 / total_customers
        ) + 1 AS frequency_score,

        FLOOR(
            (monetary_row - 1) * 5.0 / total_customers
        ) + 1 AS monetary_score

    FROM rfm_ranked
),

segmented_customers AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,
        recency_score,
        frequency_score,
        monetary_score,

        CASE

            WHEN recency_score >= 4
             AND frequency_score >= 4
             AND monetary_score >= 4
                THEN 'Champions'

            WHEN recency_score >= 4
             AND frequency_score >= 3
                THEN 'Loyal Customers'

            WHEN recency_score >= 4
             AND frequency_score <= 2
                THEN 'New / Promising'

            WHEN recency_score <= 2
             AND frequency_score >= 4
                THEN 'At Risk High Value'

            WHEN recency_score <= 2
             AND frequency_score <= 2
                THEN 'Lost Customers'

            WHEN monetary_score >= 4
             AND recency_score <= 3
                THEN 'High Value At Risk'

            ELSE 'Potential Loyalists'

        END AS customer_segment

    FROM rfm_scores
)

SELECT
    customer_segment,
    COUNT(*) AS customer_count,

    ROUND(
        SUM(monetary),
        2
    ) AS segment_revenue,

    ROUND(
        AVG(monetary),
        2
    ) AS average_customer_value,

    ROUND(
        AVG(frequency),
        2
    ) AS average_frequency,

    ROUND(
        AVG(recency),
        2
    ) AS average_recency_days

FROM segmented_customers

GROUP BY customer_segment

ORDER BY segment_revenue DESC;



-- d. RFM SEGMENT CUSTOMER DETAILS
-- ********************************

WITH customer_rfm AS (

    SELECT
        o.customer_id,

        DATEDIFF(
            (SELECT MAX(order_date)
             FROM orders
             WHERE order_status = 'Completed'),
            MAX(o.order_date)
        ) AS recency,

        COUNT(DISTINCT o.order_id) AS frequency,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS monetary

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY o.customer_id
),

rfm_ranked AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,

        ROW_NUMBER() OVER (
            ORDER BY recency DESC, customer_id
        ) AS recency_row,

        ROW_NUMBER() OVER (
            ORDER BY frequency ASC, customer_id
        ) AS frequency_row,

        ROW_NUMBER() OVER (
            ORDER BY monetary ASC, customer_id
        ) AS monetary_row,

        COUNT(*) OVER () AS total_customers

    FROM customer_rfm
),

rfm_scores AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,

        FLOOR(
            (recency_row - 1) * 5.0 / total_customers
        ) + 1 AS recency_score,

        FLOOR(
            (frequency_row - 1) * 5.0 / total_customers
        ) + 1 AS frequency_score,

        FLOOR(
            (monetary_row - 1) * 5.0 / total_customers
        ) + 1 AS monetary_score

    FROM rfm_ranked
)

SELECT
    customer_id,
    recency,
    frequency,
    ROUND(monetary, 2) AS monetary,

    recency_score,
    frequency_score,
    monetary_score,

    CONCAT(
        recency_score,
        frequency_score,
        monetary_score
    ) AS rfm_score,

    CASE

        WHEN recency_score >= 4
         AND frequency_score >= 4
         AND monetary_score >= 4
            THEN 'Champions'

        WHEN recency_score >= 4
         AND frequency_score >= 3
            THEN 'Loyal Customers'

        WHEN recency_score >= 4
         AND frequency_score <= 2
            THEN 'New / Promising'

        WHEN recency_score <= 2
         AND frequency_score >= 4
            THEN 'At Risk High Value'

        WHEN recency_score <= 2
         AND frequency_score <= 2
            THEN 'Lost Customers'

        WHEN monetary_score >= 4
         AND recency_score <= 3
            THEN 'High Value At Risk'

        ELSE 'Potential Loyalists'

    END AS customer_segment

FROM rfm_scores

ORDER BY monetary DESC;



-- e. RFM BOUNDARY DIAGNOSTIC
-- ****************************

WITH customer_rfm AS (

    SELECT
        o.customer_id,

        DATEDIFF(
            (SELECT MAX(order_date)
             FROM orders
             WHERE order_status = 'Completed'),
            MAX(o.order_date)
        ) AS recency,

        COUNT(DISTINCT o.order_id) AS frequency,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS monetary

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY o.customer_id
),

rfm_ranked AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,

        ROW_NUMBER() OVER (
            ORDER BY recency DESC, customer_id
        ) AS recency_row,

        ROW_NUMBER() OVER (
            ORDER BY frequency ASC, customer_id
        ) AS frequency_row,

        ROW_NUMBER() OVER (
            ORDER BY monetary ASC, customer_id
        ) AS monetary_row,

        COUNT(*) OVER () AS total_customers

    FROM customer_rfm
),

rfm_scores AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,

        FLOOR(
            (recency_row - 1) * 5.0 / total_customers
        ) + 1 AS recency_score,

        FLOOR(
            (frequency_row - 1) * 5.0 / total_customers
        ) + 1 AS frequency_score,

        FLOOR(
            (monetary_row - 1) * 5.0 / total_customers
        ) + 1 AS monetary_score

    FROM rfm_ranked
),

segmented AS (

    SELECT
        customer_id,
        recency,
        frequency,
        monetary,
        recency_score,
        frequency_score,
        monetary_score,

        CONCAT(
            recency_score,
            frequency_score,
            monetary_score
        ) AS rfm_score,

        CASE

            WHEN recency_score >= 4
             AND frequency_score >= 4
             AND monetary_score >= 4
                THEN 'Champions'

            WHEN recency_score >= 4
             AND frequency_score >= 3
                THEN 'Loyal Customers'

            WHEN recency_score >= 4
             AND frequency_score <= 2
                THEN 'New / Promising'

            WHEN recency_score <= 2
             AND frequency_score >= 4
                THEN 'At Risk High Value'

            WHEN recency_score <= 2
             AND frequency_score <= 2
                THEN 'Lost Customers'

            WHEN monetary_score >= 4
             AND recency_score <= 3
                THEN 'High Value At Risk'

            ELSE 'Potential Loyalists'

        END AS customer_segment

    FROM rfm_scores
)

SELECT
    customer_id,
    recency,
    frequency,
    ROUND(monetary, 2) AS monetary,
    recency_score,
    frequency_score,
    monetary_score,
    rfm_score,
    customer_segment

FROM segmented

WHERE
       (recency_score = 2 AND frequency_score >= 4)
    OR (recency_score = 3 AND monetary_score >= 4)
    OR (recency_score = 2 AND frequency_score <= 2)
    OR (recency_score = 3 AND frequency_score <= 2)

ORDER BY
    recency_score,
    frequency_score,
    monetary_score,
    customer_id;