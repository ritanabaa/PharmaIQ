import os
import pandas as pd
import pyodbc
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from config import CONNECTION_STRING


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
VISUALS_DIR = os.path.join(BASE_DIR, "visuals")

os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(VISUALS_DIR, exist_ok=True)


def read_query(query):
    connection = pyodbc.connect(CONNECTION_STRING)
    df = pd.read_sql_query(query, connection)
    connection.close()
    return df


def load_shortage_data():
    query = """
    SELECT
        p.ProductID,
        p.ProductName,
        c.CategoryName,
        sp.SupplierName,
        sp.AverageDelayDays,
        p.UnitPrice,
        p.CostPrice,
        p.StockQuantity,
        p.ReorderLevel,
        DATEDIFF(DAY, GETDATE(), p.ExpiryDate) AS DaysUntilExpiry,
        ISNULL(SUM(s.QuantitySold), 0) AS TotalQuantitySold,
        ISNULL(SUM(s.QuantitySold * p.UnitPrice * (1 - s.Discount)), 0) AS TotalRevenue
    FROM Products p
    JOIN Categories c
        ON p.CategoryID = c.CategoryID
    JOIN Suppliers sp
        ON p.SupplierID = sp.SupplierID
    LEFT JOIN Sales s
        ON p.ProductID = s.ProductID
    GROUP BY
        p.ProductID,
        p.ProductName,
        c.CategoryName,
        sp.SupplierName,
        sp.AverageDelayDays,
        p.UnitPrice,
        p.CostPrice,
        p.StockQuantity,
        p.ReorderLevel,
        p.ExpiryDate;
    """

    df = read_query(query)

    high_sales_threshold = df["TotalQuantitySold"].median()

    df["ShortageRisk"] = df.apply(
        lambda row: 1
        if (
            row["StockQuantity"] <= row["ReorderLevel"]
            or row["AverageDelayDays"] >= 10
            or (
                row["TotalQuantitySold"] >= high_sales_threshold
                and row["StockQuantity"] <= row["ReorderLevel"] * 2
            )
        )
        else 0,
        axis=1
    )

    return df


def prepare_features(df):
    model_df = df.copy()

    model_df["ProfitMargin"] = model_df["UnitPrice"] - model_df["CostPrice"]
    model_df["StockToReorderRatio"] = model_df["StockQuantity"] / model_df["ReorderLevel"]

    category_dummies = pd.get_dummies(model_df["CategoryName"], prefix="Category", drop_first=True)

    numeric_features = model_df[
        [
            "AverageDelayDays",
            "UnitPrice",
            "CostPrice",
            "ProfitMargin",
            "StockQuantity",
            "ReorderLevel",
            "StockToReorderRatio",
            "DaysUntilExpiry",
            "TotalQuantitySold",
            "TotalRevenue",
        ]
    ]

    X = pd.concat([numeric_features, category_dummies], axis=1)
    y = model_df["ShortageRisk"]

    return X, y


def train_models(X, y):
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=42,
        stratify=y
    )

    models = {
        "Decision Tree": DecisionTreeClassifier(
            random_state=42,
            max_depth=4
        ),

        "KNN": Pipeline([
            ("scaler", StandardScaler()),
            ("model", KNeighborsClassifier(n_neighbors=5))
        ]),

        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(max_iter=2000))
        ])
    }

    results = []

    for model_name, model in models.items():
        model.fit(X_train, y_train)

        predictions = model.predict(X_test)
        accuracy = accuracy_score(y_test, predictions)

        print("\n======================================")
        print(model_name)
        print("======================================")
        print("Accuracy:", round(accuracy, 4))
        print("\nConfusion Matrix:")
        print(confusion_matrix(y_test, predictions))
        print("\nClassification Report:")
        print(classification_report(y_test, predictions))

        results.append({
            "Model": model_name,
            "Accuracy": accuracy
        })

    results_df = pd.DataFrame(results).sort_values(by="Accuracy", ascending=False)

    return results_df


def save_feature_importance_chart(X, y):
    model = DecisionTreeClassifier(random_state=42, max_depth=4)
    model.fit(X, y)

    importance_df = pd.DataFrame({
        "Feature": X.columns,
        "Importance": model.feature_importances_
    }).sort_values(by="Importance", ascending=False)

    importance_df.to_csv(
        os.path.join(REPORTS_DIR, "feature_importance.csv"),
        index=False
    )

    top_features = importance_df.head(10)

    plt.figure(figsize=(10, 6))
    plt.barh(top_features["Feature"], top_features["Importance"])
    plt.title("Top Features Affecting Shortage Risk")
    plt.xlabel("Importance")
    plt.ylabel("Feature")
    plt.gca().invert_yaxis()
    plt.tight_layout()

    plt.savefig(os.path.join(VISUALS_DIR, "shortage_risk_feature_importance.png"))
    plt.close()

    print("\nSaved: visuals/shortage_risk_feature_importance.png")
    print("Saved: reports/feature_importance.csv")


def save_ml_report(results_df):
    results_path = os.path.join(REPORTS_DIR, "ml_model_results.csv")
    results_df.to_csv(results_path, index=False)

    best_model = results_df.iloc[0]

    markdown_path = os.path.join(REPORTS_DIR, "shortage_prediction_summary.md")

    with open(markdown_path, "w", encoding="utf-8") as report:
        report.write("# PharmaIQ Shortage Risk Prediction Report\n\n")

        report.write("## Objective\n\n")
        report.write(
            "The goal of this machine learning component is to classify pharmaceutical products "
            "as either high shortage risk or low shortage risk based on stock, sales, expiry, supplier delay, "
            "pricing, and category-related features.\n\n"
        )

        report.write("## Models Compared\n\n")
        for _, row in results_df.iterrows():
            report.write(f"- {row['Model']}: {row['Accuracy']:.4f} accuracy\n")

        report.write("\n## Best Model\n\n")
        report.write(f"- Best Model: {best_model['Model']}\n")
        report.write(f"- Accuracy: {best_model['Accuracy']:.4f}\n\n")

        report.write("## Business Value\n\n")
        report.write(
            "This model can support inventory planning by identifying products that may require attention "
            "before they become critical shortages. It connects machine learning with MIS decision support.\n\n"
        )

        report.write("## Recommended Actions\n\n")
        report.write("1. Review high-risk products before stock becomes critical.\n")
        report.write("2. Prioritize suppliers with lower delay risk.\n")
        report.write("3. Combine sales trends with reorder levels for better planning.\n")
        report.write("4. Use BI dashboards and ML predictions together for decision-making.\n")

    print("Saved: reports/ml_model_results.csv")
    print("Saved: reports/shortage_prediction_summary.md")


def main():
    print("\n======================================")
    print(" PHARMAIQ SHORTAGE RISK ML MODEL")
    print("======================================\n")

    df = load_shortage_data()

    print("Dataset loaded from SQL Server.")
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    print("\nShortage Risk Distribution:")
    print(df["ShortageRisk"].value_counts())

    X, y = prepare_features(df)

    results_df = train_models(X, y)

    print("\n======================================")
    print("MODEL COMPARISON")
    print("======================================")
    print(results_df)

    save_feature_importance_chart(X, y)
    save_ml_report(results_df)

    print("\nMachine learning model completed successfully.")


if __name__ == "__main__":
    main()