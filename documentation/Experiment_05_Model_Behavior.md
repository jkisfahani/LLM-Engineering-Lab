# Experiment 05 — Model Behavior and Parameters

## Objective

Investigate how system instructions, temperature, and maximum output tokens affect LLM responses.

## Environment

- Provider: 1xAi
- Model: `gemini-2.5-flash-lite`
- Python SDK: `openai`

## 1. System Instructions and Response Style

Three tests explored the effects of different system instructions and temperature settings.

### Test A: Technical instructor
- Temperature: 0
- Maximum output tokens: 120
- Result: Technical explanation using blockchain terminology.
- Completion tokens: 120
- Finish reason: `length` (response truncated).

### Test B: Friendly teacher
- Temperature: 0
- Maximum output tokens: 200
- Result: Simple explanation using a sticker-trading analogy.
- Completion tokens: 200
- Finish reason: `length` (response truncated).

### Test C: Friendly teacher with higher temperature
- Temperature: 1.0
- Maximum output tokens: 200
- Result: More animated and conversational wording.
- Completion tokens: 200
- Finish reason: `length` (response truncated).

These are qualitative observations from a small number of tests, not a rigorous statistical comparison.

## 2. Understanding Temperature

Temperature affects how the model selects the next token from its probability distribution.

- Lower values generally produce more predictable responses.
- Higher values generally allow greater variation.
- Temperature does not guarantee accuracy or factual correctness.

## 3. Maximum Output Tokens

`max_tokens` sets an upper limit on generated output.

- `length`: Generation stopped after reaching the output limit.
- `stop`: The response completed normally.

## 4. Selected Default Configuration

The following settings were selected as practical starting defaults:

    MODEL = 'gemini-2.5-flash-lite'
    TEMPERATURE = 0.2
    MAX_TOKENS = 300

## 5. Validation Request

Prompt: Explain the three main characteristics of blockchain technology.

The model returned a complete, structured explanation:

1. Decentralization — the ledger is distributed across network participants.
2. Immutability — cryptographic links help protect recorded data integrity.
3. Transparency — transactions on public blockchains can be inspected and verified.

API usage:

| Metric | Value |
|---|---:|
| Prompt tokens | 24 |
| Completion tokens | 207 |
| Total tokens | 231 |
| Finish reason | `stop` |

## 6. Engineering Observations

1. System instructions influence response style, terminology, and examples.
2. Temperature influences response variation; repeated tests are needed for stronger conclusions.
3. Maximum output tokens can cause truncation.
4. The finish reason helps identify how generation ended.
5. A low temperature and moderate output limit are useful starting settings for concise technical explanations.

## 7. Limitations

These experiments used a small number of requests and qualitative comparisons. Results may vary across models and API providers.

## Conclusion

Experiment 5 established a basic understanding of model behavior and generation parameters. The project will initially use `gemini-2.5-flash-lite`, temperature `0.2`, and `max_tokens=300`. These settings can be revised as more demanding tasks are introduced.
