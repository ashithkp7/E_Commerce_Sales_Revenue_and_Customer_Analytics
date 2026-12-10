import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)


# ============================================================
# LOAD DATA
# ============================================================

print("Loading Nexora Analytics data...")

orders = pd.read_csv(
    DATA_DIR / "orders.csv",
    parse_dates=["order_date", "shipping_date"]
)

order_items = pd.read_csv(
    DATA_DIR / "order_items.csv"
)

products = pd.read_csv(
    DATA_DIR / "products.csv"
)

print(f"Orders loaded      : {len(orders):,}")
print(f"Order items loaded : {len(order_items):,}")
print(f"Products loaded    : {len(products):,}")


# ============================================================
# PREPARE COMPLETED ORDERS
# ============================================================

completed_orders = orders[
    orders["order_status"].eq("Completed")
].copy()

completed_orders = completed_orders.reset_index(drop=True)

print(f"Completed orders   : {len(completed_orders):,}")


# ============================================================
# SELECT ORDERS FOR RETURN
# ============================================================

return_rate = 0.12

num_return_orders = int(
    len(completed_orders) * return_rate
)

return_order_indices = np.random.choice(
    completed_orders.index,
    size=num_return_orders,
    replace=False
)

return_orders = completed_orders.loc[
    return_order_indices
].copy()

return_orders = return_orders.reset_index(drop=True)


# ============================================================
# MERGE ORDER ITEMS
# ============================================================

return_items = return_orders[
    [
        "order_id",
        "customer_id",
        "order_date",
        "shipping_date"
    ]
].merge(
    order_items[
        [
            "order_id",
            "order_item_id",
            "product_id",
            "quantity",
            "unit_price"
        ]
    ],
    on="order_id",
    how="inner"
)

return_items = return_items.merge(
    products[
        [
            "product_id",
            "category",
            "subcategory"
        ]
    ],
    on="product_id",
    how="left"
)


# ============================================================
# CREATE RETURN RECORDS
# ============================================================

return_records = []

return_reasons = [
    "Product damaged",
    "Wrong product received",
    "Product not as expected",
    "Size issue",
    "Quality issue",
    "Changed mind",
    "Late delivery",
    "Product defective"
]

return_reason_probabilities = [
    0.12,
    0.08,
    0.20,
    0.12,
    0.18,
    0.10,
    0.08,
    0.12
]

return_statuses = [
    "Refunded",
    "Approved",
    "Rejected",
    "Processing"
]

return_status_probabilities = [
    0.85,
    0.07,
    0.04,
    0.04
]


# ============================================================
# GENERATE RETURNS
# ============================================================

for _, row in return_items.iterrows():

    # Not every item from a returned order
    # necessarily gets returned.

    item_return_probability = 0.45

    if np.random.random() > item_return_probability:
        continue

    order_date = pd.Timestamp(
        row["order_date"]
    )

    # Return occurs 3 to 30 days after order.
    return_delay = np.random.randint(
        3,
        31
    )

    return_date = (
        order_date +
        pd.Timedelta(days=int(return_delay))
    )

    # --------------------------------------------------------
    # REFUND CALCULATION
    # --------------------------------------------------------

    returned_quantity = int(
        row["quantity"]
    )

    unit_price = float(
        row["unit_price"]
    )

    refund_amount = (
        unit_price *
        returned_quantity
    )

    # --------------------------------------------------------
    # RETURN DETAILS
    # --------------------------------------------------------

    return_reason = np.random.choice(
        return_reasons,
        p=return_reason_probabilities
    )

    return_status = np.random.choice(
        return_statuses,
        p=return_status_probabilities
    )

    # Only refunded returns receive an actual refund.
    if return_status != "Refunded":
        refund_amount = 0.0

    return_records.append(
        {
            "return_id": (
                f"RET{len(return_records) + 1:07d}"
            ),
            "order_id": row["order_id"],
            "order_item_id": row["order_item_id"],
            "customer_id": row["customer_id"],
            "product_id": row["product_id"],
            "return_date": return_date,
            "return_reason": return_reason,
            "return_status": return_status,
            "returned_quantity": returned_quantity,
            "refund_amount": round(
                refund_amount,
                2
            )
        }
    )


# ============================================================
# CREATE DATAFRAME
# ============================================================

returns = pd.DataFrame(
    return_records
)


# ============================================================
# VALIDATION
# ============================================================

print()
print("=" * 60)
print("RUNNING RETURN DATA VALIDATION")
print("=" * 60)


# ------------------------------------------------------------
# Return IDs
# ------------------------------------------------------------

assert returns["return_id"].is_unique, (
    "Duplicate return IDs found."
)


# ------------------------------------------------------------
# Order references
# ------------------------------------------------------------

assert returns["order_id"].isin(
    orders["order_id"]
).all(), (
    "Invalid order_id found in returns."
)


# ------------------------------------------------------------
# Order item references
# ------------------------------------------------------------

assert returns["order_item_id"].isin(
    order_items["order_item_id"]
).all(), (
    "Invalid order_item_id found in returns."
)


# ------------------------------------------------------------
# Product references
# ------------------------------------------------------------

assert returns["product_id"].isin(
    products["product_id"]
).all(), (
    "Invalid product_id found in returns."
)


# ------------------------------------------------------------
# Customer references
# ------------------------------------------------------------

assert returns["customer_id"].isin(
    orders["customer_id"]
).all(), (
    "Invalid customer_id found in returns."
)


# ------------------------------------------------------------
# Return date validation
# ------------------------------------------------------------

merged_validation = returns.merge(
    orders[
        [
            "order_id",
            "order_date"
        ]
    ],
    on="order_id",
    how="left"
)

assert (
    merged_validation["return_date"]
    >= merged_validation["order_date"]
).all(), (
    "Return date occurs before order date."
)


# ------------------------------------------------------------
# Quantity validation
# ------------------------------------------------------------

assert (
    returns["returned_quantity"] > 0
).all(), (
    "Invalid returned quantity found."
)


# ------------------------------------------------------------
# Refund validation
# ------------------------------------------------------------

assert (
    returns["refund_amount"] >= 0
).all(), (
    "Negative refund amount found."
)


# ============================================================
# SAVE DATA
# ============================================================

returns.to_csv(
    DATA_DIR / "returns.csv",
    index=False,
    date_format="%Y-%m-%d"
)


# ============================================================
# SUMMARY
# ============================================================

print()
print("=" * 60)
print("RETURN GENERATION SUMMARY")
print("=" * 60)

print(
    f"Return records : {len(returns):,}"
)

if len(returns) > 0:

    print(
        f"Return date   : "
        f"{returns['return_date'].min().date()} "
        f"to "
        f"{returns['return_date'].max().date()}"
    )

    print()
    print("Return status distribution:")

    print(
        returns[
            "return_status"
        ]
        .value_counts()
        .to_string()
    )

    print()
    print("Return reason distribution:")

    print(
        returns[
            "return_reason"
        ]
        .value_counts()
        .to_string()
    )

    print()
    print("Sample:")

    print(
        returns.head(5)
        .to_string(index=False)
    )


print()
print("All return validations passed.")
print()
print("returns.csv regenerated successfully.")