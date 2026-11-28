# Experiment 13 — Introduction to Text-to-SQL

**Project:** Ethereum AI Research Assistant  
**Phase:** 4 — Connecting LLMs to Analytical Data  
**Experiment:** 13 of 21  
**Status:** Completed  
**Date:** 26 November 2026

---

## 13.1 — Objective

Learn how to translate natural-language questions into SQL queries using a Large Language Model (LLM).

Objectives:
- Load Ethereum analytical data.
- Create a DuckDB table.
- Explore the dataset using SQL.
- Provide database schema information to an LLM.
- Generate SQL from natural-language questions.
- Clean and preliminarily validate generated SQL.
- Execute SQL in DuckDB and interpret results.

## 13.2 — Environment and Tools

| Component | Details |
|---|---|
| Operating system | Windows 10 64-bit |
| Python | 3.13.5 |
| Jupyter Notebook | 7.6.4 |
| DuckDB | 2.0.1 |
| LLM client | OpenAI-compatible Python client |
| LLM | gemini-2.5-flash-lite |

DuckDB was installed using `%pip install duckdb`.

Active Python environment:
`E:\DataScience\LLM_Engineering_Lab\.venv\Scripts\python.exe`

## 13.3 — Dataset Selection

The original transaction-level Parquet file was unavailable at its previously recorded location. Four CSV alternatives were inspected.

The cleaned daily transaction-count dataset was selected:

`E:\DataScience\Ethereum_TimeSeries_Forecasting\data\processed\ethereum_daily_transaction_counts_clean.csv`

Important: This dataset contains daily aggregate transaction counts, not individual transaction records.

The separate `eth.csv` contains broader daily network metrics, including `TxCnt`, `AdrActCnt`, `BlkCnt`, `FeeTotNtv`, and `PriceUSD`.

## 13.4 — Dataset Inspection

The CSV was loaded using Pandas.

```python
import pandas as pd
from pathlib import Path

clean_file = Path(r'E:\DataScience\Ethereum_TimeSeries_Forecasting\data\processed\ethereum_daily_transaction_counts_clean.csv')
df = pd.read_csv(clean_file)

print(df.shape)
print(df.dtypes)
print(df.isnull().sum())
```

Dataset characteristics:

| Property | Result |
|---|---|
| Rows | 4,066 |
| Columns | 2 |
| First date | 2015-10-01 |
| Last date | 2026-11-17 |
| Missing values | 0 |

Column types:
- `block_date`: object/string
- `daily_transaction_count`: int64

First five records:

| Date | Daily transactions |
|---|---:|
| 2015-10-01 | 6,421 |
| 2015-10-02 | 6,063 |
| 2015-10-03 | 6,112 |
| 2015-10-04 | 6,624 |
| 2015-10-05 | 6,279 |

Last five records:

| Date | Daily transactions |
|---|---:|
| 2026-11-13 | 2,099,945 |
| 2026-11-14 | 2,072,503 |
| 2026-11-15 | 1,896,200 |
| 2026-11-16 | 2,057,185 |
| 2026-11-17 | 2,116,333 |

Missing-value inspection showed zero missing values in both columns.

## 13.5 — Creating the DuckDB Table

An in-memory DuckDB connection was used to create `ethereum_daily_transactions`.

The table was created successfully and contained 4,066 records.

| Column | DuckDB type |
|---|---|
| block_date | DATE |
| daily_transaction_count | BIGINT |

The date column was converted from string to DATE to support date-based SQL operations.

## 13.6 — Basic SQL Aggregation

The first query calculated the total number of records, transaction total, average, minimum, and maximum.

```sql
SELECT
    COUNT(*) AS total_days,
    SUM(daily_transaction_count) AS total_transactions,
    ROUND(AVG(daily_transaction_count), 0) AS average_daily_transactions,
    MIN(daily_transaction_count) AS minimum_daily_transactions,
    MAX(daily_transaction_count) AS maximum_daily_transactions
FROM ethereum_daily_transactions;
```

Results:

| Metric | Result |
|---|---:|
| Total days | 4,066 |
| Total transactions | Approximately 3.856 billion |
| Average daily transactions | 948,350 |
| Minimum daily transactions | 5,830 |
| Maximum daily transactions | 3,627,491 |

Functions introduced: `COUNT()`, `SUM()`, `AVG()`, `MIN()`, and `MAX()`.

## 13.7 — Monthly Aggregation

Question: What was the average daily transaction count for each month?

```sql
SELECT
    DATE_TRUNC('month', block_date) AS month,
    ROUND(AVG(daily_transaction_count), 0) AS avg_daily_transactions,
    SUM(daily_transaction_count) AS monthly_transactions
FROM ethereum_daily_transactions
GROUP BY month
ORDER BY month;
```

First twelve results:

| Month | Average daily transactions | Monthly transactions |
|---|---:|---:|
| 2015-10 | 6,614 | 205,045 |
| 2015-11 | 7,824 | 234,733 |
| 2015-12 | 11,197 | 347,092 |
| 2016-01 | 13,059 | 404,816 |
| 2016-02 | 17,932 | 520,040 |
| 2016-03 | 29,586 | 917,170 |
| 2016-04 | 34,103 | 1,023,096 |
| 2016-05 | 43,445 | 1,346,796 |
| 2016-06 | 45,051 | 1,351,536 |
| 2016-07 | 43,771 | 1,356,907 |
| 2016-08 | 45,347 | 1,405,743 |
| 2016-09 | 46,247 | 1,387,412 |

`AVG()` calculates the average daily count within each month. `SUM()` calculates the monthly transaction total.

Other concepts introduced: `DATE_TRUNC()`, `GROUP BY`, and `ORDER BY`.

## 13.8 — Understanding Text-to-SQL

Text-to-SQL converts questions written in ordinary language into database queries.

Example question:

Which five months had the highest total number of Ethereum transactions?

The LLM received the database schema:

```text
Table: ethereum_daily_transactions

Columns:
- block_date DATE
- daily_transaction_count BIGINT
```

Providing the schema helps the LLM select the correct table and columns.

## 13.9 — Preparing the Text-to-SQL Prompt

The existing OpenAI-compatible client was available in the notebook. The model used was `gemini-2.5-flash-lite`.

```python
schema = '''
Table: ethereum_daily_transactions

Columns:
- block_date DATE
- daily_transaction_count BIGINT
'''

question = 'Which five months had the highest total number of Ethereum transactions?'

prompt = f'''
You are an expert DuckDB SQL developer.
Generate a SQL query to answer the user's question.
Database schema: {schema}
Question: {question}
Use only the provided table and columns.
Use valid DuckDB SQL.
Return SQL only.
Do not modify or delete data.
'''

response = client.chat.completions.create(
    model='gemini-2.5-flash-lite',
    messages=[{'role': 'user', 'content': prompt}],
    temperature=0
)

generated_sql = response.choices[0].message.content.strip()
```

## 13.10 — LLM-Generated SQL

The LLM generated the following query:

```sql
SELECT
  strftime('%Y-%m', block_date) AS month,
  SUM(daily_transaction_count) AS total_transactions
FROM ethereum_daily_transactions
GROUP BY
  month
ORDER BY
  total_transactions DESC
LIMIT 5;
```

Explanation:

| SQL element | Purpose |
|---|---|
| `strftime('%Y-%m', block_date)` | Formats the date as year-month |
| `SUM()` | Calculates monthly transaction totals |
| `GROUP BY month` | Groups daily records by month |
| `ORDER BY ... DESC` | Sorts from highest to lowest |
| `LIMIT 5` | Returns five records |

## 13.11 — Cleaning the LLM Response

The first validation attempt failed because the LLM returned Markdown code fences around its SQL. This was a formatting issue, not necessarily an SQL syntax error.

```python
import re

clean_sql = re.sub(
    r'^```(?:sql)?\s*|\s*```$',
    '',
    generated_sql.strip(),
    flags=re.IGNORECASE
).strip()
```

The cleaned response began directly with `SELECT`.

## 13.12 — Preliminary SQL Validation

Seven preliminary checks were performed:

```python
checks = {
    'SELECT statement': clean_sql.upper().startswith('SELECT'),
    'Uses expected table': 'ethereum_daily_transactions' in clean_sql,
    'Uses expected date column': 'block_date' in clean_sql,
    'Uses expected transaction column': 'daily_transaction_count' in clean_sql,
    'Contains LIMIT 5': 'LIMIT 5' in clean_sql.upper(),
    'No DELETE statement': not re.search(r'\bDELETE\b', clean_sql, re.I),
    'No DROP statement': not re.search(r'\bDROP\b', clean_sql, re.I)
}

for check, passed in checks.items():
    print(f'{check}: {"PASS" if passed else "FAIL"}')
```

Actual results:

| Check | Result |
|---|---|
| SELECT statement | PASS |
| Uses expected table | PASS |
| Uses expected date column | PASS |
| Uses expected transaction column | PASS |
| Contains LIMIT 5 | PASS |
| No DELETE statement | PASS |
| No DROP statement | PASS |

All seven checks passed.

Security limitation: These are preliminary string checks, not comprehensive SQL security controls. They do not guarantee arbitrary generated SQL is safe. Stronger SQL restrictions will be developed in Experiment 15.

## 13.13 — Executing the Generated SQL

The cleaned query was executed in DuckDB:

```python
result = con.execute(clean_sql).df()
display(result)
```

Execution succeeded.

Actual results:

| Rank | Month | Total transactions |
|---:|---|---:|
| 1 | 2026-04 | 72,827,602 |
| 2 | 2026-07 | 72,368,484 |
| 3 | 2026-08 | 70,070,530 |
| 4 | 2026-01 | 70,009,743 |
| 5 | 2026-03 | 68,542,985 |

## 13.14 — Complete Text-to-SQL Workflow

1. User submits a natural-language question.
2. Python provides the schema and question to the LLM.
3. LLM generates SQL.
4. Python cleans the response.
5. Preliminary validation checks are performed.
6. DuckDB executes the query.
7. Results are returned and displayed.

```text
Natural-language question
          |
          v
       LLM prompt
          |
          v
    LLM-generated SQL
          |
          v
     Clean SQL output
          |
          v
 Preliminary validation
          |
          v
    DuckDB execution
          |
          v
   Analytical results
```

## 13.15 — Lessons Learned

1. Database schema information is essential for useful SQL generation.
2. Natural-language questions can be translated into SQL.
3. Generated SQL must be inspected before execution.
4. SQL generation and SQL execution are separate tasks.
5. LLM output may require formatting cleanup.
6. Preliminary string checks are not production-grade security.
7. Dataset granularity determines which questions can be answered.

The selected dataset supports daily and monthly aggregate analysis, not individual transaction investigation.

## 13.16 — Limitations

This was an introductory implementation. It did not yet include:

- A reusable end-to-end Text-to-SQL application.
- Automatic schema discovery.
- Robust SQL parsing and validation.
- Read-only execution restrictions.
- Query timeouts and resource controls.
- Comprehensive error handling.
- Automatic correction of invalid SQL.
- Accuracy evaluation across a larger question set.
- Support for multiple analytical tables.

## 13.17 — Conclusion

Experiment 13 successfully demonstrated the basic Text-to-SQL workflow using an LLM and DuckDB.

A natural-language question was converted into SQL, cleaned, preliminarily validated, and executed successfully.

The generated query correctly identified the five months with the highest recorded Ethereum transaction totals.

**Experiment 13: COMPLETED**

## 13.18 — Next Experiment

**Experiment 14 — Generating and Executing DuckDB Queries**

Planned objectives:

1. Build a reusable Python Text-to-SQL function.
2. Accept natural-language questions as input.
3. Generate SQL automatically using the LLM.
4. Clean and validate generated SQL.
5. Execute queries through DuckDB.
6. Return structured results.
7. Handle generation and execution errors.

Experiment 15 will introduce stronger SQL safety controls and tool-calling concepts.

---

**Project:** Ethereum AI Research Assistant  
**Phase 4:** Connecting LLMs to Analytical Data  
**Progress:** 13 of 21 experiments completed
