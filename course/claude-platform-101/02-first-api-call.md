# Your first API call

[Claude Platform 101](README.md) · Module 2 of 13

## In simple words

Your code sends a request with `messages.create`, and Claude sends back a response.

## Key ideas

| Idea | Meaning |
|---|---|
| `model` | Which Claude model to use (required) |
| `max_tokens` | The longest reply allowed (required) |
| `messages` | The conversation (required) |
| `system` | Instructions for behaviour (optional) |
| `response.content` | A list of blocks, not plain text. Check each block's type |

## In our project

The call is in `run_agent` in `order_helper/agent.py`. The key comes from `ANTHROPIC_API_KEY`, never from the code.

## Example

```python
import anthropic

client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=500,
    messages=[{"role": "user", "content": "Say hello in one line."}],
)
for block in response.content:
    if block.type == "text":
        print(block.text)
```

## Try it

1. Set your API key (see the main guide).
2. Save the example as `hello.py` outside this project and run it.

## Course lesson

- [Your first API call](https://academy.claude.com/courses/claude-platform-101/your-first-api-call)

---

[← What is the Claude Platform?](01-claude-platform.md) · [Choosing the right model →](03-choosing-a-model.md)
