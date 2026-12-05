
import pandas as pd
import great_expectations as gx

# 1. Load dataset
df = pd.read_csv(
    "cleaned_dataset.csv",
    header=None,
    names=[
        "order_id", "customer_name", "product",
        "category", "amount", "city", "discount_percent"
    ]
)
# 2. Create Great Expectations context
context = gx.get_context()

# 3. Connect Pandas DataFrame
data_source = context.data_sources.add_pandas(
    name="orders_datasource"
)

data_asset = data_source.add_dataframe_asset(
    name="orders_data"
)

batch_definition = data_asset.add_batch_definition_whole_dataframe(
    "orders_batch"
)

batch = batch_definition.get_batch(
    batch_parameters={"dataframe": df}
)

# 4. Create an Expectation Suite
suite = context.suites.add(
    gx.ExpectationSuite(name="orders_quality_suite")
)

# 5. Define 8 data quality rules
expectations = [
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="order_id"
    ),
    gx.expectations.ExpectColumnValuesToBeUnique(
        column="order_id"
    ),
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="customer_name"
    ),
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="product"
    ),
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="category"
    ),
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="amount", min_value=0.01
    ),
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="discount_percent",
        min_value=0,
        max_value=100
    ),
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="city"
    )
]

for expectation in expectations:
    suite.add_expectation(expectation)

# 6. Create validation definition
validation_definition = context.validation_definitions.add(
    gx.ValidationDefinition(
        name="orders_validation",
        data=batch_definition,
        suite=suite
    )
)

# 7. Run validation
results = validation_definition.run(
    batch_parameters={"dataframe": df}
)

print("\nGREAT EXPECTATIONS VALIDATION")
print(results.describe())
