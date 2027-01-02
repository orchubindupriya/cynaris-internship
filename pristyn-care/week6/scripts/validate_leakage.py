
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.stats import chi2_contingency
from statsmodels.stats.proportion import proportion_confint

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "week4" / "data" / "p206_leads.csv"
OUTPUT_DIR = ROOT / "week6" / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_FILE)

# --------------------------------------------------
# FUNNEL DEFINITION
# --------------------------------------------------
stages = [
    ("Ad click", None),
    ("Enquiry", "enquiry"),
    ("Consultation", "consultation"),
    ("Diagnostics", "diagnostics"),
    ("Booking", "booking"),
    ("Surgery", "surgery"),
    ("Follow-up", "follow_up"),
]

segments = ["channel", "city", "procedure"]
funnel_columns = [column for _, column in stages[1:]]

# --------------------------------------------------
# DATA QUALITY CHECKS
# --------------------------------------------------
missing_funnel = int(df[funnel_columns].isnull().sum().sum())

binary_valid = all(
    set(df[column].dropna().unique()).issubset({0, 1})
    for column in funnel_columns
)

if missing_funnel > 0:
    raise ValueError("Missing values found in funnel columns.")

if not binary_valid:
    raise ValueError("Non-binary values found in funnel columns.")

# --------------------------------------------------
# TRANSITION-LEVEL LEAKAGE ANALYSIS
# --------------------------------------------------
transition_results = []
segment_results = []
test_results = []

for i in range(1, len(stages)):
    previous_name, previous_column = stages[i - 1]
    current_name, current_column = stages[i]

    transition = f"{previous_name} to {current_name}"

    if previous_column is None:
        eligible = df.copy()
    else:
        eligible = df[df[previous_column] == 1].copy()

    total = len(eligible)
    completed = int(eligible[current_column].sum())
    dropped = total - completed

    if total == 0:
        raise ValueError(f"No eligible leads for {transition}")

    dropoff_rate = dropped / total
    conversion_rate = completed / total

    # Wilson 95% confidence interval for drop-off
    ci_low, ci_high = proportion_confint(
        dropped, total, alpha=0.05, method="wilson"
    )

    transition_results.append({
        "Transition": transition,
        "Eligible_leads": total,
        "Completed": completed,
        "Dropped": dropped,
        "Conversion_pct": round(conversion_rate * 100, 2),
        "Dropoff_pct": round(dropoff_rate * 100, 2),
        "Dropoff_CI_95_Lower": round(ci_low * 100, 2),
        "Dropoff_CI_95_Upper": round(ci_high * 100, 2),
    })

    # --------------------------------------------------
    # SEGMENT ANALYSIS AND CHI-SQUARE TESTS
    # --------------------------------------------------
    for segment in segments:

        grouped = eligible.groupby(segment)[current_column].agg(
            Eligible_leads="count",
            Completed="sum"
        ).reset_index()

        grouped["Dropped"] = (
            grouped["Eligible_leads"] - grouped["Completed"]
        )

        grouped["Dropoff_pct"] = (
            grouped["Dropped"] / grouped["Eligible_leads"] * 100
        ).round(2)

        for _, row in grouped.iterrows():
            segment_results.append({
                "Transition": transition,
                "Segment": segment,
                "Group": row[segment],
                "Eligible_leads": int(row["Eligible_leads"]),
                "Completed": int(row["Completed"]),
                "Dropped": int(row["Dropped"]),
                "Dropoff_pct": row["Dropoff_pct"],
            })

        table = pd.crosstab(
            eligible[segment],
            eligible[current_column]
        ).reindex(columns=[0, 1], fill_value=0)

        if table.shape[0] >= 2 and (table.sum(axis=0) > 0).all():
            chi2, p_value, dof, expected = chi2_contingency(
                table, correction=False
            )

            n = table.to_numpy().sum()
            denominator = n * min(
                table.shape[0] - 1,
                table.shape[1] - 1
            )

            cramers_v = np.sqrt(chi2 / denominator)

            test_results.append({
                "Transition": transition,
                "Segment": segment,
                "Chi_square": round(chi2, 4),
                "Degrees_of_freedom": dof,
                "P_value": p_value,
                "Cramers_V": round(cramers_v, 4),
                "Minimum_expected_count": round(expected.min(), 2),
                "Expected_count_check": bool((expected >= 5).all()),
            })

# --------------------------------------------------
# TOP THREE LEAKAGE POINTS
# --------------------------------------------------
transitions_df = pd.DataFrame(transition_results)

top_three = transitions_df.nlargest(
    3, "Dropoff_pct"
).reset_index(drop=True)

top_three.insert(0, "Rank", range(1, len(top_three) + 1))

# --------------------------------------------------
# HOLM MULTIPLE-TESTING CORRECTION
# --------------------------------------------------
tests = pd.DataFrame(test_results)

if not tests.empty:
    p_values = tests["P_value"].to_numpy()
    order = np.argsort(p_values)
    adjusted = np.empty(len(p_values))

    running_max = 0

    for rank, index in enumerate(order):
        corrected = (len(p_values) - rank) * p_values[index]
        running_max = max(running_max, corrected)
        adjusted[index] = min(running_max, 1.0)

    tests["Holm_adjusted_p"] = adjusted
    tests["Significant_at_0_05"] = (
        tests["Holm_adjusted_p"] < 0.05
    )

# --------------------------------------------------
# SEQUENTIAL VALIDATION
# --------------------------------------------------
violations = 0

for i in range(2, len(stages)):
    previous_column = stages[i - 1][1]
    current_column = stages[i][1]

    violations += int(
        (
            (df[current_column] == 1)
            & (df[previous_column] == 0)
        ).sum()
    )

# --------------------------------------------------
# SAVE OUTPUT FILES
# --------------------------------------------------
transitions_df.to_csv(
    OUTPUT_DIR / "transition_leakage_validation.csv",
    index=False
)

top_three.to_csv(
    OUTPUT_DIR / "top3_leakage_validation.csv",
    index=False
)

pd.DataFrame(segment_results).to_csv(
    OUTPUT_DIR / "segment_dropoff_validation.csv",
    index=False
)

tests.to_csv(
    OUTPUT_DIR / "statistical_tests_validated.csv",
    index=False
)

# --------------------------------------------------
# METHODOLOGY AND ASSUMPTIONS REPORT
# --------------------------------------------------
with open(
    OUTPUT_DIR / "methodology_assumptions.txt",
    "w",
    encoding="utf-8"
) as report:

    report.write("PRISTYN CARE - WEEK 6 DEEP-DIVE VALIDATION\n")
    report.write("=" * 55 + "\n\n")

    report.write(f"Total records: {len(df)}\n")
    report.write(f"Missing funnel values: {missing_funnel}\n")
    report.write(f"Binary funnel validation: {binary_valid}\n")
    report.write(f"Sequential stage violations: {violations}\n\n")

    report.write("FUNNEL SEQUENCE\n")
    report.write(" -> ".join(stage[0] for stage in stages) + "\n\n")

    report.write("METHODOLOGY\n")
    report.write(
        "Each transition uses only leads eligible at the "
        "immediately preceding stage.\n"
    )
    report.write(
        "Drop-off rate = dropped leads / eligible leads.\n"
    )
    report.write(
        "Conversion rate = completed leads / eligible leads.\n"
    )
    report.write(
        "95% Wilson confidence intervals are calculated "
        "for overall transition drop-off rates.\n"
    )
    report.write(
        "Chi-square tests assess associations between "
        "segment categories and stage completion.\n"
    )
    report.write(
        "Holm correction is applied across all available "
        "transition-segment tests.\n\n"
    )

    report.write("ASSUMPTIONS AND LIMITATIONS\n")
    report.write(
        "1. Each row represents one lead.\n"
        "2. Funnel stage indicators are binary.\n"
        "3. The supplied funnel sequence represents the "
        "intended progression.\n"
        "4. Chi-square tests assume independent observations.\n"
        "5. Expected cell counts are checked and reported.\n"
        "6. Statistical association does not prove causation.\n"
        "7. Omnibus chi-square tests do not identify which "
        "specific groups differ; post-hoc comparisons are "
        "needed for that conclusion.\n"
        "8. The data is synthetic, as stated in its data dictionary.\n"
        "9. Missing response_time_hours values are not used "
        "in these funnel calculations.\n"
    )

# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------
print("\nWEEK 6 VALIDATION COMPLETED")

print("\nALL SIX FUNNEL TRANSITIONS")
print(transitions_df.to_string(index=False))

print("\nTOP THREE LEAKAGE POINTS")
print(top_three.to_string(index=False))

print("\nSTATISTICAL TESTS")
print(tests.to_string(index=False))

print("\nDATA QUALITY")
print("Records:", len(df))
print("Missing funnel values:", missing_funnel)
print("Binary values valid:", binary_valid)
print("Sequential violations:", violations)

print("\nOUTPUT FILES SAVED IN:", OUTPUT_DIR)
