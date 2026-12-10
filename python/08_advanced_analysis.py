# PYTHON ANALYTICS - SECTION 8: ADVANCED CUSTOMER & REVENUE ANALYTICS

import os
import mysql.connector
import pandas as pd

os.makedirs("data/python_result", exist_ok=True)

# a. DATABASE CONNECTION

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=input("Enter MySQL password: "),
    database="nexora_analytics"
)

print("\nDatabase connected successfully.")

# b. LOAD REQUIRED DATA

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

products = pd.read_sql(
    "SELECT * FROM products",
    conn
)

returns = pd.read_sql(
    "SELECT * FROM returns",
    conn
)

customers["signup_date"] = pd.to_datetime(
    customers["signup_date"]
)

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

returns["return_date"] = pd.to_datetime(
    returns["return_date"]
)

print("\nCustomers:", customers.shape)
print("Orders:", orders.shape)
print("Order Items:", order_items.shape)
print("Products:", products.shape)
print("Returns:", returns.shape)

# c. PREPARE COMPLETED SALES DATA

completed_orders = orders[
    orders["order_status"] == "Completed"
].copy()

completed_order_items = order_items[
    order_items["order_id"].isin(
        completed_orders["order_id"]
    )
].copy()

sales = completed_orders[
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

sales = sales.merge(
    products[
        [
            "product_id",
            "product_name",
            "category"
        ]
    ],
    on="product_id",
    how="left"
)

sales["revenue"] = (
    sales["quantity"]
    * sales["unit_price"]
    * (
        1
        - sales["discount_pct"]
    )
)

sales["product_cost"] = (
    sales["quantity"]
    * sales["cost_per_unit"]
)

sales["gross_profit"] = (
    sales["revenue"]
    - sales["product_cost"]
)

sales["order_month"] = (
    sales["order_date"]
    .dt.to_period("M")
    .dt.to_timestamp()
)

snapshot_date = completed_orders[
    "order_date"
].max()

print("\nCompleted Orders:", len(completed_orders))
print("Snapshot Date:", snapshot_date.date())

# d. CUSTOMER LIFETIME VALUE ANALYSIS

customer_ltv = (
    sales
    .groupby("customer_id")
    .agg(
        first_purchase=("order_date", "min"),
        last_purchase=("order_date", "max"),
        total_orders=("order_id", "nunique"),
        total_units=("quantity", "sum"),
        total_revenue=("revenue", "sum"),
        total_profit=("gross_profit", "sum")
    )
    .reset_index()
)

customer_ltv["lifetime_days"] = (
    customer_ltv["last_purchase"]
    - customer_ltv["first_purchase"]
).dt.days

customer_ltv["average_order_value"] = (
    customer_ltv["total_revenue"]
    / customer_ltv["total_orders"]
)

customer_ltv["profit_margin_pct"] = (
    customer_ltv["total_profit"]
    / customer_ltv["total_revenue"].replace(0, pd.NA)
    * 100
)

customer_ltv["orders_per_year"] = (
    customer_ltv["total_orders"]
    / (
        customer_ltv["lifetime_days"].clip(lower=1)
        / 365
    )
)

customer_ltv["revenue_per_order"] = (
    customer_ltv["total_revenue"]
    / customer_ltv["total_orders"]
)

print("\nCustomer Lifetime Value Analysis")
print(customer_ltv.head(20))

# e. CUSTOMER VALUE SEGMENTATION

customer_ltv["value_segment"] = pd.qcut(
    customer_ltv["total_revenue"].rank(
        method="first"
    ),
    4,
    labels=[
        "Low Value",
        "Medium Value",
        "High Value",
        "Very High Value"
    ]
)

value_segment_summary = (
    customer_ltv
    .groupby(
        "value_segment",
        observed=False
    )
    .agg(
        customers=("customer_id", "nunique"),
        revenue=("total_revenue", "sum"),
        profit=("total_profit", "sum"),
        average_revenue=("total_revenue", "mean"),
        average_orders=("total_orders", "mean"),
        average_aov=("average_order_value", "mean")
    )
    .reset_index()
)

value_segment_summary["revenue_share_pct"] = (
    value_segment_summary["revenue"]
    / customer_ltv["total_revenue"].sum()
    * 100
)

print("\nCustomer Value Segmentation")
print(value_segment_summary)

# f. CUSTOMER ORDER INTERVAL ANALYSIS

customer_orders = (
    completed_orders[
        [
            "customer_id",
            "order_id",
            "order_date"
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

customer_orders["previous_order_date"] = (
    customer_orders
    .groupby("customer_id")["order_date"]
    .shift(1)
)

customer_orders["days_between_orders"] = (
    customer_orders["order_date"]
    - customer_orders["previous_order_date"]
).dt.days

order_interval_analysis = (
    customer_orders[
        customer_orders["days_between_orders"].notna()
    ]
    .groupby("customer_id")
    .agg(
        average_days_between_orders=(
            "days_between_orders",
            "mean"
        ),
        median_days_between_orders=(
            "days_between_orders",
            "median"
        ),
        minimum_days_between_orders=(
            "days_between_orders",
            "min"
        ),
        maximum_days_between_orders=(
            "days_between_orders",
            "max"
        )
    )
    .reset_index()
)

print("\nCustomer Order Interval Analysis")
print(order_interval_analysis.head(20))

# g. BASKET SIZE ANALYSIS

order_basket = (
    sales
    .groupby(
        [
            "order_id",
            "customer_id"
        ]
    )
    .agg(
        units=("quantity", "sum"),
        revenue=("revenue", "sum"),
        gross_profit=("gross_profit", "sum"),
        unique_products=("product_id", "nunique"),
        unique_categories=("category", "nunique")
    )
    .reset_index()
)

order_basket["revenue_per_unit"] = (
    order_basket["revenue"]
    / order_basket["units"].replace(0, pd.NA)
)

order_basket["profit_margin_pct"] = (
    order_basket["gross_profit"]
    / order_basket["revenue"].replace(0, pd.NA)
    * 100
)

basket_summary = pd.DataFrame({
    "metric": [
        "Average Units per Order",
        "Median Units per Order",
        "Average Products per Order",
        "Average Categories per Order",
        "Average Order Revenue",
        "Average Order Profit"
    ],
    "value": [
        order_basket["units"].mean(),
        order_basket["units"].median(),
        order_basket["unique_products"].mean(),
        order_basket["unique_categories"].mean(),
        order_basket["revenue"].mean(),
        order_basket["gross_profit"].mean()
    ]
})

print("\nBasket Size Analysis")
print(basket_summary)

# h. CUSTOMER PURCHASE RECENCY

customer_recency = (
    sales
    .groupby("customer_id")
    .agg(
        last_purchase=("order_date", "max"),
        total_orders=("order_id", "nunique"),
        total_revenue=("revenue", "sum")
    )
    .reset_index()
)

customer_recency["recency_days"] = (
    snapshot_date
    - customer_recency["last_purchase"]
).dt.days

customer_recency["recency_band"] = pd.cut(
    customer_recency["recency_days"],
    bins=[
        -1,
        30,
        60,
        90,
        180,
        365,
        float("inf")
    ],
    labels=[
        "0-30 Days",
        "31-60 Days",
        "61-90 Days",
        "91-180 Days",
        "181-365 Days",
        "365+ Days"
    ]
)

recency_summary = (
    customer_recency
    .groupby(
        "recency_band",
        observed=False
    )
    .agg(
        customers=("customer_id", "nunique"),
        revenue=("total_revenue", "sum"),
        orders=("total_orders", "sum")
    )
    .reset_index()
)

print("\nCustomer Recency Analysis")
print(recency_summary)

# i. REVENUE CONCENTRATION ANALYSIS

customer_revenue = (
    customer_ltv[
        [
            "customer_id",
            "total_revenue"
        ]
    ]
    .sort_values(
        "total_revenue",
        ascending=False
    )
    .reset_index(drop=True)
)

customer_revenue["customer_rank"] = (
    customer_revenue.index + 1
)

customer_revenue["revenue_share_pct"] = (
    customer_revenue["total_revenue"]
    / customer_revenue["total_revenue"].sum()
    * 100
)

customer_revenue["cumulative_revenue_pct"] = (
    customer_revenue["revenue_share_pct"]
    .cumsum()
)

customer_revenue["customer_share_pct"] = (
    customer_revenue["customer_rank"]
    / len(customer_revenue)
    * 100
)

top_1_pct_count = max(
    1,
    round(len(customer_revenue) * 0.01)
)

top_5_pct_count = max(
    1,
    round(len(customer_revenue) * 0.05)
)

top_10_pct_count = max(
    1,
    round(len(customer_revenue) * 0.10)
)

top_20_pct_count = max(
    1,
    round(len(customer_revenue) * 0.20)
)

revenue_concentration = pd.DataFrame({
    "customer_group": [
        "Top 1%",
        "Top 5%",
        "Top 10%",
        "Top 20%"
    ],
    "customers": [
        top_1_pct_count,
        top_5_pct_count,
        top_10_pct_count,
        top_20_pct_count
    ],
    "revenue": [
        customer_revenue.iloc[
            :top_1_pct_count
        ]["total_revenue"].sum(),
        customer_revenue.iloc[
            :top_5_pct_count
        ]["total_revenue"].sum(),
        customer_revenue.iloc[
            :top_10_pct_count
        ]["total_revenue"].sum(),
        customer_revenue.iloc[
            :top_20_pct_count
        ]["total_revenue"].sum()
    ]
})

revenue_concentration["revenue_share_pct"] = (
    revenue_concentration["revenue"]
    / customer_revenue["total_revenue"].sum()
    * 100
)

print("\nRevenue Concentration")
print(revenue_concentration)

# j. MONTHLY REVENUE ANALYSIS

monthly_revenue = (
    sales
    .groupby("order_month")
    .agg(
        orders=("order_id", "nunique"),
        customers=("customer_id", "nunique"),
        units=("quantity", "sum"),
        revenue=("revenue", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
    .sort_values("order_month")
)

monthly_revenue["average_order_value"] = (
    monthly_revenue["revenue"]
    / monthly_revenue["orders"]
)

monthly_revenue["gross_margin_pct"] = (
    monthly_revenue["gross_profit"]
    / monthly_revenue["revenue"].replace(0, pd.NA)
    * 100
)

monthly_revenue["previous_month_revenue"] = (
    monthly_revenue["revenue"].shift(1)
)

monthly_revenue["mom_growth_pct"] = (
    (
        monthly_revenue["revenue"]
        - monthly_revenue["previous_month_revenue"]
    )
    / monthly_revenue["previous_month_revenue"].replace(
        0,
        pd.NA
    )
    * 100
)

print("\nMonthly Revenue Analysis")
print(monthly_revenue)

# k. YEARLY PERFORMANCE ANALYSIS

sales["year"] = sales["order_date"].dt.year

yearly_performance = (
    sales
    .groupby("year")
    .agg(
        orders=("order_id", "nunique"),
        customers=("customer_id", "nunique"),
        units=("quantity", "sum"),
        revenue=("revenue", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
    .sort_values("year")
)

yearly_performance["average_order_value"] = (
    yearly_performance["revenue"]
    / yearly_performance["orders"]
)

yearly_performance["gross_margin_pct"] = (
    yearly_performance["gross_profit"]
    / yearly_performance["revenue"]
    * 100
)

yearly_performance["previous_year_revenue"] = (
    yearly_performance["revenue"].shift(1)
)

yearly_performance["yoy_growth_pct"] = (
    (
        yearly_performance["revenue"]
        - yearly_performance["previous_year_revenue"]
    )
    / yearly_performance["previous_year_revenue"].replace(
        0,
        pd.NA
    )
    * 100
)

print("\nYearly Performance")
print(yearly_performance)

# l. CATEGORY CUSTOMER BEHAVIOR

category_customer_analysis = (
    sales
    .groupby("category")
    .agg(
        customers=("customer_id", "nunique"),
        orders=("order_id", "nunique"),
        units=("quantity", "sum"),
        revenue=("revenue", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)

category_customer_analysis["revenue_per_customer"] = (
    category_customer_analysis["revenue"]
    / category_customer_analysis["customers"]
)

category_customer_analysis["orders_per_customer"] = (
    category_customer_analysis["orders"]
    / category_customer_analysis["customers"]
)

category_customer_analysis["gross_margin_pct"] = (
    category_customer_analysis["gross_profit"]
    / category_customer_analysis["revenue"].replace(0, pd.NA)
    * 100
)

print("\nCategory Customer Behavior")
print(category_customer_analysis)

# m. RETURN CUSTOMER IMPACT

return_customer = (
    returns[
        [
            "return_id",
            "order_id"
        ]
    ]
    .merge(
        completed_orders[
            [
                "order_id",
                "customer_id"
            ]
        ],
        on="order_id",
        how="inner"
    )
)

return_customer_summary = (
    return_customer
    .groupby("customer_id")
    .agg(
        return_records=("return_id", "nunique"),
        returned_orders=("order_id", "nunique")
    )
    .reset_index()
)

customer_return_behavior = customer_ltv.merge(
    return_customer_summary,
    on="customer_id",
    how="left"
)

customer_return_behavior[
    [
        "return_records",
        "returned_orders"
    ]
] = customer_return_behavior[
    [
        "return_records",
        "returned_orders"
    ]
].fillna(0)

customer_return_behavior["has_return"] = (
    customer_return_behavior["return_records"] > 0
)

return_customer_comparison = (
    customer_return_behavior
    .groupby("has_return")
    .agg(
        customers=("customer_id", "nunique"),
        average_orders=("total_orders", "mean"),
        average_revenue=("total_revenue", "mean"),
        average_profit=("total_profit", "mean"),
        average_aov=("average_order_value", "mean")
    )
    .reset_index()
)

print("\nCustomer Return Behavior")
print(return_customer_comparison)

# n. CUSTOMER REVENUE AND PROFIT CORRELATION

customer_correlation = (
    customer_ltv[
        [
            "total_orders",
            "total_units",
            "total_revenue",
            "total_profit",
            "average_order_value",
            "lifetime_days",
            "orders_per_year"
        ]
    ]
    .corr()
)

print("\nCustomer Revenue and Profit Correlation")
print(customer_correlation)

# o. ADVANCED BUSINESS SUMMARY

advanced_summary = pd.DataFrame({
    "metric": [
        "Total Purchasing Customers",
        "Total Revenue",
        "Total Gross Profit",
        "Average Customer Revenue",
        "Average Customer Profit",
        "Average Customer Orders",
        "Average Customer Lifetime Days",
        "Average Order Value",
        "Average Units per Order",
        "Average Products per Order",
        "Top 10% Customer Revenue Share",
        "Top 20% Customer Revenue Share"
    ],
    "value": [
        customer_ltv["customer_id"].nunique(),
        customer_ltv["total_revenue"].sum(),
        customer_ltv["total_profit"].sum(),
        customer_ltv["total_revenue"].mean(),
        customer_ltv["total_profit"].mean(),
        customer_ltv["total_orders"].mean(),
        customer_ltv["lifetime_days"].mean(),
        order_basket["revenue"].mean(),
        order_basket["units"].mean(),
        order_basket["unique_products"].mean(),
        revenue_concentration.loc[
            revenue_concentration["customer_group"]
            == "Top 10%",
            "revenue_share_pct"
        ].iloc[0],
        revenue_concentration.loc[
            revenue_concentration["customer_group"]
            == "Top 20%",
            "revenue_share_pct"
        ].iloc[0]
    ]
})

print("\nAdvanced Business Summary")
print(advanced_summary)

# p. SAVE ADVANCED ANALYSIS DATA

customer_ltv.to_csv(
    "data/python_result/customer_ltv.csv",
    index=False
)

value_segment_summary.to_csv(
    "data/python_result/value_segment_summary.csv",
    index=False
)

order_interval_analysis.to_csv(
    "data/python_result/order_interval_analysis.csv",
    index=False
)

order_basket.to_csv(
    "data/python_result/order_basket_analysis.csv",
    index=False
)

recency_summary.to_csv(
    "data/python_result/customer_recency_analysis.csv",
    index=False
)

revenue_concentration.to_csv(
    "data/python_result/revenue_concentration.csv",
    index=False
)

monthly_revenue.to_csv(
    "data/python_result/monthly_revenue_advanced.csv",
    index=False
)

yearly_performance.to_csv(
    "data/python_result/yearly_performance_advanced.csv",
    index=False
)

category_customer_analysis.to_csv(
    "data/python_result/category_customer_analysis.csv",
    index=False
)

customer_return_behavior.to_csv(
    "data/python_result/customer_return_behavior.csv",
    index=False
)

customer_correlation.to_csv(
    "data/python_result/customer_correlation.csv"
)

advanced_summary.to_csv(
    "data/python_result/advanced_business_summary.csv",
    index=False
)

print("\nAdvanced analysis datasets saved.")

# q. FINAL DATAFRAME SUMMARY

print("\nAvailable DataFrames:")

dataframes = {
    "customers": customers,
    "orders": orders,
    "order_items": order_items,
    "products": products,
    "returns": returns,
    "completed_orders": completed_orders,
    "sales": sales,
    "customer_ltv": customer_ltv,
    "value_segment_summary": value_segment_summary,
    "order_interval_analysis": order_interval_analysis,
    "order_basket": order_basket,
    "basket_summary": basket_summary,
    "customer_recency": customer_recency,
    "recency_summary": recency_summary,
    "customer_revenue": customer_revenue,
    "revenue_concentration": revenue_concentration,
    "monthly_revenue": monthly_revenue,
    "yearly_performance": yearly_performance,
    "category_customer_analysis": category_customer_analysis,
    "customer_return_behavior": customer_return_behavior,
    "return_customer_comparison": return_customer_comparison,
    "customer_correlation": customer_correlation,
    "advanced_summary": advanced_summary
}

for name, dataframe in dataframes.items():
    print(f"{name}: {dataframe.shape}")

# r. CLOSE DATABASE CONNECTION

conn.close()

print("\nDatabase connection closed.")