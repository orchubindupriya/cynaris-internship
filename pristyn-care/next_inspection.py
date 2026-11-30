import pandas as pd

files = [
    "da_healthcare_appointments.csv",
    "sunrise_patient_satisfaction.csv",
    "sunrise_resource_utilisation.csv"
]

for file in files:
    print("\n" + "=" * 55)
    print("FILE:", file)
    print("=" * 55)

    df = pd.read_csv(file)

    for col in df.columns:
        if col in [
            "no_show", "specialty", "department",
            "insurance_type", "patient_age_group",
            "patient_type", "hospital", "would_recommend"
        ]:
            print(f"\n{col} values:")
            print(df[col].value_counts(dropna=False).head(15))

    for col in ["booking_date", "appointment_date", "survey_date", "date"]:
        if col in df.columns:
            dates = pd.to_datetime(df[col], errors="coerce")
            print(f"\n{col} date range:")
            print("Start:", dates.min())
            print("End:", dates.max())