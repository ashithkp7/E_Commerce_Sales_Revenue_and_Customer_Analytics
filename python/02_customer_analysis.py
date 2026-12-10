# PYTHON ANALYTICS - SECTION 2: CUSTOMER BEHAVIOR ANALYSIS

import os
import mysql.connector
import pandas as pd


# a. DATABASE CONNECTION

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=input("Enter MySQL password: "),
    database="nexora_analytics"
)

print("\nDatabase connected successfully.")


# b. LOAD CUSTOMER, ORDER & ORDER ITEM DATA

customers = pd.read_sql(
    "SELECT * FROM customers",
    conn
)

orders = pd.read_sql(
    "SELECT * FROM orders",
    conn
)

order_items = pd.read_sql(
    "SELECT * FROM order_items",
    conn
)

print("\nCustomers:", customers.shape)
print("Orders:", orders.shape)
print("Order Items:", order_items.shape)


# c. PREPARE COMPLETED SALES DATA

customers["signup_date"] = pd.to_datetime(
    customers["signup_date"]
)

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

completed_orders = orders[
    orders["order_status"] == "Completed"
].copy()

completed_order_items = order_items[
    order_items["order_id"].isin(
        completed_orders["order_id"]
    )
].copy()


customer_sales = completed_orders[
    [
        "order_id",
        "customer_id",
        "order_date"
    ]
].merge(
    completed_order_items,
    on="order_id",
    how="inner"
)


# Correct financial calculation
# discount_pct is stored as a decimal rate
# Example: 0.10 = 10% discount

customer_sales["line_revenue"] = (
    customer_sales["quantity"]
    * customer_sales["unit_price"]
    * (1 - customer_sales["discount_pct"])
)

customer_sales["line_cost"] = (
    customer_sales["quantity"]
    * customer_sales["cost_per_unit"]
)

customer_sales["line_profit"] = (
    customer_sales["line_revenue"]
    - customer_sales["line_cost"]
)


print("\nCompleted Orders:", len(completed_orders))
print("Completed Sales Rows:", len(customer_sales))


# d. CUSTOMER PURCHASE SUMMARY

customer_summary = (
    customer_sales
    .groupby("customer_id")
    .agg(
        completed_orders=("order_id", "nunique"),
        units_purchased=("quantity", "sum"),
        revenue=("line_revenue", "sum"),
        product_cost=("line_cost", "sum"),
        gross_profit=("line_profit", "sum"),
        first_purchase=("order_date", "min"),
        last_purchase=("order_date", "max")
    )
    .reset_index()
)


customer_summary["average_order_value"] = (
    customer_summary["revenue"]
    / customer_summary["completed_orders"]
)


customer_summary["customer_type"] = (
    customer_summary["completed_orders"]
    .apply(
        lambda x:
        "One-Time Customer"
        if x == 1
        else "Repeat Customer"
    )
)


print("\nCustomer Purchase Summary")

print(
    customer_summary.head(10)
)


# e. NEW VS REPEAT CUSTOMERS

new_vs_repeat = (
    customer_summary["customer_type"]
    .value_counts()
    .reset_index()
)

new_vs_repeat.columns = [
    "customer_type",
    "customer_count"
]


new_vs_repeat["customer_percentage"] = (
    new_vs_repeat["customer_count"]
    / new_vs_repeat["customer_count"].sum()
    * 100
)


print("\nNew vs Repeat Customers")

print(
    new_vs_repeat
)


# f. CUSTOMER PURCHASE FREQUENCY

purchase_frequency = (
    customer_summary["completed_orders"]
    .value_counts()
    .sort_index()
    .reset_index()
)

purchase_frequency.columns = [
    "completed_orders",
    "customer_count"
]


print("\nCustomer Purchase Frequency")

print(
    purchase_frequency
)


# g. TOP CUSTOMERS BY REVENUE

top_customers = (
    customer_summary
    .sort_values(
        "revenue",
        ascending=False
    )
    .head(20)
    .copy()
)


print("\nTop 20 Customers by Revenue")

print(
    top_customers[
        [
            "customer_id",
            "completed_orders",
            "units_purchased",
            "revenue",
            "gross_profit",
            "average_order_value",
            "customer_type"
        ]
    ]
)


# h. CUSTOMER REVENUE DISTRIBUTION

customer_summary["revenue_band"] = pd.cut(
    customer_summary["revenue"],
    bins=[
        -float("inf"),
        10000,
        25000,
        50000,
        100000,
        float("inf")
    ],
    labels=[
        "Below ₹10K",
        "₹10K-₹25K",
        "₹25K-₹50K",
        "₹50K-₹1L",
        "Above ₹1L"
    ]
)


revenue_distribution = (
    customer_summary["revenue_band"]
    .value_counts()
    .sort_index()
    .reset_index()
)

revenue_distribution.columns = [
    "revenue_band",
    "customer_count"
]


print("\nCustomer Revenue Distribution")

print(
    revenue_distribution
)


# i. PURCHASE INTERVAL ANALYSIS

purchase_dates = (
    customer_sales[
        [
            "customer_id",
            "order_date",
            "order_id"
        ]
    ]
    .drop_duplicates()
    .sort_values(
        [
            "customer_id",
            "order_date",
            "order_id"
        ]
    )
)


purchase_dates["previous_purchase"] = (
    purchase_dates
    .groupby("customer_id")["order_date"]
    .shift(1)
)


purchase_dates["days_between_purchases"] = (
    purchase_dates["order_date"]
    - purchase_dates["previous_purchase"]
).dt.days


purchase_intervals = purchase_dates[
    purchase_dates["days_between_purchases"].notna()
].copy()


purchase_interval_summary = pd.DataFrame({
    "average_days_between_purchases": [
        purchase_intervals[
            "days_between_purchases"
        ].mean()
    ],
    "median_days_between_purchases": [
        purchase_intervals[
            "days_between_purchases"
        ].median()
    ],
    "minimum_days_between_purchases": [
        purchase_intervals[
            "days_between_purchases"
        ].min()
    ],
    "maximum_days_between_purchases": [
        purchase_intervals[
            "days_between_purchases"
        ].max()
    ]
})


print("\nPurchase Interval Analysis")

print(
    purchase_interval_summary
)


# j. CUSTOMER ACTIVITY STATUS

snapshot_date = completed_orders[
    "order_date"
].max()


customer_summary["days_since_last_purchase"] = (
    snapshot_date
    - customer_summary["last_purchase"]
).dt.days


customer_summary["activity_status"] = pd.cut(
    customer_summary["days_since_last_purchase"],
    bins=[
        -float("inf"),
        30,
        90,
        180,
        float("inf")
    ],
    labels=[
        "Active - Last 30 Days",
        "Active - 31 to 90 Days",
        "Inactive - 91 to 180 Days",
        "Inactive - 180+ Days"
    ]
)


activity_summary = (
    customer_summary["activity_status"]
    .value_counts()
    .sort_index()
    .reset_index()
)


activity_summary.columns = [
    "activity_status",
    "customer_count"
]


print("\nCustomer Activity Status")

print(
    activity_summary
)


# k. CUSTOMER VALUE BY ACQUISITION CHANNEL

customer_channel = customers[
    [
        "customer_id",
        "acquisition_channel"
    ]
].merge(
    customer_summary[
        [
            "customer_id",
            "completed_orders",
            "revenue",
            "gross_profit",
            "customer_type"
        ]
    ],
    on="customer_id",
    how="inner"
)


channel_summary = (
    customer_channel
    .groupby("acquisition_channel")
    .agg(
        customers=("customer_id", "nunique"),
        total_orders=("completed_orders", "sum"),
        revenue=("revenue", "sum"),
        gross_profit=("gross_profit", "sum"),
        average_customer_revenue=("revenue", "mean")
    )
    .reset_index()
)


channel_repeat_rate = (
    customer_channel
    .groupby("acquisition_channel")["customer_type"]
    .apply(
        lambda x:
        (x == "Repeat Customer").mean() * 100
    )
    .reset_index(
        name="repeat_customer_rate"
    )
)


channel_summary = channel_summary.merge(
    channel_repeat_rate,
    on="acquisition_channel",
    how="left"
)


print("\nCustomer Value by Acquisition Channel")

print(
    channel_summary
)


# l. CUSTOMER BEHAVIOR SUMMARY

customer_behavior_summary = pd.DataFrame({
    "metric": [
        "Total Purchasing Customers",
        "One-Time Customers",
        "Repeat Customers",
        "Average Orders per Customer",
        "Average Customer Revenue",
        "Average Customer Gross Profit",
        "Average Days Between Purchases"
    ],
    "value": [
        customer_summary[
            "customer_id"
        ].nunique(),

        (
            customer_summary[
                "customer_type"
            ]
            == "One-Time Customer"
        ).sum(),

        (
            customer_summary[
                "customer_type"
            ]
            == "Repeat Customer"
        ).sum(),

        customer_summary[
            "completed_orders"
        ].mean(),

        customer_summary[
            "revenue"
        ].mean(),

        customer_summary[
            "gross_profit"
        ].mean(),

        purchase_intervals[
            "days_between_purchases"
        ].mean()
    ]
})


print("\nCustomer Behavior Summary")

print(
    customer_behavior_summary
)


# m. SAVE CUSTOMER ANALYSIS DATA

output_directory = "data/python_result"

os.makedirs(
    output_directory,
    exist_ok=True
)

output_path = os.path.join(
    output_directory,
    "customer_analysis.csv"
)


customer_summary.to_csv(
    output_path,
    index=False
)


print(
    "\nCustomer analysis saved to:",
    output_path
)


# n. FINAL DATAFRAME SUMMARY

print("\nAvailable DataFrames:")


dataframes = {
    "customers": customers,
    "orders": orders,
    "order_items": order_items,
    "completed_orders": completed_orders,
    "customer_sales": customer_sales,
    "customer_summary": customer_summary,
    "new_vs_repeat": new_vs_repeat,
    "purchase_frequency": purchase_frequency,
    "top_customers": top_customers,
    "revenue_distribution": revenue_distribution,
    "purchase_intervals": purchase_intervals,
    "activity_summary": activity_summary,
    "channel_summary": channel_summary,
    "customer_behavior_summary": customer_behavior_summary
}


for name, dataframe in dataframes.items():

    print(
        f"{name}: {dataframe.shape}"
    )


# o. CLOSE DATABASE CONNECTION

conn.close()

print("\nDatabase connection closed.")