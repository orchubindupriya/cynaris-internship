\# W5D4 – Pandas vs DuckDB vs Polars



\## Dataset

\- Dataset: Retail Sales

\- Records: 100,000

\- Columns: 7

\- File: retail\_sales\_100k.csv



\## Analytical Operations

1\. Total sales

2\. Sales by city

3\. Sales by product

4\. Sales by category

5\. Average order value



\## Technology Comparison



| Criteria | Pandas | DuckDB | Polars |

|---|---|---|---|

| Technology | Python library | SQL engine | Rust-based DataFrame library |

| Query language | Python | SQL | Python API |

| Data processing | In-memory | Analytical SQL | Columnar processing |

| Lazy execution | Limited | Query optimization | Supported |

| Best use | Data manipulation | SQL analytics | High-performance DataFrames |



\## Key Results

\- Total Sales: 20,123,224,053

\- Average Order Value: 201,232.24053

\- Dataset processed: 100,000 rows



\## Conclusion

Pandas, DuckDB, and Polars provide different approaches to data analysis. Pandas is suitable for general data manipulation, DuckDB is useful for analytical SQL queries, and Polars provides efficient DataFrame processing.



Execution times should be evaluated using repeated benchmarks under the same environment.

