
import pandas as pd
import numpy as np

# 1. Load dataset
df = pd.read_csv("sales_export.csv")

print("Original Dataset:")
print(df.head())

# 2. Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 3. Check duplicate records
print("\nDuplicate Rows:")
print(df.duplicated().sum())

# 4. Remove duplicates
df = df.drop_duplicates()

# 5. Handle missing numerical values
for col in df.select_dtypes(include="number").columns:
    df[col] = df[col].fillna(df[col].median())

# 6. Handle missing categorical values
for col in df.select_dtypes(include="object").columns:
    if df[col].isnull().sum() > 0:
        df[col] = df[col].fillna(df[col].mode()[0])

# 7. Standardise text values
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip()

# 8. Detect outliers using IQR
for col in df.select_dtypes(include="number").columns:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)

    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = ((df[col] < lower) | (df[col] > upper)).sum()

    print(f"{col} Outliers: {outliers}")

    # Cap outliers
    df[col] = df[col].clip(lower, upper)

# 9. Save cleaned dataset
df.to_csv("cleaned_dataset.csv", index=False)

print("\nCleaned Dataset:")
print(df.head())

print("\nRemaining Missing Values:")
print(df.isnull().sum())

print("\nRemaining Duplicates:")
print(df.duplicated().sum())

print("\nData Cleaning Completed!")
