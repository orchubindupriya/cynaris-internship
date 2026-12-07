import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ============================================================
# PRISTYN CARE - WEEK 3 BASELINE ANALYSIS
# Includes resource data-quality checks and provisional KPIs
# ============================================================

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
OUTPUT = BASE / "output"
OUTPUT.mkdir(exist_ok=True)

# Load original datasets (source files are never modified)
appointments = pd.read_csv(DATA / "da_healthcare_appointments.csv")
satisfaction = pd.read_csv(DATA / "sunrise_patient_satisfaction.csv")
resources = pd.read_csv(DATA / "sunrise_resource_utilisation.csv")

# Convert date columns safely
for df, columns in [
    (appointments, ["booking_date", "appointment_date"]),
    (satisfaction, ["survey_date"]),
    (resources, ["date"])
]:
    for col in columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

# ------------------------------------------------------------
# 1. DATA VALIDATION
# ------------------------------------------------------------

validation = []

def add_check(name, failed_count, details):
    failed_count = int(failed_count)
    validation.append({
        "Check": name,
        "Failed Records": failed_count,
        "Status": "PASS" if failed_count == 0 else "REVIEW",
        "Details": details
    })

add_check(
    "Appointment no_show is 0 or 1",
    (~appointments["no_show"].isin([0, 1])).sum(),
    "Expected binary values 0 or 1"
)

rating_columns = [
    "doctor_rating",
    "nurse_rating",
    "cleanliness_rating",
    "billing_clarity_rating",
    "overall_satisfaction"
]

for col in rating_columns:
    add_check(
        f"{col} is between 1 and 5",
        (~satisfaction[col].between(1, 5)).sum(),
        "Expected rating range: 1 to 5"
    )

# Resource validation masks. These are independent checks.
bed_valid = (
    resources["total_beds"].gt(0)
    & resources["occupied_beds"].ge(0)
    & resources["occupied_beds"].le(resources["total_beds"])
)

icu_valid = (
    resources["icu_beds_total"].gt(0)
    & resources["icu_beds_occupied"].ge(0)
    & resources["icu_beds_occupied"].le(resources["icu_beds_total"])
)

surgery_valid = (
    resources["surgeries_scheduled"].ge(0)
    & resources["surgeries_completed"].ge(0)
    & resources["surgeries_completed"].le(resources["surgeries_scheduled"])
)

doctor_attendance_valid = resources["doctor_attendance_pct"].between(0, 100)
nurse_attendance_valid = resources["nurse_attendance_pct"].between(0, 100)

add_check(
    "Occupied beds do not exceed total beds and totals are positive",
    (~bed_valid).sum(),
    "Requires total_beds > 0 and 0 <= occupied_beds <= total_beds"
)
add_check(
    "Occupied ICU beds do not exceed total ICU beds and totals are positive",
    (~icu_valid).sum(),
    "Requires icu_beds_total > 0 and 0 <= icu_beds_occupied <= icu_beds_total"
)
add_check(
    "Completed surgeries do not exceed scheduled surgeries",
    (~surgery_valid).sum(),
    "Requires 0 <= surgeries_completed <= surgeries_scheduled"
)
add_check(
    "Doctor attendance percentages are between 0 and 100",
    (~doctor_attendance_valid).sum(),
    "Expected percentages between 0 and 100"
)
add_check(
    "Nurse attendance percentages are between 0 and 100",
    (~nurse_attendance_valid).sum(),
    "Expected percentages between 0 and 100"
)

validation_df = pd.DataFrame(validation)

# Create row-level resource issue report
resource_issues = resources.copy()
resource_issues["bed_capacity_issue"] = ~bed_valid
resource_issues["icu_capacity_issue"] = ~icu_valid
resource_issues["surgery_count_issue"] = ~surgery_valid
resource_issues["has_any_resource_issue"] = (
    resource_issues["bed_capacity_issue"]
    | resource_issues["icu_capacity_issue"]
    | resource_issues["surgery_count_issue"]
)
resource_issues = resource_issues[
    resource_issues["has_any_resource_issue"]
].copy()

resource_quality_summary = pd.DataFrame([
    {
        "Metric": "Bed Occupancy",
        "Total Records": len(resources),
        "Valid Records": int(bed_valid.sum()),
        "Invalid Records": int((~bed_valid).sum()),
        "Valid Only Percentage": (
            resources.loc[bed_valid, "occupied_beds"].sum()
            / resources.loc[bed_valid, "total_beds"].sum() * 100
            if resources.loc[bed_valid, "total_beds"].sum() > 0 else np.nan
        )
    },
    {
        "Metric": "ICU Occupancy",
        "Total Records": len(resources),
        "Valid Records": int(icu_valid.sum()),
        "Invalid Records": int((~icu_valid).sum()),
        "Valid Only Percentage": (
            resources.loc[icu_valid, "icu_beds_occupied"].sum()
            / resources.loc[icu_valid, "icu_beds_total"].sum() * 100
            if resources.loc[icu_valid, "icu_beds_total"].sum() > 0 else np.nan
        )
    },
    {
        "Metric": "Surgery Completion",
        "Total Records": len(resources),
        "Valid Records": int(surgery_valid.sum()),
        "Invalid Records": int((~surgery_valid).sum()),
        "Valid Only Percentage": (
            resources.loc[surgery_valid, "surgeries_completed"].sum()
            / resources.loc[surgery_valid, "surgeries_scheduled"].sum() * 100
            if resources.loc[surgery_valid, "surgeries_scheduled"].sum() > 0 else np.nan
        )
    }
])

all_resource_valid = bed_valid & icu_valid & surgery_valid
overall_valid_count = int(all_resource_valid.sum())
overall_issue_count = int((~all_resource_valid).sum())

# ------------------------------------------------------------
# 2. APPOINTMENT BASELINE
# ------------------------------------------------------------

appointment_kpis = pd.DataFrame([
    ["Total Appointments", len(appointments)],
    ["Unique Patients", appointments["patient_id"].nunique()],
    ["No-show Appointments", (appointments["no_show"] == 1).sum()],
    ["Attended Appointments", (appointments["no_show"] == 0).sum()],
    ["No-show Rate (%)", appointments["no_show"].mean() * 100],
    ["Attendance Rate (%)", (1 - appointments["no_show"].mean()) * 100],
    ["Average Waiting Time (mins)", appointments["wait_time_mins"].mean()],
    ["Average Consultation Time (mins)", appointments["consultation_mins"].mean()]
], columns=["Metric", "Value"])

def no_show_group(column):
    result = appointments.groupby(column, dropna=False).agg(
        appointments=("appointment_id", "count"),
        no_shows=("no_show", "sum")
    ).reset_index()

    result["no_show_rate_pct"] = (
        result["no_shows"] / result["appointments"] * 100
    ).round(2)

    return result.sort_values("no_show_rate_pct", ascending=False)

specialty = no_show_group("specialty")
department = no_show_group("department")
insurance = no_show_group("insurance_type")
age_group = no_show_group("patient_age_group")
reason = no_show_group("reason")

# ------------------------------------------------------------
# 3. PATIENT SATISFACTION
# ------------------------------------------------------------

satisfaction_kpis = []

for col in rating_columns:
    satisfaction_kpis.append({
        "Metric": f"Average {col}",
        "Value": round(satisfaction[col].mean(), 2)
    })
    satisfaction_kpis.append({
        "Metric": f"Positive {col} ratings (4 or 5) %",
        "Value": round(satisfaction[col].isin([4, 5]).mean() * 100, 2)
    })

satisfaction_kpis.extend([
    {
        "Metric": "Total Survey Responses",
        "Value": len(satisfaction)
    },
    {
        "Metric": "Missing Feedback Comments",
        "Value": satisfaction["feedback_comment"].isna().sum()
    },
    {
        "Metric": "Feedback Comment Completion %",
        "Value": round(satisfaction["feedback_comment"].notna().mean() * 100, 2)
    }
])

satisfaction_kpis = pd.DataFrame(satisfaction_kpis)

recommendation = (
    satisfaction["would_recommend"]
    .value_counts()
    .rename_axis("Response")
    .reset_index(name="Count")
)
recommendation["Percentage"] = (
    recommendation["Count"] / len(satisfaction) * 100
).round(2)

# ------------------------------------------------------------
# 4. RESOURCE UTILIZATION
# ------------------------------------------------------------

# Keep raw, unvalidated metrics visible for audit, but label them clearly.
raw_bed_pct = (
    resources["occupied_beds"].sum() / resources["total_beds"].sum() * 100
    if resources["total_beds"].sum() > 0 else np.nan
)
raw_icu_pct = (
    resources["icu_beds_occupied"].sum() / resources["icu_beds_total"].sum() * 100
    if resources["icu_beds_total"].sum() > 0 else np.nan
)
raw_surgery_pct = (
    resources["surgeries_completed"].sum() / resources["surgeries_scheduled"].sum() * 100
    if resources["surgeries_scheduled"].sum() > 0 else np.nan
)

bed_valid_pct = resource_quality_summary.loc[
    resource_quality_summary["Metric"] == "Bed Occupancy",
    "Valid Only Percentage"
].iloc[0]
icu_valid_pct = resource_quality_summary.loc[
    resource_quality_summary["Metric"] == "ICU Occupancy",
    "Valid Only Percentage"
].iloc[0]
surgery_valid_pct = resource_quality_summary.loc[
    resource_quality_summary["Metric"] == "Surgery Completion",
    "Valid Only Percentage"
].iloc[0]

resource_kpis = pd.DataFrame([
    ["Total Resource Records", len(resources), "Source record count"],
    ["Bed Occupancy - Valid Records Only (%)", bed_valid_pct, "PROVISIONAL - 225 valid records; confirm source data"],
    ["ICU Occupancy - Valid Records Only (%)", icu_valid_pct, "PROVISIONAL - 225 valid records; confirm source data"],
    ["Surgery Completion - Valid Records Only (%)", surgery_valid_pct, "PROVISIONAL - 218 valid records; confirm source data"],
    ["Bed Occupancy - Raw Unvalidated (%)", raw_bed_pct, "DO NOT USE - includes invalid capacity records"],
    ["ICU Occupancy - Raw Unvalidated (%)", raw_icu_pct, "DO NOT USE - includes invalid capacity records"],
    ["Surgery Completion - Raw Unvalidated (%)", raw_surgery_pct, "DO NOT USE - includes invalid surgery counts"],
    ["Doctor Attendance (%)", resources["doctor_attendance_pct"].mean(), "Check passed: values between 0 and 100"],
    ["Nurse Attendance (%)", resources["nurse_attendance_pct"].mean(), "Check passed: values between 0 and 100"],
    ["Average Patient Waiting Time (mins)", resources["avg_patient_wait_mins"].mean(), "Descriptive average; confirm source definitions"],
    ["Average Readmission Count", resources["readmission_count"].mean(), "Descriptive average; confirm source definitions"],
    ["Records Passing All Three Resource Checks", overall_valid_count, "Only records passing bed, ICU and surgery checks"],
    ["Records With One or More Resource Issues", overall_issue_count, "Requires source-owner review"]
], columns=["Metric", "Value", "Data Quality Note"])

# Hospital-level resource summary based on valid records for each metric.
# Each metric uses its own validity mask; counts are shown to avoid hiding exclusions.
hospital_bed = resources.loc[bed_valid].groupby("hospital").agg(
    valid_bed_records=("record_id", "count"),
    total_beds=("total_beds", "sum"),
    occupied_beds=("occupied_beds", "sum")
).reset_index()
hospital_bed["bed_occupancy_pct_valid_only"] = (
    hospital_bed["occupied_beds"] / hospital_bed["total_beds"] * 100
).round(2)

hospital_icu = resources.loc[icu_valid].groupby("hospital").agg(
    valid_icu_records=("record_id", "count"),
    total_icu_beds=("icu_beds_total", "sum"),
    occupied_icu_beds=("icu_beds_occupied", "sum")
).reset_index()
hospital_icu["icu_occupancy_pct_valid_only"] = (
    hospital_icu["occupied_icu_beds"] / hospital_icu["total_icu_beds"] * 100
).round(2)

hospital_surgery = resources.loc[surgery_valid].groupby("hospital").agg(
    valid_surgery_records=("record_id", "count"),
    surgeries_scheduled=("surgeries_scheduled", "sum"),
    surgeries_completed=("surgeries_completed", "sum")
).reset_index()
hospital_surgery["surgery_completion_pct_valid_only"] = (
    hospital_surgery["surgeries_completed"]
    / hospital_surgery["surgeries_scheduled"].replace(0, np.nan) * 100
).round(2)

hospital_resources = (
    hospital_bed.merge(hospital_icu, on="hospital", how="outer")
    .merge(hospital_surgery, on="hospital", how="outer")
)

# Other hospital averages are descriptive and not capacity-derived.
hospital_other = resources.groupby("hospital").agg(
    avg_doctor_attendance=("doctor_attendance_pct", "mean"),
    avg_nurse_attendance=("nurse_attendance_pct", "mean"),
    avg_wait_mins=("avg_patient_wait_mins", "mean")
).reset_index()

hospital_resources = hospital_resources.merge(
    hospital_other, on="hospital", how="left"
)

# ------------------------------------------------------------
# 5. DATA LIMITATIONS
# ------------------------------------------------------------

data_limitations = pd.DataFrame([
    ["Resource dataset identity",
     "The supplied resource file is named sunrise_resource_utilisation.csv.",
     "Confirm whether it is intended to represent Pristyn Care before attributing results to the client."],
    ["Bed capacity",
     "175 of 400 records fail the bed-capacity validation.",
     "Do not use raw bed occupancy. Request corrected source records."],
    ["ICU capacity",
     "175 of 400 records fail the ICU-capacity validation.",
     "Do not use raw ICU occupancy. Request corrected source records."],
    ["Surgery counts",
     "182 of 400 records fail the completed-versus-scheduled validation.",
     "Do not use raw surgery completion. Request corrected source records."],
    ["Overall resource quality",
     f"{overall_valid_count} of 400 records pass all three checks; {overall_issue_count} have one or more issues.",
     "Treat valid-only resource metrics as provisional, not confirmed operational KPIs."],
    ["Patient funnel",
     "The supplied datasets do not provide complete ad click, enquiry, consultation, diagnostics, booking, surgery and follow-up stage counts.",
     "Request stage-level funnel data before calculating funnel conversion or drop-off."],
    ["Revenue impact",
     "The supplied datasets do not provide the required revenue or contribution-margin values for the funnel model.",
     "Request revenue per completed surgery or an approved financial assumption before estimating revenue impact."],
    ["Statistical significance",
     "The supplied appointment data measures appointment attendance, not the full patient acquisition-to-surgery funnel.",
     "Do not describe appointment no-show differences as funnel leakage significance."]
], columns=["Area", "Observed Limitation", "Recommended Action"])

# ------------------------------------------------------------
# 6. EXPORT EXCEL AND CSV REPORTS
# ------------------------------------------------------------

sheets = {
    "Data_Validation": validation_df,
    "Appointment_KPIs": appointment_kpis,
    "Specialty_No_Show": specialty,
    "Department_No_Show": department,
    "Insurance_No_Show": insurance,
    "Age_Group_No_Show": age_group,
    "Reason_No_Show": reason,
    "Satisfaction_KPIs": satisfaction_kpis,
    "Recommendation": recommendation,
    "Resource_KPIs": resource_kpis,
    "Resource_Quality": resource_quality_summary,
    "Resource_Issues": resource_issues,
    "Hospital_Resources": hospital_resources,
    "Data_Limitations": data_limitations
}

excel_path = OUTPUT / "Pristyn_Care_Week3_Baseline.xlsx"

with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    for sheet_name, frame in sheets.items():
        frame.to_excel(writer, sheet_name=sheet_name, index=False)

for sheet_name, frame in sheets.items():
    frame.to_csv(OUTPUT / f"{sheet_name}.csv", index=False)

# Also save the resource records passing all three validation checks.
resources.loc[all_resource_valid].to_csv(
    OUTPUT / "resource_fully_valid_records.csv",
    index=False
)
resource_issues.to_csv(
    OUTPUT / "resource_validation_issues.csv",
    index=False
)
resource_quality_summary.to_csv(
    OUTPUT / "resource_quality_summary.csv",
    index=False
)

# ------------------------------------------------------------
# 7. VISUALIZATIONS
# ------------------------------------------------------------

plt.figure(figsize=(10, 6))
specialty.plot(
    x="specialty", y="no_show_rate_pct",
    kind="bar", legend=False, figsize=(10, 6)
)
plt.title("Appointment No-show Rate by Specialty")
plt.xlabel("Specialty")
plt.ylabel("No-show Rate (%)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(OUTPUT / "specialty_no_show_analysis.png")
plt.close()

plt.figure(figsize=(8, 5))
recommendation.plot(
    x="Response", y="Percentage",
    kind="bar", legend=False, figsize=(8, 5)
)
plt.title("Patient Recommendation Distribution")
plt.ylabel("Percentage (%)")
plt.tight_layout()
plt.savefig(OUTPUT / "patient_recommendation_analysis.png")
plt.close()

plt.figure(figsize=(9, 5))
hospital_resources.plot(
    x="hospital",
    y="bed_occupancy_pct_valid_only",
    kind="bar", legend=False, figsize=(9, 5)
)
plt.title("Bed Occupancy by Hospital - Valid Records Only")
plt.ylabel("Bed Occupancy (%)")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig(OUTPUT / "hospital_bed_occupancy.png")
plt.close()

# ------------------------------------------------------------
# 8. FINAL SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("PRISTYN CARE - WEEK 3 BASELINE ANALYSIS")
print("=" * 60)

print("\nDATA VALIDATION")
print(validation_df.to_string(index=False))

print("\nAPPOINTMENT KPIs")
print(appointment_kpis.to_string(index=False))

print("\nSATISFACTION KPIs")
print(satisfaction_kpis.to_string(index=False))

print("\nRESOURCE QUALITY SUMMARY")
print(resource_quality_summary.to_string(index=False))

print("\nRESOURCE KPIs")
print(resource_kpis.to_string(index=False))

print("\nOVERALL RESOURCE VALIDATION")
print("Records passing all three checks:", overall_valid_count)
print("Records with one or more issues:", overall_issue_count)

print("\nSPECIALTY NO-SHOW ANALYSIS")
print(specialty.to_string(index=False))

print("\nFINAL EXCEL REPORT CREATED:")
print(excel_path)

print("\nBASELINE ANALYSIS COMPLETED")
