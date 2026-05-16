# PharmaIQ — Pharmaceutical BI & Shortage Risk Decision-Support System

## Overview

PharmaIQ is a self-initiated Management Information Systems project that I built to apply and strengthen my skills in **SQL Server, Python, Business Intelligence, data cleaning, machine learning, and real FDA drug shortage data integration**.

The project simulates internal pharmaceutical company operations such as products, suppliers, sales, stock levels, reorder levels, expiry dates, discounts, customer types, and regional performance.

It also integrates **real FDA drug shortage records** to compare internal product risks with real-world shortage signals.

The goal of this project is to practice building an end-to-end decision-support system that connects databases, analytics, reporting, and business decision-making.

---

## Why I Built This Project

I built PharmaIQ as a personal learning project to challenge myself beyond basic coursework and small coding exercises.

My goal was to create a stronger portfolio project that combines several areas I am learning and practicing:

- SQL Server and database management
- Data cleaning
- Business Intelligence
- KPI analysis
- Python reporting
- Data visualization
- Machine Learning
- Real-world external data integration using FDA shortage records

This project represents my own effort to connect technical skills with realistic business problems in the pharmaceutical field.

---

## Project Objective

This project answers business questions such as:

- Which products generate the highest revenue and profit?
- Which product categories perform best?
- Which products are at stock risk?
- Which products are expired or near expiry?
- Which suppliers have delay-related risk?
- Which regions generate the most revenue?
- Which products may be at shortage risk?
- Which internal products match real FDA drug shortage records?

---

## Data Sources

### 1. Synthetic Internal Pharmaceutical Dataset

A synthetic pharmaceutical company dataset was generated to simulate internal business operations.

It includes:

- Products
- Categories
- Suppliers
- Sales transactions
- Stock quantities
- Reorder levels
- Expiry dates
- Discounts
- Customer types
- Regions

### 2. Real FDA Drug Shortage Data

The project integrates real FDA drug shortage records using openFDA drug shortage data.

The FDA data includes fields such as:

- Generic name
- Proprietary name
- Company name
- Shortage status
- Shortage reason
- Therapeutic category
- Dosage form
- Update date

---

## Tools & Technologies

- SQL Server Management Studio, SSMS
- SQL Server
- Python
- pandas
- pyodbc
- matplotlib
- scikit-learn
- requests
- openFDA drug shortages data
- VS Code
- GitHub

---

## Project Structure

```text
PharmaIQ/
│
├── README.md
│
├── data/
│   ├── raw/
│   │   ├── categories.csv
│   │   ├── suppliers.csv
│   │   ├── products.csv
│   │   ├── sales.csv
│   │   └── fda_drug_shortages.csv
│   │
│   └── processed/
│       ├── categories.csv
│       ├── suppliers.csv
│       ├── products.csv
│       ├── sales.csv
│       └── fda_drug_shortages.csv
│
├── reports/
│   ├── data_cleaning_report.md
│   ├── data_cleaning_summary.csv
│   ├── executive_summary.csv
│   ├── top_10_products_by_revenue.csv
│   ├── category_performance.csv
│   ├── stock_risk_products.csv
│   ├── expiry_risk_products.csv
│   ├── supplier_risk.csv
│   ├── regional_performance.csv
│   ├── monthly_revenue.csv
│   ├── pharmaiq_kpi_summary.md
│   ├── ml_model_results.csv
│   ├── feature_importance.csv
│   ├── shortage_prediction_summary.md
│   ├── fda_drug_shortages.csv
│   ├── products_matched_to_fda_shortages.csv
│   └── real_shortage_risk_summary.md
│
├── sql/
│   ├── 00_create_database.sql
│   ├── 01_create_tables.sql
│   ├── 02_data_quality_checks.sql
│   ├── 03_kpi_views.sql
│   ├── 04_business_analysis_queries.sql
│   ├── 05_create_fda_shortages_table.sql
│   └── 06_create_fda_matches_table.sql
│
├── src/
│   ├── config.py
│   ├── create_dataset.py
│   ├── data_cleaning.py
│   ├── load_data_to_sql.py
│   ├── kpi_report.py
│   ├── visualizations.py
│   ├── shortage_prediction_model.py
│   ├── fetch_fda_shortages.py
│   ├── load_fda_csv_to_sql.py
│   └── match_fda_shortages.py
│
└── visuals/
    ├── revenue_by_category.png
    ├── top_10_products_by_revenue.png
    ├── stock_risk_distribution.png
    ├── supplier_delay_risk.png
    ├── monthly_revenue_trend.png
    ├── revenue_by_region.png
    ├── shortage_risk_feature_importance.png
    └── fda_shortage_match_status_distribution.png
```

---

## Main Features

### Database Design

The project uses a relational SQL Server database with tables for:

- Categories
- Suppliers
- Products
- Sales
- FDA drug shortages
- Product-FDA shortage matches

---

### Data Cleaning

A Python data-cleaning layer was created to:

- Remove duplicate rows
- Trim extra spaces from text values
- Convert numeric columns to valid numeric types
- Convert date columns to valid date formats
- Remove invalid prices
- Remove invalid stock values
- Validate discount values
- Clean external FDA shortage text fields
- Save cleaned datasets into `data/processed`
- Generate a data-cleaning report

---

### SQL Data Quality Checks

SQL was used to check for:

- Missing prices
- Negative stock
- Invalid sales quantities
- Low-stock products
- Near-expiry products
- Products with no sales
- Supplier delay risks

---

### Business Intelligence KPI Views

SQL views were created for:

- Product performance
- Category performance
- Stock risk
- Expiry risk
- Supplier risk
- Monthly revenue
- Regional performance

---

### Business Analysis Queries

The project analyzes:

- Executive KPI summary
- Top products by revenue
- Top products by profit
- Category performance
- Stock-risk products
- Expired and near-expiry products
- Supplier risk
- Monthly revenue trends
- Regional performance
- Products needing business action

---

### Python Reporting

Python was used to generate report files such as:

- Executive summary
- Top products by revenue
- Category performance
- Stock-risk products
- Expiry-risk products
- Supplier-risk records
- Regional performance
- Monthly revenue report
- KPI summary report
- FDA shortage match summary

---

### Visualizations

Python visualizations were created for:

- Revenue by category
- Top 10 products by revenue
- Stock risk distribution
- Supplier delay risk
- Monthly revenue trend
- Revenue by region
- Shortage-risk feature importance
- FDA shortage match status distribution

---

### Machine Learning Component

A machine learning shortage-risk model was created to classify products as shortage-risk or non-shortage-risk.

Models compared:

- Decision Tree
- KNN
- Logistic Regression

Features used include:

- Stock quantity
- Reorder level
- Supplier average delay
- Days until expiry
- Product sales quantity
- Total revenue
- Cost price
- Unit price
- Product category

Important note: because the internal dataset is synthetic and the shortage-risk target is generated using business rules, the model accuracy should be interpreted as validation of the simulated business logic, not proof of real-world predictive performance.

---

### Real FDA Shortage Matching

The project integrates real FDA shortage records and matches them with internal products using name-based and token-based matching.

This creates a real-world external risk layer by comparing internal pharmaceutical products with FDA shortage signals.

The matching layer generates:

- Product-FDA shortage matches
- Match scores
- Match types
- Business recommendations
- Real shortage risk summary

---

## Example KPIs

The project calculates KPIs such as:

- Total revenue
- Total profit
- Total units sold
- Top products by revenue
- Top products by profit
- Best-performing categories
- High stock-risk products
- Near-expiry products
- Supplier delay risk
- Regional revenue
- Monthly revenue trend
- FDA shortage match count

---
## Who Can Benefit From This Type of System?

A system like PharmaIQ can be useful for:

- Pharmaceutical companies that need to monitor product performance and shortage risk
- Pharmacies that want to track stock, expiry dates, and reorder needs
- Hospitals and clinics that depend on medicine availability
- Supply-chain and procurement teams that monitor supplier delays
- Inventory managers responsible for stock planning
- Business analysts who need KPI reports and visual insights
- MIS students or beginners who want to see how databases, analytics, and decision-support systems connect in a realistic business case
---

## Business Value

PharmaIQ supports decision-making by helping a pharmaceutical business:

- Monitor inventory risks
- Detect products that may need reordering
- Identify near-expiry products
- Evaluate supplier delay risks
- Analyze product and category performance
- Compare internal product risk with real FDA shortage records
- Support data-driven business decisions

---

## MIS Perspective

As a Management Information Systems student, I wanted this project to reflect how MIS connects business needs with technology.

This project helped me practice connecting:

- Business processes
- Data
- SQL databases
- Python analytics
- Business Intelligence reporting
- Machine Learning
- Decision-making

It shows how technical tools can support business analysis and help transform raw data into useful insights.

---

## Project Limitations

- The internal company dataset is synthetic and was generated for analysis and portfolio purposes.
- FDA shortage data is real, but matching is based on text similarity and should be reviewed manually before business use.
- The machine learning shortage-risk target is rule-generated, so model accuracy should not be interpreted as real-world medical or supply-chain prediction accuracy.
- This project is for educational and portfolio purposes, not medical, pharmaceutical, or regulatory decision-making.

---

## Future Improvements

- Add Power BI or Orange Data Mining dashboards
- Improve matching using fuzzy matching or NLP
- Add real historical sales and inventory data
- Add time-series forecasting
- Add supplier risk scoring
- Add automated monthly reporting
- Build a Streamlit dashboard
- Add more advanced machine learning models

---

## Author

Created by **Rita Nabaa** as a self-initiated portfolio project to apply MIS, SQL Server, Python, Business Intelligence, and Machine Learning skills.