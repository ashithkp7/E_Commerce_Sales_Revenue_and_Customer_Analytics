# PYTHON ANALYTICS - SECTION 9: POWER BI EXPORT

import os
import pandas as pd


# a. PROJECT PATH

data_path = "data"

print("\nData folder:", os.path.abspath(data_path))


# b. LOAD ANALYSIS DATASETS

result_path = "data/python_result"

customer_analysis = pd.read_csv(
    f"{result_path}/customer_analysis.csv"
)

rfm_analysis = pd.read_csv(
    f"{result_path}/rfm_analysis.csv"
)

cohort_retention = pd.read_csv(
    f"{result_path}/cohort_retention.csv"
)

customer_lifetime = pd.read_csv(
    f"{result_path}/customer_lifetime.csv"
)

monthly_retention = pd.read_csv(
    f"{result_path}/monthly_retention.csv"
)

cohort_revenue = pd.read_csv(
    f"{result_path}/cohort_revenue.csv"
)

product_profitability = pd.read_csv(
    f"{result_path}/product_profitability.csv"
)

category_profitability = pd.read_csv(
    f"{result_path}/category_profitability.csv"
)

product_pareto = pd.read_csv(
    f"{result_path}/product_pareto.csv"
)

discount_sales = pd.read_csv(
    f"{result_path}/discount_sales.csv"
)

discount_band_performance = pd.read_csv(
    f"{result_path}/discount_band_performance.csv"
)

product_discount_analysis = pd.read_csv(
    f"{result_path}/product_discount_analysis.csv"
)

category_discount_analysis = pd.read_csv(
    f"{result_path}/category_discount_analysis.csv"
)

returns_analysis = pd.read_csv(
    f"{result_path}/returns_analysis.csv"
)

product_return_performance = pd.read_csv(
    f"{result_path}/product_return_performance.csv"
)

category_return_performance = pd.read_csv(
    f"{result_path}/category_return_performance.csv"
)

monthly_return_trend = pd.read_csv(
    f"{result_path}/monthly_return_trend.csv"
)

return_reason_analysis = pd.read_csv(
    f"{result_path}/return_reason_analysis.csv"
)

customer_ltv = pd.read_csv(
    f"{result_path}/customer_ltv.csv"
)

value_segment_summary = pd.read_csv(
    f"{result_path}/value_segment_summary.csv"
)

customer_recency = pd.read_csv(
    f"{result_path}/customer_recency_analysis.csv"
)

revenue_concentration = pd.read_csv(
    f"{result_path}/revenue_concentration.csv"
)

monthly_revenue = pd.read_csv(
    f"{result_path}/monthly_revenue_advanced.csv"
)

yearly_performance = pd.read_csv(
    f"{result_path}/yearly_performance_advanced.csv"
)

category_customer_analysis = pd.read_csv(
    f"{result_path}/category_customer_analysis.csv"
)

customer_return_behavior = pd.read_csv(
    f"{result_path}/customer_return_behavior.csv"
)

print("\nAnalysis datasets loaded.")


# c. PREPARE CUSTOMER DASHBOARD DATA

powerbi_customer = customer_analysis.copy()

powerbi_customer["first_purchase"] = pd.to_datetime(
    powerbi_customer["first_purchase"]
)

powerbi_customer["last_purchase"] = pd.to_datetime(
    powerbi_customer["last_purchase"]
)

powerbi_customer = powerbi_customer[
    [
        "customer_id",
        "completed_orders",
        "units_purchased",
        "revenue",
        "product_cost",
        "gross_profit",
        "average_order_value",
        "customer_type",
        "revenue_band",
        "days_since_last_purchase",
        "activity_status"
    ]
]

print("\nCustomer Dashboard Data")
print(powerbi_customer.head())


# d. PREPARE RFM DASHBOARD DATA

powerbi_rfm = rfm_analysis.copy()

powerbi_rfm["last_purchase"] = pd.to_datetime(
    powerbi_rfm["last_purchase"]
)

powerbi_rfm = powerbi_rfm[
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

print("\nRFM Dashboard Data")
print(powerbi_rfm.head())


# e. PREPARE RETENTION DASHBOARD DATA

powerbi_retention = monthly_retention.copy()

powerbi_retention["order_month"] = pd.to_datetime(
    powerbi_retention["order_month"]
)

powerbi_retention = powerbi_retention[
    [
        "order_month",
        "active_customers",
        "orders",
        "orders_per_customer",
        "repeat_customers",
        "repeat_purchase_rate_pct"
    ]
]

print("\nRetention Dashboard Data")
print(powerbi_retention.head())


# f. PREPARE COHORT DASHBOARD DATA

powerbi_cohort = cohort_retention.copy()

powerbi_cohort["cohort_month"] = pd.to_datetime(
    powerbi_cohort["cohort_month"]
)

powerbi_cohort = powerbi_cohort[
    [
        "cohort_month",
        "cohort_index",
        "active_customers",
        "cohort_customers",
        "retention_pct"
    ]
]

print("\nCohort Dashboard Data")
print(powerbi_cohort.head())


# g. PREPARE COHORT REVENUE DATA

powerbi_cohort_revenue = cohort_revenue.copy()

powerbi_cohort_revenue["cohort_month"] = pd.to_datetime(
    powerbi_cohort_revenue["cohort_month"]
)

powerbi_cohort_revenue["order_month"] = pd.to_datetime(
    powerbi_cohort_revenue["order_month"]
)

powerbi_cohort_revenue = powerbi_cohort_revenue[
    [
        "cohort_month",
        "order_month",
        "cohort_index",
        "revenue",
        "gross_profit",
        "orders",
        "customers"
    ]
]

print("\nCohort Revenue Data")
print(powerbi_cohort_revenue.head())


# h. PREPARE PRODUCT DASHBOARD DATA

powerbi_product = product_profitability.copy()

powerbi_product = powerbi_product[
    [
        "product_id",
        "product_name",
        "category",
        "orders",
        "units_sold",
        "revenue",
        "product_cost",
        "gross_profit",
        "gross_margin_pct",
        "profitability_status",
        "performance_group"
    ]
]

print("\nProduct Dashboard Data")
print(powerbi_product.head())


# i. PREPARE CATEGORY DASHBOARD DATA

powerbi_category = category_profitability.copy()

powerbi_category = powerbi_category[
    [
        "category",
        "products",
        "revenue",
        "product_cost",
        "gross_profit",
        "units_sold",
        "gross_margin_pct"
    ]
]

print("\nCategory Dashboard Data")
print(powerbi_category)


# j. PREPARE PRODUCT PARETO DATA

powerbi_pareto = product_pareto.copy()

powerbi_pareto = powerbi_pareto[
    [
        "product_id",
        "product_name",
        "category",
        "revenue",
        "revenue_share_pct",
        "cumulative_revenue_pct",
        "pareto_group"
    ]
]

print("\nProduct Pareto Data")
print(powerbi_pareto.head())


# k. PREPARE DISCOUNT DASHBOARD DATA

powerbi_discount = discount_band_performance.copy()

powerbi_discount = powerbi_discount[
    [
        "discount_band",
        "orders",
        "units_sold",
        "gross_sales",
        "discount_amount",
        "revenue",
        "product_cost",
        "gross_profit",
        "gross_margin_pct",
        "discount_rate_pct"
    ]
]

print("\nDiscount Dashboard Data")
print(powerbi_discount)


# l. PREPARE PRODUCT DISCOUNT DATA

powerbi_product_discount = product_discount_analysis.copy()

powerbi_product_discount = powerbi_product_discount[
    [
        "product_id",
        "product_name",
        "category",
        "orders",
        "units_sold",
        "average_discount_pct",
        "discount_amount",
        "revenue",
        "product_cost",
        "gross_profit",
        "gross_margin_pct"
    ]
]

print("\nProduct Discount Data")
print(powerbi_product_discount.head())


# m. PREPARE CATEGORY DISCOUNT DATA

powerbi_category_discount = category_discount_analysis.copy()

powerbi_category_discount = powerbi_category_discount[
    [
        "category",
        "products",
        "orders",
        "units_sold",
        "gross_sales",
        "discount_amount",
        "revenue",
        "product_cost",
        "gross_profit",
        "average_discount_pct",
        "gross_margin_pct",
        "discount_to_sales_pct"
    ]
]

print("\nCategory Discount Data")
print(powerbi_category_discount)


# n. PREPARE RETURNS DASHBOARD DATA

powerbi_returns = returns_analysis.copy()

powerbi_returns = powerbi_returns.rename(
    columns={
        "customer_id_x": "customer_id",
        "returned_quantity": "quantity"
    }
)

powerbi_returns["return_date"] = pd.to_datetime(
    powerbi_returns["return_date"]
)

powerbi_returns = powerbi_returns[
    [
        "return_id",
        "order_id",
        "customer_id",
        "product_id",
        "product_name",
        "category",
        "quantity",
        "return_date",
        "return_status",
        "return_reason",
        "refund_amount"
    ]
]

print("\nReturns Dashboard Data")
print(powerbi_returns.head())


# o. PREPARE PRODUCT RETURNS DATA

powerbi_product_returns = product_return_performance.copy()

powerbi_product_returns = powerbi_product_returns[
    [
        "product_id",
        "product_name",
        "category",
        "units_sold",
        "revenue",
        "gross_profit",
        "returned_units",
        "return_records",
        "refund_amount",
        "return_rate_pct",
        "refund_to_revenue_pct"
    ]
]

print("\nProduct Returns Data")
print(powerbi_product_returns.head())


# p. PREPARE CATEGORY RETURNS DATA

powerbi_category_returns = category_return_performance.copy()

powerbi_category_returns = powerbi_category_returns[
    [
        "category",
        "units_sold",
        "revenue",
        "gross_profit",
        "returned_units",
        "return_records",
        "refund_amount",
        "return_rate_pct",
        "refund_to_revenue_pct"
    ]
]

print("\nCategory Returns Data")
print(powerbi_category_returns)


# q. PREPARE RETURN TREND DATA

powerbi_return_trend = monthly_return_trend.copy()

powerbi_return_trend["order_month"] = pd.to_datetime(
    powerbi_return_trend["order_month"]
)

powerbi_return_trend["return_month"] = pd.to_datetime(
    powerbi_return_trend["return_month"]
)

powerbi_return_trend = powerbi_return_trend[
    [
        "order_month",
        "units_sold",
        "revenue",
        "return_month",
        "returned_units",
        "return_records",
        "refund_amount",
        "return_rate_pct"
    ]
]

print("\nReturn Trend Data")
print(powerbi_return_trend.head())


# r. PREPARE RETURN REASON DATA

powerbi_return_reason = return_reason_analysis.copy()

powerbi_return_reason = powerbi_return_reason[
    [
        "return_reason",
        "return_records",
        "returned_units",
        "refund_amount",
        "return_share_pct"
    ]
]

print("\nReturn Reason Data")
print(powerbi_return_reason)


# s. PREPARE CUSTOMER LTV DATA

powerbi_ltv = customer_ltv.copy()

powerbi_ltv["first_purchase"] = pd.to_datetime(
    powerbi_ltv["first_purchase"]
)

powerbi_ltv["last_purchase"] = pd.to_datetime(
    powerbi_ltv["last_purchase"]
)

powerbi_ltv = powerbi_ltv[
    [
        "customer_id",
        "first_purchase",
        "last_purchase",
        "total_orders",
        "total_units",
        "total_revenue",
        "total_profit",
        "lifetime_days",
        "average_order_value",
        "profit_margin_pct",
        "orders_per_year",
        "revenue_per_order",
        "value_segment"
    ]
]

print("\nCustomer LTV Data")
print(powerbi_ltv.head())


# t. PREPARE CUSTOMER VALUE SEGMENT DATA

powerbi_value_segment = value_segment_summary.copy()

powerbi_value_segment = powerbi_value_segment[
    [
        "value_segment",
        "customers",
        "revenue",
        "profit",
        "average_revenue",
        "average_orders",
        "average_aov",
        "revenue_share_pct"
    ]
]

print("\nCustomer Value Segment Data")
print(powerbi_value_segment)


# u. PREPARE CUSTOMER RECENCY DATA

powerbi_recency = customer_recency.copy()

powerbi_recency = powerbi_recency[
    [
        "recency_band",
        "customers",
        "revenue",
        "orders"
    ]
]

print("\nCustomer Recency Data")
print(powerbi_recency)


# v. PREPARE REVENUE CONCENTRATION DATA

powerbi_concentration = revenue_concentration.copy()

powerbi_concentration = powerbi_concentration[
    [
        "customer_group",
        "customers",
        "revenue",
        "revenue_share_pct"
    ]
]

print("\nRevenue Concentration Data")
print(powerbi_concentration)


# w. PREPARE MONTHLY REVENUE DATA

powerbi_monthly_revenue = monthly_revenue.copy()

powerbi_monthly_revenue["order_month"] = pd.to_datetime(
    powerbi_monthly_revenue["order_month"]
)

powerbi_monthly_revenue = powerbi_monthly_revenue[
    [
        "order_month",
        "orders",
        "customers",
        "units",
        "revenue",
        "gross_profit",
        "average_order_value",
        "gross_margin_pct",
        "previous_month_revenue",
        "mom_growth_pct"
    ]
]

print("\nMonthly Revenue Data")
print(powerbi_monthly_revenue.head())


# x. PREPARE YEARLY PERFORMANCE DATA

powerbi_yearly = yearly_performance.copy()

powerbi_yearly = powerbi_yearly[
    [
        "year",
        "orders",
        "customers",
        "units",
        "revenue",
        "gross_profit",
        "average_order_value",
        "gross_margin_pct",
        "previous_year_revenue",
        "yoy_growth_pct"
    ]
]

print("\nYearly Performance Data")
print(powerbi_yearly)


# y. PREPARE CATEGORY CUSTOMER DATA

powerbi_category_customer = category_customer_analysis.copy()

powerbi_category_customer = powerbi_category_customer[
    [
        "category",
        "customers",
        "orders",
        "units",
        "revenue",
        "gross_profit",
        "revenue_per_customer",
        "orders_per_customer",
        "gross_margin_pct"
    ]
]

print("\nCategory Customer Data")
print(powerbi_category_customer)


# z. PREPARE CUSTOMER RETURN BEHAVIOR

powerbi_customer_returns = customer_return_behavior.copy()

powerbi_customer_returns["first_purchase"] = pd.to_datetime(
    powerbi_customer_returns["first_purchase"]
)

powerbi_customer_returns["last_purchase"] = pd.to_datetime(
    powerbi_customer_returns["last_purchase"]
)

powerbi_customer_returns = powerbi_customer_returns[
    [
        "customer_id",
        "first_purchase",
        "last_purchase",
        "total_orders",
        "total_units",
        "total_revenue",
        "total_profit",
        "average_order_value",
        "lifetime_days",
        "return_records",
        "returned_orders",
        "has_return"
    ]
]

print("\nCustomer Return Behavior Data")
print(powerbi_customer_returns.head())


# aa. CREATE POWER BI EXPORT PATH

export_path = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "data" / "python_result" / "powerbi")


# ab. EXPORT POWER BI DATASETS

exports = {
    "powerbi_customer.csv":
        powerbi_customer,

    "powerbi_rfm.csv":
        powerbi_rfm,

    "powerbi_retention.csv":
        powerbi_retention,

    "powerbi_cohort.csv":
        powerbi_cohort,

    "powerbi_cohort_revenue.csv":
        powerbi_cohort_revenue,

    "powerbi_product.csv":
        powerbi_product,

    "powerbi_category.csv":
        powerbi_category,

    "powerbi_pareto.csv":
        powerbi_pareto,

    "powerbi_discount.csv":
        powerbi_discount,

    "powerbi_product_discount.csv":
        powerbi_product_discount,

    "powerbi_category_discount.csv":
        powerbi_category_discount,

    "powerbi_returns.csv":
        powerbi_returns,

    "powerbi_product_returns.csv":
        powerbi_product_returns,

    "powerbi_category_returns.csv":
        powerbi_category_returns,

    "powerbi_return_trend.csv":
        powerbi_return_trend,

    "powerbi_return_reason.csv":
        powerbi_return_reason,

    "powerbi_ltv.csv":
        powerbi_ltv,

    "powerbi_value_segment.csv":
        powerbi_value_segment,

    "powerbi_recency.csv":
        powerbi_recency,

    "powerbi_concentration.csv":
        powerbi_concentration,

    "powerbi_monthly_revenue.csv":
        powerbi_monthly_revenue,

    "powerbi_yearly.csv":
        powerbi_yearly,

    "powerbi_category_customer.csv":
        powerbi_category_customer,

    "powerbi_customer_returns.csv":
        powerbi_customer_returns
}


# ac. EXPORT DATASETS

export_summary = []

for filename, dataframe in exports.items():

    output_file = os.path.join(
        export_path,
        filename
    )

    dataframe.to_csv(
        output_file,
        index=False
    )

    export_summary.append({
        "file_name": filename,
        "rows": len(dataframe),
        "columns": len(dataframe.columns)
    })


# ad. EXPORT SUMMARY

export_summary = pd.DataFrame(
    export_summary
)

print("\nPower BI Export Summary")
print(export_summary.to_string(index=False))


# ae. FINAL DATASET SUMMARY

print("\nTotal Power BI Datasets:", len(exports))

print("\nExport Location:")
print(export_path)

print("\nPYTHON SECTION 9 COMPLETE")
