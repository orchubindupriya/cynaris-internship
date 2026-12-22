
import os
import pandas as pd
import sweetviz as sv
from autoviz.AutoViz_Class import AutoViz_Class

# Dataset path
DATA_PATH = "week5/day1-pandasai/indian_retail_sales.csv"

# Output folder
OUTPUT_DIR = "week5/day2-autoviz-sweetviz"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)
print("\nDataset preview:")
print(df.head())
print("\nMissing values:")
print(df.isnull().sum())

# AutoViz analysis
AV = AutoViz_Class()

autoviz_report = AV.AutoViz(
    filename="",
    sep=",",
    depVar="",
    dfte=df,
    header=0,
    verbose=2,
    lowess=False,
    chart_format="html",
    max_rows_analyzed=150000,
    max_cols_analyzed=30,
    save_plot_dir=OUTPUT_DIR
)

print("AutoViz analysis completed!")

# SweetViz analysis
sweetviz_report = sv.analyze(df)

sweetviz_report.show_html(
    filepath=os.path.join(OUTPUT_DIR, "sweetviz_report.html"),
    open_browser=False
)

print("\nBoth EDA analyses completed!")
print("Reports saved in:", OUTPUT_DIR)
