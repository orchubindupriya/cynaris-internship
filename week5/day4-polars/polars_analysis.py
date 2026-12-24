

import polars as pl
import time

# Dataset
file_path = "week5/day4-polars/retail_sales_100k.csv"

# Load CSV
start = time.perf_counter()
df = pl.read_csv(file_path)
load_time = time.perf_counter() - start

print("POLARS DATA ANALYSIS")
print("--------------------")
print("Rows:", df.height)
print("Columns:", df.width)
print("Loading time:", round(load_time, 6), "seconds")

# 1. Total sales
start = time.perf_counter()
total_sales = df.select(pl.col("total_sales").sum())
print("\n1. Total Sales")
print(total_sales)
print("Time:", round(time.perf_counter() - start, 6))

# 2. Sales by city
start = time.perf_counter()
city_sales = df.group_by("city").agg(
    pl.col("total_sales").sum().alias("total_sales")
)
print("\n2. Sales by City")
print(city_sales)
print("Time:", round(time.perf_counter() - start, 6))

# 3. Sales by product
start = time.perf_counter()
product_sales = df.group_by("product").agg(
    pl.col("total_sales").sum().alias("total_sales")
)
print("\n3. Sales by Product")
print(product_sales)
print("Time:", round(time.perf_counter() - start, 6))

# 4. Sales by category
start = time.perf_counter()
category_sales = df.group_by("category").agg(
    pl.col("total_sales").sum().alias("total_sales")
)
print("\n4. Sales by Category")
print(category_sales)
print("Time:", round(time.perf_counter() - start, 6))

# 5. Average order value
start = time.perf_counter()
average_order = df.select(
    pl.col("total_sales").mean()
)
print("\n5. Average Order Value")
print(average_order)
print("Time:", round(time.perf_counter() - start, 6))

print("\nPolars analysis completed successfully!")
