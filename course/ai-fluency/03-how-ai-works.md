# How AI works, and its limits

[AI Fluency](README.md) · Module 3 of 9

## In simple words

Generative AI writes new content. It builds an answer as it goes, so it can sound sure and still be wrong.

## Key ideas

| Idea | Meaning |
|---|---|
| **Good at** | Writing, summarising, coding, switching between tasks, using tools |
| **Knowledge cutoff** | It does not know about events after its training |
| **Hallucination** | It can state wrong facts |
| **Context window** | It can only read a limited amount at once |
| **Hard reasoning** | Long or tricky problems can go wrong |

## In our project

Claude does not know our orders. That is why it must call `get_order` and may only state facts from tools.

## Example

Ask an AI about an order without a tool, and it can only guess.

## Try it

1. Run `python app.py --practice` and ask `Where is order 9999?`.
2. Notice that it does not invent a status.

## Course lesson

- [Generative AI fundamentals](https://academy.claude.com/courses/ai-fluency-framework-foundations/generative-ai-fundamentals)
- [Capabilities & limitations](https://academy.claude.com/courses/ai-fluency-framework-foundations/capabilities-limitations)

---

[← The 4D Framework](02-the-4d-framework.md) · [Delegation →](04-delegation.md)
