# Experiment 1 — LLM Conversation Structure

## 1. Objective

Understand how Large Language Models (LLMs) receive instructions and user requests through structured messages.

This experiment introduces the basic message roles used in LLM applications and demonstrates how conversations can be represented in Python.

## 2. Key Concepts

### 2.1 Structured Messages

LLMs commonly receive conversations as a sequence of messages.

Each message has a role and content.

- `system`: Provides instructions that guide the model's behavior.
- `user`: Contains the user's question, request, or input.
- `assistant`: Represents the model's response.
- `tool`: Represents output returned by an external tool or function.

The exact supported roles and message formats depend on the model and API.

### 2.2 System Message

A system message establishes instructions for the model.

For example, it can define:

- The model's role.
- The expected communication style.
- The level of technical detail.
- Specific rules or restrictions.

### 2.3 User Message

A user message contains the task or question that the model must address.

### 2.4 Assistant Message

An assistant message contains the model's generated response.

### 2.5 Tool Message

A tool message contains information returned by an external function or service, such as a database query or Python execution.

Tools allow LLM applications to access information or perform operations beyond text generation.

---

## 3. Experiment 1A — Creating Individual Messages

### Python Implementation

```python
system_message = """
You are a professional data scientist.
Explain technical concepts clearly and accurately.
"""

user_message = """
What is an LLM, and how does it generate text?
"""

print("SYSTEM MESSAGE:")
print(system_message)

print("\nUSER MESSAGE:")
print(user_message)
```

### Expected Output

```text
SYSTEM MESSAGE:

You are a professional data scientist.
Explain technical concepts clearly and accurately.

USER MESSAGE:

What is an LLM, and how does it generate text?
```

### Analysis

This experiment demonstrates that instructions and user requests can be represented as separate Python variables.

Separating these messages makes an application easier to organize and maintain.

The system message defines the intended behavior, while the user message provides the actual task.

---

## 4. Experiment 1B — Representing Conversations as Structured Data

### Python Implementation

```python
messages = [
    {
        "role": "system",
        "content": "You are a professional data scientist. Explain technical concepts clearly."
    },
    {
        "role": "user",
        "content": "What is an LLM, and how does it generate text?"
    }
]

import json

print(json.dumps(messages, indent=4))
```

### Expected Output

```json
[
    {
        "role": "system",
        "content": "You are a professional data scientist. Explain technical concepts clearly."
    },
    {
        "role": "user",
        "content": "What is an LLM, and how does it generate text?"
    }
]
```

### Analysis

The conversation is represented as a Python list containing dictionaries.

Each dictionary represents one message and contains two fields:

| Field | Description |
|---|---|
| `role` | Identifies the message source or role |
| `content` | Contains the message text |

The list preserves the order of messages.

This structure provides a foundation for preparing conversation data for an LLM API request.

---

## 5. Engineering Implications

Structured conversations are fundamental to LLM application development.

They are used in:

1. Chatbots and conversational assistants.
2. Customer-support automation.
3. Document-analysis systems.
4. Retrieval-Augmented Generation (RAG).
5. Tool-using AI agents.
6. Multi-step LLM workflows.

Separating instructions, user input, assistant responses, and tool outputs makes it easier to control and maintain an application.

---

## 6. Limitations

This experiment demonstrates message organization in Python, but it does not communicate with an actual LLM.

The messages are stored locally and printed to the notebook output.

No API key, network request, or model inference is involved.

The exact message format and available roles may vary between LLM providers and APIs.

---

## 7. Conclusion

This experiment introduced the basic structure of LLM conversations.

The main finding is that LLM interactions can be organized as ordered messages with distinct roles and content.

Understanding this structure is essential before implementing API requests, conversation history management, and more advanced LLM applications.

## 8. Next Experiment

**Experiment 2 — Tokenization Efficiency**

The next experiment investigates how text is converted into tokens, how token counts vary across different types of text, and why tokenization matters for context-window management and API usage.
