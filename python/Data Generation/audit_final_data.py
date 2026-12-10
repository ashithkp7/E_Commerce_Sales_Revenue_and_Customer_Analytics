import pandas as pd
import os

# FILE PATHS

data_path = "data"

customers_path = os.path.join(data_path, "customers.csv")
products_path = os.path.join(data_path, "products.csv")
orders_path = os.path.join(data_path, "orders.csv")
order_items_path = os.path.join(data_path, "order_items.csv")
payments_path = os.path.join(data_path, "payments.csv")
returns_path = os.path.join(data_path, "returns.csv")
reviews_path = os.path.join(data_path, "reviews.csv")

# LOAD DATA

customers = pd.read_csv(customers_path)
products = pd.read_csv(products_path)
orders = pd.read_csv(orders_path)
order_items = pd.read_csv(order_items_path)
payments = pd.read_csv(payments_path)
returns = pd.read_csv(returns_path)
reviews = pd.read_csv(reviews_path)

print("\nDATASET ROW COUNTS")
print("Customers:", len(customers))
print("Products:", len(products))
print("Orders:", len(orders))
print("Order items:", len(order_items))
print("Payments:", len(payments))
print("Returns:", len(returns))
print("Reviews:", len(reviews))

# EXPECTED ROW COUNTS

expected_counts = {
    "customers": 25000,
    "products": 500,
    "orders": 120000,
    "order_items": 225214,
    "payments": 110433,
    "returns": 11229,
    "reviews": 38651
}

actual_counts = {
    "customers": len(customers),
    "products": len(products),
    "orders": len(orders),
    "order_items": len(order_items),
    "payments": len(payments),
    "returns": len(returns),
    "reviews": len(reviews)
}

print("\nROW COUNT VALIDATION")

for table, expected in expected_counts.items():
    actual = actual_counts[table]

    if actual == expected:
        print(f"{table}: PASS ({actual})")
    else:
        print(
            f"{table}: FAIL "
            f"(expected {expected}, found {actual})"
        )

# DUPLICATE PRIMARY KEY CHECK

print("\nDUPLICATE PRIMARY KEY CHECK")

primary_keys = {
    "customers": (customers, "customer_id"),
    "products": (products, "product_id"),
    "orders": (orders, "order_id"),
    "order_items": (order_items, "order_item_id"),
    "payments": (payments, "payment_id"),
    "returns": (returns, "return_id"),
    "reviews": (reviews, "review_id")
}

for table, (df, key) in primary_keys.items():
    duplicates = df[key].duplicated().sum()

    if duplicates == 0:
        print(f"{table}: PASS")
    else:
        print(
            f"{table}: FAIL ({duplicates} duplicate {key} values)"
        )

# MISSING VALUE CHECK

print("\nMISSING VALUE CHECK")

for table, df in [
    ("customers", customers),
    ("products", products),
    ("orders", orders),
    ("order_items", order_items),
    ("payments", payments),
    ("returns", returns),
    ("reviews", reviews)
]:
    missing = df.isna().sum()
    missing = missing[missing > 0]

    if len(missing) == 0:
        print(f"{table}: PASS")
    else:
        print(f"\n{table}:")
        print(missing)

# PRODUCT CATALOGUE CHECK

print("\nPRODUCT CATALOGUE CHECK")

print(
    "Unique categories:",
    products["category"].nunique()
)

print(
    "Unique subcategories:",
    products["subcategory"].nunique()
)

print(
    "Unique brands:",
    products["brand"].nunique()
)

print("\nCategory distribution:")
print(
    products["category"].value_counts()
)

print("\nSubcategory distribution:")
print(
    products["subcategory"].value_counts()
)

category_count = products["category"].nunique()
subcategory_count = products["subcategory"].nunique()
brand_count = products["brand"].nunique()

if category_count > 1:
    print("Category diversity: PASS")
else:
    print("Category diversity: FAIL")

if subcategory_count > 1:
    print("Subcategory diversity: PASS")
else:
    print("Subcategory diversity: FAIL")

if brand_count > 1:
    print("Brand diversity: PASS")
else:
    print("Brand diversity: FAIL")

# PRODUCT PRICE VALIDATION

print("\nPRODUCT PRICE VALIDATION")

invalid_product_prices = products[
    (products["standard_cost"] <= 0)
    |
    (products["standard_price"] <= 0)
    |
    (products["standard_price"] <= products["standard_cost"])
]

print(
    "Invalid product prices:",
    len(invalid_product_prices)
)

if len(invalid_product_prices) == 0:
    print("Product price logic: PASS")
else:
    print("Product price logic: FAIL")

# ORDER ITEM VALIDATION

print("\nORDER ITEM VALIDATION")

invalid_quantities = order_items[
    order_items["quantity"] <= 0
]

invalid_discounts = order_items[
    (order_items["discount_pct"] < 0)
    |
    (order_items["discount_pct"] > 1)
]

invalid_prices = order_items[
    (order_items["unit_price"] <= 0)
    |
    (order_items["cost_per_unit"] <= 0)
]

print(
    "Invalid quantities:",
    len(invalid_quantities)
)

print(
    "Invalid discounts:",
    len(invalid_discounts)
)

print(
    "Invalid prices:",
    len(invalid_prices)
)

# ORDER ITEM PRODUCT PRICE CONSISTENCY

print("\nORDER ITEM PRODUCT CONSISTENCY")

product_reference = products[
    [
        "product_id",
        "standard_price",
        "standard_cost"
    ]
]

item_product_check = order_items.merge(
    product_reference,
    on="product_id",
    how="left"
)

missing_products = item_product_check[
    "standard_price"
].isna().sum()

price_mismatches = (
    item_product_check["unit_price"].round(2)
    != item_product_check["standard_price"].round(2)
).sum()

cost_mismatches = (
    item_product_check["cost_per_unit"].round(2)
    != item_product_check["standard_cost"].round(2)
).sum()

print(
    "Missing product references:",
    missing_products
)

print(
    "Unit price mismatches:",
    price_mismatches
)

print(
    "Cost mismatches:",
    cost_mismatches
)

# CUSTOMER RELATIONSHIPS

print("\nCUSTOMER RELATIONSHIP CHECK")

customer_ids = set(customers["customer_id"])

invalid_order_customers = (
    ~orders["customer_id"].isin(customer_ids)
).sum()

invalid_return_customers = (
    ~returns["customer_id"].isin(customer_ids)
).sum()

invalid_review_customers = (
    ~reviews["customer_id"].isin(customer_ids)
).sum()

print(
    "Orders with invalid customers:",
    invalid_order_customers
)

print(
    "Returns with invalid customers:",
    invalid_return_customers
)

print(
    "Reviews with invalid customers:",
    invalid_review_customers
)

# ORDER RELATIONSHIPS

print("\nORDER RELATIONSHIP CHECK")

order_ids = set(orders["order_id"])

invalid_order_items = (
    ~order_items["order_id"].isin(order_ids)
).sum()

invalid_payments = (
    ~payments["order_id"].isin(order_ids)
).sum()

invalid_returns = (
    ~returns["order_id"].isin(order_ids)
).sum()

invalid_reviews = (
    ~reviews["order_id"].isin(order_ids)
).sum()

print(
    "Order items with invalid orders:",
    invalid_order_items
)

print(
    "Payments with invalid orders:",
    invalid_payments
)

print(
    "Returns with invalid orders:",
    invalid_returns
)

print(
    "Reviews with invalid orders:",
    invalid_reviews
)

# ORDER ITEM RELATIONSHIPS

print("\nORDER ITEM RELATIONSHIP CHECK")

order_item_ids = set(
    order_items["order_item_id"]
)

invalid_return_items = (
    ~returns["order_item_id"].isin(order_item_ids)
).sum()

invalid_review_items = (
    ~reviews["order_item_id"].isin(order_item_ids)
).sum()

print(
    "Returns with invalid order items:",
    invalid_return_items
)

print(
    "Reviews with invalid order items:",
    invalid_review_items
)

# PRODUCT RELATIONSHIPS

print("\nPRODUCT RELATIONSHIP CHECK")

product_ids = set(products["product_id"])

invalid_item_products = (
    ~order_items["product_id"].isin(product_ids)
).sum()

invalid_return_products = (
    ~returns["product_id"].isin(product_ids)
).sum()

invalid_review_products = (
    ~reviews["product_id"].isin(product_ids)
).sum()

print(
    "Order items with invalid products:",
    invalid_item_products
)

print(
    "Returns with invalid products:",
    invalid_return_products
)

print(
    "Reviews with invalid products:",
    invalid_review_products
)

# DATE CONVERSION

customers["signup_date"] = pd.to_datetime(
    customers["signup_date"]
)

products["launch_date"] = pd.to_datetime(
    products["launch_date"]
)

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

orders["shipping_date"] = pd.to_datetime(
    orders["shipping_date"]
)

payments["payment_date"] = pd.to_datetime(
    payments["payment_date"]
)

returns["return_date"] = pd.to_datetime(
    returns["return_date"]
)

reviews["review_date"] = pd.to_datetime(
    reviews["review_date"]
)

# CHRONOLOGY CHECKS

print("\nCHRONOLOGY CHECK")

order_customer_dates = orders.merge(
    customers[
        [
            "customer_id",
            "signup_date"
        ]
    ],
    on="customer_id",
    how="left"
)

orders_before_signup = (
    order_customer_dates["order_date"]
    < order_customer_dates["signup_date"]
).sum()

print(
    "Orders before customer signup:",
    orders_before_signup
)

order_product_dates = order_items.merge(
    orders[
        [
            "order_id",
            "order_date"
        ]
    ],
    on="order_id",
    how="left"
).merge(
    products[
        [
            "product_id",
            "launch_date"
        ]
    ],
    on="product_id",
    how="left"
)

products_before_launch = (
    order_product_dates["order_date"]
    < order_product_dates["launch_date"]
).sum()

print(
    "Purchases before product launch:",
    products_before_launch
)

shipping_before_order = (
    orders["shipping_date"].notna()
    &
    (
        orders["shipping_date"]
        < orders["order_date"]
    )
).sum()

print(
    "Shipping before order:",
    shipping_before_order
)

# PAYMENT VALIDATION

print("\nPAYMENT VALIDATION")

order_totals = (
    order_items.assign(
        line_amount=
        order_items["quantity"]
        * order_items["unit_price"]
        * (
            1
            - order_items["discount_pct"]
        )
    )
    .groupby("order_id", as_index=False)
    ["line_amount"]
    .sum()
    .rename(
        columns={
            "line_amount": "calculated_order_amount"
        }
    )
)

payment_check = payments.merge(
    order_totals,
    on="order_id",
    how="left"
)

missing_payment_orders = payment_check[
    "calculated_order_amount"
].isna().sum()

payment_amount_mismatches = (
    (
        payment_check["payment_amount"]
        - payment_check["calculated_order_amount"]
    ).abs()
    > 0.01
).sum()

print(
    "Payments without order total:",
    missing_payment_orders
)

print(
    "Payment amount mismatches:",
    payment_amount_mismatches
)

# PAYMENT DATE VALIDATION

payment_order_dates = payments.merge(
    orders[
        [
            "order_id",
            "order_date"
        ]
    ],
    on="order_id",
    how="left"
)

payments_before_orders = (
    payment_order_dates["payment_date"]
    < payment_order_dates["order_date"]
).sum()

print(
    "Payments before orders:",
    payments_before_orders
)

# RETURN VALIDATION

print("\nRETURN VALIDATION")

return_check = returns.merge(
    order_items[
        [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
            "unit_price",
            "discount_pct"
        ]
    ],
    on="order_item_id",
    how="left",
    suffixes=("_return", "_item")
)

return_order_mismatches = (
    return_check["order_id_return"]
    != return_check["order_id_item"]
).sum()

return_product_mismatches = (
    return_check["product_id_return"]
    != return_check["product_id_item"]
).sum()

returned_quantity_invalid = (
    return_check["returned_quantity"]
    > return_check["quantity"]
).sum()

expected_refund = (
    return_check["returned_quantity"]
    * return_check["unit_price"]
    * (
        1
        - return_check["discount_pct"]
    )
).round(2)

expected_refund[
    return_check["return_status"] != "Refunded"
] = 0

refund_mismatches = (
    (
        returns["refund_amount"]
        - expected_refund
    ).abs()
    > 0.01
).sum()

print(
    "Return order mismatches:",
    return_order_mismatches
)

print(
    "Return product mismatches:",
    return_product_mismatches
)

print(
    "Returned quantity greater than purchased:",
    returned_quantity_invalid
)

print(
    "Refund amount mismatches:",
    refund_mismatches
)

# RETURN DATE VALIDATION

return_order_dates = returns.merge(
    orders[
        [
            "order_id",
            "order_date"
        ]
    ],
    on="order_id",
    how="left"
)

returns_before_orders = (
    return_order_dates["return_date"]
    < return_order_dates["order_date"]
).sum()

print(
    "Returns before orders:",
    returns_before_orders
)

# REVIEW VALIDATION

print("\nREVIEW VALIDATION")

invalid_ratings = reviews[
    (reviews["rating"] < 1)
    |
    (reviews["rating"] > 5)
].shape[0]

print(
    "Ratings outside 1-5:",
    invalid_ratings
)

review_order_dates = reviews.merge(
    orders[
        [
            "order_id",
            "order_date"
        ]
    ],
    on="order_id",
    how="left"
)

reviews_before_orders = (
    review_order_dates["review_date"]
    < review_order_dates["order_date"]
).sum()

print(
    "Reviews before orders:",
    reviews_before_orders
)

# ORDER STATUS DISTRIBUTION

print("\nORDER STATUS DISTRIBUTION")

print(
    orders["order_status"].value_counts()
)

# PAYMENT STATUS DISTRIBUTION

print("\nPAYMENT STATUS DISTRIBUTION")

print(
    payments["payment_status"].value_counts()
)

# RETURN STATUS DISTRIBUTION

print("\nRETURN STATUS DISTRIBUTION")

print(
    returns["return_status"].value_counts()
)

# RETURN REASON DISTRIBUTION

print("\nRETURN REASON DISTRIBUTION")

print(
    returns["return_reason"].value_counts()
)

# DISCOUNT DISTRIBUTION

print("\nDISCOUNT DISTRIBUTION")

print(
    order_items["discount_pct"].value_counts().sort_index()
)

# OVERALL BUSINESS SANITY CHECK

print("\nBUSINESS SANITY CHECK")

completed_orders = orders[
    orders["order_status"] == "Completed"
]

completed_order_ids = set(
    completed_orders["order_id"]
)

completed_items = order_items[
    order_items["order_id"].isin(completed_order_ids)
].copy()

completed_items["revenue"] = (
    completed_items["quantity"]
    * completed_items["unit_price"]
    * (
        1
        - completed_items["discount_pct"]
    )
)

completed_items["product_cost"] = (
    completed_items["quantity"]
    * completed_items["cost_per_unit"]
)

completed_items["gross_profit"] = (
    completed_items["revenue"]
    - completed_items["product_cost"]
)

total_revenue = completed_items["revenue"].sum()
total_cost = completed_items["product_cost"].sum()
gross_profit = completed_items["gross_profit"].sum()

gross_margin = (
    gross_profit / total_revenue * 100
    if total_revenue != 0
    else 0
)

print(
    "Completed orders:",
    len(completed_orders)
)

print(
    "Units sold:",
    completed_items["quantity"].sum()
)

print(
    "Revenue:",
    round(total_revenue, 2)
)

print(
    "Product cost:",
    round(total_cost, 2)
)

print(
    "Gross profit:",
    round(gross_profit, 2)
)

print(
    "Gross margin:",
    round(gross_margin, 2),
    "%"
)

# FINAL AUDIT SUMMARY

print("\nFINAL AUDIT SUMMARY")

checks = {
    "Customer row count": actual_counts["customers"] == 25000,
    "Product row count": actual_counts["products"] == 500,
    "Order row count": actual_counts["orders"] == 120000,
    "Order item row count": actual_counts["order_items"] == 225214,
    "Payment row count": actual_counts["payments"] == 110433,
    "Return row count": actual_counts["returns"] == 11229,
    "Review row count": actual_counts["reviews"] == 38651,

    "Product category diversity": category_count > 1,
    "Product subcategory diversity": subcategory_count > 1,
    "Product brand diversity": brand_count > 1,

    "Invalid product prices": len(invalid_product_prices) == 0,
    "Invalid quantities": len(invalid_quantities) == 0,
    "Invalid discounts": len(invalid_discounts) == 0,
    "Invalid order item prices": len(invalid_prices) == 0,

    "Missing product references": missing_products == 0,
    "Unit price consistency": price_mismatches == 0,
    "Cost consistency": cost_mismatches == 0,

    "Invalid order customers": invalid_order_customers == 0,
    "Invalid return customers": invalid_return_customers == 0,
    "Invalid review customers": invalid_review_customers == 0,

    "Invalid order item orders": invalid_order_items == 0,
    "Invalid payment orders": invalid_payments == 0,
    "Invalid return orders": invalid_returns == 0,
    "Invalid review orders": invalid_reviews == 0,

    "Invalid return order items": invalid_return_items == 0,
    "Invalid review order items": invalid_review_items == 0,

    "Invalid order item products": invalid_item_products == 0,
    "Invalid return products": invalid_return_products == 0,
    "Invalid review products": invalid_review_products == 0,

    "Orders before signup": orders_before_signup == 0,
    "Purchases before launch": products_before_launch == 0,
    "Shipping before order": shipping_before_order == 0,

    "Payments without orders": missing_payment_orders == 0,
    "Payment amount consistency": payment_amount_mismatches == 0,
    "Payments before orders": payments_before_orders == 0,

    "Return order consistency": return_order_mismatches == 0,
    "Return product consistency": return_product_mismatches == 0,
    "Returned quantity validity": returned_quantity_invalid == 0,
    "Refund consistency": refund_mismatches == 0,
    "Returns before orders": returns_before_orders == 0,

    "Rating validity": invalid_ratings == 0,
    "Reviews before orders": reviews_before_orders == 0
}

passed = 0
failed = 0

for check, result in checks.items():

    if result:
        print(f"PASS: {check}")
        passed += 1
    else:
        print(f"FAIL: {check}")
        failed += 1

print("\nAUDIT RESULT")
print("Passed:", passed)
print("Failed:", failed)

if failed == 0:
    print("\nFINAL RESULT: DATASET AUDIT PASSED")
else:
    print("\nFINAL RESULT: DATASET AUDIT REQUIRES ATTENTION")