# PYTHON ANALYTICS - SECTION 6: DISCOUNT ANALYSIS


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


# c. PREPARE COMPLETED SALES DATA


completed_orders = orders[
    orders["order_status"] == "Completed"
].copy()


completed_order_items = order_items[
    order_items["order_id"].isin(
        completed_orders["order_id"]
    )
].copy()


discount_sales = completed_orders[
    [
        "order_id",
        "order_date"
    ]
].merge(
    completed_order_items,
    on="order_id",
    how="inner"
)


discount_sales = discount_sales.merge(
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


discount_sales["gross_sales"] = (
    discount_sales["quantity"]
    * discount_sales["unit_price"]
)


discount_sales["discount_amount"] = (
    discount_sales["gross_sales"]
    * discount_sales["discount_pct"]
)


discount_sales["net_revenue"] = (
    discount_sales["gross_sales"]
    - discount_sales["discount_amount"]
)


discount_sales["product_cost"] = (
    discount_sales["quantity"]
    * discount_sales["cost_per_unit"]
)


discount_sales["gross_profit"] = (
    discount_sales["net_revenue"]
    - discount_sales["product_cost"]
)


discount_sales["gross_margin_pct"] = (
    discount_sales["gross_profit"]
    / discount_sales["net_revenue"].replace(0, pd.NA)
    * 100
)


print("\nCompleted Orders:", len(completed_orders))
print("Discount Sales Rows:", len(discount_sales))


# d. DISCOUNT BAND PERFORMANCE


discount_sales["discount_band"] = pd.cut(
    discount_sales["discount_pct"],
    bins=[
        -0.000001,
        0,
        0.05,
        0.10,
        0.20,
        0.30,
        0.50,
        float("inf")
    ],
    labels=[
        "No Discount",
        "0% - 5%",
        "5% - 10%",
        "10% - 20%",
        "20% - 30%",
        "30% - 50%",
        "Above 50%"
    ],
    include_lowest=True
)


discount_band_performance = (
    discount_sales
    .groupby(
        "discount_band",
        observed=False
    )
    .agg(
        products=("product_id", "nunique"),
        orders=("order_id", "nunique"),
        units_sold=("quantity", "sum"),
        gross_sales=("gross_sales", "sum"),
        discount_amount=("discount_amount", "sum"),
        revenue=("net_revenue", "sum"),
        product_cost=("product_cost", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)


discount_band_performance["gross_margin_pct"] = (
    discount_band_performance["gross_profit"]
    / discount_band_performance["revenue"].replace(0, pd.NA)
    * 100
)


discount_band_performance["discount_rate_pct"] = (
    discount_band_performance["discount_amount"]
    / discount_band_performance["gross_sales"].replace(0, pd.NA)
    * 100
)


print("\nDiscount Band Performance")
print(discount_band_performance)


# e. DISCOUNT IMPACT ON REVENUE AND PROFIT


discount_impact = (
    discount_sales
    .groupby(
        "discount_band",
        observed=False
    )
    .agg(
        products=("product_id", "nunique"),
        orders=("order_id", "nunique"),
        units=("quantity", "sum"),
        revenue=("net_revenue", "sum"),
        discount_amount=("discount_amount", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)


discount_impact["average_order_revenue"] = (
    discount_impact["revenue"]
    / discount_impact["orders"].replace(0, pd.NA)
)


discount_impact["profit_margin_pct"] = (
    discount_impact["gross_profit"]
    / discount_impact["revenue"].replace(0, pd.NA)
    * 100
)


discount_impact["discount_to_revenue_pct"] = (
    discount_impact["discount_amount"]
    / (
        discount_impact["revenue"]
        + discount_impact["discount_amount"]
    ).replace(0, pd.NA)
    * 100
)


print("\nDiscount Impact on Revenue and Profit")
print(discount_impact)


# f. HIGH-DISCOUNT PRODUCTS


high_discount_products = (
    discount_sales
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
        average_discount_pct=("discount_pct", "mean"),
        maximum_discount_pct=("discount_pct", "max"),
        discount_amount=("discount_amount", "sum"),
        revenue=("net_revenue", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)


high_discount_products["average_discount_pct"] = (
    high_discount_products["average_discount_pct"]
    * 100
)


high_discount_products["maximum_discount_pct"] = (
    high_discount_products["maximum_discount_pct"]
    * 100
)


high_discount_products["gross_margin_pct"] = (
    high_discount_products["gross_profit"]
    / high_discount_products["revenue"].replace(0, pd.NA)
    * 100
)


high_discount_products = (
    high_discount_products
    .sort_values(
        "average_discount_pct",
        ascending=False
    )
)


print("\nHigh-Discount Products")
print(high_discount_products.head(20))


# g. PRODUCT DISCOUNT VS PROFITABILITY


product_discount_analysis = (
    discount_sales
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
        average_discount_pct=("discount_pct", "mean"),
        discount_amount=("discount_amount", "sum"),
        revenue=("net_revenue", "sum"),
        product_cost=("product_cost", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)


product_discount_analysis["gross_margin_pct"] = (
    product_discount_analysis["gross_profit"]
    / product_discount_analysis["revenue"].replace(0, pd.NA)
    * 100
)


product_discount_analysis["average_discount_pct"] = (
    product_discount_analysis["average_discount_pct"]
    * 100
)


print("\nProduct Discount vs Profitability")
print(
    product_discount_analysis
    .sort_values(
        "revenue",
        ascending=False
    )
    .head(20)
)


# h. CATEGORY-LEVEL DISCOUNT ANALYSIS


category_discount_analysis = (
    discount_sales
    .groupby("category")
    .agg(
        products=("product_id", "nunique"),
        orders=("order_id", "nunique"),
        units_sold=("quantity", "sum"),
        gross_sales=("gross_sales", "sum"),
        discount_amount=("discount_amount", "sum"),
        revenue=("net_revenue", "sum"),
        product_cost=("product_cost", "sum"),
        gross_profit=("gross_profit", "sum"),
        average_discount_pct=("discount_pct", "mean")
    )
    .reset_index()
)


category_discount_analysis["gross_margin_pct"] = (
    category_discount_analysis["gross_profit"]
    / category_discount_analysis["revenue"].replace(0, pd.NA)
    * 100
)


category_discount_analysis["discount_to_sales_pct"] = (
    category_discount_analysis["discount_amount"]
    / category_discount_analysis["gross_sales"].replace(0, pd.NA)
    * 100
)


category_discount_analysis["average_discount_pct"] = (
    category_discount_analysis["average_discount_pct"]
    * 100
)


print("\nCategory-Level Discount Analysis")
print(category_discount_analysis)


# i. DISCOUNT BAND VS MARGIN


discount_margin_analysis = (
    discount_sales
    .groupby(
        "discount_band",
        observed=False
    )
    .agg(
        revenue=("net_revenue", "sum"),
        product_cost=("product_cost", "sum"),
        gross_profit=("gross_profit", "sum"),
        average_discount_pct=("discount_pct", "mean")
    )
    .reset_index()
)


discount_margin_analysis["gross_margin_pct"] = (
    discount_margin_analysis["gross_profit"]
    / discount_margin_analysis["revenue"].replace(0, pd.NA)
    * 100
)


discount_margin_analysis["average_discount_pct"] = (
    discount_margin_analysis["average_discount_pct"]
    * 100
)


print("\nDiscount Band vs Margin")
print(discount_margin_analysis)


# j. HIGH DISCOUNT + LOW MARGIN PRODUCTS


high_discount_low_margin = product_discount_analysis[
    (
        product_discount_analysis["average_discount_pct"] >= 20
    )
    &
    (
        product_discount_analysis["gross_margin_pct"] < 20
    )
].copy()


high_discount_low_margin = (
    high_discount_low_margin
    .sort_values(
        "revenue",
        ascending=False
    )
)


print("\nHigh Discount + Low Margin Products")
print(high_discount_low_margin.head(30))


# k. DISCOUNT CORRELATION ANALYSIS


discount_correlation = (
    discount_sales[
        [
            "discount_pct",
            "gross_sales",
            "discount_amount",
            "net_revenue",
            "gross_profit",
            "gross_margin_pct"
        ]
    ]
    .corr(numeric_only=True)
)


print("\nDiscount Correlation Analysis")
print(discount_correlation)


# l. DISCOUNT SUMMARY


discount_summary = pd.DataFrame({
    "metric": [
        "Average Discount %",
        "Total Discount Amount",
        "Gross Sales Before Discount",
        "Net Revenue After Discount",
        "Gross Profit After Discount",
        "Overall Gross Margin %"
    ],
    "value": [
        discount_sales["discount_pct"].mean() * 100,
        discount_sales["discount_amount"].sum(),
        discount_sales["gross_sales"].sum(),
        discount_sales["net_revenue"].sum(),
        discount_sales["gross_profit"].sum(),
        (
            discount_sales["gross_profit"].sum()
            / discount_sales["net_revenue"].sum()
            * 100
        )
    ]
})


print("\nDiscount Summary")
print(discount_summary)


# m. SAVE DISCOUNT ANALYSIS DATA


discount_sales.to_csv(
    "data/python_result/discount_sales.csv",
    index=False
)


discount_band_performance.to_csv(
    "data/python_result/discount_band_performance.csv",
    index=False
)


product_discount_analysis.to_csv(
    "data/python_result/product_discount_analysis.csv",
    index=False
)


category_discount_analysis.to_csv(
    "data/python_result/category_discount_analysis.csv",
    index=False
)


high_discount_low_margin.to_csv(
    "data/python_result/high_discount_low_margin.csv",
    index=False
)


print("\nDiscount analysis datasets saved.")


# n. FINAL DATAFRAME SUMMARY


print("\nAvailable DataFrames:")


dataframes = {
    "products": products,
    "orders": orders,
    "order_items": order_items,
    "completed_orders": completed_orders,
    "discount_sales": discount_sales,
    "discount_band_performance": discount_band_performance,
    "discount_impact": discount_impact,
    "high_discount_products": high_discount_products,
    "product_discount_analysis": product_discount_analysis,
    "category_discount_analysis": category_discount_analysis,
    "discount_margin_analysis": discount_margin_analysis,
    "high_discount_low_margin": high_discount_low_margin,
    "discount_correlation": discount_correlation,
    "discount_summary": discount_summary
}


for name, dataframe in dataframes.items():
    print(f"{name}: {dataframe.shape}")


# o. CLOSE DATABASE CONNECTION


conn.close()

print("\nDatabase connection closed.")