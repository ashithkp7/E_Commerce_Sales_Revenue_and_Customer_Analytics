# PYTHON ANALYTICS - SECTION 5: PRODUCT & PROFITABILITY ANALYSIS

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


# b. LOAD PRODUCT, ORDER & ORDER ITEM DATA

products = pd.read_sql(
    "SELECT * FROM products",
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

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

print("\nProducts:", products.shape)
print("Orders:", orders.shape)
print("Order Items:", order_items.shape)


# c. PREPARE COMPLETED PRODUCT SALES DATA

completed_orders = orders[
    orders["order_status"] == "Completed"
].copy()

completed_order_items = order_items[
    order_items["order_id"].isin(
        completed_orders["order_id"]
    )
].copy()

product_sales = completed_orders[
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

product_sales = product_sales.merge(
    products,
    on="product_id",
    how="left",
    suffixes=("", "_product")
)

product_sales["gross_sales"] = (
    product_sales["quantity"]
    * product_sales["unit_price"]
)

product_sales["discount_amount"] = (
    product_sales["gross_sales"]
    * product_sales["discount_pct"]
)

product_sales["revenue"] = (
    product_sales["gross_sales"]
    - product_sales["discount_amount"]
)

product_sales["product_cost"] = (
    product_sales["quantity"]
    * product_sales["cost_per_unit"]
)

product_sales["gross_profit"] = (
    product_sales["revenue"]
    - product_sales["product_cost"]
)

product_sales["gross_margin_pct"] = (
    product_sales["gross_profit"]
    / product_sales["revenue"]
    * 100
)

print("\nCompleted Orders:", len(completed_orders))
print("Product Sales Rows:", len(product_sales))


# d. CATEGORY PERFORMANCE

category_performance = (
    product_sales
    .groupby("category")
    .agg(
        orders=("order_id", "nunique"),
        customers=("customer_id", "nunique"),
        products=("product_id", "nunique"),
        units_sold=("quantity", "sum"),
        revenue=("revenue", "sum"),
        product_cost=("product_cost", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)

category_performance["gross_margin_pct"] = (
    category_performance["gross_profit"]
    / category_performance["revenue"]
    * 100
)

category_performance = (
    category_performance
    .sort_values("revenue", ascending=False)
)

print("\nCategory Performance")
print(category_performance)


# e. TOP 20 PRODUCTS BY REVENUE

product_revenue = (
    product_sales
    .groupby(
        [
            "product_id",
            "product_name",
            "category"
        ]
    )
    .agg(
        orders=("order_id", "nunique"),
        units_sold=("quantity", "sum"),
        revenue=("revenue", "sum"),
        product_cost=("product_cost", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)

product_revenue["gross_margin_pct"] = (
    product_revenue["gross_profit"]
    / product_revenue["revenue"]
    * 100
)

top_products_revenue = (
    product_revenue
    .sort_values(
        "revenue",
        ascending=False
    )
    .head(20)
)

print("\nTop 20 Products by Revenue")
print(top_products_revenue)


# f. BOTTOM 20 PRODUCTS BY REVENUE

bottom_products_revenue = (
    product_revenue
    .sort_values(
        "revenue",
        ascending=True
    )
    .head(20)
)

print("\nBottom 20 Products by Revenue")
print(bottom_products_revenue)


# g. TOP 20 PRODUCTS BY GROSS PROFIT

top_products_profit = (
    product_revenue
    .sort_values(
        "gross_profit",
        ascending=False
    )
    .head(20)
)

print("\nTop 20 Products by Gross Profit")
print(top_products_profit)


# h. PRODUCT PROFITABILITY ANALYSIS

product_profitability = (
    products[
        [
            "product_id",
            "product_name",
            "category",
            "standard_cost",
            "standard_price"
        ]
    ]
    .merge(
        product_revenue,
        on=[
            "product_id",
            "product_name",
            "category"
        ],
        how="left"
    )
)

numeric_columns = [
    "orders",
    "units_sold",
    "revenue",
    "product_cost",
    "gross_profit"
]

product_profitability[
    numeric_columns
] = product_profitability[
    numeric_columns
].fillna(0)

product_profitability["average_selling_price"] = (
    product_profitability["revenue"]
    / product_profitability["units_sold"]
).where(
    product_profitability["units_sold"] > 0,
    0
)

product_profitability["gross_margin_pct"] = (
    product_profitability["gross_profit"]
    / product_profitability["revenue"].replace(0, pd.NA)
    * 100
)

product_profitability["gross_margin_pct"] = (
    product_profitability["gross_margin_pct"]
    .fillna(0)
)

print("\nProduct Profitability")
print(
    product_profitability.head(20)
)


# i. PROFITABILITY SEGMENTS

product_profitability["profitability_status"] = pd.cut(
    product_profitability["gross_margin_pct"],
    bins=[
        -float("inf"),
        10,
        20,
        30,
        40,
        float("inf")
    ],
    labels=[
        "Below 10%",
        "10% - 20%",
        "20% - 30%",
        "30% - 40%",
        "Above 40%"
    ]
)

profitability_distribution = (
    product_profitability[
        "profitability_status"
    ]
    .value_counts()
    .sort_index()
    .reset_index()
)

profitability_distribution.columns = [
    "profitability_status",
    "product_count"
]

print("\nProduct Profitability Distribution")
print(profitability_distribution)


# j. CATEGORY REVENUE CONTRIBUTION

category_contribution = (
    category_performance[
        [
            "category",
            "revenue"
        ]
    ]
    .copy()
)

total_revenue = (
    category_contribution["revenue"].sum()
)

category_contribution["revenue_share_pct"] = (
    category_contribution["revenue"]
    / total_revenue
    * 100
)

category_contribution = (
    category_contribution
    .sort_values(
        "revenue",
        ascending=False
    )
)

category_contribution["cumulative_revenue_pct"] = (
    category_contribution["revenue_share_pct"]
    .cumsum()
)

print("\nCategory Revenue Contribution")
print(category_contribution)


# k. PRODUCT PARETO ANALYSIS

product_pareto = (
    product_revenue[
        [
            "product_id",
            "product_name",
            "category",
            "revenue"
        ]
    ]
    .sort_values(
        "revenue",
        ascending=False
    )
    .copy()
)

product_pareto["revenue_share_pct"] = (
    product_pareto["revenue"]
    / product_pareto["revenue"].sum()
    * 100
)

product_pareto["cumulative_revenue_pct"] = (
    product_pareto["revenue_share_pct"]
    .cumsum()
)

product_pareto["pareto_group"] = (
    product_pareto["cumulative_revenue_pct"]
    .apply(
        lambda x:
        "Top 80% Revenue"
        if x <= 80
        else "Remaining 20% Revenue"
    )
)

print("\nProduct Pareto Analysis")
print(product_pareto.head(30))


# l. HIGH REVENUE + HIGH PROFIT PRODUCTS

revenue_median = (
    product_profitability["revenue"].median()
)

profit_median = (
    product_profitability["gross_profit"].median()
)

product_profitability["performance_group"] = (
    product_profitability.apply(
        lambda row:
        "High Revenue - High Profit"
        if (
            row["revenue"] >= revenue_median
            and
            row["gross_profit"] >= profit_median
        )
        else
        "High Revenue - Low Profit"
        if (
            row["revenue"] >= revenue_median
            and
            row["gross_profit"] < profit_median
        )
        else
        "Low Revenue - High Profit"
        if (
            row["revenue"] < revenue_median
            and
            row["gross_profit"] >= profit_median
        )
        else
        "Low Revenue - Low Profit",
        axis=1
    )
)

performance_groups = (
    product_profitability[
        "performance_group"
    ]
    .value_counts()
    .reset_index()
)

performance_groups.columns = [
    "performance_group",
    "product_count"
]

print("\nProduct Performance Groups")
print(performance_groups)


# m. LOW MARGIN PRODUCTS

low_margin_products = (
    product_profitability[
        product_profitability["gross_margin_pct"] < 20
    ]
    .sort_values(
        "revenue",
        ascending=False
    )
)

print("\nLow Margin Products")
print(low_margin_products.head(20))


# n. CATEGORY PROFITABILITY SUMMARY

category_profitability = (
    product_profitability
    .groupby("category")
    .agg(
        products=("product_id", "nunique"),
        revenue=("revenue", "sum"),
        product_cost=("product_cost", "sum"),
        gross_profit=("gross_profit", "sum"),
        units_sold=("units_sold", "sum")
    )
    .reset_index()
)

category_profitability["gross_margin_pct"] = (
    category_profitability["gross_profit"]
    / category_profitability["revenue"]
    * 100
)

category_profitability = (
    category_profitability
    .sort_values(
        "gross_profit",
        ascending=False
    )
)

print("\nCategory Profitability Summary")
print(category_profitability)


# o. SAVE PRODUCT ANALYSIS DATA

product_profitability.to_csv(
    "data/python_result/product_profitability.csv",
    index=False
)

category_profitability.to_csv(
    "data/python_result/category_profitability.csv",
    index=False
)

product_pareto.to_csv(
    "data/python_result/product_pareto.csv",
    index=False
)

top_products_revenue.to_csv(
    "data/python_result/top_products_revenue.csv",
    index=False
)

top_products_profit.to_csv(
    "data/python_result/top_products_profit.csv",
    index=False
)

print("\nProduct analysis datasets saved.")


# p. FINAL DATAFRAME SUMMARY

print("\nAvailable DataFrames:")

dataframes = {
    "products": products,
    "orders": orders,
    "order_items": order_items,
    "completed_orders": completed_orders,
    "product_sales": product_sales,
    "category_performance": category_performance,
    "product_revenue": product_revenue,
    "top_products_revenue": top_products_revenue,
    "bottom_products_revenue": bottom_products_revenue,
    "top_products_profit": top_products_profit,
    "product_profitability": product_profitability,
    "profitability_distribution": profitability_distribution,
    "category_contribution": category_contribution,
    "product_pareto": product_pareto,
    "performance_groups": performance_groups,
    "low_margin_products": low_margin_products,
    "category_profitability": category_profitability
}

for name, dataframe in dataframes.items():
    print(f"{name}: {dataframe.shape}")


# q. CLOSE DATABASE CONNECTION

conn.close()

print("\nDatabase connection closed.")