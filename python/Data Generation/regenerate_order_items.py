# REGENERATE ORDER ITEMS PRICING

import pandas as pd
import numpy as np
from pathlib import Path

# a. SETTINGS

order_items_path = Path("data/order_items.csv")
products_path = Path("data/products.csv")

backup_path = Path("data/order_items_backup.csv")
output_path = Path("data/order_items.csv")

# b. LOAD DATA

order_items = pd.read_csv(order_items_path)
products = pd.read_csv(products_path)

# c. VALIDATE ORDER ITEMS

expected_order_item_columns = [
    "order_item_id",
    "order_id",
    "product_id",
    "quantity",
    "unit_price",
    "discount_pct",
    "cost_per_unit"
]

if list(order_items.columns) != expected_order_item_columns:
    raise ValueError(
        f"Unexpected order_items columns.\n"
        f"Expected: {expected_order_item_columns}\n"
        f"Found: {list(order_items.columns)}"
    )

if len(order_items) != 225214:
    raise ValueError(
        f"Expected 225214 order items, found {len(order_items)}."
    )

# d. VALIDATE PRODUCTS

required_product_columns = [
    "product_id",
    "product_name",
    "category",
    "subcategory",
    "brand",
    "standard_cost",
    "standard_price",
    "launch_date"
]

if list(products.columns) != required_product_columns:
    raise ValueError(
        f"Unexpected products columns.\n"
        f"Expected: {required_product_columns}\n"
        f"Found: {list(products.columns)}"
    )

if len(products) != 500:
    raise ValueError(
        f"Expected 500 products, found {len(products)}."
    )

# e. VALIDATE PRODUCT IDs

if products["product_id"].duplicated().any():
    raise ValueError("Duplicate product IDs found in products.csv.")

missing_products = set(order_items["product_id"]) - set(
    products["product_id"]
)

if missing_products:
    raise ValueError(
        f"Order items contain product IDs missing from products.csv: "
        f"{sorted(missing_products)}"
    )

# f. BACKUP ORIGINAL ORDER ITEMS

order_items.to_csv(
    backup_path,
    index=False
)

# g. CREATE PRODUCT PRICE LOOKUP

product_prices = products[
    [
        "product_id",
        "standard_price",
        "standard_cost"
    ]
].copy()

product_prices = product_prices.rename(
    columns={
        "standard_price": "new_standard_price",
        "standard_cost": "new_standard_cost"
    }
)

# h. MERGE PRODUCT PRICES

updated_order_items = order_items.merge(
    product_prices,
    on="product_id",
    how="left",
    validate="many_to_one"
)

# i. VALIDATE MERGE

if updated_order_items["new_standard_price"].isna().any():
    raise ValueError(
        "Some order items could not be matched with a product."
    )

if updated_order_items["new_standard_cost"].isna().any():
    raise ValueError(
        "Some order items could not be matched with a product cost."
    )

# j. UPDATE UNIT PRICE AND COST

updated_order_items["unit_price"] = (
    updated_order_items["new_standard_price"]
)

updated_order_items["cost_per_unit"] = (
    updated_order_items["new_standard_cost"]
)

# k. REMOVE TEMPORARY COLUMNS

updated_order_items = updated_order_items[
    [
        "order_item_id",
        "order_id",
        "product_id",
        "quantity",
        "unit_price",
        "discount_pct",
        "cost_per_unit"
    ]
]

# l. ROUND PRICES

updated_order_items["unit_price"] = (
    updated_order_items["unit_price"].round(2)
)

updated_order_items["cost_per_unit"] = (
    updated_order_items["cost_per_unit"].round(2)
)

# m. VALIDATION

if len(updated_order_items) != len(order_items):
    raise ValueError(
        "Row count changed during regeneration."
    )

if updated_order_items["order_item_id"].duplicated().any():
    raise ValueError(
        "Duplicate order_item_id detected."
    )

if updated_order_items["order_id"].isna().any():
    raise ValueError(
        "Missing order_id detected."
    )

if updated_order_items["product_id"].isna().any():
    raise ValueError(
        "Missing product_id detected."
    )

if updated_order_items["unit_price"].le(0).any():
    raise ValueError(
        "Invalid unit price detected."
    )

if updated_order_items["cost_per_unit"].le(0).any():
    raise ValueError(
        "Invalid cost per unit detected."
    )

if updated_order_items["quantity"].le(0).any():
    raise ValueError(
        "Invalid quantity detected."
    )

if updated_order_items["discount_pct"].lt(0).any():
    raise ValueError(
        "Negative discount detected."
    )

if updated_order_items["discount_pct"].gt(1).any():
    raise ValueError(
        "Discount percentage contains values greater than 100%."
    )

# n. SAVE

updated_order_items.to_csv(
    output_path,
    index=False
)

# o. DISPLAY RESULTS

print("\nOrder items regenerated successfully.")

print("\nShape:")
print(updated_order_items.shape)

print("\nColumns:")
print(updated_order_items.columns.tolist())

print("\nDiscount distribution:")
print(
    updated_order_items["discount_pct"]
    .value_counts()
    .sort_index()
)

print("\nUnit price summary:")
print(
    updated_order_items["unit_price"].describe()
)

print("\nCost per unit summary:")
print(
    updated_order_items["cost_per_unit"].describe()
)

print("\nSample updated order items:")
print(
    updated_order_items.head(15).to_string(index=False)
)

print("\nUnique products used:")
print(
    updated_order_items["product_id"].nunique()
)

print("\nOriginal backup:")
print(backup_path)

print("\nUpdated file:")
print(output_path)