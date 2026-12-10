-- ============================================================
-- NEXORA COMMERCE ANALYTICS
-- DATABASE SCHEMA
-- ============================================================

CREATE DATABASE nexora_analytics;
USE nexora_analytics;

-- 1. CUSTOMERS

CREATE TABLE customers (
    customer_id VARCHAR(20) NOT NULL,
    signup_date DATE NOT NULL,
    gender VARCHAR(20) NOT NULL,
    age INT NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    acquisition_channel VARCHAR(50) NOT NULL,

    PRIMARY KEY (customer_id),

    INDEX idx_customers_signup_date (signup_date),
    INDEX idx_customers_state (state),
    INDEX idx_customers_region (region),
    INDEX idx_customers_acquisition_channel (acquisition_channel)
);

-- 2. PRODUCTS


CREATE TABLE products (
    product_id VARCHAR(20) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    subcategory VARCHAR(100) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    standard_cost DECIMAL(12,2) NOT NULL,
    standard_price DECIMAL(12,2) NOT NULL,
    launch_date DATE NOT NULL,

    PRIMARY KEY (product_id),

    INDEX idx_products_category (category),
    INDEX idx_products_subcategory (subcategory),
    INDEX idx_products_brand (brand),
    INDEX idx_products_launch_date (launch_date)
);

-- 3. ORDERS


CREATE TABLE orders (
    order_id VARCHAR(20) NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    order_date DATE NOT NULL,
    shipping_date DATE NULL,
    order_status VARCHAR(20) NOT NULL,
    shipping_cost DECIMAL(12,2) NOT NULL,

    PRIMARY KEY (order_id),

    INDEX idx_orders_customer_id (customer_id),
    INDEX idx_orders_order_date (order_date),
    INDEX idx_orders_order_status (order_status),

    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
);

-- 4. ORDER ITEMS

CREATE TABLE order_items (
    order_item_id VARCHAR(20) NOT NULL,
    order_id VARCHAR(20) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    discount_pct DECIMAL(5,2) NOT NULL,
    cost_per_unit DECIMAL(12,2) NOT NULL,

    PRIMARY KEY (order_item_id),

    INDEX idx_order_items_order_id (order_id),
    INDEX idx_order_items_product_id (product_id),

    CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id),

    CONSTRAINT fk_order_items_product
        FOREIGN KEY (product_id)
        REFERENCES products(product_id)
);

-- 5. PAYMENTS

CREATE TABLE payments (
    payment_id VARCHAR(20) NOT NULL,
    order_id VARCHAR(20) NOT NULL,
    payment_date DATE NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    payment_status VARCHAR(30) NOT NULL,
    payment_amount DECIMAL(12,2) NOT NULL,

    PRIMARY KEY (payment_id),

    INDEX idx_payments_order_id (order_id),
    INDEX idx_payments_payment_date (payment_date),
    INDEX idx_payments_payment_method (payment_method),

    CONSTRAINT fk_payments_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
);

-- 6. RETURNS

CREATE TABLE returns (
    return_id VARCHAR(20) NOT NULL,
    order_id VARCHAR(20) NOT NULL,
    order_item_id VARCHAR(20) NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    return_date DATE NOT NULL,
    return_reason VARCHAR(100) NOT NULL,
    return_status VARCHAR(30) NOT NULL,
    returned_quantity INT NOT NULL,
    refund_amount DECIMAL(12,2) NOT NULL,

    PRIMARY KEY (return_id),

    INDEX idx_returns_order_id (order_id),
    INDEX idx_returns_order_item_id (order_item_id),
    INDEX idx_returns_customer_id (customer_id),
    INDEX idx_returns_product_id (product_id),
    INDEX idx_returns_return_date (return_date),
    INDEX idx_returns_status (return_status),

    CONSTRAINT fk_returns_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id),

    CONSTRAINT fk_returns_order_item
        FOREIGN KEY (order_item_id)
        REFERENCES order_items(order_item_id),

    CONSTRAINT fk_returns_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    CONSTRAINT fk_returns_product
        FOREIGN KEY (product_id)
        REFERENCES products(product_id)
);

-- 7. REVIEWS

CREATE TABLE reviews (
    review_id VARCHAR(20) NOT NULL,
    order_id VARCHAR(20) NOT NULL,
    order_item_id VARCHAR(20) NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    review_date DATE NOT NULL,
    rating INT NOT NULL,
    review_text TEXT NOT NULL,

    PRIMARY KEY (review_id),

    INDEX idx_reviews_order_id (order_id),
    INDEX idx_reviews_order_item_id (order_item_id),
    INDEX idx_reviews_customer_id (customer_id),
    INDEX idx_reviews_product_id (product_id),
    INDEX idx_reviews_review_date (review_date),
    INDEX idx_reviews_rating (rating),

    CONSTRAINT fk_reviews_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id),

    CONSTRAINT fk_reviews_order_item
        FOREIGN KEY (order_item_id)
        REFERENCES order_items(order_item_id),

    CONSTRAINT fk_reviews_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    CONSTRAINT fk_reviews_product
        FOREIGN KEY (product_id)
        REFERENCES products(product_id)
);

SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'payments', COUNT(*) FROM payments
UNION ALL
SELECT 'returns', COUNT(*) FROM returns
UNION ALL
SELECT 'reviews', COUNT(*) FROM reviews;























    
    


























