
import pandas as pd
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "week6" / "output"

workbook_path = OUTPUT / "Pristyn_Care_Week6_Analysis.xlsx"

# Load validated outputs
transitions = pd.read_csv(
    OUTPUT / "transition_leakage_validation.csv"
)

top_three = pd.read_csv(
    OUTPUT / "top3_leakage_validation.csv"
)

segments = pd.read_csv(
    OUTPUT / "segment_dropoff_validation.csv"
)

tests = pd.read_csv(
    OUTPUT / "statistical_tests_validated.csv"
)

methodology = (
    OUTPUT / "methodology_assumptions.txt"
).read_text(encoding="utf-8")

# Create Excel workbook
with pd.ExcelWriter(workbook_path, engine="openpyxl") as writer:

    top_three.to_excel(
        writer, sheet_name="Top 3 Leakage", index=False
    )

    transitions.to_excel(
        writer, sheet_name="All Transitions", index=False
    )

    segments.to_excel(
        writer, sheet_name="Segment Analysis", index=False
    )

    tests.to_excel(
        writer, sheet_name="Statistical Tests", index=False
    )

    methodology_df = pd.DataFrame({
        "Methodology and Assumptions": methodology.splitlines()
    })

    methodology_df.to_excel(
        writer, sheet_name="Methodology", index=False
    )

# Format workbook
wb = load_workbook(workbook_path)

header_fill = PatternFill(
    fill_type="solid",
    fgColor="1F4E78"
)

for ws in wb.worksheets:
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    for cell in ws[1]:
        cell.font = Font(
            bold=True,
            color="FFFFFF"
        )
        cell.fill = header_fill
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )

    for column_cells in ws.columns:
        max_length = 0
        column_letter = get_column_letter(
            column_cells[0].column
        )

        for cell in column_cells:
            cell.alignment = Alignment(
                vertical="top",
                wrap_text=True
            )

            if cell.value is not None:
                max_length = max(
                    max_length,
                    len(str(cell.value))
                )

        ws.column_dimensions[column_letter].width = min(
            max(max_length + 3, 15), 55
        )

    ws.row_dimensions[1].height = 30

wb.save(workbook_path)

print("WEEK 6 EXCEL WORKBOOK CREATED")
print("File:", workbook_path)
print("Sheets:", wb.sheetnames)
print("Size:", workbook_path.stat().st_size, "bytes")
