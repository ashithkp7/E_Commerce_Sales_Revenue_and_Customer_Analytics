import pandas as pd
import os
import shutil

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

ORDER_ITEMS_FILE = os.path.join(DATA_DIR, "order_items.csv")
PAYMENTS_FILE = os.path.join(DATA_DIR, "payments.csv")
RETURNS_FILE = os.path.join(DATA_DIR, "returns.csv")

PAYMENTS_BACKUP = os.path.join(DATA_DIR, "payments_backup_before_discount_fix.csv")
RETURNS_BACKUP = os.path.join(DATA_DIR, "returns_backup_before_discount_fix.csv")

print("LOADING DATA")

order_items = pd.read_csv(ORDER_ITEMS_FILE)
payments = pd.read_csv(PAYMENTS_FILE)
returns = pd.read_csv(RETURNS_FILE)

print(f"Order items: {len(order_items)}")
print(f"Payments: {len(payments)}")
print(f"Returns: {len(returns)}")

print("\nBACKING UP ORIGINAL FILES")

if not os.path.exists(PAYMENTS_BACKUP):
    shutil.copy2(PAYMENTS_FILE, PAYMENTS_BACKUP)
    print(f"Payment backup created: {PAYMENTS_BACKUP}")
else:
    print("Payment backup already exists")

if not os.path.exists(RETURNS_BACKUP):
    shutil.copy2(RETURNS_FILE, RETURNS_BACKUP)
    print(f"Return backup created: {RETURNS_BACKUP}")
else:
    print("Return backup already exists")

print("\nFIXING PAYMENT AMOUNTS")

order_totals = (
    order_items.assign(
        line_total=
        order_items["quantity"]
        * order_items["unit_price"]
        * (1 - order_items["discount_pct"])
    )
    .groupby("order_id", as_index=False)["line_total"]
    .sum()
    .rename(columns={"line_total": "expected_payment_amount"})
)

payments_check = payments.merge(
    order_totals,
    on="order_id",
    how="left"
)

missing_payment_totals = payments_check["expected_payment_amount"].isna().sum()

print(f"Payments without calculated order total: {missing_payment_totals}")

payments_check["expected_payment_amount"] = (
    payments_check["expected_payment_amount"].round(2)
)

payment_difference = (
    payments_check["payment_amount"]
    - payments_check["expected_payment_amount"]
).abs()

payment_mismatches_before = (payment_difference > 0.01).sum()

print(f"Payment mismatches before fix: {payment_mismatches_before}")

payments["payment_amount"] = payments_check["expected_payment_amount"]

payment_difference_after = (
    payments["payment_amount"]
    - payments_check["expected_payment_amount"]
).abs()

payment_mismatches_after = (payment_difference_after > 0.01).sum()

print(f"Payment mismatches after fix: {payment_mismatches_after}")

payments.to_csv(PAYMENTS_FILE, index=False)

print("Payments file updated")

print("\nFIXING REFUND AMOUNTS")

return_items = returns.merge(
    order_items[
        [
            "order_item_id",
            "unit_price",
            "discount_pct",
            "quantity"
        ]
    ],
    on="order_item_id",
    how="left",
    suffixes=("", "_purchased")
)

missing_return_items = return_items["unit_price"].isna().sum()

print(f"Returns without order item information: {missing_return_items}")

return_items["expected_refund_amount"] = (
    return_items["returned_quantity"]
    * return_items["unit_price"]
    * (1 - return_items["discount_pct"])
)

return_items.loc[
    return_items["return_status"] != "Refunded",
    "expected_refund_amount"
] = 0

return_items["expected_refund_amount"] = (
    return_items["expected_refund_amount"].round(2)
)

refund_difference = (
    return_items["refund_amount"]
    - return_items["expected_refund_amount"]
).abs()

refund_mismatches_before = (refund_difference > 0.01).sum()

print(f"Refund mismatches before fix: {refund_mismatches_before}")

returns["refund_amount"] = return_items["expected_refund_amount"]

refund_difference_after = (
    returns["refund_amount"]
    - return_items["expected_refund_amount"]
).abs()

refund_mismatches_after = (refund_difference_after > 0.01).sum()

print(f"Refund mismatches after fix: {refund_mismatches_after}")

returns.to_csv(RETURNS_FILE, index=False)

print("Returns file updated")

print("\nFINAL VALIDATION")

print(f"Payments rows: {len(payments)}")
print(f"Returns rows: {len(returns)}")

print(
    f"Payment amount range: "
    f"{payments['payment_amount'].min():.2f} - "
    f"{payments['payment_amount'].max():.2f}"
)

print(
    f"Refund amount range: "
    f"{returns['refund_amount'].min():.2f} - "
    f"{returns['refund_amount'].max():.2f}"
)

print("\nPAYMENT STATUS")
print(payments["payment_status"].value_counts())

print("\nRETURN STATUS")
print(returns["return_status"].value_counts())

print("\nCORRECTION RESULT")

if (
    missing_payment_totals == 0
    and payment_mismatches_after == 0
    and missing_return_items == 0
    and refund_mismatches_after == 0
):
    print("PASS: Financial values corrected successfully")
else:
    print("FAIL: Financial validation requires investigation")

print("\nDONE")
