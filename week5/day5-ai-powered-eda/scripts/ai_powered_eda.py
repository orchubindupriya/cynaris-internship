
import os
import logging
import warnings
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import datetime

warnings.filterwarnings("ignore")

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "indian_retail_sales.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# Logging configuration
logging.basicConfig(
    filename=OUTPUT_DIR / "eda.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def run_eda():
    print("=" * 55)
    print("AI-POWERED EDA - INDIAN RETAIL SALES")
    print("=" * 55)

    # 1. Load dataset
    logging.info("Loading dataset")
    df = pd.read_csv(DATA_PATH)

    print("\nDataset Shape:", df.shape)
    print("\nDataset Preview:")
    print(df.head())

    # 2. Data quality analysis
    quality = pd.DataFrame({
        "Data_Type": df.dtypes.astype(str),
        "Missing_Values": df.isnull().sum(),
        "Unique_Values": df.nunique()
    })

    quality["Missing_Percentage"] = (
        quality["Missing_Values"] / len(df) * 100
    ).round(2)

    quality.to_csv(OUTPUT_DIR / "data_quality_report.csv")

    duplicates = df.duplicated().sum()

    # 3. Descriptive statistics
    numeric_summary = df.describe()
    numeric_summary.to_csv(OUTPUT_DIR / "descriptive_statistics.csv")

    # 4. Business analysis
    total_revenue = df["Total_Sales"].sum()
    total_orders = df["Order_ID"].nunique()
    total_quantity = df["Quantity"].sum()
    average_order_value = total_revenue / total_orders

    print("\nBUSINESS KPIs")
    print("Total Revenue: Rs.", total_revenue)
    print("Total Orders:", total_orders)
    print("Total Quantity Sold:", total_quantity)
    print("Average Order Value: Rs.", round(average_order_value, 2))
    print("Duplicate Rows:", duplicates)

    # 5. Product analysis
    product_sales = (
        df.groupby("Product")["Total_Sales"]
        .sum()
        .sort_values(ascending=False)
    )

    product_sales.to_csv(OUTPUT_DIR / "sales_by_product.csv")

    # 6. Category analysis
    category_sales = (
        df.groupby("Category")["Total_Sales"]
        .sum()
        .sort_values(ascending=False)
    )

    category_sales.to_csv(OUTPUT_DIR / "sales_by_category.csv")

    # 7. City analysis
    city_sales = (
        df.groupby("City")["Total_Sales"]
        .sum()
        .sort_values(ascending=False)
    )

    city_sales.to_csv(OUTPUT_DIR / "sales_by_city.csv")

    # 8. Visualization
    plt.figure(figsize=(10, 6))
    product_sales.plot(kind="bar")
    plt.title("Total Sales by Product")
    plt.xlabel("Product")
    plt.ylabel("Sales (INR)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "product_sales.png")
    plt.close()

    plt.figure(figsize=(9, 5))
    category_sales.plot(kind="bar")
    plt.title("Total Sales by Category")
    plt.xlabel("Category")
    plt.ylabel("Sales (INR)")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "category_sales.png")
    plt.close()

    # 9. Generate business insights
    top_product = product_sales.idxmax()
    top_category = category_sales.idxmax()
    top_city = city_sales.idxmax()

    insights = f"""
AI-POWERED EDA REPORT
Indian Retail Sales Dataset
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

DATASET OVERVIEW
Rows: {df.shape[0]}
Columns: {df.shape[1]}
Duplicate Rows: {duplicates}

BUSINESS KPIs
Total Revenue: Rs. {total_revenue:,.2f}
Total Orders: {total_orders}
Total Quantity Sold: {total_quantity}
Average Order Value: Rs. {average_order_value:,.2f}

KEY BUSINESS INSIGHTS
1. Top-selling product by revenue: {top_product}
2. Highest revenue category: {top_category}
3. Highest revenue city: {top_city}

DATA QUALITY
Total Missing Values: {df.isnull().sum().sum()}
Duplicate Rows: {duplicates}

LIMITATION
This is a small simulated dataset containing only 15 records.
Findings are descriptive and should not be generalized to
the entire Indian retail market.
"""

    with open(OUTPUT_DIR / "business_insights.txt", "w",
              encoding="utf-8") as file:
        file.write(insights)

    # 10. Excel report
    with pd.ExcelWriter(
        OUTPUT_DIR / "ai_powered_eda_report.xlsx"
    ) as writer:
        df.to_excel(writer, sheet_name="Raw Data", index=False)
        quality.to_excel(writer, sheet_name="Data Quality")
        numeric_summary.to_excel(writer, sheet_name="Statistics")
        product_sales.to_frame().to_excel(
            writer, sheet_name="Product Sales"
        )
        category_sales.to_frame().to_excel(
            writer, sheet_name="Category Sales"
        )
        city_sales.to_frame().to_excel(
            writer, sheet_name="City Sales"
        )

    logging.info("EDA completed successfully")

    print("\nEDA COMPLETED SUCCESSFULLY!")
    print("Output folder:", OUTPUT_DIR)
    print("\nGenerated reports:")
    for file in OUTPUT_DIR.iterdir():
        print("-", file.name)

if __name__ == "__main__":
    try:
        run_eda()
    except Exception as error:
        logging.exception("EDA failed")
        print("ERROR:", error)
        raise
