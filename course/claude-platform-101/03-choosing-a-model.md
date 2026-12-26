# Choosing the right model

[Claude Platform 101](README.md) · Module 3 of 13

## In simple words

Use the cheapest model whose answers you would really use. Test with your own examples, not by guessing.

## Key ideas

| Idea | Meaning |
|---|---|
| **Haiku** | Fastest and cheapest, for simple and high-volume work |
| **Sonnet** | A balance, for most production work |
| **Opus** | For deep reasoning and complex work |
| **Fable** | The most capable and most expensive, for the hardest work |

## In our project

`compare_models.py` runs 3 questions on Haiku, Sonnet and Opus. The course suggests 20 to 30 real examples, so add more before a real decision.

## Example

One app can use several models: a cheap one to sort messages, a stronger one to write replies.

## Try it

1. Add two questions to `TESTS` in `compare_models.py`.
2. Run it with your API key.
3. Start with Haiku. Move up only if it fails.

## Course lesson

- [Choosing the right model](https://academy.claude.com/courses/claude-platform-101/choosing-the-right-model)

---

[← Your first API call](02-first-api-call.md) · [The agent loop →](04-agent-loop.md)
