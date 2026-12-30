

import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR.parent.parent / "week5" / "day1-pandasai" / "indian_retail_sales.csv"
DB_PATH = BASE_DIR / "data" / "retail_sales.db"

print("Reading CSV:", CSV_PATH)

df = pd.read_csv(CSV_PATH)

print("Dataset shape:", df.shape)

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

with sqlite3.connect(DB_PATH) as conn:
    df.to_sql("retail_sales", conn, if_exists="replace", index=False)

    count = conn.execute(
        "SELECT COUNT(*) FROM retail_sales"
    ).fetchone()[0]

    print("\nDatabase created successfully!")
    print("Database path:", DB_PATH)
    print("Table name: retail_sales")
    print("Total records:", count)

    print("\nColumns:")
    for column in conn.execute("PRAGMA table_info(retail_sales)"):
        print(column[1], "-", column[2])

    print("\nFirst five records:")
    for row in conn.execute("SELECT * FROM retail_sales LIMIT 5"):
        print(row)

print("\nW6D1 database setup completed!")
