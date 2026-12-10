use nexora_analytics;

-- =========================================================
-- 1. Executive KPIs
-- =========================================================

SELECT
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT o.customer_id) AS purchasing_customers,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount_pct)), 2) AS revenue,
    ROUND(SUM(oi.quantity * oi.cost_per_unit), 2) AS product_cost,
    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - oi.discount_pct)
        ) - SUM(oi.quantity * oi.cost_per_unit),
        2
    ) AS gross_profit,
    ROUND(
        (
            SUM(
                oi.quantity * oi.unit_price * (1 - oi.discount_pct)
            ) - SUM(oi.quantity * oi.cost_per_unit)
        )
        /
        NULLIF(
            SUM(oi.quantity * oi.unit_price * (1 - oi.discount_pct)),
            0
        ) * 100,
        2
    ) AS gross_margin_pct,
    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - oi.discount_pct))
        / NULLIF(COUNT(DISTINCT o.order_id), 0),
        2
    ) AS average_order_value
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed';