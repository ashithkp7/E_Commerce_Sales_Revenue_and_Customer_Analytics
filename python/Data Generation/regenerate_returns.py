# REGENERATE RETURNS DATA

import pandas as pd
import os

# a. FILE PATHS

returns_path = "data/returns.csv"
order_items_path = "data/order_items.csv"
backup_path = "data/returns_backup.csv"
output_path = "data/returns.csv"

# b. LOAD DATA

returns = pd.read_csv(returns_path)
order_items = pd.read_csv(order_items_path)

print("Returns shape:", returns.shape)
print("Order items shape:", order_items.shape)

# c. VALIDATE COLUMNS

required_return_columns = [
    "return_id",
    "order_id",
    "order_item_id",
    "customer_id",
    "product_id",
    "return_date",
    "return_reason",
    "return_status",
    "returned_quantity",
    "refund_amount"
]

required_order_item_columns = [
    "order_item_id",
    "order_id",
    "product_id",
    "quantity",
    "unit_price",
    "discount_pct",
    "cost_per_unit"
]

missing_return_columns = [
    col for col in required_return_columns
    if col not in returns.columns
]

missing_order_item_columns = [
    col for col in required_order_item_columns
    if col not in order_items.columns
]

if missing_return_columns:
    raise ValueError(
        f"Missing return columns: {missing_return_columns}"
    )

if missing_order_item_columns:
    raise ValueError(
        f"Missing order item columns: {missing_order_item_columns}"
    )

# d. VALIDATE RETURN DATA

if returns["return_id"].duplicated().any():
    raise ValueError("Duplicate return_id values found.")

if returns["order_item_id"].isna().any():
    raise ValueError("Missing order_item_id values found.")

if returns["returned_quantity"].isna().any():
    raise ValueError("Missing returned_quantity values found.")

if (returns["returned_quantity"] <= 0).any():
    raise ValueError("Invalid returned_quantity values found.")

# e. VALIDATE ORDER ITEM IDS

if order_items["order_item_id"].duplicated().any():
    raise ValueError("Duplicate order_item_id values found.")

return_item_check = returns.merge(
    order_items[
        [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
            "unit_price",
            "discount_pct"
        ]
    ],
    on="order_item_id",
    how="left",
    suffixes=("_return", "_item")
)

missing_items = return_item_check[
    "unit_price"
].isna().sum()

if missing_items > 0:
    raise ValueError(
        f"{missing_items} returns have no matching order item."
    )

# f. VALIDATE ORDER AND PRODUCT RELATIONSHIPS

order_mismatch = (
    return_item_check["order_id_return"]
    != return_item_check["order_id_item"]
).sum()

product_mismatch = (
    return_item_check["product_id_return"]
    != return_item_check["product_id_item"]
).sum()

print("\nRelationship validation")
print("Order ID mismatches:", order_mismatch)
print("Product ID mismatches:", product_mismatch)

if order_mismatch > 0:
    raise ValueError(
        f"{order_mismatch} returns have mismatched order_id values."
    )

if product_mismatch > 0:
    raise ValueError(
        f"{product_mismatch} returns have mismatched product_id values."
    )

# g. CALCULATE UPDATED REFUNDS

return_item_check["new_refund_amount"] = (
    return_item_check["returned_quantity"]
    * return_item_check["unit_price"]
    * (
        1
        - return_item_check["discount_pct"] / 100
    )
)

# h. APPLY REFUND LOGIC

return_item_check.loc[
    return_item_check["return_status"] != "Refunded",
    "new_refund_amount"
] = 0

return_item_check["new_refund_amount"] = (
    return_item_check["new_refund_amount"]
    .round(2)
)

# i. UPDATE ONLY REFUND AMOUNT

returns_updated = returns.copy()

returns_updated["refund_amount"] = (
    return_item_check["new_refund_amount"]
)

# j. CREATE BACKUP

if os.path.exists(backup_path):
    print("\nBackup already exists:", backup_path)
else:
    returns.to_csv(
        backup_path,
        index=False
    )
    print("\nBackup created:", backup_path)

# k. VALIDATE CHANGES

validation = returns.merge(
    returns_updated[
        ["return_id", "refund_amount"]
    ],
    on="return_id",
    suffixes=("_old", "_new")
)

validation["difference"] = (
    validation["refund_amount_new"]
    - validation["refund_amount_old"]
).abs()

changed_returns = (
    validation["difference"] > 0.01
).sum()

print("\nRefund amount validation")
print("Total returns:", len(validation))
print("Changed refunds:", changed_returns)
print(
    "Maximum difference:",
    round(validation["difference"].max(), 2)
)

# l. RETURN STATUS VALIDATION

print("\nReturn status distribution:")
print(
    returns_updated["return_status"].value_counts()
)

# m. REFUND VALIDATION BY STATUS

non_refunded_with_amount = returns_updated[
    (
        returns_updated["return_status"] != "Refunded"
    )
    &
    (
        returns_updated["refund_amount"] > 0
    )
].shape[0]

refunded_without_amount = returns_updated[
    (
        returns_updated["return_status"] == "Refunded"
    )
    &
    (
        returns_updated["refund_amount"] <= 0
    )
].shape[0]

print(
    "\nNon-refunded records with refund amount:",
    non_refunded_with_amount
)

print(
    "Refunded records without refund amount:",
    refunded_without_amount
)

if non_refunded_with_amount > 0:
    raise ValueError(
        "Non-refunded records contain refund amounts."
    )

if refunded_without_amount > 0:
    raise ValueError(
        "Refunded records contain zero or negative refund amounts."
    )

# n. SAVE UPDATED FILE

returns_updated.to_csv(
    output_path,
    index=False
)

print("\nUpdated returns saved:", output_path)

# o. FINAL VALIDATION

final_returns = pd.read_csv(output_path)

print("\nFinal validation")
print("Shape:", final_returns.shape)
print("Columns:", list(final_returns.columns))
print(
    "Duplicate return IDs:",
    final_returns["return_id"].duplicated().sum()
)
print(
    "Missing refund amounts:",
    final_returns["refund_amount"].isna().sum()
)

print("\nRefund amount summary")
print(
    final_returns["refund_amount"].describe()
)

print("\nSample updated returns")
print(
    final_returns.head(10).to_string(index=False)
)