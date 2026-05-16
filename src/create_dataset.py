import csv
import random
import os
from datetime import datetime, timedelta

random.seed(42)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

os.makedirs(RAW_DIR, exist_ok=True)

categories = [
    [1, "Pain Relief"],
    [2, "Antibiotics"],
    [3, "Vitamins"],
    [4, "Diabetes Care"],
    [5, "Heart Health"],
    [6, "Cold and Flu"],
    [7, "Skin Care"],
    [8, "Digestive Health"],
    [9, "Respiratory Care"],
    [10, "Eye Care"],
    [11, "Women Health"],
    [12, "Baby Care"]
]

suppliers = [
    [1, "MediSupply International", "Germany", 4],
    [2, "Global Pharma Distributors", "USA", 7],
    [3, "HealthBridge Suppliers", "Lebanon", 3],
    [4, "BioMed Exporters", "France", 10],
    [5, "Cedar Medical Supply", "Lebanon", 2],
    [6, "Eastern Pharma Logistics", "Turkey", 12],
    [7, "NovaCare Distribution", "Italy", 6],
    [8, "PrimeLife Medical", "UK", 8],
    [9, "MedLine Europe", "Spain", 5],
    [10, "CareSource Pharma", "UAE", 9],
    [11, "VitalCure Logistics", "India", 11],
    [12, "PharmaLink Global", "Canada", 4],
    [13, "Trusted Health Supply", "Jordan", 6],
    [14, "LifeMed Distribution", "Egypt", 13],
    [15, "AlphaCare Medical", "Switzerland", 3],
    [16, "Wellness Pharma Group", "Netherlands", 5],
    [17, "NextGen Pharma Supply", "Belgium", 8],
    [18, "SmartMed Importers", "Lebanon", 2],
    [19, "EuroHealth Distribution", "Austria", 7],
    [20, "SafeDose Logistics", "Turkey", 10]
]

category_product_roots = {
    1: ["Paracetamol", "Ibuprofen", "Aspirin", "Diclofenac", "Naproxen"],
    2: ["Amoxicillin", "Azithromycin", "Cefixime", "Ciprofloxacin", "Doxycycline"],
    3: ["Vitamin C", "Vitamin D3", "Multivitamin", "Zinc Plus", "Omega 3"],
    4: ["Metformin", "Insulin Pen", "Glucose Strips", "Gliclazide", "Diabetic Care Kit"],
    5: ["Atorvastatin", "Bisoprolol", "Amlodipine", "Losartan", "Cardio Protect"],
    6: ["ColdMax Syrup", "FluRelief", "Nasal Spray", "CoughStop", "Throat Relief"],
    7: ["AcneCare Gel", "Skin Repair Cream", "Antiseptic Solution", "HydraDerm", "Burn Relief"],
    8: ["Omeprazole", "Digestive Enzymes", "Anti-Acid", "Probiotic", "Stomach Relief"],
    9: ["Salbutamol", "Allergy Relief", "Asthma Inhaler", "BronchoClear", "Respira Plus"],
    10: ["Eye Drops", "VisionCare", "Dry Eye Gel", "OptiClean", "Anti-Redness Drops"],
    11: ["Iron Supplement", "Folic Acid", "Women Multi", "Hormone Balance", "Calcium Plus"],
    12: ["Baby Syrup", "Infant Drops", "Baby Cream", "Kids Vitamins", "Baby Fever Relief"]
}

dosage_forms = [
    "250mg",
    "500mg",
    "850mg",
    "1000mg",
    "20mg",
    "10mg",
    "5mg",
    "Syrup",
    "Cream",
    "Gel",
    "Drops",
    "Tablets",
    "Capsules",
    "Spray",
    "Inhaler"
]

regions = [
    "Beirut",
    "Mount Lebanon",
    "North Lebanon",
    "South Lebanon",
    "Bekaa",
    "Nabatieh"
]

customer_types = [
    "Pharmacy",
    "Hospital",
    "Clinic",
    "Online Order",
    "Medical Center"
]

products = []

PRODUCT_COUNT = 2000
SALES_COUNT = 50000

for product_id in range(1, PRODUCT_COUNT + 1):
    category_id = random.randint(1, len(categories))
    supplier_id = random.randint(1, len(suppliers))

    root_name = random.choice(category_product_roots[category_id])
    dosage = random.choice(dosage_forms)

    product_name = f"{root_name} {dosage} #{product_id}"

    base_cost_by_category = {
        1: (2.0, 12.0),
        2: (4.0, 25.0),
        3: (3.0, 18.0),
        4: (8.0, 55.0),
        5: (7.0, 40.0),
        6: (2.5, 16.0),
        7: (3.0, 22.0),
        8: (3.0, 20.0),
        9: (6.0, 50.0),
        10: (3.0, 25.0),
        11: (4.0, 30.0),
        12: (2.5, 18.0)
    }

    min_cost, max_cost = base_cost_by_category[category_id]

    cost_price = round(random.uniform(min_cost, max_cost), 2)
    unit_price = round(cost_price * random.uniform(1.25, 2.30), 2)

    demand_level = random.choice(["Low", "Medium", "High", "Critical"])

    if demand_level == "Low":
        stock_quantity = random.randint(120, 700)
        reorder_level = random.randint(30, 90)
    elif demand_level == "Medium":
        stock_quantity = random.randint(70, 500)
        reorder_level = random.randint(50, 130)
    elif demand_level == "High":
        stock_quantity = random.randint(30, 300)
        reorder_level = random.randint(80, 180)
    else:
        stock_quantity = random.randint(5, 180)
        reorder_level = random.randint(100, 220)

    expiry_bucket = random.choice(["Expired", "Near Expiry", "Normal", "Long Term"])

    if expiry_bucket == "Expired":
        expiry_days = random.randint(-120, -1)
    elif expiry_bucket == "Near Expiry":
        expiry_days = random.randint(1, 90)
    elif expiry_bucket == "Normal":
        expiry_days = random.randint(91, 365)
    else:
        expiry_days = random.randint(366, 900)

    expiry_date = datetime.today() + timedelta(days=expiry_days)
    expiry_date = expiry_date.strftime("%Y-%m-%d")

    products.append([
        product_id,
        product_name,
        category_id,
        supplier_id,
        unit_price,
        cost_price,
        stock_quantity,
        reorder_level,
        expiry_date
    ])

sales = []

product_weights = []

for product in products:
    stock_quantity = product[6]
    reorder_level = product[7]

    if stock_quantity <= reorder_level:
        weight = 8
    elif stock_quantity <= reorder_level * 2:
        weight = 5
    else:
        weight = 2

    product_weights.append(weight)

for sale_id in range(1, SALES_COUNT + 1):
    product = random.choices(products, weights=product_weights, k=1)[0]

    product_id = product[0]

    sale_date = datetime.today() - timedelta(days=random.randint(1, 730))
    sale_date = sale_date.strftime("%Y-%m-%d")

    quantity_sold = random.randint(1, 60)

    discount = random.choice([
        0,
        0,
        0,
        0.03,
        0.05,
        0.10,
        0.15,
        0.20
    ])

    customer_type = random.choice(customer_types)
    region = random.choice(regions)

    sales.append([
        sale_id,
        product_id,
        sale_date,
        quantity_sold,
        discount,
        customer_type,
        region
    ])


def write_csv(file_path, headers, rows):
    with open(file_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)


write_csv(
    os.path.join(RAW_DIR, "categories.csv"),
    ["CategoryID", "CategoryName"],
    categories
)

write_csv(
    os.path.join(RAW_DIR, "suppliers.csv"),
    ["SupplierID", "SupplierName", "Country", "AverageDelayDays"],
    suppliers
)

write_csv(
    os.path.join(RAW_DIR, "products.csv"),
    [
        "ProductID",
        "ProductName",
        "CategoryID",
        "SupplierID",
        "UnitPrice",
        "CostPrice",
        "StockQuantity",
        "ReorderLevel",
        "ExpiryDate"
    ],
    products
)

write_csv(
    os.path.join(RAW_DIR, "sales.csv"),
    [
        "SaleID",
        "ProductID",
        "SaleDate",
        "QuantitySold",
        "Discount",
        "CustomerType",
        "Region"
    ],
    sales
)

print("Large pharmaceutical dataset created successfully.")
print("Files saved inside data/raw/")
print(f"- categories.csv: {len(categories)} rows")
print(f"- suppliers.csv: {len(suppliers)} rows")
print(f"- products.csv: {len(products)} rows")
print(f"- sales.csv: {len(sales)} rows")