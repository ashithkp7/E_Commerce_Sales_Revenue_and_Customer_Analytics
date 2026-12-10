import pandas as pd
import numpy as np
from pathlib import Path


# ==================================================
# PROJECT SETUP
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

print("=" * 60)
print("NEXORA COMMERCE - DATA QUALITY AUDIT")
print("=" * 60)


# ==================================================
# LOAD DATA
# ==================================================

customers = pd.read_csv(
    DATA_DIR / "customers.csv"
)

products = pd.read_csv(
    DATA_DIR / "products.csv"
)

orders = pd.read_csv(
    DATA_DIR / "orders.csv"
)

order_items = pd.read_csv(
    DATA_DIR / "order_items.csv"
)

payments = pd.read_csv(
    DATA_DIR / "payments.csv"
)

returns = pd.read_csv(
    DATA_DIR / "returns.csv"
)

reviews = pd.read_csv(
    DATA_DIR / "reviews.csv"
)


# ==================================================
# CONVERT DATE COLUMNS
# ==================================================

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
    orders["shipping_date"],
    errors="coerce"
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


# ==================================================
# 1. ROW COUNTS
# ==================================================

print("\n" + "=" * 60)
print("1. ROW COUNTS")
print("=" * 60)

tables = {
    "Customers": customers,
    "Products": products,
    "Orders": orders,
    "Order Items": order_items,
    "Payments": payments,
    "Returns": returns,
    "Reviews": reviews
}

for name, df in tables.items():

    print(
        f"{name:<15}: "
        f"{len(df):,} rows"
    )


# ==================================================
# 2. DUPLICATE ID CHECK
# ==================================================

print("\n" + "=" * 60)
print("2. DUPLICATE ID CHECK")
print("=" * 60)

id_columns = {
    "Customers": (customers, "customer_id"),
    "Products": (products, "product_id"),
    "Orders": (orders, "order_id"),
    "Order Items": (order_items, "order_item_id"),
    "Payments": (payments, "payment_id"),
    "Returns": (returns, "return_id"),
    "Reviews": (reviews, "review_id")
}

for name, (df, column) in id_columns.items():

    duplicates = df[column].duplicated().sum()

    if duplicates == 0:

        print(
            f"PASS  {name}: No duplicate IDs"
        )

    else:

        print(
            f"FAIL  {name}: "
            f"{duplicates:,} duplicate IDs"
        )


# ==================================================
# 3. MISSING VALUE CHECK
# ==================================================

print("\n" + "=" * 60)
print("3. MISSING VALUE CHECK")
print("=" * 60)

for name, df in tables.items():

    missing = df.isnull().sum()

    missing = missing[
        missing > 0
    ]

    if missing.empty:

        print(
            f"PASS  {name}: No missing values"
        )

    else:

        print(f"\n{name}:")

        for column, count in missing.items():

            percentage = (
                count / len(df)
            ) * 100

            print(
                f"  {column}: "
                f"{count:,} "
                f"({percentage:.2f}%)"
            )


# ==================================================
# 4. CUSTOMER RELATIONSHIP CHECK
# ==================================================

print("\n" + "=" * 60)
print("4. CUSTOMER RELATIONSHIP CHECK")
print("=" * 60)

invalid_order_customers = (
    ~orders["customer_id"].isin(
        customers["customer_id"]
    )
)

invalid_count = (
    invalid_order_customers.sum()
)

if invalid_count == 0:

    print(
        "PASS  All orders reference valid customers."
    )

else:

    print(
        f"FAIL  {invalid_count:,} orders "
        f"reference invalid customers."
    )


# ==================================================
# 5. ORDER ITEM RELATIONSHIP CHECK
# ==================================================

print("\n" + "=" * 60)
print("5. ORDER ITEM RELATIONSHIP CHECK")
print("=" * 60)

invalid_item_orders = (
    ~order_items["order_id"].isin(
        orders["order_id"]
    )
)

invalid_item_products = (
    ~order_items["product_id"].isin(
        products["product_id"]
    )
)

print(
    f"Invalid order references: "
    f"{invalid_item_orders.sum():,}"
)

print(
    f"Invalid product references: "
    f"{invalid_item_products.sum():,}"
)


# ==================================================
# 6. PAYMENT RELATIONSHIP CHECK
# ==================================================

print("\n" + "=" * 60)
print("6. PAYMENT RELATIONSHIP CHECK")
print("=" * 60)

invalid_payment_orders = (
    ~payments["order_id"].isin(
        orders["order_id"]
    )
)

print(
    f"Invalid payment order references: "
    f"{invalid_payment_orders.sum():,}"
)

payment_orders = set(
    payments["order_id"]
)

completed_order_ids = set(
    orders.loc[
        orders["order_status"] == "Completed",
        "order_id"
    ]
)

missing_payments = (
    completed_order_ids
    -
    payment_orders
)

print(
    f"Completed orders without payment: "
    f"{len(missing_payments):,}"
)


# ==================================================
# 7. RETURN RELATIONSHIP CHECK
# ==================================================

print("\n" + "=" * 60)
print("7. RETURN RELATIONSHIP CHECK")
print("=" * 60)

invalid_return_orders = (
    ~returns["order_id"].isin(
        orders["order_id"]
    )
)

invalid_return_items = (
    ~returns["order_item_id"].isin(
        order_items["order_item_id"]
    )
)

invalid_return_products = (
    ~returns["product_id"].isin(
        products["product_id"]
    )
)

print(
    f"Invalid order references: "
    f"{invalid_return_orders.sum():,}"
)

print(
    f"Invalid order-item references: "
    f"{invalid_return_items.sum():,}"
)

print(
    f"Invalid product references: "
    f"{invalid_return_products.sum():,}"
)


# ==================================================
# 8. REVIEW RELATIONSHIP CHECK
# ==================================================

print("\n" + "=" * 60)
print("8. REVIEW RELATIONSHIP CHECK")
print("=" * 60)

invalid_review_customers = (
    ~reviews["customer_id"].isin(
        customers["customer_id"]
    )
)

invalid_review_orders = (
    ~reviews["order_id"].isin(
        orders["order_id"]
    )
)

invalid_review_products = (
    ~reviews["product_id"].isin(
        products["product_id"]
    )
)

print(
    f"Invalid customer references: "
    f"{invalid_review_customers.sum():,}"
)

print(
    f"Invalid order references: "
    f"{invalid_review_orders.sum():,}"
)

print(
    f"Invalid product references: "
    f"{invalid_review_products.sum():,}"
)


# ==================================================
# 9. CUSTOMER SIGNUP VS ORDER DATE
# ==================================================

print("\n" + "=" * 60)
print("9. CUSTOMER SIGNUP DATE VS ORDER DATE")
print("=" * 60)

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
    <
    order_customer_dates["signup_date"]
)

invalid_count = (
    orders_before_signup.sum()
)

print(
    f"Orders before customer signup: "
    f"{invalid_count:,}"
)

if invalid_count == 0:

    print(
        "PASS  No order occurs before signup."
    )

else:

    print(
        "WARNING  Some orders occur before "
        "customer signup."
    )


# ==================================================
# 10. PRODUCT LAUNCH VS ORDER DATE
# ==================================================

print("\n" + "=" * 60)
print("10. PRODUCT LAUNCH DATE VS ORDER DATE")
print("=" * 60)

item_product_dates = order_items.merge(
    products[
        [
            "product_id",
            "launch_date"
        ]
    ],
    on="product_id",
    how="left"
)

item_order_dates = item_product_dates.merge(
    orders[
        [
            "order_id",
            "order_date"
        ]
    ],
    on="order_id",
    how="left"
)

orders_before_product_launch = (
    item_order_dates["order_date"]
    <
    item_order_dates["launch_date"]
)

invalid_count = (
    orders_before_product_launch.sum()
)

print(
    f"Order items before product launch: "
    f"{invalid_count:,}"
)

if invalid_count == 0:

    print(
        "PASS  No purchases occur before "
        "product launch."
    )

else:

    print(
        "WARNING  Some products were purchased "
        "before their launch date."
    )


# ==================================================
# 11. SHIPPING DATE CHECK
# ==================================================

print("\n" + "=" * 60)
print("11. SHIPPING DATE CHECK")
print("=" * 60)

shipping_before_order = (
    orders["shipping_date"].notna()
    &
    (
        orders["shipping_date"]
        <
        orders["order_date"]
    )
)

print(
    f"Orders shipped before order date: "
    f"{shipping_before_order.sum():,}"
)


# ==================================================
# 12. RETURN DATE CHECK
# ==================================================

print("\n" + "=" * 60)
print("12. RETURN DATE CHECK")
print("=" * 60)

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

returns_before_order = (
    return_order_dates["return_date"]
    <
    return_order_dates["order_date"]
)

print(
    f"Returns before order date: "
    f"{returns_before_order.sum():,}"
)


# ==================================================
# 13. REVIEW DATE CHECK
# ==================================================

print("\n" + "=" * 60)
print("13. REVIEW DATE CHECK")
print("=" * 60)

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

reviews_before_order = (
    review_order_dates["review_date"]
    <
    review_order_dates["order_date"]
)

print(
    f"Reviews before order date: "
    f"{reviews_before_order.sum():,}"
)


# ==================================================
# 14. NUMERICAL VALIDATION
# ==================================================

print("\n" + "=" * 60)
print("14. NUMERICAL VALIDATION")
print("=" * 60)

invalid_quantity = (
    order_items["quantity"] <= 0
).sum()

invalid_unit_price = (
    order_items["unit_price"] <= 0
).sum()

invalid_cost = (
    order_items["cost_per_unit"] <= 0
).sum()

invalid_payment = (
    payments["payment_amount"] <= 0
).sum()


# --------------------------------------------------
# REFUND VALIDATION
# --------------------------------------------------
#
# Business rule:
#
# Refunded:
#     refund_amount must be greater than 0
#
# Approved / Processing / Rejected:
#     refund_amount may legitimately be 0
#
# --------------------------------------------------

invalid_refund = (
    (
        returns["return_status"] == "Refunded"
    )
    &
    (
        returns["refund_amount"] <= 0
    )
).sum()

invalid_non_refunded_amount = (
    (
        returns["return_status"]
        !=
        "Refunded"
    )
    &
    (
        returns["refund_amount"] < 0
    )
).sum()


print(
    f"Invalid quantities: "
    f"{invalid_quantity:,}"
)

print(
    f"Invalid unit prices: "
    f"{invalid_unit_price:,}"
)

print(
    f"Invalid costs: "
    f"{invalid_cost:,}"
)

print(
    f"Invalid payment amounts: "
    f"{invalid_payment:,}"
)

print(
    f"Refunded returns with invalid refund amounts: "
    f"{invalid_refund:,}"
)

print(
    f"Non-refunded returns with negative amounts: "
    f"{invalid_non_refunded_amount:,}"
)

if (
    invalid_refund == 0
    and
    invalid_non_refunded_amount == 0
):

    print(
        "PASS  Refund amounts follow return-status rules."
    )

else:

    print(
        "FAIL  Some refund amounts violate "
        "return-status rules."
    )


# ==================================================
# 15. RATING VALIDATION
# ==================================================

print("\n" + "=" * 60)
print("15. REVIEW RATING VALIDATION")
print("=" * 60)

invalid_ratings = (
    ~reviews["rating"].between(
        1,
        5
    )
).sum()

print(
    f"Ratings outside 1-5: "
    f"{invalid_ratings:,}"
)


# ==================================================
# 16. ORDER STATUS ANALYSIS
# ==================================================

print("\n" + "=" * 60)
print("16. ORDER STATUS DISTRIBUTION")
print("=" * 60)

print(
    orders["order_status"]
    .value_counts()
)


# ==================================================
# 17. PAYMENT AMOUNT RECONCILIATION
# ==================================================

print("\n" + "=" * 60)
print("17. PAYMENT RECONCILIATION")
print("=" * 60)

order_items["line_revenue"] = (
    order_items["quantity"]
    * order_items["unit_price"]
    * (
        1
        -
        order_items["discount_pct"]
    )
)

order_revenue = (
    order_items
    .groupby("order_id")["line_revenue"]
    .sum()
    .reset_index()
)

order_revenue = order_revenue.merge(
    orders[
        [
            "order_id",
            "shipping_cost"
        ]
    ],
    on="order_id",
    how="left"
)

order_revenue["expected_payment"] = (
    order_revenue["line_revenue"]
    +
    order_revenue["shipping_cost"]
)

payment_check = payments.merge(
    order_revenue[
        [
            "order_id",
            "expected_payment"
        ]
    ],
    on="order_id",
    how="left"
)

payment_check["difference"] = (
    payment_check["payment_amount"]
    -
    payment_check["expected_payment"]
)

payment_mismatches = (
    payment_check["difference"]
    .abs()
    >
    0.01
)

print(
    f"Payment mismatches: "
    f"{payment_mismatches.sum():,}"
)


# ==================================================
# 18. DATASET DATE RANGE
# ==================================================

print("\n" + "=" * 60)
print("18. DATE RANGE SUMMARY")
print("=" * 60)

print(
    f"Customer signup: "
    f"{customers['signup_date'].min().date()} "
    f"to "
    f"{customers['signup_date'].max().date()}"
)

print(
    f"Product launch:   "
    f"{products['launch_date'].min().date()} "
    f"to "
    f"{products['launch_date'].max().date()}"
)

print(
    f"Orders:           "
    f"{orders['order_date'].min().date()} "
    f"to "
    f"{orders['order_date'].max().date()}"
)

print(
    f"Payments:         "
    f"{payments['payment_date'].min().date()} "
    f"to "
    f"{payments['payment_date'].max().date()}"
)

print(
    f"Returns:          "
    f"{returns['return_date'].min().date()} "
    f"to "
    f"{returns['return_date'].max().date()}"
)

print(
    f"Reviews:          "
    f"{reviews['review_date'].min().date()} "
    f"to "
    f"{reviews['review_date'].max().date()}"
)


# ==================================================
# FINAL SUMMARY
# ==================================================

print("\n" + "=" * 60)
print("AUDIT COMPLETE")
print("=" * 60)

print(
    """
Important:
This audit does NOT modify any data.

Refund validation now follows the
business meaning of return status.

The dataset is ready for the next
data-engineering stage if all checks pass.
"""
)

print("=" * 60)