import os
import pandas as pd
import pyodbc
import matplotlib.pyplot as plt
from config import CONNECTION_STRING

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VISUALS_DIR = os.path.join(BASE_DIR, "visuals")

os.makedirs(VISUALS_DIR, exist_ok=True)


def read_query(query):
    connection = pyodbc.connect(CONNECTION_STRING)
    df = pd.read_sql_query(query, connection)
    connection.close()
    return df


def save_category_revenue_chart():
    query = """
    SELECT
        CategoryName,
        TotalRevenue
    FROM vw_CategoryPerformance
    ORDER BY TotalRevenue DESC;
    """

    df = read_query(query)

    plt.figure(figsize=(10, 6))
    plt.bar(df["CategoryName"], df["TotalRevenue"])
    plt.title("Revenue by Product Category")
    plt.xlabel("Product Category")
    plt.ylabel("Total Revenue")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    file_path = os.path.join(VISUALS_DIR, "revenue_by_category.png")
    plt.savefig(file_path)
    plt.close()

    print("Saved: visuals/revenue_by_category.png")


def save_top_products_chart():
    query = """
    SELECT TOP 10
        ProductName,
        TotalRevenue
    FROM vw_ProductPerformance
    ORDER BY TotalRevenue DESC;
    """

    df = read_query(query)

    plt.figure(figsize=(10, 6))
    plt.barh(df["ProductName"], df["TotalRevenue"])
    plt.title("Top 10 Products by Revenue")
    plt.xlabel("Total Revenue")
    plt.ylabel("Product")
    plt.gca().invert_yaxis()
    plt.tight_layout()

    file_path = os.path.join(VISUALS_DIR, "top_10_products_by_revenue.png")
    plt.savefig(file_path)
    plt.close()

    print("Saved: visuals/top_10_products_by_revenue.png")


def save_stock_risk_chart():
    query = """
    SELECT
        StockRisk,
        COUNT(*) AS ProductCount
    FROM vw_StockRisk
    GROUP BY StockRisk;
    """

    df = read_query(query)

    plt.figure(figsize=(8, 5))
    plt.bar(df["StockRisk"], df["ProductCount"])
    plt.title("Stock Risk Distribution")
    plt.xlabel("Stock Risk Level")
    plt.ylabel("Number of Products")
    plt.tight_layout()

    file_path = os.path.join(VISUALS_DIR, "stock_risk_distribution.png")
    plt.savefig(file_path)
    plt.close()

    print("Saved: visuals/stock_risk_distribution.png")


def save_supplier_risk_chart():
    query = """
    SELECT
        SupplierName,
        AverageDelayDays
    FROM vw_SupplierRisk
    ORDER BY AverageDelayDays DESC;
    """

    df = read_query(query)

    plt.figure(figsize=(10, 6))
    plt.barh(df["SupplierName"], df["AverageDelayDays"])
    plt.title("Supplier Average Delay Days")
    plt.xlabel("Average Delay Days")
    plt.ylabel("Supplier")
    plt.gca().invert_yaxis()
    plt.tight_layout()

    file_path = os.path.join(VISUALS_DIR, "supplier_delay_risk.png")
    plt.savefig(file_path)
    plt.close()

    print("Saved: visuals/supplier_delay_risk.png")


def save_monthly_revenue_chart():
    query = """
    SELECT
        SalesYear,
        SalesMonth,
        MonthlyRevenue
    FROM vw_MonthlyRevenue
    ORDER BY SalesYear, SalesMonth;
    """

    df = read_query(query)

    df["MonthLabel"] = df["SalesYear"].astype(str) + "-" + df["SalesMonth"].astype(str).str.zfill(2)

    plt.figure(figsize=(12, 6))
    plt.plot(df["MonthLabel"], df["MonthlyRevenue"], marker="o")
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Monthly Revenue")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    file_path = os.path.join(VISUALS_DIR, "monthly_revenue_trend.png")
    plt.savefig(file_path)
    plt.close()

    print("Saved: visuals/monthly_revenue_trend.png")


def save_regional_performance_chart():
    query = """
    SELECT
        Region,
        TotalRevenue
    FROM vw_RegionalPerformance
    ORDER BY TotalRevenue DESC;
    """

    df = read_query(query)

    plt.figure(figsize=(9, 5))
    plt.bar(df["Region"], df["TotalRevenue"])
    plt.title("Revenue by Region")
    plt.xlabel("Region")
    plt.ylabel("Total Revenue")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    file_path = os.path.join(VISUALS_DIR, "revenue_by_region.png")
    plt.savefig(file_path)
    plt.close()

    print("Saved: visuals/revenue_by_region.png")


def main():
    print("\nGenerating PharmaIQ visualizations...\n")

    save_category_revenue_chart()
    save_top_products_chart()
    save_stock_risk_chart()
    save_supplier_risk_chart()
    save_monthly_revenue_chart()
    save_regional_performance_chart()

    print("\nVisualization generation completed successfully.")


if __name__ == "__main__":
    main()