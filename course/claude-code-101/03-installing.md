# Installing Claude Code

[Claude Code 101](README.md) · Module 3 of 12

## In simple words

Install it once, open your project folder, and run `claude`.

## Key ideas

| Idea | Meaning |
|---|---|
| **Windows PowerShell** | `irm https://claude.ai/install.ps1 \| iex` |
| **Mac, Linux, WSL** | `curl -fsSL https://claude.ai/install.sh \| bash` |
| **Account** | A paid plan, a Console account, or a supported cloud provider. The free plan does not include it |
| **Access** | It can use the folder you start it in, and everything inside |

## In our project

Start it in the `AI` folder, not inside `order_helper/`. Then it finds `CLAUDE.md` and `.claude/`.

## Example

```
git clone https://github.com/pratik29046/AI.git
cd AI
claude
```

## Try it

1. Install Claude Code.
2. Start it in this project and sign in.
3. When it asks, read what the project settings and `order-helper` do before you approve.

## Course lesson

- [Installing Claude Code](https://academy.claude.com/courses/claude-code-101/installing-claude-code)

---

[← How Claude Code works](02-how-it-works.md) · [Your first prompt →](04-first-prompt.md)
