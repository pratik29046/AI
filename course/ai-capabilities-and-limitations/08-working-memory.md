# Working memory

[AI capabilities and limitations](README.md) · Module 8 of 13

## In simple words

A model sees only what fits in its context window. A new chat starts from zero unless a memory feature is on.

## Key ideas

| Idea | Meaning |
|---|---|
| **Limit** | The window has a fixed size |
| **Weak spot** | A detail in the middle of long text |
| **Fix** | Put key things first, work in parts |

## In our project

The checker warns about long messages and about two order numbers, because the agent checks only one.

**Where:** `order_helper/checks.py`

## Try it

Run the 'Very long message' and 'Two orders' cases.

## Course lesson

- [Working memory](https://academy.claude.com/courses/ai-capabilities-and-limitations/working-memory)

---

[← Practice: knowledge](07-practice-knowledge.md) · [Practice: working memory →](09-practice-working-memory.md)
