# Our offline agent

[Back to the main guide](../README.md)

The project no longer depends on Claude. Our own agent does the work on one computer, with no internet, no API key and no cost.

![How our offline agent works](images/07-offline-agent.png)

## Review: where did we depend on Claude?

| Part | Before | Now |
|---|---|---|
| Understanding the question | Claude | **Our own model** |
| Choosing the next tool | Claude | **Our own rules** |
| Writing the reply | Claude | **Our ready sentences, filled with facts** |
| Finding the order and the policy | Our code | Our code |
| Approving the reply | A person | A person |
| Tests and the auto demo | Our code | Our code |
| `app.py --claude`, `compare_models.py` | Claude | Claude, **optional** |
| `.claude/`, `CLAUDE.md`, `.mcp.json` | For Claude Code | For Claude Code, optional. The app does not need Claude to run |

## How it works

1. **Our model** reads the question and chooses one of 6 kinds: order, not received, refund, cancel or change, complaint, or something else.
2. **Rules** choose the tool. With an order number, find the order. If it is late, check the policy.
3. **The reply** joins ready sentences from `replies.json` and fills in facts from the tools. It cannot invent a date or an offer.
4. **A person** approves or rejects it.

If the model is less than 50% sure, a person is asked to read the question.

## What is the model?

It is a small softmax classifier, written in plain Python in `order_helper/offline/model.py`. It learns from words, word pairs and 3-letter parts, so it can handle many spelling mistakes. It is **not** a large language model like Claude. It sorts questions. It does not write its own text.

## How good is it?

| Test | Correct |
|---|---|
| 5-fold cross check: questions kept out of training | **80%** |
| 35 extra questions in `tests/check_questions.csv` | 97% |

Trust the 80% more. All the example questions were made up for this project, so real customers will be harder. When the model picks the wrong kind, the order facts are still right, but the last sentence may not fit. That is why a person checks every reply.

## Teach it

1. Run `python app.py` and ask a question.
2. If the draft is wrong, type `n` and choose what the question was about. It is saved in `my_examples.csv`.
3. Run `python train.py`. It takes a few seconds and shows the new score.

You can also add many questions at once to `order_helper/offline/training_data.csv`. Real questions help most. **Remove names, phone numbers and addresses first**, because words from the questions are stored in `model.json`.

To change the wording of replies, edit `order_helper/offline/replies.json`. No training is needed.

## Offline agent or Claude?

| | Our offline agent | Claude |
|---|---|---|
| Internet and API key | Not needed | Needed |
| Cost per question | None | Pay for tokens |
| Customer text | Stays on this computer | Sent to the Claude API |
| Reply wording | Fixed sentences | Natural, fits the question |
| Two problems in one message | Handles one | Can handle both |
| New kinds of question | Needs new examples | Usually works |

With `python app.py --claude`, the offline agent is the backup if Claude cannot be reached.

## Next step

To write free text offline, a bigger open model can run on your own computer, with a tool such as Ollama. It needs a one-time download and a stronger computer. The same agent loop can use it.
