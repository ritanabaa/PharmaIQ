import os
import pandas as pd
import pyodbc
from config import CONNECTION_STRING

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

os.makedirs(REPORTS_DIR, exist_ok=True)


def read_query(query):
    connection = pyodbc.connect(CONNECTION_STRING)
    df = pd.read_sql_query(query, connection)
    connection.close()
    return df


def save_dataframe(df, file_name):
    file_path = os.path.join(REPORTS_DIR, file_name)
    df.to_csv(file_path, index=False)
    print(f"Saved: reports/{file_name}")


def generate_kpi_report():
    print("\n======================================")
    print("        PHARMAIQ KPI REPORT")
    print("======================================\n")

    executive_summary_query = """
    SELECT
        SUM(TotalRevenue) AS TotalRevenue,
        SUM(TotalProfit) AS TotalProfit,
        SUM(TotalQuantitySold) AS TotalUnitsSold
    FROM vw_ProductPerformance;
    """

    top_products_query = """
    SELECT TOP 10
        ProductName,
        CategoryName,
        SupplierName,
        TotalQuantitySold,
        TotalRevenue,
        TotalProfit
    FROM vw_ProductPerformance
    ORDER BY TotalRevenue DESC;
    """

    category_performance_query = """
    SELECT
        CategoryName,
        TotalQuantitySold,
        TotalRevenue,
        TotalProfit
    FROM vw_CategoryPerformance
    ORDER BY TotalRevenue DESC;
    """

    stock_risk_query = """
    SELECT
        ProductName,
        CategoryName,
        StockQuantity,
        ReorderLevel,
        StockRisk
    FROM vw_StockRisk
    WHERE StockRisk IN ('High Risk', 'Medium Risk')
    ORDER BY
        CASE
            WHEN StockRisk = 'High Risk' THEN 1
            WHEN StockRisk = 'Medium Risk' THEN 2
            ELSE 3
        END,
        StockQuantity ASC;
    """

    expiry_risk_query = """
    SELECT
        ProductName,
        StockQuantity,
        ExpiryDate,
        DaysUntilExpiry,
        ExpiryRisk
    FROM vw_ExpiryRisk
    WHERE ExpiryRisk IN ('Expired', 'Near Expiry')
    ORDER BY DaysUntilExpiry ASC;
    """

    supplier_risk_query = """
    SELECT
        SupplierName,
        Country,
        AverageDelayDays,
        NumberOfProducts,
        TotalStockManaged,
        SupplierRisk
    FROM vw_SupplierRisk
    ORDER BY
        CASE
            WHEN SupplierRisk = 'High Delay Risk' THEN 1
            WHEN SupplierRisk = 'Medium Delay Risk' THEN 2
            ELSE 3
        END,
        AverageDelayDays DESC;
    """

    regional_performance_query = """
    SELECT
        Region,
        TotalUnitsSold,
        TotalRevenue,
        TotalProfit
    FROM vw_RegionalPerformance
    ORDER BY TotalRevenue DESC;
    """

    monthly_revenue_query = """
    SELECT
        SalesYear,
        SalesMonth,
        MonthlyRevenue,
        MonthlyProfit,
        MonthlyUnitsSold
    FROM vw_MonthlyRevenue
    ORDER BY SalesYear, SalesMonth;
    """

    executive_summary = read_query(executive_summary_query)
    top_products = read_query(top_products_query)
    category_performance = read_query(category_performance_query)
    stock_risk = read_query(stock_risk_query)
    expiry_risk = read_query(expiry_risk_query)
    supplier_risk = read_query(supplier_risk_query)
    regional_performance = read_query(regional_performance_query)
    monthly_revenue = read_query(monthly_revenue_query)

    total_revenue = executive_summary.loc[0, "TotalRevenue"]
    total_profit = executive_summary.loc[0, "TotalProfit"]
    total_units_sold = executive_summary.loc[0, "TotalUnitsSold"]

    print("Executive Summary")
    print("-----------------")
    print(f"Total Revenue: ${total_revenue:,.2f}")
    print(f"Total Profit: ${total_profit:,.2f}")
    print(f"Total Units Sold: {int(total_units_sold):,}")

    print("\nTop 10 Products by Revenue")
    print("--------------------------")
    print(top_products)

    print("\nCategory Performance")
    print("--------------------")
    print(category_performance)

    print("\nStock Risk Products")
    print("-------------------")
    print(stock_risk)

    print("\nExpiry Risk Products")
    print("--------------------")
    print(expiry_risk)

    print("\nSupplier Risk")
    print("-------------")
    print(supplier_risk)

    save_dataframe(executive_summary, "executive_summary.csv")
    save_dataframe(top_products, "top_10_products_by_revenue.csv")
    save_dataframe(category_performance, "category_performance.csv")
    save_dataframe(stock_risk, "stock_risk_products.csv")
    save_dataframe(expiry_risk, "expiry_risk_products.csv")
    save_dataframe(supplier_risk, "supplier_risk.csv")
    save_dataframe(regional_performance, "regional_performance.csv")
    save_dataframe(monthly_revenue, "monthly_revenue.csv")

    markdown_report_path = os.path.join(REPORTS_DIR, "pharmaiq_kpi_summary.md")

    with open(markdown_report_path, "w", encoding="utf-8") as report:
        report.write("# PharmaIQ KPI Summary Report\n\n")

        report.write("## Executive Summary\n\n")
        report.write(f"- Total Revenue: ${total_revenue:,.2f}\n")
        report.write(f"- Total Profit: ${total_profit:,.2f}\n")
        report.write(f"- Total Units Sold: {int(total_units_sold):,}\n\n")

        report.write("## Top Product by Revenue\n\n")
        top_product = top_products.iloc[0]
        report.write(f"- Product: {top_product['ProductName']}\n")
        report.write(f"- Category: {top_product['CategoryName']}\n")
        report.write(f"- Supplier: {top_product['SupplierName']}\n")
        report.write(f"- Revenue: ${top_product['TotalRevenue']:,.2f}\n")
        report.write(f"- Profit: ${top_product['TotalProfit']:,.2f}\n\n")

        report.write("## Highest Performing Category\n\n")
        top_category = category_performance.iloc[0]
        report.write(f"- Category: {top_category['CategoryName']}\n")
        report.write(f"- Revenue: ${top_category['TotalRevenue']:,.2f}\n")
        report.write(f"- Profit: ${top_category['TotalProfit']:,.2f}\n\n")

        report.write("## Risk Summary\n\n")
        report.write(f"- Stock Risk Products: {len(stock_risk)}\n")
        report.write(f"- Expired / Near-Expiry Products: {len(expiry_risk)}\n")
        report.write(f"- Supplier Risk Records: {len(supplier_risk)}\n\n")

        report.write("## Business Recommendations\n\n")
        report.write("1. Prioritize reordering high-risk stock products.\n")
        report.write("2. Monitor suppliers with high average delay days.\n")
        report.write("3. Review near-expiry products and consider discounts or redistribution.\n")
        report.write("4. Focus on high-revenue and high-profit product categories.\n")
        report.write("5. Use monthly revenue trends for demand planning.\n")

    print("\nSaved: reports/pharmaiq_kpi_summary.md")
    print("\nKPI report generation completed successfully.")


if __name__ == "__main__":
    generate_kpi_report()