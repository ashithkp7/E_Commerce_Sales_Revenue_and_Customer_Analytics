import os

import mysql.connector

import pandas as pd


# Database connection

password = input("Enter MySQL password: ")


conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=password,
    database="nexora_analytics"
)


print("Database connected successfully.")


# Load data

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


print(f"\nCustomers: {customers.shape}")

print(f"Orders: {orders.shape}")

print(f"Order Items: {order_items.shape}")


# Convert dates

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)


# Keep completed orders only

completed_orders = orders[
    orders["order_status"] == "Completed"
].copy()


print(f"\nCompleted Orders: {len(completed_orders)}")


# Merge completed orders with order items

completed_sales = completed_orders.merge(
    order_items,
    on="order_id",
    how="inner"
)


print(f"Completed Sales Rows: {len(completed_sales)}")


# Calculate revenue

completed_sales["line_revenue"] = (
    completed_sales["quantity"]
    * completed_sales["unit_price"]
    * (1 - completed_sales["discount_pct"])
)


# Snapshot date

snapshot_date = completed_orders["order_date"].max()


print(
    f"Snapshot Date: {snapshot_date.date()}"
)


# Customer RFM metrics

customer_rfm = (
    completed_sales
    .groupby("customer_id")
    .agg(
        last_purchase=("order_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("line_revenue", "sum")
    )
    .reset_index()
)


# Calculate recency

customer_rfm["recency_days"] = (
    snapshot_date
    - customer_rfm["last_purchase"]
).dt.days


# Keep full precision for RFM scoring

customer_rfm = customer_rfm[
    [
        "customer_id",
        "recency_days",
        "frequency",
        "monetary",
        "last_purchase"
    ]
]


print("\nCustomer RFM Metrics")

print(
    customer_rfm.head(10)
)


# ---------------------------------------------------------
# RFM SCORING
# ---------------------------------------------------------

# Total number of purchasing customers

total_customers = len(customer_rfm)


# Recency scoring

# SQL equivalent:
# ROW_NUMBER() OVER (
#     ORDER BY recency DESC, customer_id
# )

recency_sorted = customer_rfm.sort_values(
    ["recency_days", "customer_id"],
    ascending=[False, True]
).reset_index(drop=True)


# Create 1-based row number

recency_sorted["recency_row"] = (
    recency_sorted.index + 1
)


# Apply the same bucket formula as SQL:
# FLOOR((row_number - 1) * 5 / total_customers) + 1

recency_sorted["recency_score"] = (
    (
        (recency_sorted["recency_row"] - 1)
        * 5
        // total_customers
    )
    + 1
)


recency_scores = recency_sorted[
    [
        "customer_id",
        "recency_score"
    ]
]


# Frequency scoring

# SQL equivalent:
# ROW_NUMBER() OVER (
#     ORDER BY frequency ASC, customer_id
# )

frequency_sorted = customer_rfm.sort_values(
    ["frequency", "customer_id"],
    ascending=[True, True]
).reset_index(drop=True)


# Create 1-based row number

frequency_sorted["frequency_row"] = (
    frequency_sorted.index + 1
)


# Apply the same bucket formula as SQL

frequency_sorted["frequency_score"] = (
    (
        (frequency_sorted["frequency_row"] - 1)
        * 5
        // total_customers
    )
    + 1
)


frequency_scores = frequency_sorted[
    [
        "customer_id",
        "frequency_score"
    ]
]


# Monetary scoring

# SQL equivalent:
# ROW_NUMBER() OVER (
#     ORDER BY monetary ASC, customer_id
# )

monetary_sorted = customer_rfm.sort_values(
    ["monetary", "customer_id"],
    ascending=[True, True]
).reset_index(drop=True)


# Create 1-based row number

monetary_sorted["monetary_row"] = (
    monetary_sorted.index + 1
)


# Apply the same bucket formula as SQL

monetary_sorted["monetary_score"] = (
    (
        (monetary_sorted["monetary_row"] - 1)
        * 5
        // total_customers
    )
    + 1
)


monetary_scores = monetary_sorted[
    [
        "customer_id",
        "monetary_score"
    ]
]


# Merge scores

rfm_scores = customer_rfm.merge(
    recency_scores,
    on="customer_id",
    how="left"
)


rfm_scores = rfm_scores.merge(
    frequency_scores,
    on="customer_id",
    how="left"
)


rfm_scores = rfm_scores.merge(
    monetary_scores,
    on="customer_id",
    how="left"
)


# Create RFM score

rfm_scores["rfm_score"] = (
    rfm_scores["recency_score"].astype(str)
    + rfm_scores["frequency_score"].astype(str)
    + rfm_scores["monetary_score"].astype(str)
)


print("\nRFM Scores")

print(
    rfm_scores[
        [
            "customer_id",
            "recency_score",
            "frequency_score",
            "monetary_score",
            "rfm_score"
        ]
    ].head(10)
)


# ---------------------------------------------------------
# CUSTOMER SEGMENTATION
# ---------------------------------------------------------

def assign_segment(row):

    if (
        row["recency_score"] >= 4
        and row["frequency_score"] >= 4
        and row["monetary_score"] >= 4
    ):

        return "Champions"


    elif (
        row["recency_score"] >= 4
        and row["frequency_score"] >= 3
    ):

        return "Loyal Customers"


    elif (
        row["recency_score"] >= 4
        and row["frequency_score"] <= 2
    ):

        return "New / Promising"


    elif (
        row["recency_score"] <= 2
        and row["frequency_score"] >= 4
    ):

        return "At Risk High Value"


    elif (
        row["recency_score"] <= 2
        and row["frequency_score"] <= 2
    ):

        return "Lost Customers"


    elif (
        row["monetary_score"] >= 4
        and row["recency_score"] <= 3
    ):

        return "High Value At Risk"


    else:

        return "Potential Loyalists"


rfm_scores["customer_segment"] = rfm_scores.apply(
    assign_segment,
    axis=1
)


print("\nRFM Customer Segments")

print(
    rfm_scores[
        [
            "customer_id",
            "rfm_score",
            "customer_segment"
        ]
    ].head(20)
)


# ---------------------------------------------------------
# SEGMENT SUMMARY
# ---------------------------------------------------------

segment_summary = (
    rfm_scores
    .groupby("customer_segment")
    .agg(
        customer_count=("customer_id", "count"),
        total_revenue=("monetary", "sum"),
        average_recency=("recency_days", "mean"),
        average_frequency=("frequency", "mean"),
        average_monetary=("monetary", "mean")
    )
    .reset_index()
)


total_revenue = rfm_scores["monetary"].sum()


segment_summary["revenue_share_pct"] = (
    segment_summary["total_revenue"]
    / total_revenue
    * 100
)


# Round only for display

segment_summary["total_revenue"] = (
    segment_summary["total_revenue"].round(2)
)


segment_summary["average_recency"] = (
    segment_summary["average_recency"].round(2)
)


segment_summary["average_frequency"] = (
    segment_summary["average_frequency"].round(2)
)


segment_summary["average_monetary"] = (
    segment_summary["average_monetary"].round(2)
)


segment_summary["revenue_share_pct"] = (
    segment_summary["revenue_share_pct"].round(2)
)


segment_summary = segment_summary.sort_values(
    "total_revenue",
    ascending=False
)


print("\nRFM Segment Summary")

print(segment_summary)


# ---------------------------------------------------------
# RFM SCORE DISTRIBUTION
# ---------------------------------------------------------

rfm_score_distribution = (
    rfm_scores
    .groupby("rfm_score")
    .size()
    .reset_index(name="customer_count")
)


print("\nRFM Score Distribution")

print(rfm_score_distribution)


# ---------------------------------------------------------
# TOP 20 CUSTOMERS BY MONETARY VALUE
# ---------------------------------------------------------

top_rfm_customers = (
    rfm_scores
    .sort_values(
        "monetary",
        ascending=False
    )
    .head(20)
)


print("\nTop 20 Customers by Monetary Value")

print(top_rfm_customers)


# ---------------------------------------------------------
# CUSTOMER DETAILS
# ---------------------------------------------------------

rfm_customer_details = rfm_scores.merge(
    customers[
        [
            "customer_id",
            "state",
            "acquisition_channel"
        ]
    ],
    on="customer_id",
    how="left"
)


rfm_customer_details = rfm_customer_details[
    [
        "customer_id",
        "state",
        "acquisition_channel",
        "recency_days",
        "frequency",
        "monetary",
        "recency_score",
        "frequency_score",
        "monetary_score",
        "rfm_score",
        "customer_segment",
        "last_purchase"
    ]
]


# Round monetary only for final output

rfm_customer_details["monetary"] = (
    rfm_customer_details["monetary"].round(2)
)


print("\nRFM Customer Details")

print(
    rfm_customer_details.head(20)
)


# ---------------------------------------------------------
# SEGMENT PERFORMANCE
# ---------------------------------------------------------

segment_performance = (
    rfm_scores
    .groupby("customer_segment")
    .agg(
        customers=("customer_id", "count"),
        revenue=("monetary", "sum"),
        average_revenue=("monetary", "mean"),
        average_frequency=("frequency", "mean"),
        average_recency=("recency_days", "mean")
    )
    .reset_index()
)


segment_performance["revenue_share_pct"] = (
    segment_performance["revenue"]
    / segment_performance["revenue"].sum()
    * 100
)


segment_performance["revenue"] = (
    segment_performance["revenue"].round(2)
)


segment_performance["average_revenue"] = (
    segment_performance["average_revenue"].round(2)
)


segment_performance["average_frequency"] = (
    segment_performance["average_frequency"].round(2)
)


segment_performance["average_recency"] = (
    segment_performance["average_recency"].round(2)
)


segment_performance["revenue_share_pct"] = (
    segment_performance["revenue_share_pct"].round(2)
)


segment_performance = segment_performance.sort_values(
    "revenue",
    ascending=False
)


print("\nSegment Performance")

print(segment_performance)


# ---------------------------------------------------------
# SAVE RESULTS
# ---------------------------------------------------------

output_dir = "data/python_result"


os.makedirs(
    output_dir,
    exist_ok=True
)


output_file = os.path.join(
    output_dir,
    "rfm_analysis.csv"
)


rfm_customer_details.to_csv(
    output_file,
    index=False
)


print(
    f"\nRFM analysis saved to: {output_file}"
)


# Available DataFrames

print("\nAvailable DataFrames:")

print(f"customers: {customers.shape}")

print(f"orders: {orders.shape}")

print(f"order_items: {order_items.shape}")

print(f"completed_orders: {completed_orders.shape}")

print(f"customer_sales: {completed_sales.shape}")

print(f"customer_rfm: {customer_rfm.shape}")

print(f"segment_summary: {segment_summary.shape}")

print(f"rfm_score_distribution: {rfm_score_distribution.shape}")

print(f"top_rfm_customers: {top_rfm_customers.shape}")

print(f"rfm_customer_details: {rfm_customer_details.shape}")

print(f"segment_performance: {segment_performance.shape}")


# Close connection

conn.close()


print("\nDatabase connection closed.")