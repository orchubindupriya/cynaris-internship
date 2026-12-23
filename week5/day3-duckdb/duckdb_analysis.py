
import duckdb
from pathlib import Path
import time

data_path = Path(__file__).parent / "data" / "retail_sales_100k.csv"

con = duckdb.connect(database=":memory:")

# Load CSV into DuckDB
con.execute("""
CREATE TABLE sales AS
SELECT * FROM read_csv_auto(?)
""", [str(data_path)])

print("Dataset loaded into DuckDB!")
print("Total rows:", con.execute("SELECT COUNT(*) FROM sales").fetchone()[0])

# Query 1: Total sales
print("\n1. Total Sales")
print(con.execute("""
SELECT SUM(total_sales) AS total_revenue
FROM sales
""").df())

# Query 2: Sales by city
print("\n2. Sales by City")
print(con.execute("""
SELECT city, SUM(total_sales) AS revenue
FROM sales
GROUP BY city
ORDER BY revenue DESC
""").df())

# Query 3: Sales by product
print("\n3. Sales by Product")
print(con.execute("""
SELECT product, SUM(total_sales) AS revenue
FROM sales
GROUP BY product
ORDER BY revenue DESC
""").df())

# Query 4: Average order value
print("\n4. Average Order Value")
print(con.execute("""
SELECT AVG(total_sales) AS average_order_value
FROM sales
""").df())

# Query 5: Category performance
print("\n5. Category Performance")
print(con.execute("""
SELECT category,
       COUNT(*) AS total_orders,
       SUM(total_sales) AS revenue,
       AVG(total_sales) AS average_sales
FROM sales
GROUP BY category
ORDER BY revenue DESC
""").df())

con.close()
print("\nDuckDB analysis completed successfully!")
