
import pandas as pd
import time
from pathlib import Path

data_path = Path(__file__).parent / "data" / "retail_sales_100k.csv"

start = time.perf_counter()

df = pd.read_csv(data_path)

# 1. Total sales
total_sales = df["total_sales"].sum()

# 2. City-wise sales
city_sales = df.groupby("city")["total_sales"].sum()

# 3. Product-wise sales
product_sales = df.groupby("product")["total_sales"].sum()

# 4. Average order value
average_sales = df["total_sales"].mean()

# 5. Category performance
category_sales = df.groupby("category").agg(
    total_orders=("order_id", "count"),
    revenue=("total_sales", "sum"),
    average_sales=("total_sales", "mean")
)

elapsed = time.perf_counter() - start

print("Pandas Analysis Completed!")
print("Total rows:", len(df))
print("Total sales:", total_sales)
print("\nCity-wise sales:\n", city_sales)
print("\nProduct-wise sales:\n", product_sales)
print("\nAverage order value:", average_sales)
print("\nCategory performance:\n", category_sales)
print("\nPandas execution time:", round(elapsed, 4), "seconds")
