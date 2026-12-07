
import pandas as pd

file_path = "data/sunrise_resource_utilisation.csv"
df = pd.read_csv(file_path)

print("\n========== RESOURCE DATA INVESTIGATION ==========")

# 1. Check bed capacity
bed_issues = df[df["occupied_beds"] > df["total_beds"]]

print("\n1. BED CAPACITY ISSUES")
print("Number of records:", len(bed_issues))
print(
    bed_issues[
        ["record_id", "hospital", "department", "date",
         "total_beds", "occupied_beds"]
    ].head(15).to_string(index=False)
)

# 2. Check ICU capacity
icu_issues = df[df["icu_beds_occupied"] > df["icu_beds_total"]]

print("\n2. ICU CAPACITY ISSUES")
print("Number of records:", len(icu_issues))
print(
    icu_issues[
        ["record_id", "hospital", "department", "date",
         "icu_beds_total", "icu_beds_occupied"]
    ].head(15).to_string(index=False)
)

# 3. Check surgery counts
surgery_issues = df[
    df["surgeries_completed"] > df["surgeries_scheduled"]
]

print("\n3. SURGERY COUNT ISSUES")
print("Number of records:", len(surgery_issues))
print(
    surgery_issues[
        ["record_id", "hospital", "department", "date",
         "surgeries_scheduled", "surgeries_completed"]
    ].head(15).to_string(index=False)
)

# 4. Save all problematic records for review
all_issues = df[
    (df["occupied_beds"] > df["total_beds"]) |
    (df["icu_beds_occupied"] > df["icu_beds_total"]) |
    (df["surgeries_completed"] > df["surgeries_scheduled"])
]

all_issues.to_csv(
    "output/resource_validation_issues.csv",
    index=False
)

print("\nTotal records with one or more issues:", len(all_issues))
print("Issue records saved to output/resource_validation_issues.csv")
print("\nINVESTIGATION COMPLETED")
