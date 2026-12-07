
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_DIR / "sunrise_resource_utilisation.csv")

# Validate each metric independently
bed_valid = (
    (df["total_beds"] > 0) &
    (df["occupied_beds"] >= 0) &
    (df["occupied_beds"] <= df["total_beds"])
)

icu_valid = (
    (df["icu_beds_total"] > 0) &
    (df["icu_beds_occupied"] >= 0) &
    (df["icu_beds_occupied"] <= df["icu_beds_total"])
)

surgery_valid = (
    (df["surgeries_scheduled"] >= 0) &
    (df["surgeries_completed"] >= 0) &
    (df["surgeries_completed"] <= df["surgeries_scheduled"])
)

# Calculate separate metrics using valid records only
summary = []

def add_result(metric, valid_mask, numerator, denominator):
    valid = df.loc[valid_mask]

    if len(valid) == 0 or valid[denominator].sum() == 0:
        value = None
    else:
        value = (
            valid[numerator].sum() /
            valid[denominator].sum()
        ) * 100

    summary.append({
        "Metric": metric,
        "Total Records": len(df),
        "Valid Records": int(valid_mask.sum()),
        "Invalid Records": int((~valid_mask).sum()),
        "Valid Only Percentage": value
    })

add_result(
    "Bed Occupancy",
    bed_valid,
    "occupied_beds",
    "total_beds"
)

add_result(
    "ICU Occupancy",
    icu_valid,
    "icu_beds_occupied",
    "icu_beds_total"
)

add_result(
    "Surgery Completion",
    surgery_valid,
    "surgeries_completed",
    "surgeries_scheduled"
)

result = pd.DataFrame(summary)

result.to_csv(
    OUTPUT_DIR / "resource_quality_summary.csv",
    index=False
)

# Save records that pass all three checks
all_valid = bed_valid & icu_valid & surgery_valid

df.loc[all_valid].to_csv(
    OUTPUT_DIR / "resource_fully_valid_records.csv",
    index=False
)

print("\n========== RESOURCE QUALITY SUMMARY ==========")
print(result.to_string(index=False))

print("\nRecords passing all three checks:", int(all_valid.sum()))
print("Records with one or more issues:", int((~all_valid).sum()))

print("\nFiles saved:")
print("output/resource_quality_summary.csv")
print("output/resource_fully_valid_records.csv")

print("\nRESOURCE QUALITY ANALYSIS COMPLETED")
