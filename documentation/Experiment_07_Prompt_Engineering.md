# Experiment 07 — Prompt Engineering Techniques

## Objective

Compare zero-shot, few-shot, and step-by-step prompting, and evaluate their usefulness for Ethereum transaction analysis.

## Environment

- Provider: 1xAi
- Model: `gemini-2.5-flash-lite`
- Default temperature: 0.2

## 1. Zero-shot Prompting

Zero-shot prompting provides an instruction without examples.

Task: Analyze a 25 ETH transfer to an address that received funds from 50 different wallets within 24 hours.

Observed result:

- The model produced a detailed analysis.
- It identified the recipient's high inflow activity as a potential risk indicator.
- It made strong suggestions about money laundering and mixing without sufficient supporting evidence.
- The response was truncated at 200 completion tokens.

Finish reason: `length`.

Observation: Zero-shot prompting is simple, but the instruction should explicitly require caution and distinguish evidence from speculation.

## 2. Few-shot Prompting

Few-shot prompting provides examples to demonstrate the expected analysis and response style.

Two examples were supplied:

- An established exchange deposit address, assessed as low risk based on the available information.
- A newly created address rapidly forwarding funds, assessed as medium risk and requiring investigation.

Observed result:

- The model assessed the target transaction as medium risk.
- It identified high inflow volume as a potential indicator.
- It considered legitimate explanations such as DeFi protocols.
- The response was truncated at 200 completion tokens.

Finish reason: `length`.

Observation: Examples helped establish a more cautious assessment style and encouraged alternative explanations.

## 3. Step-by-step Prompting

The model was instructed to organize its analysis into four stages:

1. Observable facts.
2. Potential risk indicators.
3. Possible legitimate explanations.
4. Recommended investigation.

Observed result:

- The response clearly separated facts from potential risks.
- It considered several legitimate explanations, including exchanges, smart contracts, and service providers.
- The response was truncated at 300 completion tokens.

Finish reason: `length`.

Observation: Explicit stages helped organize the analysis, but a longer structured response required more output tokens.

## 4. Combined Few-shot and Structured Output

A final prompt combined an example with a request for JSON containing:

- `risk_level`
- `risk_indicators`
- `legitimate_explanations`
- `recommended_action`

Observed result:

- Preliminary risk level: medium.
- The model identified high incoming transaction volume as an indicator.
- It considered legitimate explanations such as exchanges, DeFi protocols, and crowdfunding.
- The response was truncated at 180 completion tokens.

Finish reason: `length`.

The JSON was incomplete because the response ended before the required fields were all generated. It must not be passed to the JSON parser as a valid result.

## 5. Comparison

| Technique | Main benefit | Main limitation |
|---|---|---|
| Zero-shot | Simple instructions | May make unsupported assumptions |
| Few-shot | Examples establish expected behavior | Uses more prompt tokens |
| Step-by-step | Organizes complex analysis | Can produce longer responses |
| Combined approach | Consistency and structured data | Needs sufficient output capacity |

These were practical qualitative experiments, not a controlled statistical comparison. The prompts and output limits differed.

## 6. Engineering Observations

1. Prompt design influences the structure, tone, and content of responses.
2. Examples can demonstrate desired classification criteria and cautious reasoning.
3. Explicit stages can make complex tasks easier to organize.
4. Structured output makes integration with Python easier, provided the output is complete and valid.
5. Output-token limits must be large enough to accommodate the requested response.
6. A finish reason of `length` should trigger a truncation check before parsing.

## 7. Selected Approach for the Ethereum Analytics Assistant

The preferred initial approach is few-shot prompting combined with structured JSON output and Python schema validation.

The system instruction should require the model to:

- Distinguish observable facts from hypotheses.
- Consider legitimate explanations.
- Avoid treating unusual activity as proof of wrongdoing.
- Return all required fields in the expected format.

Application code should reject incomplete responses and validate the schema before using the result.

## 8. Limitations and Safety

The transaction examples were hypothetical. No independent blockchain investigation was performed.

Receiving funds from many wallets does not by itself prove money laundering or other wrongdoing. Reliable risk assessment requires additional on-chain evidence and human review.

## Conclusion

Experiment 7 demonstrated how zero-shot, few-shot, and step-by-step prompting can influence LLM responses. Few-shot prompting combined with structured JSON is the preferred starting approach for the Ethereum Analytics Assistant, subject to output completeness and Python validation.
