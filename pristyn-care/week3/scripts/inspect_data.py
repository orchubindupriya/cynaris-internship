
import pandas as pd
from pathlib import Path

data_dir = Path(__file__).resolve().parent.parent / "data"

files = {
    "APPOINTMENTS": "da_healthcare_appointments.csv",
    "SATISFACTION": "sunrise_patient_satisfaction.csv",
    "RESOURCES": "sunrise_resource_utilisation.csv"
}

for name, filename in files.items():

    df = pd.read_csv(data_dir / filename)

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    print("\nRows and Columns:", df.shape)

    print("\nColumn Names:")
    for col in df.columns:
        print("-", col)

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    print(df.isna().sum())

    print("\nNumeric Summary:")
    print(df.describe().to_string())

print("\nINSPECTION COMPLETED")
