
import pandas as pd

df = pd.read_csv("week5/day1-pandasai/indian_retail_sales.csv")

print("DATASET SHAPE:", df.shape)

print("\nCOLUMN DETAILS:")
print(df.dtypes)

print("\nNUMERICAL SUMMARY:")
print(df.describe(include="all"))

print("\nMISSING VALUES:")
print(df.isnull().sum())

print("\nCATEGORICAL VALUE COUNTS:")
for col in df.select_dtypes(include="object").columns:
    print(f"\n{col}:")
    print(df[col].value_counts())

print("\nCORRELATION:")
print(df.corr(numeric_only=True).round(2))
