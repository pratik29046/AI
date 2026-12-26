# Course 1: AI Fluency

How to work well with AI. Course: [AI Fluency: Framework and foundations](https://academy.claude.com/courses/ai-fluency-framework-foundations)

[Back to the main guide](../README.md)

## The 4Ds

| Skill | Question to ask | In this project |
|---|---|---|
| Delegation | Who should do this: me, AI, or both? | Claude drafts the reply, a person decides |
| Description | Have I explained what I need? | `INSTRUCTIONS` in `order_helper/agent.py` |
| Discernment | Is the answer good and correct? | The y/n check in `app.py`, and the tests |
| Diligence | Am I using AI responsibly? | Hidden emails and the "Drafted with AI" note |

## Three ways to work with AI

| Way | Meaning | Example |
|---|---|---|
| Automation | AI does a task you define | Summarise meeting notes |
| Augmentation | You and AI think together | Improve a presentation |
| Agency | You set AI up to work on its own | This order assistant |

## Try it

1. Open `order_helper/agent.py` and read `INSTRUCTIONS`. Find the product, process and performance parts.
2. Run `python app.py --practice` and reject one draft. That is Discernment.
3. Take one weak prompt from your own work and improve it with the 4Ds.
