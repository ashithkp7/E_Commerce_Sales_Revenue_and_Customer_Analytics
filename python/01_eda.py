# ============================================================
# PYTHON ANALYTICS - SECTION 1: DATA CONNECTION & EDA
# ============================================================

import mysql.connector
import pandas as pd
import numpy as np


# a. DATABASE CONNECTION

print("\n" + "=" * 70)
print("NEXORA ANALYTICS - PYTHON EDA")
print("=" * 70)

try:

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=input("Enter MySQL password: "),
        database="nexora_analytics"
    )

    print("\nDatabase connection successful.")

except mysql.connector.Error as error:

    print("\nDatabase connection failed.")
    print("Error:", error)

    raise SystemExit


# b. LOAD ALL TABLES

tables = {
    "customers": "SELECT * FROM customers",
    "products": "SELECT * FROM products",
    "orders": "SELECT * FROM orders",
    "order_items": "SELECT * FROM order_items",
    "payments": "SELECT * FROM payments",
    "returns": "SELECT * FROM returns",
    "reviews": "SELECT * FROM reviews"
}

data = {}

print("\n" + "=" * 70)
print("LOADING TABLES")
print("=" * 70)

for table_name, query in tables.items():

    df = pd.read_sql(query, connection)

    data[table_name] = df

    print(
        f"{table_name:<15} "
        f"{df.shape[0]:>10,} rows   "
        f"{df.shape[1]:>3} columns"
    )


# Create convenient DataFrame variables

customers = data["customers"]
products = data["products"]
orders = data["orders"]
order_items = data["order_items"]
payments = data["payments"]
returns = data["returns"]
reviews = data["reviews"]


# c. DATASET DIMENSIONS

print("\n" + "=" * 70)
print("DATASET DIMENSIONS")
print("=" * 70)

for name, df in data.items():

    print(
        f"{name:<15} "
        f"Rows: {df.shape[0]:>10,}   "
        f"Columns: {df.shape[1]:>3}"
    )


# d. COLUMN INFORMATION

print("\n" + "=" * 70)
print("COLUMN INFORMATION")
print("=" * 70)

for name, df in data.items():

    print(f"\n--- {name.upper()} ---")

    for column in df.columns:

        print(
            f"{column:<25} "
            f"{str(df[column].dtype)}"
        )


# e. MISSING VALUE ANALYSIS

print("\n" + "=" * 70)
print("MISSING VALUE ANALYSIS")
print("=" * 70)

for name, df in data.items():

    missing = df.isna().sum()

    missing = missing[missing > 0]

    print(f"\n--- {name.upper()} ---")

    if missing.empty:

        print("No missing values.")

    else:

        for column, count in missing.items():

            percentage = count / len(df) * 100

            print(
                f"{column:<25} "
                f"{count:>8,} missing "
                f"({percentage:.2f}%)"
            )


# f. DUPLICATE ANALYSIS

print("\n" + "=" * 70)
print("DUPLICATE ANALYSIS")
print("=" * 70)

for name, df in data.items():

    duplicate_count = df.duplicated().sum()

    print(
        f"{name:<15} "
        f"duplicate rows: {duplicate_count:,}"
    )


# g. UNIQUE VALUE ANALYSIS

print("\n" + "=" * 70)
print("CUSTOMER DISTRIBUTIONS")
print("=" * 70)

if "gender" in customers.columns:

    print("\nGender:")
    print(customers["gender"].value_counts())

if "acquisition_channel" in customers.columns:

    print("\nAcquisition Channel:")
    print(customers["acquisition_channel"].value_counts())

if "state" in customers.columns:

    print("\nTop 15 States:")
    print(
        customers["state"]
        .value_counts()
        .head(15)
    )


print("\n" + "=" * 70)
print("PRODUCT DISTRIBUTIONS")
print("=" * 70)

if "category" in products.columns:

    print("\nProduct Categories:")
    print(products["category"].value_counts())

if "brand" in products.columns:

    print("\nTop 15 Brands:")
    print(
        products["brand"]
        .value_counts()
        .head(15)
    )


print("\n" + "=" * 70)
print("ORDER DISTRIBUTIONS")
print("=" * 70)

if "order_status" in orders.columns:

    print("\nOrder Status:")
    print(orders["order_status"].value_counts())


# h. DATE RANGE ANALYSIS

print("\n" + "=" * 70)
print("DATE RANGE ANALYSIS")
print("=" * 70)

date_columns = {

    "customers": ["signup_date"],

    "products": ["launch_date"],

    "orders": ["order_date", "shipping_date"],

    "payments": ["payment_date"],

    "returns": ["return_date"],

    "reviews": ["review_date"]

}

for table_name, columns in date_columns.items():

    df = data[table_name]

    print(f"\n--- {table_name.upper()} ---")

    for column in columns:

        if column not in df.columns:
            continue

        df[column] = pd.to_datetime(
            df[column],
            errors="coerce"
        )

        print(
            f"{column:<20} "
            f"{df[column].min()} "
            f"to "
            f"{df[column].max()}"
        )


# i. NUMERICAL SUMMARY

print("\n" + "=" * 70)
print("NUMERICAL SUMMARY")
print("=" * 70)

numerical_tables = {

    "customers": customers,

    "products": products,

    "orders": orders,

    "order_items": order_items,

    "payments": payments,

    "returns": returns,

    "reviews": reviews

}

for name, df in numerical_tables.items():

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns

    print(f"\n--- {name.upper()} ---")

    if len(numeric_columns) == 0:

        print("No numerical columns.")

    else:

        print(
            df[numeric_columns]
            .describe()
            .round(2)
        )


# j. BUSINESS SUMMARY

print("\n" + "=" * 70)
print("BUSINESS SUMMARY")
print("=" * 70)

completed_orders = orders[
    orders["order_status"] == "Completed"
].copy()

completed_order_items = order_items[
    order_items["order_id"].isin(
        completed_orders["order_id"]
    )
].copy()


# Calculate financial metrics using the final dataset convention

completed_order_items["line_revenue"] = (
    completed_order_items["quantity"]
    * completed_order_items["unit_price"]
    * (1 - completed_order_items["discount_pct"])
)

completed_order_items["line_cost"] = (
    completed_order_items["quantity"]
    * completed_order_items["cost_per_unit"]
)

completed_order_items["gross_profit"] = (
    completed_order_items["line_revenue"]
    - completed_order_items["line_cost"]
)


revenue = completed_order_items[
    "line_revenue"
].sum()

product_cost = completed_order_items[
    "line_cost"
].sum()

gross_profit = completed_order_items[
    "gross_profit"
].sum()

gross_margin = (
    gross_profit / revenue * 100
    if revenue != 0
    else 0
)

units_sold = completed_order_items[
    "quantity"
].sum()

total_orders = completed_orders[
    "order_id"
].nunique()

total_customers = completed_orders[
    "customer_id"
].nunique()

average_order_value = (
    revenue / total_orders
    if total_orders != 0
    else 0
)


print(
    f"Completed Orders       : {total_orders:,}"
)

print(
    f"Purchasing Customers   : {total_customers:,}"
)

print(
    f"Units Sold             : {units_sold:,}"
)

print(
    f"Revenue                : ₹{revenue:,.2f}"
)

print(
    f"Product Cost           : ₹{product_cost:,.2f}"
)

print(
    f"Gross Profit           : ₹{gross_profit:,.2f}"
)

print(
    f"Gross Margin            : {gross_margin:.2f}%"
)

print(
    f"Average Order Value    : ₹{average_order_value:,.2f}"
)


# k. CUSTOMER PURCHASE BEHAVIOR

customer_summary = (

    completed_orders
    .groupby("customer_id")
    .agg(

        completed_orders=("order_id", "nunique"),

        first_purchase=("order_date", "min"),

        last_purchase=("order_date", "max")

    )
    .reset_index()
)


print("\n" + "=" * 70)
print("CUSTOMER PURCHASE BEHAVIOR")
print("=" * 70)

print(
    customer_summary
    .describe()
    .round(2)
)


# l. PRODUCT SALES SUMMARY

product_summary = (

    completed_order_items
    .groupby("product_id")
    .agg(

        units_sold=("quantity", "sum"),

        revenue=("line_revenue", "sum"),

        product_cost=("line_cost", "sum")

    )
    .reset_index()
)


product_summary["gross_profit"] = (
    product_summary["revenue"]
    - product_summary["product_cost"]
)


product_summary["gross_margin_pct"] = np.where(

    product_summary["revenue"] != 0,

    product_summary["gross_profit"]
    /
    product_summary["revenue"]
    * 100,

    0

)


print("\n" + "=" * 70)
print("TOP 10 PRODUCTS BY REVENUE")
print("=" * 70)

print(

    product_summary
    .sort_values(
        "revenue",
        ascending=False
    )
    .head(10)
    .round(2)

)


# m. FINAL DATAFRAME SUMMARY

print("\n" + "=" * 70)
print("PYTHON DATAFRAME SUMMARY")
print("=" * 70)

print(
    "\nDataFrames available:"
)

print(
    """
customers
products
orders
order_items
payments
returns
reviews
completed_orders
completed_order_items
customer_summary
product_summary
"""
)


# n. CLOSE DATABASE CONNECTION

connection.close()

print("\n" + "=" * 70)
print("PYTHON EDA COMPLETED SUCCESSFULLY")
print("=" * 70)