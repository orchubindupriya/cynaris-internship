
import pandas as pd

columns = [
    "order_id", "customer_name", "product",
    "category", "amount", "city", "discount_percent"
]

df = pd.read_csv(
    "cleaned_dataset.csv",
    header=None,
    names=columns
)

# Inject 3 intentional errors
df.loc[0, "order_id"] = None          # Error 1: Missing Order ID
df.loc[1, "amount"] = -500            # Error 2: Negative amount
df.loc[2, "discount_percent"] = 150   # Error 3: Invalid discount

df.to_csv("orders_with_errors.csv", index=False)

print("3 intentional errors added!")
print(df.head(3).to_string(index=False))
