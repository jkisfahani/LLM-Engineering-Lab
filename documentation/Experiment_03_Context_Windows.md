# Experiment 3 — Context Windows and Conversation History

## 1. Objective

Understand how Large Language Models (LLMs) handle conversation history, how token consumption increases as conversations become longer, and why context-window management is important when developing LLM applications.

## 2. Key Concepts

### 2.1 Context Window

A context window is the maximum amount of tokenized information a model can process in a single request.

It may include:

- System instructions
- Conversation history
- The current user message
- Retrieved documents
- Tool definitions and tool outputs
- Space reserved for the model's response

### 2.2 Conversation History

Conversation history contains previous messages exchanged between the user and the assistant.

When an application sends previous messages along with a new question, the model can use earlier information to produce a more relevant response.

### 2.3 Context Consumption

Every token included in a request contributes to context consumption.

As a conversation becomes longer, more tokens are required to preserve its history.

### 2.4 Context Limitations

When a conversation approaches the model's context limit, an application may need to:

- Remove less relevant messages.
- Summarize older conversation history.
- Retain important information.
- Retrieve relevant information from external storage.
- Limit the amount of information included in each request.

---

## 3. Experiment Setup

We use the `tiktoken` library to estimate the number of tokens in a simulated conversation.

The tokenizer used in this experiment is `cl100k_base`.

**Important:** This tokenizer is not universal. Actual token counts depend on the model and its tokenizer. This experiment demonstrates the underlying concept.

## 4. Experiment 3A — Measuring Conversation Token Consumption

### Python Implementation

```python
import tiktoken

# Load the tokenizer
encoding = tiktoken.get_encoding("cl100k_base")

# Simulated conversation
messages = [
    "What is machine learning?",
    "Explain supervised learning.",
    "What is the difference between classification and regression?",
    "Give me an example using Ethereum transaction data.",
    "How could we use an LSTM to forecast daily transactions?",
    "What features would be useful for this forecasting model?",
    "How can we evaluate the model's performance?",
    "Explain the difference between RMSE and MAE."
]

conversation = []

print("CONVERSATION TOKEN ANALYSIS")
print("=" * 55)

for i, message in enumerate(messages, start=1):

    conversation.append(message)

    full_conversation = "\n".join(conversation)

    token_count = len(encoding.encode(full_conversation))

    print(f"\nMessage {i}: {message}")
    print(f"Total conversation tokens: {token_count}")

print("\n" + "=" * 55)
print("Final message count:", len(conversation))
print("Final token count:", len(encoding.encode("\n".join(conversation))))
```

### Expected Observations

The exact token counts depend on the tokenizer and the text.

Observe the following:

1. Token counts increase as additional messages are added.
2. Counting the complete conversation produces a larger count than counting only the latest message.
3. Longer conversations require more context capacity.
4. Previous messages can consume a significant portion of the available context window.

---

## 5. Experiment 3B — Comparing Individual Messages and Conversation History

### Objective

Compare the token count of individual messages with the cumulative token count of the conversation.

### Python Implementation

```python
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")

messages = [
    "What is machine learning?",
    "Explain supervised learning.",
    "What is the difference between classification and regression?",
    "Give me an example using Ethereum transaction data.",
    "How could we use an LSTM to forecast daily transactions?"
]

print("INDIVIDUAL VS CUMULATIVE TOKEN COUNTS")
print("=" * 60)

conversation = []

for i, message in enumerate(messages, start=1):

    individual_tokens = len(encoding.encode(message))

    conversation.append(message)

    full_conversation = "\n".join(conversation)

    cumulative_tokens = len(encoding.encode(full_conversation))

    print(f"\nMessage {i}")
    print("Individual tokens:", individual_tokens)
    print("Cumulative tokens:", cumulative_tokens)
```

### Analysis

This experiment distinguishes two measurements:

- Individual token count: The number of tokens in one message.
- Cumulative token count: The number of tokens in all messages combined, including the newline separators used in this simulation.

The cumulative count is more relevant when an application sends the entire conversation history in each request.

---

## 6. Experiment 3C — Simulating a Context-Window Limit

### Objective

Demonstrate how an application can retain recent conversation messages when the available token budget is limited.

This experiment introduces an artificial context limit.

### Python Implementation

```python
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")

messages = [
    "What is machine learning?",
    "Explain supervised learning.",
    "What is the difference between classification and regression?",
    "Give me an example using Ethereum transaction data.",
    "How could we use an LSTM to forecast daily transactions?",
    "What features would be useful for this