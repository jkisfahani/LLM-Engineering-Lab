# Experiment 14 — Generating and Executing DuckDB Queries

**Phase:** 4 — Connecting LLMs to Analytical Data
**Experiment:** 14 of 21
**Status:** Completed
**Date:** 26 November 2026

---

## 14.1 — Objective

The objective was to build a practical Text-to-SQL workflow that translates natural-language questions into DuckDB SQL, executes the generated queries, and returns analytical results from Ethereum data.

The experiment builds on Experiment 13, which introduced Text-to-SQL and basic SQL generation.

## 14.2 — Learning Outcomes

By completing this experiment, the following capabilities were developed:

1. Supplying database schema information to an LLM.
2. Generating DuckDB SQL from natural-language questions.
3. Executing generated SQL through Python.
4. Returning query results as Pandas DataFrames.
5. Creating reusable SQL-generation and query-execution functions.
6. Handling database execution errors.
7. Identifying limitations of LLM-generated SQL.

## 14.3 — Environment

| Component | Version or configuration |
|---|---|
| Operating system | Windows 10 64-bit |
| Python | 3.13.5, 64-bit |
| Jupyter Notebook | 7.6.4 |
| DuckDB | 2.0.1 |
| LLM client | OpenAI Python client |
| LLM model | gemini-2.5-flash-lite |
| Database | DuckDB in-memory connection |

The existing Jupyter kernel retained the DuckDB connection (`con`) and LLM client (`client`) from the previous experiment.

## 14.4 — Dataset

The experiment used the cleaned daily Ethereum transaction-count dataset:

`ethereum_daily_transaction_counts_clean.csv`

Original location:

`E:\DataScience\Ethereum_TimeSeries_Forecasting\data\processed\ethereum_daily_transaction_counts_clean.csv`

Dataset characteristics:

- Total records: 4,066 daily observations.
- First date: 2015-10-01.
- Last date: 2026-11-17.
- Missing values: None.
- Each row represents one day.
- The dataset contains daily aggregate transaction counts, not individual transaction records.

## 14.5 — DuckDB Table Schema

The CSV data was loaded into the DuckDB table `ethereum_daily_transactions`.

| Column | Data type | Description |
|---|---|---|
| block_date | DATE | Date of the observation |
| daily_transaction_count | BIGINT | Number of transactions recorded on that day |

Total records in the table: 4,066.

## 14.6 — Database Schema Description

A textual schema description was prepared and supplied to the LLM:

```text
Table: ethereum_daily_transactions

Columns:
- block_date DATE
- daily_transaction_count BIGINT

Description:
This table contains daily Ethereum transaction counts.
Each row represents one day.
It does not contain individual transaction records.
```

Providing the schema helps the LLM generate SQL using the available table and columns.

## 14.7 — SQL Generation Function

The function `generate_sql()` accepts a natural-language question and a schema description.

It sends both to the LLM and requests DuckDB-compatible, read-only SELECT SQL.

```python
def generate_sql(question, schema):
    prompt = f'''
You are an expert DuckDB SQL assistant.

Your task is to convert the user's question into a SQL query.

Database schema:
{schema}

User question:
{question}

Rules:
1. Generate valid DuckDB SQL.
2. Use only the tables and columns provided.
3. Generate read-only SELECT queries.
4. Do not generate INSERT, UPDATE, DELETE, DROP, ALTER, or CREATE.
5. Return only SQL code without explanations or Markdown fences.
'''

    response = client.chat.completions.create(
        model='gemini-2.5-flash-lite',
        messages=[
            {'role': 'user', 'content': prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content.strip()
```

The function was created and successfully generated SQL queries.

## 14.8 — Test 1: Average Daily Transactions in 2025

**Question:**

What was the average daily number of Ethereum transactions in 2025?

**Generated SQL:**

```sql
SELECT AVG(daily_transaction_count)
FROM ethereum_daily_transactions
WHERE STRFTIME('%Y', block_date) = '2025';
```

**Result:**

1,435,446.0 average daily transactions.

The query executed successfully.

## 14.9 — Test 2: Rounded Average

The same question was repeated with a requirement to round the result.

**Generated SQL:**

```sql
SELECT ROUND(AVG(daily_transaction_count))
FROM ethereum_daily_transactions
WHERE STRFTIME('%Y', block_date) = '2025';
```

**Result:**

1,435,446 average daily transactions.

The output column was renamed in Pandas for readability.

## 14.10 — Test 3: Minimum, Maximum, and Average

**Question:**

What were the minimum, maximum, and average daily Ethereum transactions in 2025?

**Generated SQL:**

```sql
SELECT
    MIN(daily_transaction_count) AS minimum_daily_transactions,
    MAX(daily_transaction_count) AS maximum_daily_transactions,
    AVG(daily_transaction_count) AS average_daily_transactions
FROM ethereum_daily_transactions
WHERE EXTRACT(YEAR FROM block_date) = 2025;
```

**Results:**

| Metric | Result |
|---|---:|
| Minimum daily transactions | 971,166 |
| Maximum daily transactions | 2,230,801 |
| Average daily transactions | 1,435,446 |

The query successfully returned three aggregate statistics in one execution.

## 14.11 — Reusable Query Execution Function

A reusable function named `ask_ethereum_database()` was developed.

It combines SQL generation, query execution, and basic error handling.

```python
def ask_ethereum_database(question, schema):
    print('Question:', question)

    sql = generate_sql(question, schema)

    print('\nGenerated SQL:')
    print(sql)

    clean_sql = sql.strip().rstrip(';')

    try:
        result = con.execute(clean_sql).df()
        print('\nQuery executed successfully.')
        return result

    except Exception as e:
        print('\nQuery execution failed:')
        print(e)
        return None
```

This function became the main interface between natural-language questions and the DuckDB database.

## 14.12 — Test 4: Five Days with the Highest Transaction Counts

**Question:**

Which five days in 2025 had the highest number of Ethereum transactions?

**Initial generated SQL:**

```sql
SELECT block_date
FROM ethereum_daily_transactions
WHERE STRFTIME('%Y', block_date) = '2025'
ORDER BY daily_transaction_count DESC
LIMIT 5;
```

The query executed successfully and returned five dates.

The question was then refined to request both dates and transaction counts.

**Improved generated SQL:**

```sql
SELECT
    block_date,
    daily_transaction_count
FROM ethereum_daily_transactions
WHERE STRFTIME('%Y', block_date) = '2025'
ORDER BY daily_transaction_count DESC
LIMIT 5;
```

**Results:**

| Rank | Date | Daily transactions |
|---:|---|---:|
| 1 | 2025-12-29 | 2,230,801 |
| 2 | 2025-12-31 | 2,130,049 |
| 3 | 2025-12-30 | 2,122,776 |
| 4 | 2025-12-23 | 1,913,481 |
| 5 | 2025-11-27 | 1,892,795 |

The test demonstrated filtering, sorting, limiting, and selecting multiple columns.

## 14.13 — Test 5: Invalid Column Request

**Question:**

Show the average value of the column transaction_volume from ethereum_daily_transactions.

The requested column did not exist in the database.

However, the LLM generated:

```sql
SELECT AVG(daily_transaction_count)
FROM ethereum_daily_transactions;
```

The query executed successfully and returned 948,350.44122.

This result did not answer the original question. The LLM substituted an available column rather than reporting that the requested column was unavailable.

**Lesson:** Successful SQL execution does not guarantee semantic correctness.

## 14.14 — Test 6: Unsupported Individual Transaction Question

**Question:**

Who was the largest individual Ethereum transaction sender in 2025?

The LLM generated a query using:

- Table: `ethereum_transactions`
- Column: `sender_address`
- Column: `block_timestamp`

None of these fields or the requested transaction-level table existed in the available dataset.

DuckDB rejected the query because `ethereum_transactions` did not exist.

The application caught the database exception and returned `None` without terminating the notebook.

**Lesson:** The LLM can hallucinate table and column names when asked questions that require unavailable data.

## 14.15 — Test 7: Total Transactions in 2025

**Question:**

What was the total number of Ethereum transactions recorded during 2025?

**Generated SQL:**

```sql
SELECT SUM(daily_transaction_count)
FROM ethereum_daily_transactions
WHERE STRFTIME('%Y', block_date) = '2025';
```

**Result:**

523,937,952 transactions.

The query executed successfully.

## 14.16 — Overall Results

| Test | Description | Outcome |
|---|---|---|
| 1 | Average daily transactions | Successful |
| 2 | Rounded average | Successful |
| 3 | Minimum, maximum, and average | Successful |
| 4 | Five highest transaction-count days | Successful |
| 5 | Invalid column request | Executed, but semantically incorrect |
| 6 | Individual sender question | Database error handled |
| 7 | Total transactions in 2025 | Successful |

The experiment demonstrated that the LLM can generate and execute a range of analytical queries against a structured DuckDB dataset.

## 14.17 — Limitations and Lessons Learned

The experiment revealed several important limitations:

1. **Schema adherence:** The LLM may generate references to tables and columns that do not exist.
2. **Semantic correctness:** A valid and executable SQL query may still answer a different question.
3. **Data limitations:** Daily aggregate data cannot answer questions about individual transactions, sender addresses, or transaction-level details.
4. **SQL security:** The current function does not implement comprehensive SQL validation or execution restrictions.
5. **Result verification:** Query results are returned without independently checking whether they satisfy the original question.

The prompt requests read-only SELECT statements, but prompt instructions alone are not a security boundary.

The current implementation should therefore be treated as an educational prototype, not a production-ready Text-to-SQL system.

## 14.18 — Conclusion and Next Experiment

Experiment 14 successfully established a basic LLM-to-DuckDB analytical workflow.

The implementation can:

- Accept natural-language analytical questions.
- Generate DuckDB-compatible SQL.
- Execute generated queries.
- Return results as Pandas DataFrames.
- Catch and report database execution errors.

The main remaining challenge is ensuring that generated SQL is safe, valid, and consistent with the user's actual question.

**Next: Experiment 15 — Tool Calling and Safe SQL Execution.**

The next experiment will focus on controlled tool execution, SQL validation, schema enforcement, and restricting database access to safe read-only analytical queries.

---

**Project:** Ethereum AI Research Assistant
**Learning roadmap:** 6 phases, 21 proposed experiments
**Progress after this experiment:** 14 of 21 experiments completed.
