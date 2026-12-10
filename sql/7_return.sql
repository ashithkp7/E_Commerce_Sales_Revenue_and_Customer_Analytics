USE nexora_analytics;

-- ============================================================
-- SECTION 7: RETURNS ANALYSIS
-- ============================================================


-- a. OVERALL RETURN PERFORMANCE
-- *******************************
-- Measures sold units, returned units, return rate, refunded amount and refund rate.

WITH completed_sales AS (
    SELECT
        SUM(oi.quantity) AS sold_units,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'
),

return_summary AS (
    SELECT
        SUM(r.returned_quantity) AS returned_units,
        SUM(r.refund_amount) AS total_refund,
        COUNT(DISTINCT r.return_id) AS return_records,
        COUNT(DISTINCT r.order_id) AS returned_orders

    FROM returns r
)

SELECT
    cs.sold_units,
    rs.returned_units,

    ROUND(
        rs.returned_units /
        NULLIF(cs.sold_units, 0) * 100,
        2
    ) AS return_rate_pct,

    rs.return_records,
    rs.returned_orders,

    ROUND(
        rs.total_refund,
        2
    ) AS total_refund,

    ROUND(
        rs.total_refund /
        NULLIF(cs.revenue, 0) * 100,
        2
    ) AS refund_rate_pct

FROM completed_sales cs
CROSS JOIN return_summary rs;



-- b. RETURN STATUS ANALYSIS
-- **************************
-- Shows how return requests are distributed by status.

SELECT
    r.return_status,

    COUNT(*) AS return_records,

    COUNT(DISTINCT r.order_id) AS affected_orders,

    SUM(r.returned_quantity) AS returned_units,

    ROUND(
        SUM(r.refund_amount),
        2
    ) AS total_refund,

    ROUND(
        AVG(r.refund_amount),
        2
    ) AS average_refund

FROM returns r

GROUP BY
    r.return_status

ORDER BY
    returned_units DESC;



-- c. RETURN REASONS
-- ******************
-- Identifies the most common reasons customers return products.

SELECT
    r.return_reason,

    COUNT(*) AS return_records,

    COUNT(DISTINCT r.order_id) AS affected_orders,

    SUM(r.returned_quantity) AS returned_units,

    ROUND(
        SUM(r.refund_amount),
        2
    ) AS total_refund,

    ROUND(
        AVG(r.refund_amount),
        2
    ) AS average_refund,

    ROUND(
        COUNT(*) /
        NULLIF(
            (SELECT COUNT(*) FROM returns),
            0
        ) * 100,
        2
    ) AS return_reason_share_pct

FROM returns r

GROUP BY
    r.return_reason

ORDER BY
    returned_units DESC;



-- d. PRODUCTS WITH HIGHEST RETURN RATES
-- **************************************
-- Minimum 50 units sold is used so that products with tiny sales volumes do not dominate the ranking.

WITH product_sales AS (

    SELECT
        oi.product_id,

        SUM(oi.quantity) AS sold_units,

        COUNT(DISTINCT o.order_id) AS orders,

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
        oi.product_id
),

product_returns AS (

    SELECT
        r.product_id,

        SUM(r.returned_quantity) AS returned_units,

        COUNT(DISTINCT r.return_id) AS return_records,

        ROUND(
            SUM(r.refund_amount),
            2
        ) AS total_refund

    FROM returns r

    GROUP BY
        r.product_id
)

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand,

    ps.sold_units,

    COALESCE(
        pr.returned_units,
        0
    ) AS returned_units,

    ROUND(
        COALESCE(pr.returned_units, 0) /
        NULLIF(ps.sold_units, 0) * 100,
        2
    ) AS return_rate_pct,

    ps.orders,

    ROUND(
        ps.revenue,
        2
    ) AS revenue,

    COALESCE(
        pr.return_records,
        0
    ) AS return_records,

    COALESCE(
        pr.total_refund,
        0
    ) AS total_refund

FROM product_sales ps

JOIN products p
    ON ps.product_id = p.product_id

LEFT JOIN product_returns pr
    ON ps.product_id = pr.product_id

WHERE ps.sold_units >= 50

ORDER BY
    return_rate_pct DESC,
    returned_units DESC

LIMIT 20;



-- e. CATEGORY RETURN PERFORMANCE
-- *******************************
-- Compares return behavior across product categories.

WITH category_sales AS (

    SELECT
        p.category,

        SUM(oi.quantity) AS sold_units,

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
        p.category
),

category_returns AS (

    SELECT
        p.category,

        SUM(r.returned_quantity) AS returned_units,

        COUNT(DISTINCT r.return_id) AS return_records,

        SUM(r.refund_amount) AS total_refund

    FROM returns r

    JOIN products p
        ON r.product_id = p.product_id

    GROUP BY
        p.category
)

SELECT
    cs.category,

    cs.sold_units,

    COALESCE(
        cr.returned_units,
        0
    ) AS returned_units,

    ROUND(
        COALESCE(cr.returned_units, 0) /
        NULLIF(cs.sold_units, 0) * 100,
        2
    ) AS return_rate_pct,

    ROUND(
        cs.revenue,
        2
    ) AS revenue,

    COALESCE(
        cr.return_records,
        0
    ) AS return_records,

    ROUND(
        COALESCE(cr.total_refund, 0),
        2
    ) AS total_refund,

    ROUND(
        COALESCE(cr.total_refund, 0) /
        NULLIF(cs.revenue, 0) * 100,
        2
    ) AS refund_rate_pct

FROM category_sales cs

LEFT JOIN category_returns cr
    ON cs.category = cr.category

ORDER BY
    return_rate_pct DESC;



-- f. MONTHLY RETURN TREND
-- ************************
-- Tracks returned units and refunds over time.

SELECT
    DATE_FORMAT(r.return_date, '%Y-%m') AS return_month,

    COUNT(DISTINCT r.return_id) AS return_records,

    COUNT(DISTINCT r.order_id) AS affected_orders,

    SUM(r.returned_quantity) AS returned_units,

    ROUND(
        SUM(r.refund_amount),
        2
    ) AS total_refund,

    ROUND(
        AVG(r.refund_amount),
        2
    ) AS average_refund

FROM returns r

GROUP BY
    DATE_FORMAT(r.return_date, '%Y-%m')

ORDER BY
    return_month;



-- g. REFUND IMPACT ON REVENUE
-- *****************************
-- Calculates revenue before and after refunds.

WITH sales AS (

    SELECT
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS gross_sales

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'
),

refunds AS (

    SELECT
        SUM(r.refund_amount) AS total_refund

    FROM returns r
)

SELECT
    ROUND(
        s.gross_sales,
        2
    ) AS revenue_before_refunds,

    ROUND(
        r.total_refund,
        2
    ) AS total_refunds,

    ROUND(
        s.gross_sales - r.total_refund,
        2
    ) AS net_revenue_after_refunds,

    ROUND(
        r.total_refund /
        NULLIF(s.gross_sales, 0) * 100,
        2
    ) AS revenue_reduction_pct

FROM sales s

CROSS JOIN refunds r;



-- h. HIGH-RETURN + HIGH-REFUND PRODUCTS
-- *****************************************
-- Identifies products that have:
--   1. meaningful sales volume
--   2. high return rate
--   3. significant refund value

WITH product_sales AS (

    SELECT
        oi.product_id,

        SUM(oi.quantity) AS sold_units,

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
        oi.product_id
),

product_returns AS (

    SELECT
        r.product_id,

        SUM(r.returned_quantity) AS returned_units,

        SUM(r.refund_amount) AS total_refund,

        COUNT(DISTINCT r.return_id) AS return_records

    FROM returns r

    GROUP BY
        r.product_id
)

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand,

    ps.sold_units,

    COALESCE(
        pr.returned_units,
        0
    ) AS returned_units,

    ROUND(
        COALESCE(pr.returned_units, 0) /
        NULLIF(ps.sold_units, 0) * 100,
        2
    ) AS return_rate_pct,

    ROUND(
        ps.revenue,
        2
    ) AS revenue,

    ROUND(
        COALESCE(pr.total_refund, 0),
        2
    ) AS total_refund,

    ROUND(
        COALESCE(pr.total_refund, 0) /
        NULLIF(ps.revenue, 0) * 100,
        2
    ) AS refund_rate_pct,

    COALESCE(
        pr.return_records,
        0
    ) AS return_records

FROM product_sales ps

JOIN products p
    ON ps.product_id = p.product_id

LEFT JOIN product_returns pr
    ON ps.product_id = pr.product_id

WHERE
    ps.sold_units >= 50

    AND
    COALESCE(pr.returned_units, 0) /
    NULLIF(ps.sold_units, 0) * 100 >= 10

ORDER BY
    return_rate_pct DESC,
    total_refund DESC;



-- i. RETURN RATE BY PRODUCT
-- ****************************
-- Full product-level return analysis for Power BI / further investigation.

WITH product_sales AS (

    SELECT
        oi.product_id,

        SUM(oi.quantity) AS sold_units,

        COUNT(DISTINCT o.order_id) AS orders,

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
        oi.product_id
),

product_returns AS (

    SELECT
        r.product_id,

        SUM(r.returned_quantity) AS returned_units,

        COUNT(DISTINCT r.return_id) AS return_records,

        SUM(r.refund_amount) AS total_refund

    FROM returns r

    GROUP BY
        r.product_id
)

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand,

    ps.sold_units,

    COALESCE(
        pr.returned_units,
        0
    ) AS returned_units,

    ROUND(
        COALESCE(pr.returned_units, 0) /
        NULLIF(ps.sold_units, 0) * 100,
        2
    ) AS return_rate_pct,

    ps.orders,

    ROUND(
        ps.revenue,
        2
    ) AS revenue,

    COALESCE(
        pr.return_records,
        0
    ) AS return_records,

    ROUND(
        COALESCE(pr.total_refund, 0),
        2
    ) AS total_refund

FROM product_sales ps

JOIN products p
    ON ps.product_id = p.product_id

LEFT JOIN product_returns pr
    ON ps.product_id = pr.product_id

ORDER BY
    return_rate_pct DESC;