

\# Data Quality Scorecard



\## Dataset Overview

\- Dataset: Orders Dataset

\- Total Records: 10

\- Total Columns: 7

\- Validation Tool: Great Expectations 1.25.0



\## Great Expectations Results

\- Total Expectations: 8

\- Passed: 8

\- Failed: 0

\- Success Rate: 100%



\## Six Data Quality Dimensions



| Dimension | Assessment | Evidence |

|---|---|---|

| Completeness | Pass | No missing values |

| Uniqueness | Pass | Unique order IDs |

| Validity | Pass | Amount and discount rules passed |

| Accuracy | Not verified | No trusted reference data |

| Consistency | Partially assessed | Single dataset only |

| Timeliness | Not assessed | No timestamp available |



\## PII Classification

\- customer\_name: Personal data

\- Protection: Masking or tokenization

\- Access: Restrict identifiable data



\## Error Injection Test

Three intentional errors were added:

1\. Missing order\_id

2\. Negative amount

3\. Discount percentage of 150



All three corresponding validation rules detected the errors.



\## Recommendations

1\. Validate data whenever a new file is received.

2\. Keep order\_id unique and non-null.

3\. Restrict access to customer names.

4\. Monitor amount and discount ranges.

5\. Add timestamps to support timeliness checks.

6\. Compare with trusted source data to assess accuracy.



\## Conclusion

The original dataset passed all 8 configured Great Expectations rules.

The error-injection test confirmed that the validation process detects

the three tested data quality issues.



