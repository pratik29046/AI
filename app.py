"""Order help assistant.

  python app.py --practice    rehearse with scripted replies (no key, no cost)
  python app.py               use the real Claude API
"""
import json
import sys

from orders import TOOLS, run_tool

MODEL = "claude-haiku-5-5"  # compare_models.py helps you choose this
MAX_STEPS = 6               # stops the agent from running forever

# DESCRIPTION: what to make, how to do it, and how to behave.
INSTRUCTIONS = """You draft replies for a small online shop's support team.

Product: a reply to the customer, under 80 words, in plain text.
Process: look up the order first. If it is late, check the late policy.
Only state facts that came from a tool. Never invent a date or an offer.
If there is no order number, or the order is not found, ask for the number.
Performance: be warm, clear and honest.

Output only the reply itself."""


def run_agent(client, question, model=MODEL, show=True):
    """The agent loop: Claude asks for a tool, we run it, repeat until done."""
    messages = [{"role": "user", "content": question}]
    tokens = 0
    for _ in range(MAX_STEPS):
        response = client.messages.create(
            model=model,
            max_tokens=2000,
            system=INSTRUCTIONS,
            tools=TOOLS,
            messages=messages,
        )
        tokens += response.usage.input_tokens + response.usage.output_tokens

        if response.stop_reason == "end_turn":
            text = "".join(b.text for b in response.content if b.type == "text")
            return text.strip(), tokens
        if response.stop_reason != "tool_use":
            raise RuntimeError(f"Claude stopped early: {response.stop_reason}")

        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                result = run_tool(block.name, block.input)
                if show:
                    print(f"  [Claude asks]   {block.name}({block.input})")
                    print(f"  [our code runs] {result}")
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": results})
    raise RuntimeError("The agent used too many steps, so we stopped it")


def main():
    if "--practice" in sys.argv:
        from practice import PracticeClient
        client = PracticeClient()
        print("PRACTICE MODE: replies are scripted, not written by Claude.")
    else:
        import anthropic
        client = anthropic.Anthropic()  # reads the ANTHROPIC_API_KEY variable

    question = input("\nCustomer question: ").strip()
    if not question:
        print("Please type a question.")
        return
    print()
    draft, tokens = run_agent(client, question)
    print(f"\n--- DRAFT ---\n{draft}\n-------------")
    print(f"Tokens used: {tokens}")

    # DISCERNMENT: a person checks the draft against the tool results above.
    if input("\nIs this correct? Approve it? (y/n): ").strip().lower() != "y":
        print("Rejected. Nothing was saved.")
        return

    # DILIGENCE: we say that AI helped, and a person owns the result.
    with open("approved_replies.txt", "a", encoding="utf-8") as file:
        file.write(f"{draft}\n(Drafted with AI, checked by our team)\n\n")
    print("Approved and saved to approved_replies.txt. No email was sent.")


if __name__ == "__main__":
    main()
