# PYTHON ANALYTICS - SECTION 4: COHORT & RETENTION ANALYSIS


import mysql.connector
import pandas as pd
import os


# a. DATABASE CONNECTION


conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=input("Enter MySQL password: "),
    database="nexora_analytics"
)

os.makedirs("data/python_result", exist_ok=True)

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

customers["signup_date"] = pd.to_datetime(
    customers["signup_date"]
)

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

print("\nCustomers:", customers.shape)
print("Orders:", orders.shape)
print("Order Items:", order_items.shape)


# c. PREPARE COMPLETED SALES DATA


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


customer_sales["line_revenue"] = (
    customer_sales["quantity"]
    * customer_sales["unit_price"]
    * (
        1
        - customer_sales["discount_pct"]
    )
)


customer_sales["line_cost"] = (
    customer_sales["quantity"]
    * customer_sales["cost_per_unit"]
)


customer_sales["line_profit"] = (
    customer_sales["line_revenue"]
    - customer_sales["line_cost"]
)


customer_sales["order_month"] = (
    customer_sales["order_date"]
    .dt.to_period("M")
    .dt.to_timestamp()
)


print("\nCompleted Orders:", len(completed_orders))
print("Completed Sales Rows:", len(customer_sales))


# d. FIRST PURCHASE MONTH


customer_first_purchase = (
    completed_orders
    .groupby("customer_id")
    .agg(
        first_purchase_date=("order_date", "min")
    )
    .reset_index()
)


customer_first_purchase["cohort_month"] = (
    customer_first_purchase["first_purchase_date"]
    .dt.to_period("M")
    .dt.to_timestamp()
)


print("\nFirst Purchase Month")
print(customer_first_purchase.head(10))


# e. NEW VS REPEAT CUSTOMERS BY MONTH


monthly_customer_orders = (
    completed_orders[
        [
            "customer_id",
            "order_date",
            "order_id"
        ]
    ]
    .drop_duplicates()
)


monthly_customer_orders["order_month"] = (
    monthly_customer_orders["order_date"]
    .dt.to_period("M")
    .dt.to_timestamp()
)


monthly_customer_orders = monthly_customer_orders.merge(
    customer_first_purchase[
        [
            "customer_id",
            "cohort_month"
        ]
    ],
    on="customer_id",
    how="left"
)


monthly_customer_orders["customer_type"] = (
    monthly_customer_orders["order_month"]
    == monthly_customer_orders["cohort_month"]
).map({
    True: "New Customer",
    False: "Repeat Customer"
})


monthly_new_repeat = (
    monthly_customer_orders
    .groupby(
        [
            "order_month",
            "customer_type"
        ]
    )
    .agg(
        customers=("customer_id", "nunique"),
        orders=("order_id", "nunique")
    )
    .reset_index()
)


print("\nMonthly New vs Repeat Customers")
print(monthly_new_repeat)


# f. MONTHLY ACTIVE CUSTOMERS


monthly_active_customers = (
    monthly_customer_orders
    .groupby("order_month")
    .agg(
        active_customers=("customer_id", "nunique"),
        orders=("order_id", "nunique")
    )
    .reset_index()
)


monthly_active_customers["orders_per_customer"] = (
    monthly_active_customers["orders"]
    / monthly_active_customers["active_customers"]
)


print("\nMonthly Active Customers")
print(monthly_active_customers)


# g. MONTHLY REPEAT PURCHASE RATE


monthly_repeat_customers = (
    monthly_customer_orders[
        monthly_customer_orders["customer_type"]
        == "Repeat Customer"
    ]
    .groupby("order_month")
    .agg(
        repeat_customers=("customer_id", "nunique")
    )
    .reset_index()
)


monthly_repeat_rate = monthly_active_customers.merge(
    monthly_repeat_customers,
    on="order_month",
    how="left"
)


monthly_repeat_rate["repeat_customers"] = (
    monthly_repeat_rate["repeat_customers"]
    .fillna(0)
)


monthly_repeat_rate["repeat_purchase_rate_pct"] = (
    monthly_repeat_rate["repeat_customers"]
    / monthly_repeat_rate["active_customers"]
    * 100
)


print("\nMonthly Repeat Purchase Rate")
print(monthly_repeat_rate)


# h. COHORT CUSTOMER SIZE


cohort_size = (
    customer_first_purchase
    .groupby("cohort_month")
    .agg(
        cohort_customers=("customer_id", "nunique")
    )
    .reset_index()
)


print("\nCohort Customer Size")
print(cohort_size)


# i. COHORT RETENTION DATA


cohort_activity = (
    monthly_customer_orders[
        [
            "customer_id",
            "order_month"
        ]
    ]
    .drop_duplicates()
    .merge(
        customer_first_purchase[
            [
                "customer_id",
                "cohort_month"
            ]
        ],
        on="customer_id",
        how="left"
    )
)


cohort_activity["cohort_index"] = (
    (
        cohort_activity["order_month"].dt.year
        - cohort_activity["cohort_month"].dt.year
    ) * 12
    + (
        cohort_activity["order_month"].dt.month
        - cohort_activity["cohort_month"].dt.month
    )
)


cohort_retention = (
    cohort_activity
    .groupby(
        [
            "cohort_month",
            "cohort_index"
        ]
    )
    .agg(
        active_customers=("customer_id", "nunique")
    )
    .reset_index()
)


cohort_retention = cohort_retention.merge(
    cohort_size,
    on="cohort_month",
    how="left"
)


cohort_retention["retention_pct"] = (
    cohort_retention["active_customers"]
    / cohort_retention["cohort_customers"]
    * 100
)


print("\nCohort Retention")
print(cohort_retention)


# j. COHORT RETENTION MATRIX


retention_matrix = (
    cohort_retention
    .pivot(
        index="cohort_month",
        columns="cohort_index",
        values="retention_pct"
    )
)


retention_matrix = retention_matrix.round(2)


print("\nCohort Retention Matrix")
print(retention_matrix)


# k. COHORT REVENUE ANALYSIS


cohort_sales = customer_sales.merge(
    customer_first_purchase[
        [
            "customer_id",
            "cohort_month"
        ]
    ],
    on="customer_id",
    how="left"
)


cohort_revenue = (
    cohort_sales
    .groupby(
        [
            "cohort_month",
            "order_month"
        ]
    )
    .agg(
        revenue=("line_revenue", "sum"),
        gross_profit=("line_profit", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_id", "nunique")
    )
    .reset_index()
)


cohort_revenue["cohort_index"] = (
    (
        cohort_revenue["order_month"].dt.year
        - cohort_revenue["cohort_month"].dt.year
    ) * 12
    + (
        cohort_revenue["order_month"].dt.month
        - cohort_revenue["cohort_month"].dt.month
    )
)


print("\nCohort Revenue Analysis")
print(cohort_revenue)


# l. CUSTOMER LIFETIME BEHAVIOR


customer_lifetime = (
    customer_sales
    .groupby("customer_id")
    .agg(
        first_purchase=("order_date", "min"),
        last_purchase=("order_date", "max"),
        total_orders=("order_id", "nunique"),
        total_units=("quantity", "sum"),
        total_revenue=("line_revenue", "sum"),
        total_profit=("line_profit", "sum")
    )
    .reset_index()
)


customer_lifetime["customer_lifetime_days"] = (
    customer_lifetime["last_purchase"]
    - customer_lifetime["first_purchase"]
).dt.days


customer_lifetime["average_order_value"] = (
    customer_lifetime["total_revenue"]
    / customer_lifetime["total_orders"]
)


customer_lifetime["orders_per_year"] = (
    customer_lifetime["total_orders"]
    / (
        customer_lifetime["customer_lifetime_days"]
        .clip(lower=1)
        / 365
    )
)


print("\nCustomer Lifetime Behavior")
print(customer_lifetime.head(20))


# m. RETENTION SUMMARY


retention_summary = pd.DataFrame({
    "metric": [
        "Total Purchasing Customers",
        "Repeat Customers",
        "Repeat Customer Rate",
        "Average Orders per Customer",
        "Average Customer Lifetime Days",
        "Average Customer Revenue",
        "Average Customer Profit"
    ],
    "value": [
        customer_lifetime["customer_id"].nunique(),

        (
            customer_lifetime["total_orders"] > 1
        ).sum(),

        (
            (
                customer_lifetime["total_orders"] > 1
            ).mean()
            * 100
        ),

        customer_lifetime["total_orders"].mean(),

        customer_lifetime[
            "customer_lifetime_days"
        ].mean(),

        customer_lifetime[
            "total_revenue"
        ].mean(),

        customer_lifetime[
            "total_profit"
        ].mean()
    ]
})


print("\nRetention Summary")
print(retention_summary)


# n. SAVE COHORT & RETENTION DATA


cohort_retention.to_csv(
    "data/python_result/cohort_retention.csv",
    index=False
)


customer_lifetime.to_csv(
    "data/python_result/customer_lifetime.csv",
    index=False
)


monthly_repeat_rate.to_csv(
    "data/python_result/monthly_retention.csv",
    index=False
)


cohort_revenue.to_csv(
    "data/python_result/cohort_revenue.csv",
    index=False
)


print("\nCohort and retention datasets saved.")


# o. FINAL DATAFRAME SUMMARY


print("\nAvailable DataFrames:")


dataframes = {
    "customers": customers,
    "orders": orders,
    "order_items": order_items,
    "completed_orders": completed_orders,
    "customer_sales": customer_sales,
    "customer_first_purchase": customer_first_purchase,
    "monthly_new_repeat": monthly_new_repeat,
    "monthly_active_customers": monthly_active_customers,
    "monthly_repeat_rate": monthly_repeat_rate,
    "cohort_size": cohort_size,
    "cohort_activity": cohort_activity,
    "cohort_retention": cohort_retention,
    "retention_matrix": retention_matrix,
    "cohort_revenue": cohort_revenue,
    "customer_lifetime": customer_lifetime,
    "retention_summary": retention_summary
}


for name, dataframe in dataframes.items():
    print(f"{name}: {dataframe.shape}")


# p. CLOSE DATABASE CONNECTION


conn.close()

print("\nDatabase connection closed.")