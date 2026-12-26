"""MODEL CHOICE: ask each model the same questions and compare.

Needs an API key and uses a little credit. Run: python compare_models.py
"""
import time

import anthropic

from order_helper.agent import run_agent

MODELS = ["claude-haiku-5-5", "claude-sonnet-5-6", "claude-opus-5-6"]

# Each question has a word that a correct reply should contain.
TESTS = [
    ("Where is order 1001?", "stand"),
    ("Order 1002 is late! What will you do?", "free"),
    ("Where is my order?", "number"),
]

if __name__ == "__main__":
    client = anthropic.Anthropic()
    print(f"{'Model':<20}{'Passed':<10}{'Seconds':<10}Tokens")
    for model in MODELS:
        passed = tokens = 0
        start = time.time()
        for question, expected in TESTS:
            reply, used = run_agent(client, question, model=model, show=False)
            passed += expected in reply.lower()
            tokens += used
        seconds = time.time() - start
        print(f"{model:<20}{f'{passed}/{len(TESTS)}':<10}{seconds:<10.1f}{tokens}")
    print("\nPick the cheapest model that passes. Read the replies too: "
          "this is only a simple check.")
