
import pandas as pd
import os

# Dataset folder
folder = "."

# Three CSV files
files = [
    "da_healthcare_appointments.csv",
    "sunrise_patient_satisfaction.csv",
    "sunrise_resource_utilisation.csv"
]

# Inspect each dataset
for file in files:

    print("\n" + "=" * 60)
    print("DATASET:", file)
    print("=" * 60)

    if os.path.exists(os.path.join(folder, file)):

        df = pd.read_csv(os.path.join(folder, file))

        # Number of rows and columns
        print("\n1. Dataset Size:")
        print("Rows and Columns:", df.shape)

        # Column names
        print("\n2. Column Names:")
        print(df.columns.tolist())

        # First five records
        print("\n3. First 5 Records:")
        print(df.head())

        # Missing values
        print("\n4. Missing Values:")
        print(df.isnull().sum())

        # Duplicate records
        print("\n5. Duplicate Records:")
        print(df.duplicated().sum())

        # Data types
        print("\n6. Data Types:")
        print(df.dtypes)

    else:
        print("File not found:", file)
