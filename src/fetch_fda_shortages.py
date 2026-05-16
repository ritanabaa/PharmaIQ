import os
import time
import requests
import pandas as pd
import pyodbc
from config import CONNECTION_STRING

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

FDA_API_URL = "https://api.fda.gov/drug/shortages.json"


def safe_join(value):
    if value is None:
        return None

    if isinstance(value, list):
        return ", ".join(str(item) for item in value)

    return str(value)


def fetch_fda_shortages(max_records=5000):
    print("\nFetching real FDA drug shortage data from openFDA...\n")

    all_records = []
    limit = 100
    skip = 0

    while skip < max_records:
        params = {
            "limit": limit,
            "skip": skip
        }

        response = requests.get(FDA_API_URL, params=params, timeout=30)

        if response.status_code != 200:
            print("Stopped fetching.")
            print("Status code:", response.status_code)
            print("Response:", response.text[:500])
            break

        data = response.json()
        results = data.get("results", [])

        if not results:
            break

        for record in results:
            all_records.append({
                "PackageNDC": safe_join(record.get("package_ndc")),
                "GenericName": safe_join(record.get("generic_name")),
                "ProprietaryName": safe_join(record.get("proprietary_name")),
                "CompanyName": safe_join(record.get("company_name")),
                "Presentation": safe_join(record.get("presentation")),
                "UpdateType": safe_join(record.get("update_type")),
                "Availability": safe_join(record.get("availability")),
                "RelatedInfo": safe_join(record.get("related_info")),
                "ShortageReason": safe_join(record.get("shortage_reason")),
                "TherapeuticCategory": safe_join(record.get("therapeutic_category")),
                "DosageForm": safe_join(record.get("dosage_form")),
                "Strength": safe_join(record.get("strength")),
                "Status": safe_join(record.get("status")),
                "UpdateDate": safe_join(record.get("update_date")),
                "ChangeDate": safe_join(record.get("change_date")),
                "DiscontinuedDate": safe_join(record.get("discontinued_date")),
                "InitialPostingDate": safe_join(record.get("initial_posting_date")),
            })

        print(f"Fetched records: {len(all_records)}")

        if len(results) < limit:
            break

        skip += limit
        time.sleep(0.2)

    df = pd.DataFrame(all_records)

    raw_path = os.path.join(RAW_DIR, "fda_drug_shortages.csv")
    report_path = os.path.join(REPORTS_DIR, "fda_drug_shortages.csv")

    df.to_csv(raw_path, index=False)
    df.to_csv(report_path, index=False)

    print("\nFDA shortage data saved:")
    print("data/raw/fda_drug_shortages.csv")
    print("reports/fda_drug_shortages.csv")
    print("Total FDA records fetched:", len(df))

    return df


def clear_fda_table(cursor):
    cursor.execute("DELETE FROM FdaDrugShortages")


def load_fda_data_to_sql(df):
    print("\nLoading FDA shortage data into SQL Server...")

    connection = pyodbc.connect(CONNECTION_STRING)
    cursor = connection.cursor()

    try:
        clear_fda_table(cursor)

        insert_query = """
        INSERT INTO FdaDrugShortages
        (
            PackageNDC,
            GenericName,
            ProprietaryName,
            CompanyName,
            Presentation,
            UpdateType,
            Availability,
            RelatedInfo,
            ShortageReason,
            TherapeuticCategory,
            DosageForm,
            Strength,
            Status,
            UpdateDate,
            ChangeDate,
            DiscontinuedDate,
            InitialPostingDate
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        rows = []

        for _, row in df.iterrows():
            rows.append((
                row.get("PackageNDC"),
                row.get("GenericName"),
                row.get("ProprietaryName"),
                row.get("CompanyName"),
                row.get("Presentation"),
                row.get("UpdateType"),
                row.get("Availability"),
                row.get("RelatedInfo"),
                row.get("ShortageReason"),
                row.get("TherapeuticCategory"),
                row.get("DosageForm"),
                row.get("Strength"),
                row.get("Status"),
                row.get("UpdateDate"),
                row.get("ChangeDate"),
                row.get("DiscontinuedDate"),
                row.get("InitialPostingDate"),
            ))

        
        cursor.executemany(insert_query, rows)

        connection.commit()

        cursor.execute("SELECT COUNT(*) FROM FdaDrugShortages")
        count = cursor.fetchone()[0]

        print("FDA data loaded successfully.")
        print("Rows in FdaDrugShortages:", count)

    except Exception as error:
        connection.rollback()
        print("\nSomething went wrong while loading FDA data.")
        print(error)

    finally:
        cursor.close()
        connection.close()
        print("SQL connection closed.")


def main():
    df = fetch_fda_shortages(max_records=5000)

    if df.empty:
        print("No FDA shortage records were fetched.")
        return
def clean_sql_value(value, max_length=3900):
    if pd.isna(value):
        return None

    value = str(value)

    if len(value) > max_length:
        return value[:max_length]

    return value
    load_fda_data_to_sql(df)

    print("\nFDA shortage integration step completed successfully.")


if __name__ == "__main__":
    main()