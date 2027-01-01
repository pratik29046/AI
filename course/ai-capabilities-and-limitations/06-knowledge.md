# Knowledge

[AI capabilities and limitations](README.md) · Module 6 of 13

## In simple words

A model knows what was in its training data, up to a cutoff date. Rare and recent things are weak spots.

## Key ideas

| Idea | Meaning |
|---|---|
| **Strong** | Common and stable topics |
| **Weak** | New, local or niche topics |
| **Fix** | Give it the facts with tools, documents or search |

## In our project

Order facts come from tools. The checker warns when a customer asks about something no tool knows, such as price or courier.

**Where:** `order_helper/tools.py`, `order_helper/checks.py`

## Try it

Ask the agent: `What is the price of the keyboard in order 1003?`

## Course lesson

- [Knowledge](https://academy.claude.com/courses/ai-capabilities-and-limitations/knowledge)

---

[← Practice: next token prediction](05-practice-prediction.md) · [Practice: knowledge →](07-practice-knowledge.md)
