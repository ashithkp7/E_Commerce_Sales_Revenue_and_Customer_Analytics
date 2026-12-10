use nexora_analytics;


-- =========================================================
-- 6. DISCOUNT ANALYSIS
-- =========================================================



-- a. DISCOUNT BAND PERFORMANCE
-- *****************************

SELECT
    CASE
        WHEN oi.discount_pct = 0 THEN '0%'
        WHEN oi.discount_pct > 0 AND oi.discount_pct <= 0.05 THEN '1-5%'
        WHEN oi.discount_pct > 0.05 AND oi.discount_pct <= 0.10 THEN '6-10%'
        WHEN oi.discount_pct > 0.10 AND oi.discount_pct <= 0.20 THEN '11-20%'
        WHEN oi.discount_pct > 0.20 AND oi.discount_pct <= 0.30 THEN '21-30%'
        ELSE '30%+'
    END AS discount_band,

    COUNT(DISTINCT o.order_id) AS orders,
    COUNT(DISTINCT o.customer_id) AS customers,
    SUM(oi.quantity) AS units_sold,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ), 2
    ) AS revenue,

    ROUND(
        SUM(
            oi.quantity * oi.cost_per_unit
        ), 2
    ) AS product_cost,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ), 2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity *
                oi.unit_price *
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
                oi.quantity *
                oi.unit_price *
                (1 - oi.discount_pct)
            ), 0
        ) * 100,
        2
    ) AS gross_margin_pct

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'Completed'

GROUP BY
    CASE
        WHEN oi.discount_pct = 0 THEN '0%'
        WHEN oi.discount_pct > 0 AND oi.discount_pct <= 0.05 THEN '1-5%'
        WHEN oi.discount_pct > 0.05 AND oi.discount_pct <= 0.10 THEN '6-10%'
        WHEN oi.discount_pct > 0.10 AND oi.discount_pct <= 0.20 THEN '11-20%'
        WHEN oi.discount_pct > 0.20 AND oi.discount_pct <= 0.30 THEN '21-30%'
        ELSE '30%+'
    END

ORDER BY
    MIN(oi.discount_pct);



-- b. DISCOUNT IMPACT ON REVENUE AND PROFIT
-- ***************************************

SELECT
    ROUND(
        SUM(
            oi.quantity * oi.unit_price
        ), 2
    ) AS revenue_before_discount,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ), 2
    ) AS revenue_after_discount,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price
        )
        -
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ), 2
    ) AS total_discount_value,

    ROUND(
        (
            SUM(
                oi.quantity * oi.unit_price
            )
            -
            SUM(
                oi.quantity *
                oi.unit_price *
                (1 - oi.discount_pct)
            )
        )
        /
        NULLIF(
            SUM(
                oi.quantity * oi.unit_price
            ), 0
        ) * 100,
        2
    ) AS effective_discount_pct,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ), 2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity *
                oi.unit_price *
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
                oi.quantity *
                oi.unit_price *
                (1 - oi.discount_pct)
            ), 0
        ) * 100,
        2
    ) AS gross_margin_pct

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'Completed';



-- c. HIGH-DISCOUNT PRODUCTS
-- *****************************

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand,

    SUM(oi.quantity) AS units_sold,

    COUNT(DISTINCT o.order_id) AS orders,

    ROUND(
        AVG(oi.discount_pct) * 100, 2
    ) AS average_discount_pct,

    ROUND(
        MIN(oi.discount_pct) * 100, 2
    ) AS minimum_discount_pct,

    ROUND(
        MAX(oi.discount_pct) * 100, 2
    ) AS maximum_discount_pct,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ), 2
    ) AS revenue,

    ROUND(
        SUM(
            oi.quantity * oi.cost_per_unit
        ), 2
    ) AS product_cost,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ), 2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity *
                oi.unit_price *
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
                oi.quantity *
                oi.unit_price *
                (1 - oi.discount_pct)
            ), 0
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

HAVING
    SUM(oi.quantity) >= 50
    AND MAX(oi.discount_pct) >= 0.20

ORDER BY
    maximum_discount_pct DESC,
    average_discount_pct DESC,
    revenue DESC;



-- d. DISCOUNT VS PRODUCT PROFITABILITY
-- *************************************

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.brand,

    SUM(oi.quantity) AS units_sold,

    ROUND(
        AVG(oi.discount_pct) * 100, 2
    ) AS average_discount_pct,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ), 2
    ) AS revenue,

    ROUND(
        SUM(
            oi.quantity * oi.cost_per_unit
        ), 2
    ) AS product_cost,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ), 2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity *
                oi.unit_price *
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
                oi.quantity *
                oi.unit_price *
                (1 - oi.discount_pct)
            ), 0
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

HAVING
    SUM(oi.quantity) >= 50

ORDER BY
    average_discount_pct DESC,
    gross_margin_pct ASC;



-- e. CATEGORY-LEVEL DISCOUNT ANALYSIS
-- ************************************

SELECT
    p.category,

    SUM(oi.quantity) AS units_sold,

    ROUND(
        AVG(oi.discount_pct) * 100, 2
    ) AS average_discount_pct,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price
        ), 2
    ) AS revenue_before_discount,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ), 2
    ) AS revenue_after_discount,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price
        )
        -
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ), 2
    ) AS discount_value,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        )
        -
        SUM(
            oi.quantity * oi.cost_per_unit
        ), 2
    ) AS gross_profit,

    ROUND(
        (
            SUM(
                oi.quantity *
                oi.unit_price *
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
                oi.quantity *
                oi.unit_price *
                (1 - oi.discount_pct)
            ), 0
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
    p.category

ORDER BY
    average_discount_pct DESC;



-- f. DISCOUNT BAND VS MARGIN
-- *****************************

WITH discount_analysis AS (

    SELECT
        CASE
            WHEN oi.discount_pct = 0 THEN '0%'
            WHEN oi.discount_pct > 0 AND oi.discount_pct <= 0.05 THEN '1-5%'
            WHEN oi.discount_pct > 0.05 AND oi.discount_pct <= 0.10 THEN '6-10%'
            WHEN oi.discount_pct > 0.10 AND oi.discount_pct <= 0.20 THEN '11-20%'
            WHEN oi.discount_pct > 0.20 AND oi.discount_pct <= 0.30 THEN '21-30%'
            ELSE '30%+'
        END AS discount_band,

        oi.quantity,

        oi.quantity *
        oi.unit_price *
        (1 - oi.discount_pct) AS revenue,

        oi.quantity *
        oi.cost_per_unit AS cost

    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'
)

SELECT
    discount_band,

    ROUND(
        SUM(revenue), 2
    ) AS revenue,

    ROUND(
        SUM(revenue - cost), 2
    ) AS gross_profit,

    ROUND(
        (
            SUM(revenue - cost)
            /
            NULLIF(SUM(revenue), 0)
        ) * 100,
        2
    ) AS gross_margin_pct

FROM discount_analysis

GROUP BY discount_band

ORDER BY
    MIN(
        CASE discount_band
            WHEN '0%' THEN 0
            WHEN '1-5%' THEN 1
            WHEN '6-10%' THEN 6
            WHEN '11-20%' THEN 11
            WHEN '21-30%' THEN 21
            WHEN '30%+' THEN 31
        END
    );



-- g. HIGH-DISCOUNT PRODUCTS WITH LOW MARGIN
-- ****************************************

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.brand,

    SUM(oi.quantity) AS units_sold,

    ROUND(
        AVG(oi.discount_pct) * 100,
        2
    ) AS average_discount_pct,

    ROUND(
        MAX(oi.discount_pct) * 100,
        2
    ) AS maximum_discount_pct,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ),
        2
    ) AS revenue,

    ROUND(
        (
            SUM(
                oi.quantity *
                oi.unit_price *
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
                oi.quantity *
                oi.unit_price *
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

WHERE
    o.order_status = 'Completed'

GROUP BY
    p.product_id,
    p.product_name,
    p.category,
    p.brand

HAVING
    SUM(oi.quantity) >= 50
    AND MAX(oi.discount_pct) >= 0.20
    AND gross_margin_pct < 20

ORDER BY
    gross_margin_pct ASC,
    average_discount_pct DESC

LIMIT 20;