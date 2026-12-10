import pandas as pd
import numpy as np
from faker import Faker
from pathlib import Path


# ==================================================
# PROJECT SETUP
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

fake = Faker("en_IN")

np.random.seed(42)
Faker.seed(42)

print("Nexora Analytics data generator started.")


# ==================================================
# DATASET SIZES
# ==================================================

NUM_CUSTOMERS = 25_000
NUM_PRODUCTS = 500
NUM_ORDERS = 120_000


# ==================================================
# PROJECT DATE RANGE
# ==================================================

PROJECT_START_DATE = pd.Timestamp("2023-01-01")
PROJECT_END_DATE = pd.Timestamp("2025-12-31")


# ==================================================
# GEOGRAPHY
# ==================================================

regions = {
    "South": {
        "Kerala": [
            "Kochi",
            "Thiruvananthapuram",
            "Kozhikode"
        ],
        "Karnataka": [
            "Bengaluru",
            "Mysuru",
            "Mangaluru"
        ],
        "Tamil Nadu": [
            "Chennai",
            "Coimbatore",
            "Madurai"
        ],
        "Telangana": [
            "Hyderabad",
            "Warangal"
        ],
        "Andhra Pradesh": [
            "Vijayawada",
            "Visakhapatnam"
        ]
    },

    "West": {
        "Maharashtra": [
            "Mumbai",
            "Pune",
            "Nagpur"
        ],
        "Gujarat": [
            "Ahmedabad",
            "Surat",
            "Vadodara"
        ],
        "Goa": [
            "Panaji",
            "Margao"
        ]
    },

    "North": {
        "Delhi": [
            "New Delhi"
        ],
        "Uttar Pradesh": [
            "Lucknow",
            "Noida",
            "Kanpur"
        ],
        "Rajasthan": [
            "Jaipur",
            "Udaipur"
        ],
        "Punjab": [
            "Ludhiana",
            "Amritsar"
        ]
    },

    "East": {
        "West Bengal": [
            "Kolkata",
            "Siliguri"
        ],
        "Odisha": [
            "Bhubaneswar",
            "Cuttack"
        ],
        "Bihar": [
            "Patna",
            "Gaya"
        ]
    },

    "Central": {
        "Madhya Pradesh": [
            "Bhopal",
            "Indore"
        ],
        "Chhattisgarh": [
            "Raipur",
            "Bhilai"
        ]
    }
}


# ==================================================
# CUSTOMER DATA
# ==================================================

customer_rows = []

region_names = list(regions.keys())

for i in range(1, NUM_CUSTOMERS + 1):

    region = np.random.choice(
        region_names,
        p=[
            0.35,
            0.20,
            0.20,
            0.15,
            0.10
        ]
    )

    state = np.random.choice(
        list(regions[region].keys())
    )

    city = np.random.choice(
        regions[region][state]
    )

    acquisition_channel = np.random.choice(
        [
            "Organic Search",
            "Paid Search",
            "Social Media",
            "Email",
            "Referral",
            "Direct"
        ],
        p=[
            0.22,
            0.18,
            0.20,
            0.12,
            0.13,
            0.15
        ]
    )

    signup_date = pd.Timestamp(
        fake.date_between(
            start_date=PROJECT_START_DATE.to_pydatetime(),
            end_date=PROJECT_END_DATE.to_pydatetime()
        )
    )

    customer_rows.append({

        "customer_id":
            f"CUST{i:06d}",

        "signup_date":
            signup_date,

        "gender":
            np.random.choice(
                [
                    "Male",
                    "Female",
                    "Other"
                ],
                p=[
                    0.48,
                    0.48,
                    0.04
                ]
            ),

        "age":
            int(
                np.clip(
                    np.random.normal(
                        34,
                        10
                    ),
                    18,
                    70
                )
            ),

        "city":
            city,

        "state":
            state,

        "region":
            region,

        "acquisition_channel":
            acquisition_channel
    })


customers = pd.DataFrame(customer_rows)

customers["signup_date"] = pd.to_datetime(
    customers["signup_date"]
)


# ==================================================
# PRODUCT DATA
# ==================================================

product_catalog = {

    "Electronics": {

        "Smartphones": [
            "Nova X1",
            "Pulse Pro",
            "Zen Phone",
            "Orbit Max"
        ],

        "Laptops": [
            "AeroBook",
            "VisionBook",
            "CoreFlex",
            "UltraLite"
        ],

        "Accessories": [
            "Wireless Earbuds",
            "Smart Watch",
            "Power Bank",
            "Keyboard"
        ]
    },

    "Home & Kitchen": {

        "Appliances": [
            "Air Fryer",
            "Mixer Grinder",
            "Coffee Maker",
            "Vacuum Cleaner"
        ],

        "Cookware": [
            "Non-Stick Pan",
            "Pressure Cooker",
            "Knife Set",
            "Cookware Set"
        ],

        "Furniture": [
            "Study Table",
            "Office Chair",
            "Bookshelf",
            "Side Table"
        ]
    },

    "Fashion": {

        "Mens": [
            "Casual Shirt",
            "Jeans",
            "Jacket",
            "T-Shirt"
        ],

        "Womens": [
            "Dress",
            "Top",
            "Kurti",
            "Handbag"
        ],

        "Footwear": [
            "Running Shoes",
            "Sneakers",
            "Sandals",
            "Formal Shoes"
        ]
    },

    "Beauty & Personal Care": {

        "Skincare": [
            "Face Wash",
            "Moisturizer",
            "Sunscreen",
            "Serum"
        ],

        "Haircare": [
            "Shampoo",
            "Conditioner",
            "Hair Oil",
            "Hair Dryer"
        ],

        "Cosmetics": [
            "Lipstick",
            "Foundation",
            "Mascara",
            "Compact"
        ]
    },

    "Sports & Fitness": {

        "Equipment": [
            "Dumbbell Set",
            "Yoga Mat",
            "Treadmill",
            "Resistance Bands"
        ],

        "Accessories": [
            "Water Bottle",
            "Gym Gloves",
            "Sports Bag",
            "Fitness Tracker"
        ]
    },

    "Books & Stationery": {

        "Books": [
            "Fiction Book",
            "Business Book",
            "Self Help Book",
            "Academic Book"
        ],

        "Office Supplies": [
            "Notebook",
            "Pen Set",
            "Desk Organizer",
            "Planner"
        ]
    }
}


brands = [
    "Nexora",
    "Zenith",
    "Orbit",
    "Astra",
    "Vertex",
    "Nova",
    "Aura",
    "Pulse"
]

product_rows = []

product_id = 1

for category, subcategories in product_catalog.items():

    for subcategory, product_names in subcategories.items():

        for _ in range(500):

            if product_id > NUM_PRODUCTS:
                break

            product_name = np.random.choice(
                product_names
            )

            cost = round(
                np.random.uniform(
                    200,
                    10_000
                ),
                2
            )

            selling_price = round(
                cost * np.random.uniform(
                    1.15,
                    1.80
                ),
                2
            )

            launch_date = pd.Timestamp(
                fake.date_between(
                    start_date=pd.Timestamp(
                        "2022-01-01"
                    ).to_pydatetime(),

                    end_date=PROJECT_END_DATE.to_pydatetime()
                )
            )

            product_rows.append({

                "product_id":
                    f"PROD{product_id:04d}",

                "product_name":
                    product_name,

                "category":
                    category,

                "subcategory":
                    subcategory,

                "brand":
                    np.random.choice(
                        brands
                    ),

                "standard_cost":
                    cost,

                "standard_price":
                    selling_price,

                "launch_date":
                    launch_date
            })

            product_id += 1

            if product_id > NUM_PRODUCTS:
                break

        if product_id > NUM_PRODUCTS:
            break

    if product_id > NUM_PRODUCTS:
        break


products = pd.DataFrame(product_rows)

products["launch_date"] = pd.to_datetime(
    products["launch_date"]
)


# ==================================================
# ORDER DATA
# ==================================================

orders_rows = []

customer_ids = customers[
    "customer_id"
].tolist()

customer_signup_lookup = (
    customers
    .set_index("customer_id")["signup_date"]
    .to_dict()
)

for i in range(1, NUM_ORDERS + 1):

    customer_id = np.random.choice(
        customer_ids
    )

    customer_signup_date = (
        customer_signup_lookup[
            customer_id
        ]
    )

    order_start_date = max(
        customer_signup_date,
        PROJECT_START_DATE
    )

    order_date = pd.Timestamp(
        fake.date_between(
            start_date=order_start_date.to_pydatetime(),
            end_date=PROJECT_END_DATE.to_pydatetime()
        )
    )

    order_status = np.random.choice(
        [
            "Completed",
            "Cancelled",
            "Pending"
        ],
        p=[
            0.92,
            0.05,
            0.03
        ]
    )

    if order_status == "Completed":

        shipping_date = (
            order_date
            + pd.Timedelta(
                days=int(
                    np.random.randint(
                        1,
                        8
                    )
                )
            )
        )

    else:

        shipping_date = pd.NaT

    shipping_cost = round(
        np.random.uniform(
            40,
            250
        ),
        2
    )

    orders_rows.append({

        "order_id":
            f"ORD{i:07d}",

        "customer_id":
            customer_id,

        "order_date":
            order_date,

        "shipping_date":
            shipping_date,

        "order_status":
            order_status,

        "shipping_cost":
            shipping_cost
    })


orders = pd.DataFrame(orders_rows)

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

orders["shipping_date"] = pd.to_datetime(
    orders["shipping_date"]
)


# ==================================================
# ORDER ITEMS DATA
# ==================================================

order_items_rows = []

order_ids = orders[
    "order_id"
].tolist()

product_lookup = (
    products
    .set_index("product_id")
    .to_dict("index")
)

order_date_lookup = (
    orders
    .set_index("order_id")["order_date"]
    .to_dict()
)

order_item_id = 1

for order_id in order_ids:

    order_date = order_date_lookup[
        order_id
    ]

    num_items = np.random.choice(
        [
            1,
            2,
            3,
            4
        ],
        p=[
            0.45,
            0.30,
            0.17,
            0.08
        ]
    )

    # --------------------------------------------------
    # IMPORTANT:
    # Only products already launched on the order date
    # are eligible for purchase.
    # --------------------------------------------------

    eligible_products = products[
        products["launch_date"] <= order_date
    ]["product_id"].to_numpy()

    # Safety check
    if len(eligible_products) == 0:

        raise ValueError(
            f"No products available for order "
            f"{order_id} on {order_date.date()}."
        )

    # Prevent sampling more products than are available.
    sample_size = min(
        num_items,
        len(eligible_products)
    )

    selected_products = np.random.choice(
        eligible_products,
        size=sample_size,
        replace=False
    )

    for product_id in selected_products:

        product = product_lookup[
            product_id
        ]

        quantity = np.random.choice(
            [
                1,
                2,
                3,
                4,
                5
            ],
            p=[
                0.55,
                0.25,
                0.12,
                0.05,
                0.03
            ]
        )

        unit_price = product[
            "standard_price"
        ]

        discount_pct = np.random.choice(
            [
                0,
                0.05,
                0.10,
                0.15,
                0.20,
                0.30
            ],
            p=[
                0.30,
                0.20,
                0.25,
                0.12,
                0.08,
                0.05
            ]
        )

        cost_per_unit = product[
            "standard_cost"
        ]

        order_items_rows.append({

            "order_item_id":
                f"ITEM{order_item_id:08d}",

            "order_id":
                order_id,

            "product_id":
                product_id,

            "quantity":
                quantity,

            "unit_price":
                unit_price,

            "discount_pct":
                discount_pct,

            "cost_per_unit":
                cost_per_unit
        })

        order_item_id += 1


order_items = pd.DataFrame(
    order_items_rows
)


# ==================================================
# PAYMENT DATA
# ==================================================

payments_rows = []

payment_methods = [
    "UPI",
    "Credit Card",
    "Debit Card",
    "Net Banking",
    "Cash on Delivery"
]

completed_orders = orders[
    orders["order_status"] == "Completed"
].copy()

completed_order_ids = (
    completed_orders["order_id"]
    .tolist()
)


# ==================================================
# REVENUE PER ORDER
# ==================================================

order_items["line_revenue"] = (
    order_items["quantity"]
    * order_items["unit_price"]
    * (
        1
        - order_items["discount_pct"]
    )
)

order_subtotals = (
    order_items
    .groupby("order_id")["line_revenue"]
    .sum()
)

shipping_lookup = (
    orders
    .set_index("order_id")["shipping_cost"]
    .to_dict()
)

order_date_lookup = (
    orders
    .set_index("order_id")["order_date"]
    .to_dict()
)

payment_id = 1

for order_id in completed_order_ids:

    subtotal = order_subtotals[
        order_id
    ]

    shipping_cost = shipping_lookup[
        order_id
    ]

    payment_amount = round(
        subtotal
        + shipping_cost,
        2
    )

    payment_method = np.random.choice(
        payment_methods,
        p=[
            0.40,
            0.22,
            0.15,
            0.08,
            0.15
        ]
    )

    payment_date = order_date_lookup[
        order_id
    ]

    payments_rows.append({

        "payment_id":
            f"PAY{payment_id:07d}",

        "order_id":
            order_id,

        "payment_date":
            payment_date,

        "payment_method":
            payment_method,

        "payment_status":
            "Successful",

        "payment_amount":
            payment_amount
    })

    payment_id += 1


payments = pd.DataFrame(
    payments_rows
)

payments["payment_date"] = pd.to_datetime(
    payments["payment_date"]
)


# ==================================================
# REMOVE TEMPORARY CALCULATION COLUMN
# ==================================================

order_items = order_items.drop(
    columns=["line_revenue"]
)


# ==================================================
# FINAL DATE NORMALIZATION
# ==================================================

customers["signup_date"] = pd.to_datetime(
    customers["signup_date"]
)

products["launch_date"] = pd.to_datetime(
    products["launch_date"]
)

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)

orders["shipping_date"] = pd.to_datetime(
    orders["shipping_date"]
)

payments["payment_date"] = pd.to_datetime(
    payments["payment_date"]
)


# ==================================================
# VALIDATION
# ==================================================

print()
print("=" * 60)
print("RUNNING INTERNAL VALIDATION")
print("=" * 60)


# ==================================================
# CUSTOMER VALIDATION
# ==================================================

assert len(customers) == NUM_CUSTOMERS

assert customers[
    "customer_id"
].is_unique

assert customers[
    "signup_date"
].between(
    PROJECT_START_DATE,
    PROJECT_END_DATE
).all()


# ==================================================
# PRODUCT VALIDATION
# ==================================================

assert len(products) == NUM_PRODUCTS

assert products[
    "product_id"
].is_unique

assert (
    products["standard_price"]
    >
    products["standard_cost"]
).all()

assert products[
    "launch_date"
].le(
    PROJECT_END_DATE
).all()


# ==================================================
# ORDER VALIDATION
# ==================================================

assert len(orders) == NUM_ORDERS

assert orders[
    "order_id"
].is_unique

assert orders[
    "customer_id"
].isin(
    customers["customer_id"]
).all()

assert orders[
    "order_date"
].between(
    PROJECT_START_DATE,
    PROJECT_END_DATE
).all()


# ==================================================
# CUSTOMER SIGNUP VS ORDER DATE
# ==================================================

order_customer_check = orders.merge(
    customers[
        [
            "customer_id",
            "signup_date"
        ]
    ],
    on="customer_id",
    how="left"
)

assert (
    order_customer_check["order_date"]
    >=
    order_customer_check["signup_date"]
).all()


# ==================================================
# SHIPPING VALIDATION
# ==================================================

completed_shipping_check = orders[
    orders["shipping_date"].notna()
]

assert (
    completed_shipping_check["shipping_date"]
    >=
    completed_shipping_check["order_date"]
).all()


# ==================================================
# ORDER ITEM VALIDATION
# ==================================================

assert order_items[
    "order_id"
].isin(
    orders["order_id"]
).all()

assert order_items[
    "product_id"
].isin(
    products["product_id"]
).all()

assert order_items[
    "quantity"
].gt(0).all()

assert order_items[
    "unit_price"
].gt(0).all()

assert order_items[
    "cost_per_unit"
].gt(0).all()


# ==================================================
# PRODUCT LAUNCH VS ORDER DATE
# ==================================================

order_item_launch_check = (
    order_items
    .merge(
        orders[
            [
                "order_id",
                "order_date"
            ]
        ],
        on="order_id",
        how="left"
    )
    .merge(
        products[
            [
                "product_id",
                "launch_date"
            ]
        ],
        on="product_id",
        how="left"
    )
)

assert (
    order_item_launch_check["order_date"]
    >=
    order_item_launch_check["launch_date"]
).all()


# ==================================================
# PAYMENT VALIDATION
# ==================================================

assert payments[
    "order_id"
].isin(
    orders["order_id"]
).all()

assert payments[
    "payment_amount"
].gt(0).all()

assert payments[
    "payment_date"
].between(
    PROJECT_START_DATE,
    PROJECT_END_DATE
).all()


# ==================================================
# EVERY COMPLETED ORDER MUST HAVE A PAYMENT
# ==================================================

completed_order_set = set(
    completed_orders["order_id"]
)

payment_order_set = set(
    payments["order_id"]
)

assert completed_order_set == payment_order_set


# ==================================================
# PAYMENT RECONCILIATION
# ==================================================

payment_reconciliation = payments.merge(
    order_subtotals.reset_index(
        name="subtotal"
    ),
    on="order_id",
    how="left"
)

payment_reconciliation[
    "expected_payment"
] = (
    payment_reconciliation["subtotal"]
    +
    payment_reconciliation["order_id"].map(
        shipping_lookup
    )
)

assert np.allclose(
    payment_reconciliation[
        "payment_amount"
    ],
    payment_reconciliation[
        "expected_payment"
    ],
    atol=0.01
)


# ==================================================
# FINAL VALIDATION MESSAGE
# ==================================================

print(
    "All internal validations passed."
)


# ==================================================
# EXPORT DATA
# ==================================================

customers.to_csv(
    DATA_DIR / "customers.csv",
    index=False,
    date_format="%Y-%m-%d"
)

products.to_csv(
    DATA_DIR / "products.csv",
    index=False,
    date_format="%Y-%m-%d"
)

orders.to_csv(
    DATA_DIR / "orders.csv",
    index=False,
    date_format="%Y-%m-%d"
)

order_items.to_csv(
    DATA_DIR / "order_items.csv",
    index=False
)

payments.to_csv(
    DATA_DIR / "payments.csv",
    index=False,
    date_format="%Y-%m-%d"
)


# ==================================================
# RESULTS
# ==================================================

print()
print("=" * 60)
print("GENERATION SUMMARY")
print("=" * 60)

print(
    f"Customers generated : "
    f"{len(customers):,}"
)

print(
    f"Products generated  : "
    f"{len(products):,}"
)

print(
    f"Orders generated    : "
    f"{len(orders):,}"
)

print(
    f"Order items         : "
    f"{len(order_items):,}"
)

print(
    f"Payments generated  : "
    f"{len(payments):,}"
)


print()
print("DATE RANGES")

print(
    f"Customer signup : "
    f"{customers['signup_date'].min().date()} "
    f"to "
    f"{customers['signup_date'].max().date()}"
)

print(
    f"Product launch  : "
    f"{products['launch_date'].min().date()} "
    f"to "
    f"{products['launch_date'].max().date()}"
)

print(
    f"Orders          : "
    f"{orders['order_date'].min().date()} "
    f"to "
    f"{orders['order_date'].max().date()}"
)

print(
    f"Payments        : "
    f"{payments['payment_date'].min().date()} "
    f"to "
    f"{payments['payment_date'].max().date()}"
)


print()
print("PAYMENT DATE SAMPLE")

print(
    payments[
        [
            "payment_id",
            "order_id",
            "payment_date"
        ]
    ]
    .head(5)
    .to_string(index=False)
)


print()
print("=" * 60)
print("NEXORA ANALYTICS DATA GENERATION COMPLETED")
print("=" * 60)