import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)


FILES = {
    "categories": "categories.csv",
    "suppliers": "suppliers.csv",
    "products": "products.csv",
    "sales": "sales.csv",
    "fda_drug_shortages": "fda_drug_shortages.csv"
}


def load_csv(file_name):
    file_path = os.path.join(RAW_DIR, file_name)

    if not os.path.exists(file_path):
        print(f"File not found: {file_name}")
        return None

    return pd.read_csv(file_path)


def clean_text_columns(df):
    text_columns = df.select_dtypes(include=["object"]).columns

    for column in text_columns:
        df[column] = df[column].astype(str).str.strip()
        df[column] = df[column].replace(["nan", "None", "NULL", ""], pd.NA)

    return df


def clean_products(df):
    df = df.copy()

    df = clean_text_columns(df)
    df = df.drop_duplicates()

    numeric_columns = [
        "ProductID",
        "CategoryID",
        "SupplierID",
        "UnitPrice",
        "CostPrice",
        "StockQuantity",
        "ReorderLevel"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["ExpiryDate"] = pd.to_datetime(df["ExpiryDate"], errors="coerce")

    df = df[df["UnitPrice"] > 0]
    df = df[df["CostPrice"] > 0]
    df = df[df["StockQuantity"] >= 0]
    df = df[df["ReorderLevel"] >= 0]

    return df


def clean_sales(df):
    df = df.copy()

    df = clean_text_columns(df)
    df = df.drop_duplicates()

    numeric_columns = [
        "SaleID",
        "ProductID",
        "QuantitySold",
        "Discount"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["SaleDate"] = pd.to_datetime(df["SaleDate"], errors="coerce")

    df = df[df["QuantitySold"] > 0]
    df = df[(df["Discount"] >= 0) & (df["Discount"] <= 1)]

    return df


def clean_suppliers(df):
    df = df.copy()

    df = clean_text_columns(df)
    df = df.drop_duplicates()

    df["SupplierID"] = pd.to_numeric(df["SupplierID"], errors="coerce")
    df["AverageDelayDays"] = pd.to_numeric(df["AverageDelayDays"], errors="coerce")

    df = df[df["AverageDelayDays"] >= 0]

    return df


def clean_categories(df):
    df = df.copy()

    df = clean_text_columns(df)
    df = df.drop_duplicates()

    df["CategoryID"] = pd.to_numeric(df["CategoryID"], errors="coerce")

    return df


def clean_fda(df):
    df = df.copy()

    df = clean_text_columns(df)
    df = df.drop_duplicates()

    for column in df.columns:
        df[column] = df[column].astype("string")

    return df


def create_quality_summary(name, raw_df, cleaned_df):
    summary = {
        "Dataset": name,
        "RawRows": len(raw_df),
        "CleanedRows": len(cleaned_df),
        "RowsRemoved": len(raw_df) - len(cleaned_df),
        "RawColumns": len(raw_df.columns),
        "DuplicateRowsRaw": raw_df.duplicated().sum(),
        "MissingValuesRaw": raw_df.isna().sum().sum(),
        "MissingValuesCleaned": cleaned_df.isna().sum().sum()
    }

    return summary


def save_cleaned_file(df, file_name):
    output_path = os.path.join(PROCESSED_DIR, file_name)
    df.to_csv(output_path, index=False)
    print(f"Saved cleaned file: data/processed/{file_name}")


def main():
    print("\n======================================")
    print("       PHARMAIQ DATA CLEANING")
    print("======================================\n")

    summaries = []

    for dataset_name, file_name in FILES.items():
        raw_df = load_csv(file_name)

        if raw_df is None:
            continue

        print(f"Cleaning {file_name}...")

        if dataset_name == "categories":
            cleaned_df = clean_categories(raw_df)

        elif dataset_name == "suppliers":
            cleaned_df = clean_suppliers(raw_df)

        elif dataset_name == "products":
            cleaned_df = clean_products(raw_df)

        elif dataset_name == "sales":
            cleaned_df = clean_sales(raw_df)

        elif dataset_name == "fda_drug_shortages":
            cleaned_df = clean_fda(raw_df)

        else:
            cleaned_df = raw_df.copy()

        save_cleaned_file(cleaned_df, file_name)

        summary = create_quality_summary(dataset_name, raw_df, cleaned_df)
        summaries.append(summary)

        print(f"Raw rows: {summary['RawRows']}")
        print(f"Cleaned rows: {summary['CleanedRows']}")
        print(f"Rows removed: {summary['RowsRemoved']}")
        print()

    summary_df = pd.DataFrame(summaries)

    summary_path = os.path.join(REPORTS_DIR, "data_cleaning_summary.csv")
    summary_df.to_csv(summary_path, index=False)

    markdown_path = os.path.join(REPORTS_DIR, "data_cleaning_report.md")

    with open(markdown_path, "w", encoding="utf-8") as report:
        report.write("# PharmaIQ Data Cleaning Report\n\n")

        report.write("## Overview\n\n")
        report.write(
            "This report summarizes the data cleaning and validation process performed on the PharmaIQ datasets.\n\n"
        )

        report.write("## Cleaning Steps Applied\n\n")
        report.write("- Removed duplicate rows\n")
        report.write("- Trimmed extra spaces from text values\n")
        report.write("- Converted numeric columns to valid numeric types\n")
        report.write("- Converted date columns to valid date format\n")
        report.write("- Removed invalid product prices\n")
        report.write("- Removed invalid stock and reorder values\n")
        report.write("- Removed invalid sales quantities\n")
        report.write("- Validated discount values between 0 and 1\n")
        report.write("- Cleaned external FDA shortage text fields\n\n")

        report.write("## Dataset Summary\n\n")

        for _, row in summary_df.iterrows():
            report.write(f"### {row['Dataset']}\n\n")
            report.write(f"- Raw rows: {row['RawRows']}\n")
            report.write(f"- Cleaned rows: {row['CleanedRows']}\n")
            report.write(f"- Rows removed: {row['RowsRemoved']}\n")
            report.write(f"- Duplicate rows in raw data: {row['DuplicateRowsRaw']}\n")
            report.write(f"- Missing values in raw data: {row['MissingValuesRaw']}\n")
            report.write(f"- Missing values after cleaning: {row['MissingValuesCleaned']}\n\n")

    print("Saved: reports/data_cleaning_summary.csv")
    print("Saved: reports/data_cleaning_report.md")
    print("\nData cleaning completed successfully.")


if __name__ == "__main__":
    main()