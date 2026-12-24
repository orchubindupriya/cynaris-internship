
import duckdb
import time

file_path = "week5/day4-polars/retail_sales_100k.csv"

# Connect to DuckDB
con = duckdb.connect()

# Load CSV
start = time.perf_counter()
con.execute(f"""
    CREATE TABLE retail AS
    SELECT * FROM read_csv_auto('{file_path}')
""")
load_time = time.perf_counter() - start

print("DUCKDB DATA ANALYSIS")
print("--------------------")

rows = con.execute("SELECT COUNT(*) FROM retail").fetchone()[0]
columns = len(con.execute("DESCRIBE retail").fetchall())

print("Rows:", rows)
print("Columns:", columns)
print("Loading time:", round(load_time, 6), "seconds")

queries = {
    "1. Total Sales": """
        SELECT SUM(total_sales) FROM retail
    """,
    "2. Sales by City": """
        SELECT city, SUM(total_sales) AS total_sales
        FROM retail GROUP BY city
    """,
    "3. Sales by Product": """
        SELECT product, SUM(total_sales) AS total_sales
        FROM retail GROUP BY product
    """,
    "4. Sales by Category": """
        SELECT category, SUM(total_sales) AS total_sales
        FROM retail GROUP BY category
    """,
    "5. Average Order Value": """
        SELECT AVG(total_sales) FROM retail
    """
}

for title, query in queries.items():
    start = time.perf_counter()
    result = con.execute(query).fetchall()
    elapsed = time.perf_counter() - start

    print("\n" + title)
    print(result)
    print("Time:", round(elapsed, 6), "seconds")

print("\nDuckDB analysis completed successfully!")

con.close()
