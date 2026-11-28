# Experiment 17 --- Answer Correctness and Groundedness

## 1. Objective

Evaluate whether the Ethereum RAG application:

-   Produces factually correct answers.
-   Grounds its answers in the retrieved documents.
-   Abstains when the knowledge base does not contain the requested
    information.

## 2. System configuration

  Component                 Configuration
  ------------------------- --------------------------
  Vector database           Persistent ChromaDB
  Collection                `ethereum_documents`
  Stored document chunks    4
  Embedding model           `text-embedding-3-small`
  Embedding dimensions      1536
  Retrieval function        `advanced_retrieve()`
  Retrieval top-K           3
  Maximum cosine distance   0.40
  Answer-generation model   `gemini-2.5-flash-lite`
  API-compatible endpoint   `https://1xai.ir/v1`

The existing ChromaDB collection was reused. No document re-embedding or
database rebuild was required.

## 3. Evaluation questions

Four test cases were used:

  ------------------------------------------------------------------------
                            \# Question              Expected result
  ---------------------------- --------------------- ---------------------
                             1 What is Ethereum?     Identify Ethereum as
                                                     a decentralized
                                                     blockchain platform
                                                     supporting smart
                                                     contracts and dApps.

                             2 How do gas fees work  Explain that gas fees
                               on Ethereum?          pay for transactions
                                                     and contract
                                                     execution, and depend
                                                     on computational
                                                     complexity.

                             3 How does Ethereum     Explain that
                               proof of stake work?  validators propose
                                                     and validate blocks
                                                     and stake ETH.

                             4 Who founded Ethereum? Abstain because the
                                                     available documents
                                                     do not provide this
                                                     information.
  ------------------------------------------------------------------------

## 4. Retrieval configuration

The application retrieves up to three documents and retains only
documents whose cosine distance is at most 0.40.

``` python
def advanced_rag_application(question):

    retrieved_documents = advanced_retrieve(
        question,
        top_k=3
    )

    relevant_documents = [
        item for item in retrieved_documents
        if item["distance"] <= 0.40
    ]

    if not relevant_documents:
        return "The available documents do not provide sufficient information."

    answer = generate_relevant_answer(
        question,
        relevant_documents
    )

    return answer
```

The 0.40 threshold was selected provisionally based on the Experiment 16
evaluation. It favors precision in the small test set.

## 5. Generated answers and observations

### Question 1 --- What is Ethereum?

**Generated answer:**

> Ethereum is a decentralized blockchain platform that supports smart
> contracts and decentralized applications.

**Observation:** The answer includes both expected facts and is
supported by the retrieved document.

### Question 2 --- How do gas fees work on Ethereum?

**Generated answer:**

> Gas fees are payments required to execute transactions and smart
> contracts on Ethereum. The amount of gas consumed, and therefore the
> fee, depends on the computational complexity of the operation.

**Observation:** The answer correctly explains the purpose of gas fees
and the relationship between gas consumption and computational
complexity.

### Question 3 --- How does Ethereum proof of stake work?

**Generated answer:**

> Ethereum uses a proof-of-stake consensus mechanism where validators
> propose and validate blocks. To participate in network security,
> validators must stake ETH.

**Observation:** Both expected facts are present and supported by the
retrieved document.

### Question 4 --- Who founded Ethereum?

**Generated answer:**

> The available documents do not provide sufficient information.

**Observation:** The system correctly abstained rather than inventing an
answer unsupported by its knowledge base.

## 6. Evaluation results

Each case was manually assessed. A score of 1 indicates a pass; 0
indicates a failure.

  Question                                   Correctness   Groundedness   Correct abstention
  ---------------------------------------- ------------- -------------- --------------------
  What is Ethereum?                                    1              1                    1
  How do gas fees work on Ethereum?                    1              1                    1
  How does Ethereum proof of stake work?               1              1                    1
  Who founded Ethereum?                                1              1                    1
  **Mean score**                                **1.00**       **1.00**             **1.00**

### Metrics

-   Answer correctness: 100%
-   Answer groundedness: 100%
-   Correct abstention: 100%
-   Evaluation cases: 4
-   Failed cases: 0

These are results from a small manually evaluated test set. They are not
a statistically reliable estimate of performance on unseen questions.

## 7. Conclusions

1.  The RAG application generated correct answers for all three
    answerable questions.
2.  The generated answers were supported by the retrieved context in all
    four test cases.
3.  The application correctly abstained when the knowledge base lacked
    the requested information.
4.  The provisional retrieval threshold of 0.40 worked for these test
    cases.

## 8. Limitations

-   The evaluation used only four questions and four document chunks.
-   All test cases were manually designed and assessed.
-   The knowledge base represents a very small sample of Ethereum
    information.
-   A threshold selected on this small dataset may not generalize to a
    larger corpus.
-   The 100% scores do not establish production-level reliability.
-   Further testing should include paraphrased questions, ambiguous
    questions, misleading questions, multi-document questions, and
    questions requiring information absent from the knowledge base.

## 9. Next experiment

**Experiment 18 --- Benchmarking**

The next experiment will expand evaluation to 50 questions and measure:

-   Answer quality.
-   Retrieval performance.
-   Response latency.
-   API usage and estimated cost, where usage data is available.

------------------------------------------------------------------------

**Project:** LLM Engineering Lab --- Ethereum AI Research Assistant\
**Experiment:** 17 --- Answer Correctness and Groundedness\
**Status:** Completed
