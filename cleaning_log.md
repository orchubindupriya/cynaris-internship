# Week 2 - Day 4: Data Cleaning

## Objective

To clean the sales dataset by handling missing values,
duplicate records, outliers and inconsistent text values.

## Cleaning Activities

1. Identified missing values using isnull().sum().
2. Removed duplicate records using drop_duplicates().
3. Handled numerical missing values using median.
4. Handled categorical missing values using mode.
5. Removed unwanted spaces using str.strip().
6. Detected outliers using the IQR method.
7. Capped outliers using the lower and upper limits.

## Before and After Comparison

| Data Quality Check | Before     | After                       |
| ------------------ | ---------- | --------------------------- |
| Missing Values     | Checked    | 0 (if successfully handled) |
| Duplicate Rows     | Checked    | 0                           |
| Outliers           | Identified | Capped where appropriate    |

## Conclusion

Data cleaning improved the quality and consistency
of the dataset and prepared it for further analysis.
