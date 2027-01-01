---
name: add-training-questions
description: How to teach the offline model new customer questions. Use when the model chooses the wrong kind, or someone gives new example questions.
---

# Add training questions

1. Remove names, phone numbers, emails, addresses and real order numbers from every question.
2. Add the questions to `order_helper/offline/training_data.csv`. Use only kinds listed in `KINDS` in `model.py`.
3. Add about the same number for each kind, in different words, with some spelling mistakes.
4. Never copy questions from `tests/check_questions.csv`. Those are only for testing.
5. Note the old score, run `python train.py`, and compare the new score.
6. Run `python -m unittest`.
7. Report both scores, even if the new one is lower. Do not change the tests to make them pass.
