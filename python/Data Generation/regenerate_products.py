# REGENERATE PRODUCTS DATASET

import pandas as pd
import numpy as np
import random
from pathlib import Path

# a. SETTINGS

input_path = Path("data/products.csv")
output_path = Path("data/products.csv")
backup_path = Path("data/products_backup.csv")

random.seed(42)
np.random.seed(42)

# b. LOAD EXISTING PRODUCT DATA

products = pd.read_csv(input_path)

required_columns = [
    "product_id",
    "product_name",
    "category",
    "subcategory",
    "brand",
    "standard_cost",
    "standard_price",
    "launch_date"
]

if list(products.columns) != required_columns:
    raise ValueError(
        f"Unexpected columns found.\n"
        f"Expected: {required_columns}\n"
        f"Found: {list(products.columns)}"
    )

if len(products) != 500:
    raise ValueError(
        f"Expected 500 products, but found {len(products)}."
    )

# c. BACKUP ORIGINAL FILE

products.to_csv(backup_path, index=False)

# d. PRODUCT CATALOGUE

catalogue = {
    "Electronics": {
        "Smartphones": {
            "brands": ["Nexora", "NovaTech", "Zenith", "Orbit"],
            "names": [
                "X12 Pro", "X12 Ultra", "Nova One", "Nova Max",
                "Pulse Pro", "Orbit X5", "Zenith S1", "Edge Pro"
            ],
            "price": (15000, 80000)
        },
        "Laptops": {
            "brands": ["Nexora", "ByteCore", "Zenith", "NovaTech"],
            "names": [
                "ProBook 14", "UltraBook 15", "CoreBook X",
                "FlexBook Pro", "EdgeBook 14", "PowerBook X"
            ],
            "price": (30000, 120000)
        },
        "Audio": {
            "brands": ["SonicBeat", "Nexora Audio", "PulseSound", "AudioMax"],
            "names": [
                "AirBeat Pro", "BassMax 500", "SoundWave X",
                "Pulse ANC", "Studio Pro", "SoundCore Max"
            ],
            "price": (1500, 30000)
        },
        "Accessories": {
            "brands": ["Nexora", "TechGear", "Voltix", "NovaTech"],
            "names": [
                "FastCharge 65W", "PowerBank Pro", "Type-C Hub",
                "Wireless Charger", "Smart Cable", "PowerDock"
            ],
            "price": (300, 10000)
        }
    },

    "Home & Kitchen": {
        "Appliances": {
            "brands": ["HomeCraft", "KitchenPro", "NovaHome", "EverHome"],
            "names": [
                "Air Fryer", "Mixer Grinder", "Electric Kettle",
                "Rice Cooker", "Induction Cooktop", "OTG Oven"
            ],
            "price": (1500, 25000)
        },
        "Cookware": {
            "brands": ["CookMaster", "HomeCraft", "ChefPro", "EverHome"],
            "names": [
                "Non-Stick Cookware Set", "Pressure Cooker",
                "Granite Fry Pan", "Stainless Steel Set",
                "Ceramic Cookware Set"
            ],
            "price": (800, 12000)
        },
        "Furniture": {
            "brands": ["UrbanHome", "HomeCraft", "ComfortLiving", "CasaNova"],
            "names": [
                "Ergo Office Chair", "Modern Study Table",
                "Comfort Recliner", "Storage Cabinet",
                "Wooden Bookshelf", "Dining Chair Set"
            ],
            "price": (3000, 45000)
        },
        "Home Decor": {
            "brands": ["CasaNova", "UrbanHome", "DecorNest", "EverHome"],
            "names": [
                "Modern Wall Clock", "Decorative Lamp",
                "Premium Curtain Set", "Wall Art Set",
                "Decorative Vase", "LED Table Lamp"
            ],
            "price": (300, 10000)
        }
    },

    "Fashion": {
        "Mens Clothing": {
            "brands": ["UrbanEdge", "StyleCore", "TrendWear", "ModeX"],
            "names": [
                "Classic Oxford Shirt", "Slim Fit Jeans",
                "Premium Polo", "Casual Linen Shirt",
                "Regular Fit Trousers", "Cotton Casual Shirt"
            ],
            "price": (500, 5000)
        },
        "Womens Clothing": {
            "brands": ["AuraStyle", "UrbanMuse", "TrendWear", "StyleCore"],
            "names": [
                "Premium Kurti", "Floral Dress", "Casual Top",
                "Designer Saree", "Straight Fit Jeans", "Linen Dress"
            ],
            "price": (600, 7000)
        },
        "Footwear": {
            "brands": ["StepPro", "UrbanStep", "WalkFit", "SoleX"],
            "names": [
                "Running Shoes", "Casual Sneakers",
                "Classic Loafers", "Walking Shoes",
                "Sports Shoes", "Comfort Sandals"
            ],
            "price": (700, 10000)
        },
        "Bags": {
            "brands": ["UrbanCarry", "StyleBag", "TrendPack", "ModeCarry"],
            "names": [
                "Laptop Backpack", "Travel Backpack",
                "Leather Handbag", "Casual Sling Bag",
                "Office Tote", "Travel Duffel"
            ],
            "price": (500, 12000)
        }
    },

    "Beauty & Personal Care": {
        "Skincare": {
            "brands": ["GlowPure", "DermaCare", "SkinAura", "PureGlow"],
            "names": [
                "Vitamin C Serum", "Hydrating Face Cream",
                "Daily Sunscreen SPF 50", "Aloe Vera Gel",
                "Night Repair Serum", "Face Cleanser"
            ],
            "price": (250, 3000)
        },
        "Haircare": {
            "brands": ["HairGlow", "SilkCare", "PureHair", "GlowCare"],
            "names": [
                "Anti-Hairfall Shampoo", "Hair Repair Serum",
                "Nourishing Conditioner", "Scalp Care Oil",
                "Keratin Hair Mask", "Daily Shampoo"
            ],
            "price": (200, 2500)
        },
        "Fragrance": {
            "brands": ["AromaLux", "ScentAura", "EssencePro", "AromaHouse"],
            "names": [
                "Eau De Parfum", "Premium Body Mist",
                "Classic Eau De Toilette", "Luxury Fragrance",
                "Fresh Citrus Perfume", "Woody Oud Perfume"
            ],
            "price": (500, 8000)
        },
        "Personal Care": {
            "brands": ["CarePlus", "PureCare", "DailyFresh", "WellCare"],
            "names": [
                "Electric Trimmer", "Body Wash",
                "Premium Grooming Kit", "Face Wash",
                "Oral Care Kit", "Personal Grooming Set"
            ],
            "price": (200, 6000)
        }
    },

    "Sports & Fitness": {
        "Fitness Equipment": {
            "brands": ["PowerCore", "FitMax", "ProFit", "ActiveGear"],
            "names": [
                "Adjustable Dumbbell", "Resistance Band Set",
                "Yoga Mat Pro", "Kettlebell Set",
                "Exercise Bench", "Ab Roller"
            ],
            "price": (500, 20000)
        },
        "Sportswear": {
            "brands": ["ActiveWear", "FitStyle", "SportX", "MovePro"],
            "names": [
                "Performance T-Shirt", "Running Shorts",
                "Training Tracksuit", "Compression Tights",
                "Sports Jacket", "Training Jersey"
            ],
            "price": (500, 6000)
        },
        "Outdoor": {
            "brands": ["TrailPro", "AdventureX", "OutdoorMax", "WildGear"],
            "names": [
                "Camping Tent", "Hiking Backpack",
                "Outdoor Sleeping Bag", "Camping Chair",
                "Trekking Pole Set", "Travel Hammock"
            ],
            "price": (1000, 18000)
        },
        "Sports Accessories": {
            "brands": ["SportX", "ActiveGear", "ProFit", "GameCore"],
            "names": [
                "Football", "Cricket Bat",
                "Badminton Racket", "Tennis Racket",
                "Training Gloves", "Sports Water Bottle"
            ],
            "price": (300, 10000)
        }
    },

    "Books & Stationery": {
        "Books": {
            "brands": ["InsightPress", "KnowledgeHouse", "LearnWell", "BookCraft"],
            "names": [
                "Data Science with Python", "SQL for Analytics",
                "Power BI Mastery", "Business Analytics Guide",
                "Machine Learning Fundamentals", "Advanced Excel Guide"
            ],
            "price": (250, 2500)
        },
        "Office Supplies": {
            "brands": ["OfficePro", "WriteRight", "DeskMate", "PaperPlus"],
            "names": [
                "Premium Notebook", "Executive Diary",
                "Office Organizer", "Document Folder",
                "Desk Organizer", "Premium Pen Set"
            ],
            "price": (100, 1500)
        },
        "School Supplies": {
            "brands": ["EduMax", "StudyPro", "WriteRight", "LearnKit"],
            "names": [
                "School Backpack", "Geometry Box",
                "Student Notebook Set", "Color Pencil Set",
                "Study Planner", "Writing Kit"
            ],
            "price": (100, 2500)
        },
        "Art & Craft": {
            "brands": ["ArtPro", "CreativeKit", "ColorCraft", "ArtNest"],
            "names": [
                "Watercolor Set", "Acrylic Paint Set",
                "Professional Sketch Kit", "Canvas Painting Set",
                "Craft Paper Kit", "Artist Brush Set"
            ],
            "price": (150, 5000)
        }
    }
}

# e. CATEGORY ALLOCATION

categories = list(catalogue.keys())

category_distribution = [
    "Electronics",
    "Electronics",
    "Electronics",
    "Home & Kitchen",
    "Home & Kitchen",
    "Fashion",
    "Fashion",
    "Beauty & Personal Care",
    "Sports & Fitness",
    "Books & Stationery"
]

assigned_categories = []

for category in category_distribution:
    assigned_categories.extend([category] * 50)

random.shuffle(assigned_categories)

if len(assigned_categories) != 500:
    raise ValueError("Category allocation did not create exactly 500 products.")

# f. GENERATE PRODUCTS

new_rows = []

for i, row in products.iterrows():

    product_id = row["product_id"]
    launch_date = row["launch_date"]

    category = assigned_categories[i]

    subcategories = list(catalogue[category].keys())
    subcategory = random.choice(subcategories)

    details = catalogue[category][subcategory]

    brand = random.choice(details["brands"])
    product_base_name = random.choice(details["names"])

    # Generate a product-specific model or edition
    model_number = random.randint(100, 999)

    product_name = f"{product_base_name} {model_number}"

    min_price, max_price = details["price"]

    standard_price = round(
        random.uniform(min_price, max_price),
        2
    )

    cost_percentage = random.uniform(0.55, 0.78)

    standard_cost = round(
        standard_price * cost_percentage,
        2
    )

    if standard_cost >= standard_price:
        standard_cost = round(
            standard_price * 0.65,
            2
        )

    new_rows.append({
        "product_id": product_id,
        "product_name": product_name,
        "category": category,
        "subcategory": subcategory,
        "brand": brand,
        "standard_cost": standard_cost,
        "standard_price": standard_price,
        "launch_date": launch_date
    })

# g. CREATE DATAFRAME

new_products = pd.DataFrame(new_rows)

# h. VALIDATION

expected_ids = [
    f"PROD{i:04d}"
    for i in range(1, 501)
]

actual_ids = new_products["product_id"].tolist()

if actual_ids != expected_ids:
    raise ValueError("Product IDs were changed or reordered incorrectly.")

if new_products["product_id"].duplicated().any():
    raise ValueError("Duplicate product IDs detected.")

if len(new_products) != 500:
    raise ValueError("Product count is not 500.")

if new_products["category"].nunique() < 4:
    raise ValueError("Not enough product categories.")

if new_products["subcategory"].nunique() < 10:
    raise ValueError("Not enough product subcategories.")

if new_products["brand"].nunique() < 10:
    raise ValueError("Not enough brands.")

if (new_products["standard_price"] <= 0).any():
    raise ValueError("Invalid standard price detected.")

if (new_products["standard_cost"] <= 0).any():
    raise ValueError("Invalid standard cost detected.")

if (
    new_products["standard_cost"]
    >= new_products["standard_price"]
).any():
    raise ValueError("Some products have cost greater than selling price.")

# i. SAVE

new_products.to_csv(
    output_path,
    index=False
)

# j. DISPLAY RESULTS

print("\nProduct dataset regenerated successfully.")

print("\nShape:")
print(new_products.shape)

print("\nCategories:")
print(new_products["category"].value_counts())

print("\nSubcategories:")
print(new_products["subcategory"].value_counts())

print("\nBrands:")
print(new_products["brand"].value_counts().head(20))

print("\nPrice summary:")
print(
    new_products[
        ["standard_cost", "standard_price"]
    ].describe()
)

print("\nSample products:")
print(
    new_products.head(15).to_string(index=False)
)

print(f"\nOriginal backup:")
print(backup_path)

print(f"\nUpdated product file:")

print(output_path)