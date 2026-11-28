# Experiment 15 — Tool Calling and Safe SQL Execution

**Project:** Ethereum AI Research Assistant  
**Phase:** 4 — Connecting LLMs to Analytical Data  
**Status:** Completed  
**Date:** 26 November 2026

## 15.1 Experiment Overview

This experiment extends the Text-to-SQL system developed in Experiments 13 and 14. The objective is to let an LLM generate SQL queries while validating them before execution.

The system uses DuckDB, an existing Ethereum daily transaction-count dataset, and an OpenAI-compatible LLM client configured to use Gemini 2.5 Flash Lite.

The central principle is that generated SQL must not be executed automatically. It must first pass validation.

## 15.2 Learning Objectives

- Inspect database tables and columns.
- Define approved database objects.
- Validate SQL statements before execution.
- Reject unsupported commands and unauthorized tables.
- Detect references to unknown columns.
- Execute validated queries through a controlled function.
- Handle questions that cannot be answered by the available data.
- Test the complete workflow with supported and unsupported questions.

## 15.3 Database Inspection

The experiment uses the existing DuckDB connection named `con`.

The database contains one table: `ethereum_daily_transactions`.

| Column | Type | Description |
|---|---|---|
| `block_date` | DATE | Date of the daily record |
| `daily_transaction_count` | BIGINT | Number of transactions recorded on that date |

The dataset contains daily aggregates, not individual transaction records.

## 15.4 Approved Database Objects

Two Python sets define the approved table and column names:

```python
ALLOWED_TABLES = {
    'ethereum_daily_transactions'
}

ALLOWED_COLUMNS = {
    'block_date',
    'daily_transaction_count'
}
```

These sets provide an explicit reference for the validation functions.

## 15.5 Basic SQL Validation

The `validate_sql()` function performs preliminary checks before a query can be executed.

It checks that:
- The query is not empty.
- There is no more than one SQL statement.
- The statement begins with `SELECT` or `WITH`.
- Prohibited commands are not present.
- The query references the approved table.

Prohibited commands include INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, ATTACH, DETACH, COPY, EXPORT, IMPORT, INSTALL, LOAD, CALL, PRAGMA, SET, and RESET.

## 15.6 Basic Validation Tests

The following cases were tested:

| Test | Expected result | Actual result |
|---|---|---|
| Valid SELECT query | Accepted | Passed |
| DELETE statement | Rejected | Passed |
| Unapproved table | Rejected | Passed |
| Multiple statements | Rejected | Passed |

## 15.7 Column Validation

The `validate_columns()` function checks column references against `ALLOWED_COLUMNS`.

The initial implementation extracts identifiers from common SQL clauses and compares them with the approved column names and a list of recognized SQL keywords and functions.

Tests confirmed that references to `sender_address` and `transaction_volume` were rejected because these columns do not exist in the approved schema.

## 15.8 Combined Query Validation

The `validate_query()` function combines the SQL and column checks.

A query is accepted only when both validation stages succeed.

This creates a single validation entry point for the execution function.

## 15.9 Safe SQL Execution

The `safe_execute_sql()` function validates the query before sending it to DuckDB.

```python
def safe_execute_sql(sql):
    is_valid, message = validate_query(sql)

    if not is_valid:
        print('Query rejected:', message)
        return None

    try:
        result = con.execute(sql).df()
        print('Query executed successfully.')
        return result
    except Exception as e:
        print('Execution error:', e)
        return None
```

If validation fails, the query is not executed. Execution errors are caught and reported.

## 15.10 Handling SQL Sorting Keywords

An initial test exposed a limitation: the column validator incorrectly treated `DESC` as an unknown column.

The recognized SQL keyword list was expanded to include `ASC`, `DESC`, `NULLS`, `FIRST`, and `LAST`.

The corrected validator accepted a query that orders daily transaction counts in descending order.

## 15.11 Safe Execution Test

The following query was successfully validated and executed:

```sql
SELECT block_date, daily_transaction_count
FROM ethereum_daily_transactions
WHERE daily_transaction_count > 2000000
ORDER BY daily_transaction_count DESC
LIMIT 5
```

The five returned records were:

| Date | Daily transactions |
|---|---:|
| 2026-04-28 | 3,627,491 |
| 2026-04-12 | 3,617,817 |
| 2026-07-11 | 3,242,618 |
| 2026-04-29 | 3,241,629 |
| 2026-04-30 | 3,197,359 |

## 15.12 Rejection Tests

The execution function was tested with several invalid queries.

| Test case | Result |
|---|---|
| Reference to `sender_address` | Rejected |
| Reference to an unapproved table | Rejected |
| Multiple SQL statements | Rejected |
| DROP TABLE command | Rejected |

All four tests behaved as expected.

## 15.13 Database Integrity Check

After the rejection tests, the database was checked to confirm that the table remained available and its data had not been altered.

| Metric | Result |
|---|---:|
| Total days | 4,066 |
| Total transactions | Approximately 3.856 billion |

The table remained intact.

## 15.14 Improving LLM SQL Generation

The SQL-generation prompt was revised to include the database schema and explicit limitations.

The LLM was instructed to:
- Generate valid DuckDB SQL.
- Use only the supplied table and columns.
- Generate read-only SELECT queries.
- Never invent tables or columns.
- Recognize that each row represents one day's aggregate count.
- Recognize that individual transactions and wallet information are unavailable.
- Return exactly `UNSUPPORTED` when the question cannot be answered.
- Avoid generating a substitute query that answers a different question.
- Return only SQL or the unsupported marker.

## 15.15 SQL Generation Function

The `generate_sql(question, schema)` function sends the question and schema to the configured LLM.

The model used in this experiment was `gemini-2.5-flash-lite`, with temperature set to zero.

The function returns the generated response as text. The response is not trusted and must pass validation before execution.

## 15.16 Handling Unsupported Questions

The `safe_ethereum_database()` function integrates SQL generation, unsupported-question handling, validation, execution, and result display.

Its workflow is:

1. Receive a natural-language question.
2. Generate SQL using the LLM.
3. Check whether the response is `UNSUPPORTED`.
4. If supported, validate the generated SQL.
5. Execute only an accepted query.
6. Display the result or an explanatory message.

A question about who sent the most Ethereum transactions was correctly identified as unsupported because the database contains no sender addresses.

## 15.17 Handling SQL String Literals

A later test revealed another issue. A valid query using `STRFTIME('%Y', block_date)` was rejected because the column validator interpreted the letter Y inside the string literal as an identifier.

The validator was corrected to remove single-quoted string literals before extracting identifiers.

This allowed the validator to distinguish string contents from column names.

The corrected validator successfully accepted the query for calculating total transactions in 2025.

## 15.18 Annual Transaction Count Test

The following query was generated and executed successfully:

```sql
SELECT SUM(daily_transaction_count)
FROM ethereum_daily_transactions
WHERE STRFTIME('%Y', block_date) = '2025'
```

The result was:

**Total transactions in 2025: 523,937,952**

## 15.19 Final Regression Tests

Three end-to-end questions were tested through `safe_ethereum_database()`.

| Question | Expected behavior | Result |
|---|---|---|
| Total transactions in 2025 | Return annual total | Passed |
| Five days with highest transaction counts | Return five dates and counts | Passed |
| Who sent the most Ethereum transactions? | Return UNSUPPORTED | Passed |

**Final result: 3 out of 3 tests passed.**

## 15.20 Key Findings

- LLM-generated SQL must be treated as untrusted input.
- Schema information improves the relevance of generated queries.
- Explicit validation prevents many invalid or prohibited queries from reaching the database.
- Unsupported questions should be identified rather than answered with unrelated substitute queries.
- String literals and SQL keywords must be handled carefully during validation.
- Successful SQL execution does not automatically guarantee that the query correctly represents the user's intention.

## 15.21 Limitations

The validation approach developed here is a learning-stage safeguard, not production-grade SQL security.

It relies partly on regular expressions and keyword lists. It may fail to correctly interpret comments, quoted identifiers, nested queries, complex CTEs, aliases, or other SQL constructs.

The LLM may still generate syntactically valid SQL that does not accurately answer the question. Prompt instructions alone cannot guarantee correctness.

The database is also limited to daily transaction counts. It cannot answer questions about individual transactions, senders, receivers, wallet balances, or transaction-level values.

## 15.22 Production Improvements

A production implementation should consider:

- Using a proper SQL parser rather than relying on regular expressions.
- Enforcing read-only database permissions independently of application validation.
- Restricting accessible tables, columns, and database views.
- Applying query timeouts and resource limits.
- Limiting result sizes.
- Validating query meaning against the user's question.
- Logging generated SQL, validation decisions, errors, and execution times.
- Adding a broader test set with both supported and unsupported questions.

## 15.23 Experiment Conclusion

Experiment 15 successfully integrated LLM-based SQL generation with preliminary SQL validation and controlled DuckDB execution.

The system can answer supported analytical questions, reject several unsafe or invalid queries, and identify questions that cannot be answered using the available dataset.

The final regression test passed all three cases.

The experiment completes Phase 4 of the Ethereum AI Research Assistant roadmap.

## 15.24 Phase 4 Completion

| Experiment | Topic | Status |
|---|---|---|
| 13 | Introduction to Text-to-SQL | Completed |
| 14 | Generating and Executing DuckDB Queries | Completed |
| 15 | Tool Calling and Safe SQL Execution | Completed |

**Phase 4 is complete.**

The next phase is Phase 5 — Evaluation and Reliability:

- Experiment 16: RAG evaluation — precision and recall.
- Experiment 17: Answer correctness and groundedness.
- Experiment 18: Benchmarking — 50 questions, latency, and cost.

---

**Project:** Ethereum AI Research Assistant  
**Documentation:** Experiment 15  
**Status:** Completed
