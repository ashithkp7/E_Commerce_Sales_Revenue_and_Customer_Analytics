# REGENERATE PAYMENTS DATA

import pandas as pd
import os

# a. FILE PATHS

payments_path = "data/payments.csv"
order_items_path = "data/order_items.csv"
backup_path = "data/payments_backup.csv"
output_path = "data/payments.csv"

# b. LOAD DATA

payments = pd.read_csv(payments_path)
order_items = pd.read_csv(order_items_path)

print("Payments shape:", payments.shape)
print("Order items shape:", order_items.shape)

# c. VALIDATE COLUMNS

required_payment_columns = [
    "payment_id",
    "order_id",
    "payment_date",
    "payment_method",
    "payment_status",
    "payment_amount"
]

required_order_item_columns = [
    "order_id",
    "product_id",
    "quantity",
    "unit_price",
    "discount_pct",
    "cost_per_unit"
]

missing_payment_columns = [
    col for col in required_payment_columns
    if col not in payments.columns
]

missing_order_item_columns = [
    col for col in required_order_item_columns
    if col not in order_items.columns
]

if missing_payment_columns:
    raise ValueError(
        f"Missing payment columns: {missing_payment_columns}"
    )

if missing_order_item_columns:
    raise ValueError(
        f"Missing order item columns: {missing_order_item_columns}"
    )

# d. VALIDATE PAYMENT DATA

if payments["payment_id"].duplicated().any():
    raise ValueError("Duplicate payment_id values found.")

if payments["order_id"].isna().any():
    raise ValueError("Missing order_id values found in payments.")

if payments["payment_amount"].isna().any():
    raise ValueError("Missing payment_amount values found.")

# e. CALCULATE UPDATED ORDER AMOUNTS

order_items["line_amount"] = (
    order_items["quantity"]
    * order_items["unit_price"]
    * (1 - order_items["discount_pct"] / 100)
)

order_totals = (
    order_items
    .groupby("order_id", as_index=False)["line_amount"]
    .sum()
    .rename(columns={"line_amount": "new_payment_amount"})
)

# f. MERGE UPDATED AMOUNTS

payments_updated = payments.drop(
    columns=["payment_amount"]
).merge(
    order_totals,
    on="order_id",
    how="left"
)

# g. VALIDATE ORDER MATCHING

missing_order_totals = payments_updated[
    "new_payment_amount"
].isna().sum()

if missing_order_totals > 0:
    raise ValueError(
        f"{missing_order_totals} payments have no matching order total."
    )

# h. UPDATE PAYMENT AMOUNT

payments_updated["payment_amount"] = (
    payments_updated["new_payment_amount"]
    .round(2)
)

payments_updated = payments_updated.drop(
    columns=["new_payment_amount"]
)

# i. RESTORE ORIGINAL COLUMN ORDER

payments_updated = payments_updated[
    required_payment_columns
]

# j. CREATE BACKUP

if os.path.exists(backup_path):
    print("Backup already exists:", backup_path)
else:
    payments.to_csv(
        backup_path,
        index=False
    )
    print("Backup created:", backup_path)

# k. VALIDATE PAYMENT AMOUNTS

validation = payments.merge(
    payments_updated[
        ["payment_id", "payment_amount"]
    ],
    on="payment_id",
    suffixes=("_old", "_new")
)

validation["difference"] = (
    validation["payment_amount_new"]
    - validation["payment_amount_old"]
).abs()

changed_payments = (
    validation["difference"] > 0.01
).sum()

print("\nPayment amount validation")
print("Total payments:", len(validation))
print("Changed payments:", changed_payments)
print(
    "Maximum difference:",
    round(validation["difference"].max(), 2)
)

# l. VALIDATE PAYMENT STATUSES

print("\nPayment status distribution:")
print(payments_updated["payment_status"].value_counts())

# m. SAVE UPDATED FILE

payments_updated.to_csv(
    output_path,
    index=False
)

print("\nUpdated payments saved:", output_path)

# n. FINAL VALIDATION

final_payments = pd.read_csv(output_path)

print("\nFinal validation")
print("Shape:", final_payments.shape)
print("Columns:", list(final_payments.columns))
print(
    "Duplicate payment IDs:",
    final_payments["payment_id"].duplicated().sum()
)
print(
    "Missing payment amounts:",
    final_payments["payment_amount"].isna().sum()
)

print("\nPayment amount summary")
print(
    final_payments["payment_amount"].describe()
)

print("\nSample updated payments")
print(
    final_payments.head(10).to_string(index=False)
)