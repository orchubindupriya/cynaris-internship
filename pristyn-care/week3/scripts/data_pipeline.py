
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

# Dataset paths
FILES = {
    "appointments": "da_healthcare_appointments.csv",
    "satisfaction": "sunrise_patient_satisfaction.csv",
    "resources": "sunrise_resource_utilisation.csv"
}

# Load datasets
datasets = {}

for name, filename in FILES.items():
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing dataset: {path}")

    df = pd.read_csv(path)
    datasets[name] = df

    print(f"\n{name.upper()} DATA")
    print("Shape:", df.shape)
    print(df.head())

# Data quality profiling
quality_reports = []
cleaned_datasets = {}

for name, df in datasets.items():

    original_rows = len(df)
    original_duplicates = int(df.duplicated().sum())
    missing_cells = int(df.isna().sum().sum())

    missing_report = df.isna().sum()

    # Remove exact duplicate rows
    clean_df = df.drop_duplicates().copy()

    cleaned_datasets[name] = clean_df

    quality_reports.append({
        "Dataset": name,
        "Original Rows": original_rows,
        "Columns": len(df.columns),
        "Missing Cells": missing_cells,
        "Duplicate Rows": original_duplicates,
        "Rows After Duplicate Removal": len(clean_df),
        "Missing Percentage": round(
            missing_cells / (original_rows * len(df.columns)) * 100, 2
        ) if original_rows and len(df.columns) else 0
    })

    # Save missing-value report
    missing_report.to_csv(
        OUTPUT_DIR / f"{name}_missing_values.csv"
    )

    # Save cleaned dataset
    clean_df.to_csv(
        OUTPUT_DIR / f"cleaned_{name}.csv",
        index=False
    )

quality_df = pd.DataFrame(quality_reports)

print("\nDATA QUALITY REPORT")
print(quality_df)

# Appointment baseline metrics
appointments = cleaned_datasets["appointments"]

print("\nAPPOINTMENT COLUMNS")
print(appointments.columns.tolist())

appointment_metrics = []

def add_metric(metric, value):
    appointment_metrics.append({
        "Metric": metric,
        "Value": value
    })

add_metric("Total Appointments", len(appointments))

# Find no-show column
no_show_col = next(
    (c for c in appointments.columns if "no_show" in c.lower()),
    None
)

if no_show_col:
    no_show = pd.to_numeric(
        appointments[no_show_col], errors="coerce"
    )

    no_show_count = int((no_show == 1).sum())
    valid_count = int(no_show.notna().sum())

    add_metric("No-show Appointments", no_show_count)
    add_metric(
        "No-show Rate (%)",
        round(no_show_count / valid_count * 100, 2)
        if valid_count else np.nan
    )

# Group-wise no-show rates
group_reports = {}

if no_show_col:
    for column in appointments.columns:
        if column == no_show_col:
            continue

        if appointments[column].nunique(dropna=True) <= 20:
            temp = appointments.copy()
            temp["_no_show_numeric"] = pd.to_numeric(
                temp[no_show_col], errors="coerce"
            )

            grouped = temp.groupby(column, dropna=False)[
                "_no_show_numeric"
            ].agg(["count", "sum", "mean"]).reset_index()

            grouped["no_show_rate_pct"] = (
                grouped["mean"] * 100
            ).round(2)

            grouped = grouped.rename(columns={
                "count": "appointments",
                "sum": "no_show_count"
            })

            group_reports[column] = grouped

# Satisfaction baseline
satisfaction = cleaned_datasets["satisfaction"]

satisfaction_metrics = [{
    "Metric": "Total Feedback Records",
    "Value": len(satisfaction)
}]

for column in satisfaction.columns:
    if any(word in column.lower() for word in
           ["recommend", "satisfaction", "rating", "score"]):

        counts = satisfaction[column].value_counts(dropna=False)

        for category, count in counts.items():
            satisfaction_metrics.append({
                "Metric": f"{column}: {category}",
                "Value": int(count)
            })

# Resource utilization baseline
resources = cleaned_datasets["resources"]

resource_metrics = [{
    "Metric": "Total Resource Records",
    "Value": len(resources)
}]

for column in resources.columns:
    if any(word in column.lower() for word in
           ["occupancy", "completion", "attendance", "utilisation",
            "utilization", "readmission", "wait"]):

        values = pd.to_numeric(resources[column], errors="coerce")

        if values.notna().any():
            resource_metrics.append({
                "Metric": f"Average {column}",
                "Value": round(values.mean(), 2)
            })

# Save metrics
metrics_sheets = {
    "Data_Quality": quality_df,
    "Appointments": pd.DataFrame(appointment_metrics),
    "Satisfaction": pd.DataFrame(satisfaction_metrics),
    "Resources": pd.DataFrame(resource_metrics)
}

for name, df in metrics_sheets.items():
    df.to_csv(OUTPUT_DIR / f"{name}.csv", index=False)

# Save group-wise reports
for column, report in group_reports.items():
    safe_name = "".join(
        char if char.isalnum() else "_"
        for char in str(column)
    )
    report.to_csv(
        OUTPUT_DIR / f"no_show_by_{safe_name}.csv",
        index=False
    )

# Create Excel workbook
with pd.ExcelWriter(
    OUTPUT_DIR / "baseline_metrics.xlsx",
    engine="openpyxl"
) as writer:

    for name, df in metrics_sheets.items():
        df.to_excel(writer, sheet_name=name, index=False)

    for column, report in group_reports.items():
        sheet = "".join(
            char if char.isalnum() else "_"
            for char in str(column)
        )[:31]

        report.to_excel(
            writer, sheet_name=sheet, index=False
        )

# Create no-show chart
if no_show_col:
    no_show = pd.to_numeric(
        appointments[no_show_col], errors="coerce"
    )

    counts = no_show.value_counts().sort_index()

    plt.figure(figsize=(7, 5))
    counts.plot(kind="bar")
    plt.title("Appointment Attendance Distribution")
    plt.xlabel("No-show (0 = Attended, 1 = No-show)")
    plt.ylabel("Number of Appointments")
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "appointment_attendance.png"
    )
    plt.close()

print("\nPIPELINE COMPLETED SUCCESSFULLY!")
print("Check the output folder:", OUTPUT_DIR)
