import os
import re
import pandas as pd
import pyodbc
import matplotlib.pyplot as plt
from config import CONNECTION_STRING

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
VISUALS_DIR = os.path.join(BASE_DIR, "visuals")

os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(VISUALS_DIR, exist_ok=True)


STOPWORDS = {
    "mg", "mcg", "ml", "g", "tablet", "tablets", "capsule", "capsules",
    "syrup", "cream", "gel", "drops", "spray", "inhaler", "injection",
    "solution", "pen", "kit", "plus", "extra", "care", "relief",
    "protect", "repair", "max", "stop", "clear", "hydra", "anti",
    "baby", "kids", "infant", "multi", "fever"
}

ALIASES = {
    "paracetamol": ["acetaminophen"],
    "salbutamol": ["albuterol"],
    "anti acid": ["antacid"],
    "antiacid": ["antacid"],
    "glucose": ["dextrose", "blood glucose"],
    "flu relief": ["influenza"],
    "coldmax": ["cold"],
    "coughstop": ["cough"],
    "throat": ["throat"],
    "omega": ["omega"],
    "vitamin": ["vitamin"],
    "insulin": ["insulin"],
    "metformin": ["metformin"],
    "amoxicillin": ["amoxicillin"],
    "azithromycin": ["azithromycin"],
    "ciprofloxacin": ["ciprofloxacin"],
    "doxycycline": ["doxycycline"],
    "cef": ["cefixime"],
    "aspirin": ["aspirin"],
    "ibuprofen": ["ibuprofen"],
    "naproxen": ["naproxen"],
    "diclofenac": ["diclofenac"],
    "atorvastatin": ["atorvastatin"],
    "amlodipine": ["amlodipine"],
    "losartan": ["losartan"],
    "omeprazole": ["omeprazole"]
}


def read_query(query):
    connection = pyodbc.connect(CONNECTION_STRING)
    df = pd.read_sql_query(query, connection)
    connection.close()
    return df


def normalize_text(text):
    if pd.isna(text):
        return ""

    text = str(text).lower()
    text = re.sub(r"#\d+", " ", text)
    text = re.sub(r"\d+(\.\d+)?", " ", text)
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def tokenize(text):
    text = normalize_text(text)
    words = text.split()

    clean_words = []

    for word in words:
        if len(word) <= 2:
            continue

        if word in STOPWORDS:
            continue

        clean_words.append(word)

    return clean_words


def build_product_terms(product_name):
    tokens = tokenize(product_name)

    terms = set(tokens)

    normalized_product = normalize_text(product_name)

    for key, alias_list in ALIASES.items():
        if key in normalized_product:
            for alias in alias_list:
                terms.add(alias)

    return terms


def calculate_match_score(product_terms, fda_text):
    if not product_terms:
        return 0, "No Match"

    fda_text_normalized = normalize_text(fda_text)
    fda_tokens = set(tokenize(fda_text_normalized))

    direct_matches = []

    for term in product_terms:
        if len(term) >= 4 and term in fda_text_normalized:
            direct_matches.append(term)

    if direct_matches:
        return 0.95, "Direct Name Match"

    overlap = product_terms.intersection(fda_tokens)

    if len(product_terms) == 0:
        return 0, "No Match"

    score = len(overlap) / len(product_terms)

    if score >= 0.70:
        return score, "Token Overlap Match"

    return score, "Weak / No Match"


def create_business_recommendation(row):
    status = str(row.get("Status", "")).lower()
    shortage_reason = str(row.get("ShortageReason", "")).lower()

    if "current" in status or "shortage" in status:
        return "Monitor immediately: this product appears connected to a real FDA shortage record."

    if "discontinued" in status:
        return "Review alternatives: FDA data suggests possible discontinuation-related risk."

    if "demand" in shortage_reason:
        return "Review demand planning: FDA reason suggests demand-related shortage pressure."

    if "manufacturing" in shortage_reason or "delay" in shortage_reason:
        return "Review supplier reliability: FDA reason suggests manufacturing or supply delay issues."

    return "Review product manually: FDA shortage record found, but business action requires validation."


def load_products():
    query = """
    SELECT
        p.ProductID,
        p.ProductName,
        c.CategoryName,
        sp.SupplierName
    FROM Products p
    JOIN Categories c
        ON p.CategoryID = c.CategoryID
    JOIN Suppliers sp
        ON p.SupplierID = sp.SupplierID;
    """

    return read_query(query)


def load_fda_shortages():
    query = """
    SELECT
        FDARecordID,
        GenericName,
        ProprietaryName,
        CompanyName,
        Status,
        ShortageReason,
        TherapeuticCategory,
        DosageForm
    FROM FdaDrugShortages;
    """

    return read_query(query)


def find_matches(products_df, fda_df):
    print("Matching internal products with real FDA shortage records...")

    matches = []

    fda_records = []

    for _, fda_row in fda_df.iterrows():
        fda_text = " ".join([
            str(fda_row.get("GenericName", "")),
            str(fda_row.get("ProprietaryName", "")),
            str(fda_row.get("TherapeuticCategory", "")),
            str(fda_row.get("DosageForm", "")),
        ])

        fda_records.append((fda_row, fda_text))

    for index, product_row in products_df.iterrows():
        product_name = product_row["ProductName"]
        product_terms = build_product_terms(product_name)

        best_matches = []

        for fda_row, fda_text in fda_records:
            score, match_type = calculate_match_score(product_terms, fda_text)

            if score >= 0.70:
                best_matches.append((score, match_type, fda_row))

        best_matches = sorted(best_matches, key=lambda item: item[0], reverse=True)[:3]

        for score, match_type, fda_row in best_matches:
            match_record = {
                "ProductID": product_row["ProductID"],
                "ProductName": product_row["ProductName"],
                "CategoryName": product_row["CategoryName"],
                "SupplierName": product_row["SupplierName"],
                "FDARecordID": fda_row["FDARecordID"],
                "GenericName": fda_row["GenericName"],
                "ProprietaryName": fda_row["ProprietaryName"],
                "CompanyName": fda_row["CompanyName"],
                "Status": fda_row["Status"],
                "ShortageReason": fda_row["ShortageReason"],
                "TherapeuticCategory": fda_row["TherapeuticCategory"],
                "DosageForm": fda_row["DosageForm"],
                "MatchScore": round(score, 2),
                "MatchType": match_type,
            }

            match_record["BusinessRecommendation"] = create_business_recommendation(match_record)

            matches.append(match_record)

        if (index + 1) % 250 == 0:
            print("Products processed:", index + 1)

    matches_df = pd.DataFrame(matches)

    return matches_df


def clean_sql_value(value, max_length=3900):
    if pd.isna(value):
        return None

    value = str(value).strip()

    if value.lower() in ["nan", "none", "null", ""]:
        return None

    return value[:max_length]


def save_matches_to_sql(matches_df):
    print("\nSaving matches into SQL Server...")

    connection = pyodbc.connect(CONNECTION_STRING)
    cursor = connection.cursor()

    try:
        cursor.execute("DELETE FROM ProductFdaShortageMatches")
        connection.commit()

        insert_query = """
        INSERT INTO ProductFdaShortageMatches
        (
            ProductID,
            ProductName,
            CategoryName,
            SupplierName,
            FDARecordID,
            GenericName,
            ProprietaryName,
            CompanyName,
            Status,
            ShortageReason,
            TherapeuticCategory,
            DosageForm,
            MatchScore,
            MatchType,
            BusinessRecommendation
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        inserted_rows = 0

        for _, row in matches_df.iterrows():
            cursor.execute(
                insert_query,
                int(row["ProductID"]),
                clean_sql_value(row["ProductName"]),
                clean_sql_value(row["CategoryName"]),
                clean_sql_value(row["SupplierName"]),
                int(row["FDARecordID"]),
                clean_sql_value(row["GenericName"]),
                clean_sql_value(row["ProprietaryName"]),
                clean_sql_value(row["CompanyName"]),
                clean_sql_value(row["Status"]),
                clean_sql_value(row["ShortageReason"]),
                clean_sql_value(row["TherapeuticCategory"]),
                clean_sql_value(row["DosageForm"]),
                float(row["MatchScore"]),
                clean_sql_value(row["MatchType"], 100),
                clean_sql_value(row["BusinessRecommendation"]),
            )

            inserted_rows += 1

            if inserted_rows % 500 == 0:
                connection.commit()
                print("Inserted matches:", inserted_rows)

        connection.commit()

        print("Matches saved into SQL Server:", inserted_rows)

    except Exception as error:
        connection.rollback()
        print("Something went wrong while saving matches.")
        print(error)

    finally:
        cursor.close()
        connection.close()
        print("SQL connection closed.")


def save_reports(matches_df):
    report_csv_path = os.path.join(REPORTS_DIR, "products_matched_to_fda_shortages.csv")
    matches_df.to_csv(report_csv_path, index=False)

    print("Saved: reports/products_matched_to_fda_shortages.csv")

    summary_path = os.path.join(REPORTS_DIR, "real_shortage_risk_summary.md")

    total_matches = len(matches_df)
    unique_products = matches_df["ProductID"].nunique() if not matches_df.empty else 0
    unique_fda_records = matches_df["FDARecordID"].nunique() if not matches_df.empty else 0

    with open(summary_path, "w", encoding="utf-8") as report:
        report.write("# Real FDA Shortage Matching Summary\n\n")

        report.write("## Objective\n\n")
        report.write(
            "This report compares internal pharmaceutical products with real FDA drug shortage records "
            "to identify products that may require business attention.\n\n"
        )

        report.write("## Summary\n\n")
        report.write(f"- Total product-FDA matches: {total_matches}\n")
        report.write(f"- Unique internal products matched: {unique_products}\n")
        report.write(f"- Unique FDA shortage records matched: {unique_fda_records}\n\n")

        report.write("## Business Value\n\n")
        report.write(
            "This matching layer supports decision-making by connecting internal inventory and sales data "
            "with real-world shortage signals from FDA shortage records.\n\n"
        )

        report.write("## Recommended Business Actions\n\n")
        report.write("1. Review products matched with current FDA shortage records.\n")
        report.write("2. Prioritize stock monitoring for matched high-demand products.\n")
        report.write("3. Check supplier reliability for products connected to shortage reasons.\n")
        report.write("4. Use FDA shortage signals as an external risk layer in BI reporting.\n")

    print("Saved: reports/real_shortage_risk_summary.md")


def save_chart(matches_df):
    if matches_df.empty:
        print("No matches found. Chart skipped.")
        return

    status_counts = matches_df["Status"].fillna("Unknown").value_counts().head(10)

    plt.figure(figsize=(10, 6))
    plt.barh(status_counts.index, status_counts.values)
    plt.title("FDA Shortage Match Status Distribution")
    plt.xlabel("Number of Matches")
    plt.ylabel("FDA Status")
    plt.gca().invert_yaxis()
    plt.tight_layout()

    chart_path = os.path.join(VISUALS_DIR, "fda_shortage_match_status_distribution.png")
    plt.savefig(chart_path)
    plt.close()

    print("Saved: visuals/fda_shortage_match_status_distribution.png")


def main():
    print("\n======================================")
    print(" REAL FDA SHORTAGE MATCHING LAYER")
    print("======================================\n")

    products_df = load_products()
    fda_df = load_fda_shortages()

    print("Internal products:", len(products_df))
    print("FDA shortage records:", len(fda_df))

    if fda_df.empty:
        print("No FDA data found in SQL Server.")
        print("Run load_fda_csv_to_sql.py first.")
        return

    matches_df = find_matches(products_df, fda_df)

    print("\nMatching completed.")
    print("Total matches found:", len(matches_df))

    if matches_df.empty:
        print("No matches found. Try adjusting matching rules.")
        return

    save_matches_to_sql(matches_df)
    save_reports(matches_df)
    save_chart(matches_df)

    print("\nReal FDA shortage matching completed successfully.")


if __name__ == "__main__":
    main()