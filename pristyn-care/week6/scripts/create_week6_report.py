
import pandas as pd
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "week6" / "output"

transitions = pd.read_csv(OUTPUT / "transition_leakage_validation.csv")
top_three = pd.read_csv(OUTPUT / "top3_leakage_validation.csv")
segments = pd.read_csv(OUTPUT / "segment_dropoff_validation.csv")
tests = pd.read_csv(OUTPUT / "statistical_tests_validated.csv")

report = Document()

# Page layout
section = report.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

# Default font
styles = report.styles
styles["Normal"].font.name = "Arial"
styles["Normal"].font.size = Pt(10)

# Title
title = report.add_heading(
    "PRISTYN CARE HEALTH",
    level=0
)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

subtitle = report.add_paragraph(
    "Week 6 – Deep-Dive Analysis and Leakage Validation"
)
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

p = report.add_paragraph(
    "Healthcare Appointment Funnel | Statistical Analysis Report"
)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

report.add_paragraph(
    "Analysis dataset: 40,000 synthetic lead records"
)

# Executive summary
report.add_heading("1. Executive Summary", level=1)

report.add_paragraph(
    "This analysis evaluates the healthcare appointment funnel "
    "across six consecutive transitions, from ad click to follow-up. "
    "The objective is to validate the three largest conversion "
    "leakage points, examine segment-level differences and provide "
    "evidence-based recommendations."
)

report.add_paragraph(
    "The highest overall drop-off occurs between Ad click and Enquiry "
    "(68.30%). Diagnostics to Booking has a 54.61% drop-off, while "
    "Enquiry to Consultation has a 48.75% drop-off."
)

report.add_paragraph(
    "After Holm correction across 18 chi-square tests, significant "
    "segment associations were identified for Channel in Enquiry "
    "to Consultation and City in Diagnostics to Booking."
)

# Data validation
report.add_heading("2. Dataset and Data Quality", level=1)

quality = [
    ("Total records", "40,000"),
    ("Total columns", "13"),
    ("Missing funnel-stage values", "0"),
    ("Binary funnel indicators", "Valid"),
    ("Sequential stage violations", "0"),
    ("Missing response_time_hours", "27,320"),
]

table = report.add_table(rows=1, cols=2)
table.style = "Light Shading Accent 1"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.rows[0].cells[0].text = "Validation"
table.rows[0].cells[1].text = "Result"

for key, value in quality:
    cells = table.add_row().cells
    cells[0].text = key
    cells[1].text = value

report.add_paragraph(
    "Missing response-time values were not used in this funnel "
    "transition analysis. All six funnel indicators passed binary "
    "validation, and no sequential stage violations were detected."
)

# Funnel results
report.add_heading("3. Six-Transition Funnel Analysis", level=1)

table = report.add_table(rows=1, cols=5)
table.style = "Light Shading Accent 1"
table.alignment = WD_TABLE_ALIGNMENT.CENTER

headers = [
    "Transition",
    "Eligible",
    "Completed",
    "Drop-off",
    "95% CI"
]

for i, header in enumerate(headers):
    table.rows[0].cells[i].text = header

for _, row in transitions.iterrows():
    cells = table.add_row().cells
    cells[0].text = str(row["Transition"])
    cells[1].text = f'{int(row["Eligible_leads"]):,}'
    cells[2].text = f'{int(row["Completed"]):,}'
    cells[3].text = f'{row["Dropoff_pct"]:.2f}%'
    cells[4].text = (
        f'{row["Dropoff_CI_95_Lower"]:.2f}%–'
        f'{row["Dropoff_CI_95_Upper"]:.2f}%'
    )

report.add_paragraph(
    "Each transition uses leads who reached the immediately "
    "preceding stage as its eligible denominator. Confidence "
    "intervals are calculated using the Wilson method."
)

# Top three
report.add_heading("4. Validated Top Three Leakage Points", level=1)

table = report.add_table(rows=1, cols=5)
table.style = "Light Shading Accent 1"

for i, header in enumerate(
    ["Rank", "Transition", "Eligible", "Dropped", "Drop-off"]
):
    table.rows[0].cells[i].text = header

for _, row in top_three.iterrows():
    cells = table.add_row().cells
    cells[0].text = str(int(row["Rank"]))
    cells[1].text = str(row["Transition"])
    cells[2].text = f'{int(row["Eligible_leads"]):,}'
    cells[3].text = f'{int(row["Dropped"]):,}'
    cells[4].text = f'{row["Dropoff_pct"]:.2f}%'

# Segment insights
report.add_heading("5. Segment-Level Deep-Dive", level=1)

findings = [
    (
        "Ad click to Enquiry",
        "Organic",
        "channel",
        "69.17%",
        "No statistically significant channel, city or procedure "
        "association was found for this transition."
    ),
    (
        "Diagnostics to Booking",
        "Delhi",
        "city",
        "64.42%",
        "City-level differences were statistically significant "
        "after Holm correction."
    ),
    (
        "Enquiry to Consultation",
        "Meta Ads",
        "channel",
        "64.60%",
        "Channel-level differences were statistically significant "
        "after Holm correction."
    ),
]

for transition, group, segment, rate, explanation in findings:
    report.add_heading(transition, level=2)
    report.add_paragraph(
        f"Highest observed drop-off: {group} ({segment}) – {rate}."
    )
    report.add_paragraph(explanation)

report.add_paragraph(
    "The highest observed segment rate is descriptive. An omnibus "
    "chi-square result does not establish that the highest-rate "
    "group differs significantly from every other group. Pairwise "
    "post-hoc testing would be required for that conclusion."
)

# Statistical tests
report.add_heading("6. Statistical Significance Results", level=1)

report.add_paragraph(
    "Chi-square tests of independence were conducted for each "
    "transition against channel, city and procedure. Holm correction "
    "was applied across all 18 tests. The significance threshold "
    "was 0.05."
)

significant = tests[tests["Significant_at_0_05"] == True]

table = report.add_table(rows=1, cols=5)
table.style = "Light Shading Accent 1"

for i, header in enumerate(
    ["Transition", "Segment", "Chi-square", "Cramer's V", "Adjusted p"]
):
    table.rows[0].cells[i].text = header

for _, row in significant.iterrows():
    cells = table.add_row().cells
    cells[0].text = str(row["Transition"])
    cells[1].text = str(row["Segment"])
    cells[2].text = f'{row["Chi_square"]:.4f}'
    cells[3].text = f'{row["Cramers_V"]:.4f}'
    cells[4].text = f'{row["Holm_adjusted_p"]:.3e}'

report.add_paragraph(
    f"{len(significant)} of {len(tests)} segment-level tests "
    "remained statistically significant after Holm correction."
)

report.add_paragraph(
    "All reported minimum expected cell counts exceeded five. "
    "The chi-square expected-frequency condition was therefore "
    "satisfied for these tests."
)

# Recommendations
report.add_heading("7. Business Recommendations", level=1)

recommendations = [
    (
        "Ad click to Enquiry",
        "Review landing-page clarity, enquiry-form length, "
        "call-to-action placement and channel-specific user journeys. "
        "Organic traffic should be investigated because it has the "
        "highest observed channel drop-off."
    ),
    (
        "Diagnostics to Booking",
        "Investigate the Delhi patient journey, including diagnostic "
        "report communication, booking assistance, appointment "
        "availability and price transparency."
    ),
    (
        "Enquiry to Consultation",
        "Audit Meta Ads lead quality, response time, call attempts, "
        "lead qualification and consultation scheduling."
    ),
]

for heading, recommendation in recommendations:
    report.add_heading(heading, level=2)
    report.add_paragraph(recommendation)

report.add_paragraph(
    "These recommendations are hypotheses for operational "
    "investigation. The observational analysis does not establish "
    "the causes of patient drop-off."
)

# Methodology
report.add_heading("8. Methodology and Assumptions", level=1)

methodology_points = [
    "Each row represents one lead.",
    "The specified funnel sequence is treated as the intended progression.",
    "Each transition denominator includes only leads eligible at the previous stage.",
    "Drop-off rate = dropped leads / eligible leads.",
    "Conversion rate = completed leads / eligible leads.",
    "Wilson 95% confidence intervals were calculated for overall transition drop-off.",
    "Chi-square tests examined associations between segment and stage completion.",
    "Holm correction controlled multiple testing across 18 tests.",
    "Cramer's V was used to describe association strength.",
    "The tests assume independent observations.",
    "Statistical association does not establish causation.",
    "The supplied data dictionary identifies the dataset as synthetic."
]

for point in methodology_points:
    report.add_paragraph(point, style="List Bullet")

# Limitations
report.add_heading("9. Limitations", level=1)

report.add_paragraph(
    "The dataset is synthetic and the results should not be "
    "interpreted as actual Pristyn Care patient performance. "
    "The analysis is observational and cannot prove causal "
    "relationships. Pairwise post-hoc comparisons were not "
    "performed. Missing response-time data prevents a complete "
    "response-time analysis in this report."
)

# Conclusion
report.add_heading("10. Conclusion", level=1)

report.add_paragraph(
    "The six-transition analysis validates Ad click to Enquiry, "
    "Diagnostics to Booking and Enquiry to Consultation as the "
    "three highest leakage points by overall drop-off percentage. "
    "Segment testing identifies significant channel differences "
    "in Enquiry to Consultation and significant city differences "
    "in Diagnostics to Booking. These findings provide a "
    "structured basis for further operational investigation "
    "and targeted conversion-improvement experiments."
)

# Footer
for section in report.sections:
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run(
        "Pristyn Care Health | Week 6 Deep-Dive Analysis"
    )

report_path = OUTPUT / "Pristyn_Care_Week6_Deep_Dive_Report.docx"
report.save(report_path)

print("WEEK 6 EXECUTIVE REPORT CREATED")
print("File:", report_path)
print("Significant tests:", len(significant), "/", len(tests))
print("Size:", report_path.stat().st_size, "bytes")
