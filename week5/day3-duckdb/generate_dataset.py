
import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)

n = 100_000

products = ["Laptop", "Mobile", "Tablet", "Headphones", "Keyboard"]
categories = ["Electronics", "Accessories", "Computers"]
cities = ["Bengaluru", "Chennai", "Hyderabad", "Mumbai", "Delhi"]

df = pd.DataFrame({
    "order_id": range(1, n + 1),
    "product": np.random.choice(products, n),
    "category": np.random.choice(categories, n),
    "city": np.random.choice(cities, n),
    "quantity": np.random.randint(1, 10, n),
    "unit_price": np.random.randint(500, 80000, n)
})

df["total_sales"] = df["quantity"] * df["unit_price"]

output = Path(__file__).parent / "data" / "retail_sales_100k.csv"
df.to_csv(output, index=False)

print("Dataset created successfully!")
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Saved to:", output)
print(df.head())
