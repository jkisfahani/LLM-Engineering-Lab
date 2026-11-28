# Experiment 2 — Tokenization Efficiency Analysis

## 1. Objective

Understand how Large Language Models (LLMs) divide text into tokens and investigate how tokenization varies across different types of text.

This experiment explores the relationship between words and tokens and demonstrates why tokenization matters for context-window management, API usage, and application performance.

## 2. Key Concepts

### 2.1 What Is a Token?

A token is a unit of text processed by a language model.

Depending on the tokenizer, a token may represent:

- A complete word.
- Part of a word.
- A punctuation mark.
- A space combined with a word.
- A number or part of a number.
- A programming symbol.

Tokens are not equivalent to words or characters.

### 2.2 Tokenization

Tokenization is the process of converting text into a sequence of tokens.

Each token is represented internally by a numerical token ID.

The model processes these numerical representations rather than directly processing ordinary text.

### 2.3 Tokenizer

A tokenizer is the component responsible for converting text into tokens and reconstructing text from token sequences.

Different models may use different tokenizers.

### 2.4 Why Tokenization Matters

Token counts affect:

- Context-window consumption.
- API input and output usage.
- Processing efficiency.
- Document size and chunking strategies.
- Prompt design and optimization.

---

## 3. Experiment 2A — Basic Tokenization

### Python Implementation

```python
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")

text = "Large Language Models are powerful."

tokens = encoding.encode(text)

print("Original text:", text)
print("Token IDs:", tokens)
print("Number of tokens:", len(tokens))
print("Decoded tokens:", [encoding.decode([token]) for token in tokens])
```

### Actual Results

```text
Original text: Large Language Models are powerful.
Token IDs: [35353, 11688, 27972, 527, 8147, 13]
Number of tokens: 6
Decoded tokens: ['Large', ' Language', ' Models', ' are', ' powerful', '.']
```

### Analysis

The sentence contains six tokens.

The tokenizer divides the sentence into individual units, including punctuation.

Notice that spaces can be included as part of a token.

The numerical token IDs identify the corresponding units in the tokenizer's vocabulary.

This demonstrates that tokenization does not necessarily follow conventional word boundaries.

---

## 4. Experiment 2B — Comparing Tokenization Across Different Texts

### Python Implementation

```python
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")

test_sentences = [
    "Hello world",
    "Ethereum blockchain analytics",
    "Artificial intelligence",
    "Unbelievable",
    "DataScience123",
    "سلام دنیا"
]

for sentence in test_sentences:

    tokens = encoding.encode(sentence)

    print("\nText:", sentence)
    print("Tokens:", len(tokens))
    print("Token IDs:", tokens)
    print("Decoded:", [encoding.decode([t]) for t in tokens])
```

### Actual Results

| Text | Token Count |
|---|---:|
| Hello world | 2 |
| Ethereum blockchain analytics | 5 |
| Artificial intelligence | 3 |
| Unbelievable | 3 |
| DataScience123 | 3 |
| Persian text | 7 |

### Analysis

The results demonstrate that tokenization depends on the tokenizer's vocabulary and the structure of the input text.

Important observations:

1. Common English expressions may be represented efficiently.
2. Technical terms can be divided into multiple tokens.
3. A single word can consist of several tokens.
4. Mixed letters and numbers may require multiple tokens.
5. Non-English text may have different tokenization characteristics.

For example, `Ethereum blockchain analytics` contains three words but produces five tokens.

The Persian example was included only to demonstrate how the same tokenizer handles non-English text.

---

## 5. Experiment 2C — Token-to-Word Ratio

### Objective

Compare token consumption across different categories of text.

### Python Implementation

```python
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")

texts = {
    "Simple English": "The weather is nice today.",
    "Technical English": "Ethereum blockchain transaction analytics.",
    "Machine Learning": "Transformer architecture uses self-attention mechanisms.",
    "Programming": "import pandas as pd; df.groupby('date').mean()",
    "Numbers": "123456789 3.1415926535 20261125"
}

for category, text in texts.items():

    tokens = encoding.encode(text)

    words = len(text.split())

    ratio = len(tokens) / words

    print(f"\nCategory: {category}")
    print(f"Words: {words}")
    print(f"Tokens: {len(tokens)}")
    print(f"Token-to-word ratio: {ratio:.2f}")
```

### Actual Results

| Category | Words | Tokens | Token-to-Word Ratio |
|---|---:|---:|---:|
| Simple English | 5 | 6 | 1.20 |
| Technical English | 4 | 7 | 1.75 |
| Machine