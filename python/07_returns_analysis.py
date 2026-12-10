# PYTHON ANALYTICS - SECTION 7: RETURNS ANALYSIS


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


# b. LOAD REQUIRED DATA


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

returns = pd.read_sql(
    "SELECT * FROM returns",
    conn
)


orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

returns["return_date"] = pd.to_datetime(
    returns["return_date"]
)


print("\nProducts:", products.shape)
print("Orders:", orders.shape)
print("Order Items:", order_items.shape)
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


sales["gross_sales"] = (
    sales["quantity"]
    * sales["unit_price"]
)


sales["discount_amount"] = (
    sales["gross_sales"]
    * sales["discount_pct"]
)


sales["net_revenue"] = (
    sales["gross_sales"]
    - sales["discount_amount"]
)


sales["product_cost"] = (
    sales["quantity"]
    * sales["cost_per_unit"]
)


sales["gross_profit"] = (
    sales["net_revenue"]
    - sales["product_cost"]
)


print("\nCompleted Orders:", len(completed_orders))
print("Completed Sales Rows:", len(sales))


# d. PREPARE RETURN DATA


returns_analysis = returns.merge(
    sales[
        [
            "order_id",
            "customer_id",
            "product_id",
            "product_name",
            "category",
            "quantity",
            "unit_price",
            "discount_pct",
            "net_revenue",
            "product_cost",
            "gross_profit"
        ]
    ],
    on=[
        "order_id",
        "product_id"
    ],
    how="left"
)


returns_analysis["return_date"] = pd.to_datetime(
    returns_analysis["return_date"]
)


returns_analysis["return_month"] = (
    returns_analysis["return_date"]
    .dt.to_period("M")
    .dt.to_timestamp()
)


returns_analysis["refund_amount"] = (
    returns_analysis["refund_amount"]
    .fillna(0)
)


print(
    "\nReturn Analysis Rows:",
    len(returns_analysis)
)


# e. OVERALL RETURN PERFORMANCE


total_completed_orders = (
    completed_orders["order_id"].nunique()
)


total_completed_units = (
    sales["quantity"].sum()
)


total_return_records = (
    returns_analysis["return_id"].nunique()
)


total_return_units = (
    returns_analysis["quantity"].sum()
)


total_refund_amount = (
    returns_analysis["refund_amount"].sum()
)


overall_return_rate = (
    total_return_units
    / total_completed_units
    * 100
)


orders_with_returns = (
    returns_analysis["order_id"].nunique()
)


overall_return_order_rate = (
    orders_with_returns
    / total_completed_orders
    * 100
)


overall_return_summary = pd.DataFrame({
    "metric": [
        "Completed Orders",
        "Completed Units Sold",
        "Return Records",
        "Returned Units",
        "Return Unit Rate %",
        "Orders With Returns",
        "Return Order Rate %",
        "Total Refund Amount"
    ],
    "value": [
        total_completed_orders,
        total_completed_units,
        total_return_records,
        total_return_units,
        overall_return_rate,
        orders_with_returns,
        overall_return_order_rate,
        total_refund_amount
    ]
})


print("\nOverall Return Performance")
print(overall_return_summary)


# f. RETURN STATUS ANALYSIS


return_status_analysis = (
    returns_analysis
    .groupby("return_status")
    .agg(
        return_records=("return_id", "nunique"),
        returned_units=("quantity", "sum"),
        refund_amount=("refund_amount", "sum")
    )
    .reset_index()
)


return_status_analysis["return_record_share_pct"] = (
    return_status_analysis["return_records"]
    / return_status_analysis["return_records"].sum()
    * 100
)


print("\nReturn Status Analysis")
print(return_status_analysis)


# g. RETURN REASON ANALYSIS


return_reason_analysis = (
    returns_analysis
    .groupby("return_reason")
    .agg(
        return_records=("return_id", "nunique"),
        returned_units=("quantity", "sum"),
        refund_amount=("refund_amount", "sum")
    )
    .reset_index()
)


return_reason_analysis["return_share_pct"] = (
    return_reason_analysis["return_records"]
    / return_reason_analysis["return_records"].sum()
    * 100
)


return_reason_analysis = (
    return_reason_analysis
    .sort_values(
        "return_records",
        ascending=False
    )
)


print("\nReturn Reasons")
print(return_reason_analysis)


# h. PRODUCT RETURN PERFORMANCE


product_sales_summary = (
    sales
    .groupby(
        [
            "product_id",
            "product_name",
            "category"
        ]
    )
    .agg(
        units_sold=("quantity", "sum"),
        revenue=("net_revenue", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)


product_return_summary = (
    returns_analysis
    .groupby(
        [
            "product_id",
            "product_name",
            "category"
        ]
    )
    .agg(
        returned_units=("quantity", "sum"),
        return_records=("return_id", "nunique"),
        refund_amount=("refund_amount", "sum")
    )
    .reset_index()
)


product_return_performance = (
    product_sales_summary
    .merge(
        product_return_summary,
        on=[
            "product_id",
            "product_name",
            "category"
        ],
        how="left"
    )
)


product_return_performance[
    [
        "returned_units",
        "return_records",
        "refund_amount"
    ]
] = (
    product_return_performance[
        [
            "returned_units",
            "return_records",
            "refund_amount"
        ]
    ]
    .fillna(0)
)


product_return_performance["return_rate_pct"] = (
    product_return_performance["returned_units"]
    / product_return_performance["units_sold"].replace(0, pd.NA)
    * 100
)


product_return_performance["refund_to_revenue_pct"] = (
    product_return_performance["refund_amount"]
    / product_return_performance["revenue"].replace(0, pd.NA)
    * 100
)


product_return_performance = (
    product_return_performance
    .sort_values(
        "return_rate_pct",
        ascending=False
    )
)


print("\nProducts With Highest Return Rates")
print(
    product_return_performance.head(20)
)


# i. CATEGORY RETURN PERFORMANCE


category_sales = (
    sales
    .groupby("category")
    .agg(
        units_sold=("quantity", "sum"),
        revenue=("net_revenue", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)


category_returns = (
    returns_analysis
    .groupby("category")
    .agg(
        returned_units=("quantity", "sum"),
        return_records=("return_id", "nunique"),
        refund_amount=("refund_amount", "sum")
    )
    .reset_index()
)


category_return_performance = (
    category_sales
    .merge(
        category_returns,
        on="category",
        how="left"
    )
)


category_return_performance[
    [
        "returned_units",
        "return_records",
        "refund_amount"
    ]
] = (
    category_return_performance[
        [
            "returned_units",
            "return_records",
            "refund_amount"
        ]
    ]
    .fillna(0)
)


category_return_performance["return_rate_pct"] = (
    category_return_performance["returned_units"]
    / category_return_performance["units_sold"].replace(0, pd.NA)
    * 100
)


category_return_performance["refund_to_revenue_pct"] = (
    category_return_performance["refund_amount"]
    / category_return_performance["revenue"].replace(0, pd.NA)
    * 100
)


print("\nCategory Return Performance")
print(category_return_performance)


# j. MONTHLY RETURN TREND


monthly_sales = (
    sales
    .assign(
        order_month=lambda x:
        x["order_date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )
    .groupby("order_month")
    .agg(
        units_sold=("quantity", "sum"),
        revenue=("net_revenue", "sum")
    )
    .reset_index()
)


monthly_returns = (
    returns_analysis
    .groupby("return_month")
    .agg(
        returned_units=("quantity", "sum"),
        return_records=("return_id", "nunique"),
        refund_amount=("refund_amount", "sum")
    )
    .reset_index()
)


monthly_return_trend = (
    monthly_sales
    .merge(
        monthly_returns,
        left_on="order_month",
        right_on="return_month",
        how="left"
    )
)


monthly_return_trend[
    [
        "returned_units",
        "return_records",
        "refund_amount"
    ]
] = (
    monthly_return_trend[
        [
            "returned_units",
            "return_records",
            "refund_amount"
        ]
    ]
    .fillna(0)
)


monthly_return_trend["return_rate_pct"] = (
    monthly_return_trend["returned_units"]
    / monthly_return_trend["units_sold"].replace(0, pd.NA)
    * 100
)


print("\nMonthly Return Trend")
print(monthly_return_trend)


# k. REFUND IMPACT ON REVENUE


total_sales_revenue = (
    sales["net_revenue"].sum()
)


total_refunds = (
    returns_analysis["refund_amount"].sum()
)


revenue_after_refunds = (
    total_sales_revenue
    - total_refunds
)


refund_impact_pct = (
    total_refunds
    / total_sales_revenue
    * 100
)


refund_impact = pd.DataFrame({
    "metric": [
        "Total Revenue",
        "Total Refund Amount",
        "Revenue After Refunds",
        "Refund Impact %"
    ],
    "value": [
        total_sales_revenue,
        total_refunds,
        revenue_after_refunds,
        refund_impact_pct
    ]
})


print("\nRefund Impact on Revenue")
print(refund_impact)


# l. HIGH RETURN + HIGH REFUND PRODUCTS


high_return_refund_products = (
    product_return_performance[
        (
            product_return_performance["return_rate_pct"]
            >= 10
        )
        &
        (
            product_return_performance["refund_amount"]
            > 0
        )
    ]
    .sort_values(
        "refund_amount",
        ascending=False
    )
)


print("\nHigh Return + High Refund Products")
print(
    high_return_refund_products.head(30)
)


# m. RETURN RATE DISTRIBUTION


return_rate_distribution = pd.cut(
    product_return_performance["return_rate_pct"],
    bins=[
        -0.01,
        2,
        5,
        10,
        20,
        float("inf")
    ],
    labels=[
        "Below 2%",
        "2% - 5%",
        "5% - 10%",
        "10% - 20%",
        "Above 20%"
    ]
)


return_rate_distribution = (
    return_rate_distribution
    .value_counts()
    .sort_index()
    .reset_index()
)


return_rate_distribution.columns = [
    "return_rate_band",
    "product_count"
]


print("\nProduct Return Rate Distribution")
print(return_rate_distribution)


# n. RETURN REVENUE IMPACT BY CATEGORY


category_return_impact = (
    category_return_performance[
        [
            "category",
            "revenue",
            "refund_amount",
            "gross_profit"
        ]
    ]
    .copy()
)


category_return_impact["revenue_after_refunds"] = (
    category_return_impact["revenue"]
    - category_return_impact["refund_amount"]
)


category_return_impact["refund_impact_pct"] = (
    category_return_impact["refund_amount"]
    / category_return_impact["revenue"].replace(0, pd.NA)
    * 100
)


print("\nReturn Revenue Impact by Category")
print(category_return_impact)


# o. SAVE RETURNS ANALYSIS DATA


returns_analysis.to_csv(
    "data/python_result/returns_analysis.csv",
    index=False
)


product_return_performance.to_csv(
    "data/python_result/product_return_performance.csv",
    index=False
)


category_return_performance.to_csv(
    "data/python_result/category_return_performance.csv",
    index=False
)


monthly_return_trend.to_csv(
    "data/python_result/monthly_return_trend.csv",
    index=False
)


return_reason_analysis.to_csv(
    "data/python_result/return_reason_analysis.csv",
    index=False
)


high_return_refund_products.to_csv(
    "data/python_result/high_return_refund_products.csv",
    index=False
)


print("\nReturns analysis datasets saved.")


# p. FINAL DATAFRAME SUMMARY


print("\nAvailable DataFrames:")


dataframes = {
    "products": products,
    "orders": orders,
    "order_items": order_items,
    "returns": returns,
    "completed_orders": completed_orders,
    "sales": sales,
    "returns_analysis": returns_analysis,
    "overall_return_summary": overall_return_summary,
    "return_status_analysis": return_status_analysis,
    "return_reason_analysis": return_reason_analysis,
    "product_return_performance": product_return_performance,
    "category_return_performance": category_return_performance,
    "monthly_return_trend": monthly_return_trend,
    "refund_impact": refund_impact,
    "high_return_refund_products": high_return_refund_products,
    "return_rate_distribution": return_rate_distribution,
    "category_return_impact": category_return_impact
}


for name, dataframe in dataframes.items():
    print(f"{name}: {dataframe.shape}")


# q. CLOSE DATABASE CONNECTION


conn.close()

print("\nDatabase connection closed.")