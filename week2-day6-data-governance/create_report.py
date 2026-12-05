
import pandas as pd
import great_expectations as gx

# Load original dataset
columns = [
    "order_id", "customer_name", "product",
    "category", "amount", "city", "discount_percent"
]

df = pd.read_csv(
    "cleaned_dataset.csv",
    header=None,
    names=columns
)

# Great Expectations context
context = gx.get_context()

# Data source
data_source = context.data_sources.add_pandas(
    name="report_datasource"
)

data_asset = data_source.add_dataframe_asset(
    name="report_asset"
)

batch_definition = data_asset.add_batch_definition_whole_dataframe(
    "report_batch"
)

batch = batch_definition.get_batch(
    batch_parameters={"dataframe": df}
)

# Create suite
suite = context.suites.add(
    gx.ExpectationSuite(name="report_quality_suite")
)

expectations = [
    gx.expectations.ExpectColumnValuesToNotBeNull(column="order_id"),
    gx.expectations.ExpectColumnValuesToBeUnique(column="order_id"),
    gx.expectations.ExpectColumnValuesToNotBeNull(column="customer_name"),
    gx.expectations.ExpectColumnValuesToNotBeNull(column="product"),
    gx.expectations.ExpectColumnValuesToNotBeNull(column="category"),
    gx.expectations.ExpectColumnValuesToBeBetween(column="amount", min_value=0.01),
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="discount_percent", min_value=0, max_value=100
    ),
    gx.expectations.ExpectColumnValuesToNotBeNull(column="city")
]

for expectation in expectations:
    suite.add_expectation(expectation)

# Run validation
validation = context.validation_definitions.add(
    gx.ValidationDefinition(
        name="report_validation",
        data=batch_definition,
        suite=suite
    )
)

results = validation.run(
    batch_parameters={"dataframe": df}
)

# Create HTML report
stats = results.statistics

html = f"""
<html>
<head>
<title>Data Quality Validation Report</title>
<style>
body {{ font-family: Arial; margin: 35px; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #ccc; padding: 10px; text-align: left; }}
th {{ background: #eeeeee; }}
.pass {{ color: green; font-weight: bold; }}
</style>
</head>
<body>
<h1>Data Quality Validation Report</h1>
<h2>Orders Dataset</h2>
<p><b>Total Records:</b> {len(df)}</p>
<p><b>Evaluated Expectations:</b> {stats["evaluated_expectations"]}</p>
<p><b>Successful Expectations:</b> {stats["successful_expectations"]}</p>
<p><b>Failed Expectations:</b> {stats["unsuccessful_expectations"]}</p>
<p><b>Success Rate:</b> {stats["success_percent"]}%</p>
<h2>Validation Summary</h2>
<table>
<tr><th>Metric</th><th>Result</th></tr>
<tr><td>Overall Validation</td><td class="pass">{results.success}</td></tr>
<tr><td>Data Quality Rules</td><td>{stats["evaluated_expectations"]}</td></tr>
<tr><td>Passed Rules</td><td>{stats["successful_expectations"]}</td></tr>
<tr><td>Failed Rules</td><td>{stats["unsuccessful_expectations"]}</td></tr>
</table>
<p>Note: This report covers only the eight configured expectations.</p>
</body>
</html>
"""

with open("data_quality_report.html", "w", encoding="utf-8") as file:
    file.write(html)

print("HTML report created successfully!")
print("File: data_quality_report.html")
print("Success rate:", stats["success_percent"], "%")
