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
# SELECT COMPLETED ORDERS
# ============================================================

completed_orders = orders[
    orders["order_status"].eq("Completed")
].copy()

completed_orders = completed_orders.reset_index(
    drop=True
)

print(
    f"Completed orders   : {len(completed_orders):,}"
)


# ============================================================
# SELECT ORDERS THAT RECEIVE REVIEWS
# ============================================================

review_rate = 0.35

num_reviews = int(
    len(completed_orders) * review_rate
)

review_order_indices = np.random.choice(
    completed_orders.index,
    size=num_reviews,
    replace=False
)

review_orders = completed_orders.loc[
    review_order_indices
].copy()

review_orders = review_orders.reset_index(
    drop=True
)


# ============================================================
# MERGE REVIEW ORDERS WITH ORDER ITEMS
# ============================================================

review_items = review_orders[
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


# ============================================================
# SELECT ONE ITEM PER ORDER
# ============================================================

# Shuffle the rows first.
# Then keep the first item from each order.

review_items = review_items.sample(
    frac=1,
    random_state=RANDOM_SEED
).reset_index(drop=True)

review_items = review_items.drop_duplicates(
    subset=["order_id"],
    keep="first"
).reset_index(drop=True)


# ============================================================
# ADD PRODUCT INFORMATION
# ============================================================

review_items = review_items.merge(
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
# CATEGORY-BASED RATING DISTRIBUTION
# ============================================================

category_rating_probabilities = {

    "Electronics": [
        0.05,
        0.08,
        0.17,
        0.35,
        0.35
    ],

    "Fashion": [
        0.07,
        0.10,
        0.18,
        0.35,
        0.30
    ],

    "Home & Kitchen": [
        0.05,
        0.08,
        0.17,
        0.34,
        0.36
    ],

    "Beauty": [
        0.04,
        0.07,
        0.15,
        0.34,
        0.40
    ],

    "Sports": [
        0.05,
        0.08,
        0.18,
        0.34,
        0.35
    ],

    "Books": [
        0.03,
        0.06,
        0.15,
        0.34,
        0.42
    ]
}


# ============================================================
# REVIEW TEXT
# ============================================================

positive_reviews = [
    "Excellent product and good quality.",
    "Very happy with the purchase.",
    "Product quality is really good.",
    "Exactly as described.",
    "Good value for money.",
    "Delivery was quick and the product was good.",
    "Satisfied with the purchase.",
    "Would recommend this product.",
    "Good product for the price.",
    "Really impressed with the quality."
]

neutral_reviews = [
    "Product is okay.",
    "Average experience.",
    "The product is decent.",
    "It is fine for the price.",
    "Expected a little more.",
    "Overall an average product.",
    "Quality is acceptable.",
    "Not bad, but could be better."
]

negative_reviews = [
    "Product quality was disappointing.",
    "Not satisfied with the purchase.",
    "The product did not meet expectations.",
    "Quality could be much better.",
    "Not worth the price.",
    "Had issues with the product.",
    "Very disappointed with the purchase.",
    "Product was not as expected."
]


# ============================================================
# GENERATE REVIEWS
# ============================================================

review_records = []


for _, row in review_items.iterrows():

    category = row["category"]


    # --------------------------------------------------------
    # SELECT RATING
    # --------------------------------------------------------

    if category in category_rating_probabilities:

        probabilities = (
            category_rating_probabilities[
                category
            ]
        )

    else:

        probabilities = [
            0.05,
            0.08,
            0.17,
            0.35,
            0.35
        ]

    rating = np.random.choice(
        [1, 2, 3, 4, 5],
        p=probabilities
    )


    # --------------------------------------------------------
    # SELECT REVIEW TEXT
    # --------------------------------------------------------

    if rating >= 4:

        review_text = np.random.choice(
            positive_reviews
        )

    elif rating == 3:

        review_text = np.random.choice(
            neutral_reviews
        )

    else:

        review_text = np.random.choice(
            negative_reviews
        )


    # --------------------------------------------------------
    # REVIEW DATE
    # --------------------------------------------------------

    order_date = pd.Timestamp(
        row["order_date"]
    )

    review_delay = np.random.randint(
        3,
        46
    )

    review_date = (
        order_date +
        pd.Timedelta(
            days=int(review_delay)
        )
    )


    # --------------------------------------------------------
    # CREATE REVIEW RECORD
    # --------------------------------------------------------

    review_records.append(
        {
            "review_id": (
                f"REV{len(review_records) + 1:07d}"
            ),

            "order_id": row["order_id"],

            "order_item_id": row[
                "order_item_id"
            ],

            "customer_id": row[
                "customer_id"
            ],

            "product_id": row[
                "product_id"
            ],

            "review_date": review_date,

            "rating": int(rating),

            "review_text": review_text
        }
    )


# ============================================================
# CREATE DATAFRAME
# ============================================================

reviews = pd.DataFrame(
    review_records
)


# ============================================================
# VALIDATION
# ============================================================

print()
print("=" * 60)
print("RUNNING REVIEW DATA VALIDATION")
print("=" * 60)


# ------------------------------------------------------------
# Review IDs
# ------------------------------------------------------------

assert reviews["review_id"].is_unique, (
    "Duplicate review IDs found."
)


# ------------------------------------------------------------
# Order references
# ------------------------------------------------------------

assert reviews["order_id"].isin(
    orders["order_id"]
).all(), (
    "Invalid order_id found in reviews."
)


# ------------------------------------------------------------
# Order item references
# ------------------------------------------------------------

assert reviews["order_item_id"].isin(
    order_items["order_item_id"]
).all(), (
    "Invalid order_item_id found in reviews."
)


# ------------------------------------------------------------
# Customer references
# ------------------------------------------------------------

assert reviews["customer_id"].isin(
    orders["customer_id"]
).all(), (
    "Invalid customer_id found in reviews."
)


# ------------------------------------------------------------
# Product references
# ------------------------------------------------------------

assert reviews["product_id"].isin(
    products["product_id"]
).all(), (
    "Invalid product_id found in reviews."
)


# ------------------------------------------------------------
# Rating validation
# ------------------------------------------------------------

assert reviews["rating"].between(
    1,
    5
).all(), (
    "Invalid rating found."
)


# ------------------------------------------------------------
# Review date validation
# ------------------------------------------------------------

review_validation = reviews.merge(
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
    review_validation["review_date"]
    >= review_validation["order_date"]
).all(), (
    "Review date occurs before order date."
)


# ------------------------------------------------------------
# One review per order
# ------------------------------------------------------------

assert reviews["order_id"].is_unique, (
    "Multiple reviews found for the same order."
)


# ============================================================
# SAVE
# ============================================================

reviews.to_csv(
    DATA_DIR / "reviews.csv",
    index=False,
    date_format="%Y-%m-%d"
)


# ============================================================
# SUMMARY
# ============================================================

print()
print("=" * 60)
print("REVIEW GENERATION SUMMARY")
print("=" * 60)

print(
    f"Review records : {len(reviews):,}"
)

if len(reviews) > 0:

    print(
        f"Review date   : "
        f"{reviews['review_date'].min().date()} "
        f"to "
        f"{reviews['review_date'].max().date()}"
    )

    print()
    print("Rating distribution:")

    print(
        reviews[
            "rating"
        ]
        .value_counts()
        .sort_index()
        .to_string()
    )

    print()
    print("Average rating:")

    print(
        round(
            reviews["rating"].mean(),
            2
        )
    )

    print()
    print("Sample:")

    print(
        reviews.head(5)
        .to_string(index=False)
    )


print()
print("All review validations passed.")
print()
print("reviews.csv regenerated successfully.")