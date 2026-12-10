USE nexora_analytics;


-- ============================================================
-- SECTION 9: GEOGRAPHIC & ACQUISITION ANALYSIS
-- ============================================================


-- a. CUSTOMER DISTRIBUTION BY STATE
-- *********************************
-- Shows where Nexora Commerce customers are located.


SELECT
    c.state,

    COUNT(DISTINCT c.customer_id) AS customers,

    COUNT(DISTINCT
        CASE
            WHEN o.order_status = 'Completed'
            THEN o.customer_id
        END
    ) AS purchasing_customers,

    COUNT(DISTINCT
        CASE
            WHEN o.order_status = 'Completed'
            THEN o.order_id
        END
    ) AS completed_orders,

    SUM(
        CASE
            WHEN o.order_status = 'Completed'
            THEN oi.quantity
            ELSE 0
        END
    ) AS units_sold

FROM customers c

LEFT JOIN orders o
    ON c.customer_id = o.customer_id

LEFT JOIN order_items oi
    ON o.order_id = oi.order_id

GROUP BY
    c.state

ORDER BY
    customers DESC;



-- b. REVENUE BY STATE
-- *******************
-- Measures revenue and profitability by customer state.


SELECT
    c.state,

    COUNT(DISTINCT o.customer_id) AS purchasing_customers,

    COUNT(DISTINCT o.order_id) AS completed_orders,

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
    ) AS gross_margin_pct,

    ROUND(
        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        )
        /
        NULLIF(COUNT(DISTINCT o.order_id), 0),
        2
    ) AS average_order_value

FROM customers c

JOIN orders o
    ON c.customer_id = o.customer_id

JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'Completed'

GROUP BY
    c.state

ORDER BY
    revenue DESC;



-- c. REGIONAL PERFORMANCE
-- ***********************
-- Groups Indian states into broad regions for easier
-- business reporting and dashboard visualization.

-- Region mapping is based on common geographic groupings.


SELECT

    CASE

        WHEN c.state IN (
            'Kerala',
            'Tamil Nadu',
            'Karnataka',
            'Andhra Pradesh',
            'Telangana'
        )
        THEN 'South India'

        WHEN c.state IN (
            'Maharashtra',
            'Gujarat',
            'Goa',
            'Rajasthan'
        )
        THEN 'West India'

        WHEN c.state IN (
            'Delhi',
            'Haryana',
            'Punjab',
            'Uttar Pradesh',
            'Uttarakhand',
            'Himachal Pradesh',
            'Jammu and Kashmir'
        )
        THEN 'North India'

        WHEN c.state IN (
            'West Bengal',
            'Odisha',
            'Bihar',
            'Jharkhand'
        )
        THEN 'East India'

        WHEN c.state IN (
            'Madhya Pradesh',
            'Chhattisgarh'
        )
        THEN 'Central India'

        WHEN c.state IN (
            'Assam',
            'Meghalaya',
            'Manipur',
            'Mizoram',
            'Nagaland',
            'Tripura',
            'Arunachal Pradesh',
            'Sikkim'
        )
        THEN 'North-East India'

        ELSE 'Other'

    END AS region,

    COUNT(DISTINCT c.customer_id) AS customers,

    COUNT(DISTINCT o.order_id) AS completed_orders,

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

FROM customers c

JOIN orders o
    ON c.customer_id = o.customer_id

JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'Completed'

GROUP BY

    CASE

        WHEN c.state IN (
            'Kerala',
            'Tamil Nadu',
            'Karnataka',
            'Andhra Pradesh',
            'Telangana'
        )
        THEN 'South India'

        WHEN c.state IN (
            'Maharashtra',
            'Gujarat',
            'Goa',
            'Rajasthan'
        )
        THEN 'West India'

        WHEN c.state IN (
            'Delhi',
            'Haryana',
            'Punjab',
            'Uttar Pradesh',
            'Uttarakhand',
            'Himachal Pradesh',
            'Jammu and Kashmir'
        )
        THEN 'North India'

        WHEN c.state IN (
            'West Bengal',
            'Odisha',
            'Bihar',
            'Jharkhand'
        )
        THEN 'East India'

        WHEN c.state IN (
            'Madhya Pradesh',
            'Chhattisgarh'
        )
        THEN 'Central India'

        WHEN c.state IN (
            'Assam',
            'Meghalaya',
            'Manipur',
            'Mizoram',
            'Nagaland',
            'Tripura',
            'Arunachal Pradesh',
            'Sikkim'
        )
        THEN 'North-East India'

        ELSE 'Other'

    END

ORDER BY
    revenue DESC;



-- d. CUSTOMER ACQUISITION CHANNEL
-- *******************************
-- Measures customer acquisition by channel.
-- Acquisition channel belongs to the customer, so revenue generated by that customer is attributed to their acquisition channel.


SELECT
    c.acquisition_channel,

    COUNT(DISTINCT c.customer_id) AS customers,

    COUNT(DISTINCT
        CASE
            WHEN o.order_status = 'Completed'
            THEN o.customer_id
        END
    ) AS purchasing_customers,

    COUNT(DISTINCT
        CASE
            WHEN o.order_status = 'Completed'
            THEN o.order_id
        END
    ) AS completed_orders,

    SUM(
        CASE
            WHEN o.order_status = 'Completed'
            THEN oi.quantity
            ELSE 0
        END
    ) AS units_sold

FROM customers c

LEFT JOIN orders o
    ON c.customer_id = o.customer_id

LEFT JOIN order_items oi
    ON o.order_id = oi.order_id

GROUP BY
    c.acquisition_channel

ORDER BY
    customers DESC;



-- e. REVENUE & CUSTOMER VALUE BY ACQUISITION CHANNEL
-- **************************************************
-- Shows how much revenue each acquisition channel contributes and the average value of its customers.


WITH channel_customer_value AS (

    SELECT
        c.acquisition_channel,
        c.customer_id,

        COUNT(DISTINCT o.order_id) AS completed_orders,

        SUM(
            oi.quantity *
            oi.unit_price *
            (1 - oi.discount_pct)
        ) AS customer_revenue,

        SUM(
            oi.quantity * oi.cost_per_unit
        ) AS customer_cost

    FROM customers c

    JOIN orders o
        ON c.customer_id = o.customer_id

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        c.acquisition_channel,
        c.customer_id
)

SELECT
    acquisition_channel,

    COUNT(*) AS purchasing_customers,

    SUM(completed_orders) AS completed_orders,

    ROUND(
        SUM(customer_revenue),
        2
    ) AS revenue,

    ROUND(
        SUM(customer_cost),
        2
    ) AS product_cost,

    ROUND(
        SUM(customer_revenue)
        -
        SUM(customer_cost),
        2
    ) AS gross_profit,

    ROUND(
        (
            SUM(customer_revenue)
            -
            SUM(customer_cost)
        )
        /
        NULLIF(
            SUM(customer_revenue),
            0
        ) * 100,
        2
    ) AS gross_margin_pct,

    ROUND(
        AVG(customer_revenue),
        2
    ) AS average_customer_revenue,

    ROUND(
        AVG(completed_orders),
        2
    ) AS average_orders_per_customer

FROM channel_customer_value

GROUP BY
    acquisition_channel

ORDER BY
    revenue DESC;



-- f. ACQUISITION CHANNEL CUSTOMER RETENTION
-- ****************************************
-- Compares one-time and repeat purchasing behavior across acquisition channels.


WITH customer_orders AS (

    SELECT
        c.acquisition_channel,
        c.customer_id,

        COUNT(DISTINCT o.order_id) AS completed_orders

    FROM customers c

    JOIN orders o
        ON c.customer_id = o.customer_id

    WHERE o.order_status = 'Completed'

    GROUP BY
        c.acquisition_channel,
        c.customer_id
)

SELECT
    acquisition_channel,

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
    ) AS average_orders_per_customer

FROM customer_orders

GROUP BY
    acquisition_channel

ORDER BY
    repeat_customer_rate_pct DESC;



-- g. STATE × ACQUISITION CHANNEL PERFORMANCE
-- *****************************************
-- Combines geography and acquisition channel to identify where each channel performs best.


SELECT
    c.state,

    c.acquisition_channel,

    COUNT(DISTINCT c.customer_id) AS customers,

    COUNT(DISTINCT o.order_id) AS completed_orders,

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

FROM customers c

JOIN orders o
    ON c.customer_id = o.customer_id

JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'Completed'

GROUP BY
    c.state,
    c.acquisition_channel

ORDER BY
    revenue DESC;