use nexora_analytics;


-- =========================================================
-- 5. Product & Category Analysis
-- =========================================================




-- a. CATEGORY PERFORMANCE
-- Revenue, cost, profit, margin, orders and units
-- *************************************************

SELECT
    p.category,

    COUNT(DISTINCT o.order_id) AS orders,

    COUNT(DISTINCT o.customer_id) AS customers,

    SUM(oi.quantity) AS units_sold,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ),
        2
    ) AS revenue,

    ROUND(
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS product_cost,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            )
            -
            SUM(
                oi.quantity * oi.cost_per_unit
            )
        )
        /
        NULLIF(
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            ),
            0
        ) * 100,
        2
    ) AS gross_margin_pct

FROM orders o

JOIN order_items oi
    ON o.order_id = oi.order_id

JOIN products p
    ON oi.product_id = p.product_id

WHERE o.order_status = 'Completed'

GROUP BY p.category

ORDER BY revenue DESC;



-- b. TOP 20 PRODUCTS BY REVENUE
-- ********************************

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand,

    SUM(oi.quantity) AS units_sold,

    COUNT(DISTINCT o.order_id) AS orders,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ),
        2
    ) AS revenue,

    ROUND(
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS product_cost,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            )
            -
            SUM(
                oi.quantity * oi.cost_per_unit
            )
        )
        /
        NULLIF(
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            ),
            0
        ) * 100,
        2
    ) AS gross_margin_pct

FROM orders o

JOIN order_items oi
    ON o.order_id = oi.order_id

JOIN products p
    ON oi.product_id = p.product_id

WHERE o.order_status = 'Completed'

GROUP BY
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand

ORDER BY revenue DESC

LIMIT 20;



-- c. LOW-PERFORMING PRODUCTS
-- Bottom 20 products by revenue
-- ********************************

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand,

    SUM(oi.quantity) AS units_sold,

    COUNT(DISTINCT o.order_id) AS orders,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ),
        2
    ) AS revenue,

    ROUND(
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS product_cost,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            )
            -
            SUM(
                oi.quantity * oi.cost_per_unit
            )
        )
        /
        NULLIF(
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            ),
            0
        ) * 100,
        2
    ) AS gross_margin_pct

FROM orders o

JOIN order_items oi
    ON o.order_id = oi.order_id

JOIN products p
    ON oi.product_id = p.product_id

WHERE o.order_status = 'Completed'

GROUP BY
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand

ORDER BY revenue ASC

LIMIT 20;



-- d. TOP 20 PRODUCTS BY GROSS PROFIT
-- ***********************************

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.brand,

    SUM(oi.quantity) AS units_sold,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ),
        2
    ) AS revenue,

    ROUND(
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS product_cost,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            )
            -
            SUM(
                oi.quantity * oi.cost_per_unit
            )
        )
        /
        NULLIF(
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            ),
            0
        ) * 100,
        2
    ) AS gross_margin_pct

FROM orders o

JOIN order_items oi
    ON o.order_id = oi.order_id

JOIN products p
    ON oi.product_id = p.product_id

WHERE o.order_status = 'Completed'

GROUP BY
    p.product_id,
    p.product_name,
    p.category,
    p.brand

ORDER BY gross_profit DESC

LIMIT 20;



-- e. PRODUCT PROFITABILITY
-- All products with profitability metrics
-- *****************************************

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand,

    p.standard_cost,
    p.standard_price,

    ROUND(
        AVG(oi.unit_price),
        2
    ) AS average_selling_price,

    ROUND(
        AVG(oi.discount_pct),
        2
    ) AS average_discount_pct,

    SUM(oi.quantity) AS units_sold,

    COUNT(DISTINCT o.order_id) AS orders,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ),
        2
    ) AS revenue,

    ROUND(
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS product_cost,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ),
        2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            )
            -
            SUM(
                oi.quantity * oi.cost_per_unit
            )
        )
        /
        NULLIF(
            SUM(
                oi.quantity * oi.unit_price *
                (1 - oi.discount_pct)
            ),
            0
        ) * 100,
        2
    ) AS gross_margin_pct

FROM products p

LEFT JOIN order_items oi
    ON p.product_id = oi.product_id

LEFT JOIN orders o
    ON oi.order_id = o.order_id
    AND o.order_status = 'Completed'

GROUP BY
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand,
    p.standard_cost,
    p.standard_price

ORDER BY gross_profit DESC;



-- f. CATEGORY CONTRIBUTION TO TOTAL REVENUE
-- ******************************************

WITH category_sales AS (

    SELECT
        p.category,

        SUM(
            oi.quantity * oi.unit_price *
            (1 - oi.discount_pct)
        ) AS revenue

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    JOIN products p
        ON oi.product_id = p.product_id

    WHERE o.order_status = 'Completed'

    GROUP BY p.category
)

SELECT
    category,

    ROUND(revenue, 2) AS revenue,

    ROUND(
        revenue /
        SUM(revenue) OVER () * 100,
        2
    ) AS revenue_share_pct,

    ROUND(
        SUM(revenue) OVER (
            ORDER BY revenue DESC
        ),
        2
    ) AS cumulative_revenue,

    ROUND(
        SUM(revenue) OVER (
            ORDER BY revenue DESC
        )
        /
        SUM(revenue) OVER () * 100,
        2
    ) AS cumulative_revenue_pct

FROM category_sales

ORDER BY revenue DESC;