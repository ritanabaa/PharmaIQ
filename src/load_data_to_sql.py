import os
import pandas as pd
import pyodbc
from config import CONNECTION_STRING

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATHS = {
    "Categories": os.path.join(BASE_DIR, "data", "raw", "categories.csv"),
    "Suppliers": os.path.join(BASE_DIR, "data", "raw", "suppliers.csv"),
    "Products": os.path.join(BASE_DIR, "data", "raw", "products.csv"),
    "Sales": os.path.join(BASE_DIR, "data", "raw", "sales.csv"),
}


def load_csv(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    return pd.read_csv(file_path)


def clear_existing_data(cursor):
    print("Clearing old data...")

    cursor.execute("DELETE FROM Sales")
    cursor.execute("DELETE FROM Products")
    cursor.execute("DELETE FROM Suppliers")
    cursor.execute("DELETE FROM Categories")


def insert_categories(cursor, df):
    print("Inserting categories...")

    for _, row in df.iterrows():
        cursor.execute(
            """
            INSERT INTO Categories (CategoryID, CategoryName)
            VALUES (?, ?)
            """,
            int(row["CategoryID"]),
            row["CategoryName"]
        )


def insert_suppliers(cursor, df):
    print("Inserting suppliers...")

    for _, row in df.iterrows():
        cursor.execute(
            """
            INSERT INTO Suppliers (SupplierID, SupplierName, Country, AverageDelayDays)
            VALUES (?, ?, ?, ?)
            """,
            int(row["SupplierID"]),
            row["SupplierName"],
            row["Country"],
            int(row["AverageDelayDays"])
        )


def insert_products(cursor, df):
    print("Inserting products...")

    for _, row in df.iterrows():
        cursor.execute(
            """
            INSERT INTO Products
            (
                ProductID,
                ProductName,
                CategoryID,
                SupplierID,
                UnitPrice,
                CostPrice,
                StockQuantity,
                ReorderLevel,
                ExpiryDate
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            int(row["ProductID"]),
            row["ProductName"],
            int(row["CategoryID"]),
            int(row["SupplierID"]),
            float(row["UnitPrice"]),
            float(row["CostPrice"]),
            int(row["StockQuantity"]),
            int(row["ReorderLevel"]),
            row["ExpiryDate"]
        )


def insert_sales(cursor, df):
    print("Inserting sales...")

    for _, row in df.iterrows():
        cursor.execute(
            """
            INSERT INTO Sales
            (
                SaleID,
                ProductID,
                SaleDate,
                QuantitySold,
                Discount,
                CustomerType,
                Region
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            int(row["SaleID"]),
            int(row["ProductID"]),
            row["SaleDate"],
            int(row["QuantitySold"]),
            float(row["Discount"]),
            row["CustomerType"],
            row["Region"]
        )


def show_table_counts(cursor):
    print("\nChecking row counts...")

    tables = ["Categories", "Suppliers", "Products", "Sales"]

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{table}: {count} rows")


def main():
    print("Connecting to SQL Server...")

    connection = pyodbc.connect(CONNECTION_STRING)
    cursor = connection.cursor()

    try:
        categories_df = load_csv(DATA_PATHS["Categories"])
        suppliers_df = load_csv(DATA_PATHS["Suppliers"])
        products_df = load_csv(DATA_PATHS["Products"])
        sales_df = load_csv(DATA_PATHS["Sales"])

        clear_existing_data(cursor)

        insert_categories(cursor, categories_df)
        insert_suppliers(cursor, suppliers_df)
        insert_products(cursor, products_df)
        insert_sales(cursor, sales_df)

        connection.commit()

        print("\nData loaded successfully into SQL Server.")
        show_table_counts(cursor)

    except Exception as error:
        connection.rollback()
        print("\nSomething went wrong.")
        print(error)

    finally:
        cursor.close()
        connection.close()
        print("\nSQL connection closed.")


if __name__ == "__main__":
    main()