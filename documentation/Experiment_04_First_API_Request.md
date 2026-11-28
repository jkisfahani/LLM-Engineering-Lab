# Experiment 04 — First LLM API Request

## Objective
Connect to an external LLM API using the OpenAI-compatible Python SDK,
send a prompt, and inspect the response and usage metadata.

## Environment
- Provider: 1xAi
- API interface: OpenAI-compatible Chat Completions
- Python SDK: openai
- Primary model tested: gemini-2.5-flash
- Alternative model tested: gemini-2.5-flash-lite

## Experiment A — Gemini 2.5 Flash

Two requests were made with max_tokens values of 60 and 150.

Results:
- First response: "A"
- Second response: "A Large Language"
- Both requests ended with finish_reason="length".

Increasing the output limit did not resolve the truncation.

## Experiment B — Gemini 2.5 Flash Lite

Prompt:
"Explain what a Large Language Model is in two sentences."

Result:
A complete, coherent two-sentence explanation.

Usage:
- Prompt tokens: 12
- Completion tokens: 63
- Total tokens: 75
- Finish reason: stop

## Credit Accounting

Provider wallet summary:
- Gift credit granted: 230,000 Toman
- Credit spent after three requests: 207 Toman
- Spendable balance: 30,000 Toman

The successful Flash Lite request increased recorded spending
from 196 to 207 Toman, a difference of 11 Toman.

## Engineering Observations

1. The OpenAI-compatible client was successfully initialized.
2. The model list endpoint confirmed model availability.
3. Gemini 2.5 Flash returned unexpectedly truncated responses.
4. Gemini 2.5 Flash Lite produced a complete response.
5. The provider's usage metadata and wallet accounting provide
   useful information for monitoring API consumption.
6. The wallet's granted credit and spendable balance are different
   figures and should be monitored separately.

## Conclusion

The first successful LLM API interaction was completed using
Gemini 2.5 Flash Lite. This model is the current candidate for
subsequent experiments.

Further testing is required before drawing conclusions about
model quality, reliability, and cost efficiency.
