import os
import pandas as pd
import pyodbc
from config import CONNECTION_STRING

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "raw", "fda_drug_shortages.csv")


def clean_value(value, max_length=3900):
    if pd.isna(value):
        return None

    value = str(value).strip()

    if value.lower() in ["nan", "none", "null", ""]:
        return None

    return value[:max_length]


def main():
    print("Loading FDA CSV file...")

    if not os.path.exists(CSV_PATH):
        print("FDA CSV file not found.")
        print("Expected location:", CSV_PATH)
        return

    df = pd.read_csv(CSV_PATH, dtype=str)

    print("CSV rows found:", len(df))

    connection = pyodbc.connect(CONNECTION_STRING)
    cursor = connection.cursor()

    try:
        print("Clearing old FDA records...")
        cursor.execute("DELETE FROM FdaDrugShortages")
        connection.commit()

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

        inserted_rows = 0

        for index, row in df.iterrows():
            cursor.execute(
                insert_query,
                clean_value(row.get("PackageNDC"), 900),
                clean_value(row.get("GenericName"), 3900),
                clean_value(row.get("ProprietaryName"), 3900),
                clean_value(row.get("CompanyName"), 3900),
                clean_value(row.get("Presentation"), 3900),
                clean_value(row.get("UpdateType"), 900),
                clean_value(row.get("Availability"), 3900),
                clean_value(row.get("RelatedInfo"), 3900),
                clean_value(row.get("ShortageReason"), 3900),
                clean_value(row.get("TherapeuticCategory"), 3900),
                clean_value(row.get("DosageForm"), 900),
                clean_value(row.get("Strength"), 3900),
                clean_value(row.get("Status"), 900),
                clean_value(row.get("UpdateDate"), 90),
                clean_value(row.get("ChangeDate"), 90),
                clean_value(row.get("DiscontinuedDate"), 90),
                clean_value(row.get("InitialPostingDate"), 90),
            )

            inserted_rows += 1

            if inserted_rows % 500 == 0:
                connection.commit()
                print("Inserted rows:", inserted_rows)

        connection.commit()

        cursor.execute("SELECT COUNT(*) FROM FdaDrugShortages")
        count = cursor.fetchone()[0]

        print()
        print("FDA CSV loaded successfully into SQL Server.")
        print("Rows inserted:", count)

    except Exception as error:
        connection.rollback()
        print()
        print("Something went wrong while inserting FDA CSV data.")
        print(error)

    finally:
        cursor.close()
        connection.close()
        print("SQL connection closed.")


if __name__ == "__main__":
    main()