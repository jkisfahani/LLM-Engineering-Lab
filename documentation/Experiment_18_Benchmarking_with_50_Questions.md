# Experiment 18: Benchmarking with 50 Questions

## 1. Objective
Evaluate the Ethereum RAG system using a 50-question benchmark covering retrieval quality, answer coverage, abstention accuracy, latency, and token usage.

## 2. Benchmark Design

| Category | Questions |
|---|---:|
| Direct factual | 10 |
| Paraphrased | 10 |
| Multi-document | 10 |
| Unanswerable | 10 originally, 15 after review |
| Analytical | 10 |
| Total | 50 |

After reviewing the source documents, five additional questions (30, 44, 45, 46, 49) were reclassified as unanswerable because the requested explanations were not supported by the corpus.

Final benchmark: 35 answerable and 15 unanswerable questions.

## 3. Retrieval Performance: Top-K

| K | Precision | Recall | F1 |
|---:|---:|---:|---:|
| 1 | 0.9143 | 0.7500 | 0.8240 |
| 2 | 0.5857 | 0.8571 | 0.6959 |
| 3 | 0.4667 | 0.9643 | 0.6290 |

Top-K = 1 achieved the highest F1 score. Top-K = 3 achieved the highest recall.

## 4. Retrieval Performance: Distance Threshold

| Threshold | Precision | Recall | F1 |
|---:|---:|---:|---:|
| 0.40 | 0.4857 | 0.4048 | 0.4416 |
| 0.45 | 0.7143 | 0.6000 | 0.6522 |
| 0.50 | 0.8429 | 0.7857 | 0.8133 |
| 0.55 | 0.7619 | 0.8310 | 0.7949 |
| 0.60 | 0.6952 | 0.9119 | 0.7890 |

Threshold 0.50 achieved the highest F1 score among the tested thresholds.

## 5. Answer Coverage and Abstention

| Metric | Result |
|---|---:|
| Answerable questions | 35 |
| Questions answered | 35 |
| Answer coverage | 100% |
| Unanswerable questions | 15 |
| Correct abstentions | 15 |
| Abstention accuracy | 100% |

Abstention evaluation included manual semantic review. Five answers were correctly recognized as abstentions even though they did not contain the exact predefined abstention phrase.

## 6. Latency and Token Usage

| Metric | Result |
|---|---:|
| Total benchmark questions | 50 |
| Reported average processing time per question | 0.4513 seconds |
| Total prompt tokens | 3,758 |
| Total completion tokens | 872 |
| Total tokens | 4,630 |

These figures are from the original benchmark run. They exclude the three separately generated correction answers and the separate batch embedding and retrieval operations.

## 7. Threshold Consistency

The original benchmark used threshold 0.50. Questions 5, 9, and 23 were subsequently corrected using threshold 0.65. Therefore, the final answer set is a hybrid evaluation rather than a uniform rerun at one threshold.

## 8. Limitations

- The benchmark contains only 50 questions.
- The knowledge base contains only four document chunks from one source.
- Relevant chunks were manually labeled.
- Abstention accuracy was manually reviewed semantically.
- Answer coverage does not independently establish factual correctness.
- Ground-truth labels were refined after reviewing the corpus and benchmark cases; this post-hoc refinement should be considered when interpreting the results.
- Latency and token measurements represent the original run, not the three subsequent corrections.

## 9. Conclusion

The RAG system demonstrated strong retrieval and answer-handling performance on this small benchmark. The best observed Top-K F1 was 0.8240 at K=1, while the best threshold F1 was 0.8133 at 0.50. All 35 answerable questions received substantive answers, and all 15 unanswerable questions were correctly identified through manual semantic review.

Further testing with a larger corpus, more diverse questions, independent answer-quality scoring, and a consistently configured retrieval pipeline is necessary before drawing broader conclusions.