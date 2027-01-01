"""The agent loop. It works with our offline agent or with Claude.

INSTRUCTIONS and MODEL are used only by Claude.
"""
import json
from pathlib import Path

from .offline.client import OfflineClient
from .skills import list_skills
from .tools import TOOLS, run_tool

MODEL = "claude-haiku-5-5"  # compare_models.py helps you choose this
APPROVED_FILE = Path(__file__).resolve().parent.parent / "approved_replies.txt"
MAX_STEPS = 8               # stops the agent from running forever

# DESCRIPTION: what to make, how to do it, and how to behave.
INSTRUCTIONS = f"""You draft replies for a small online shop's support team.

Product: a reply to the customer, under 80 words, in plain text.
Process: look up the order first. If it is late, check the late policy.
Then load the skills that fit, and follow their steps.
Only state facts that came from a tool. Never invent a date or an offer.
If there is no order number, or the order is not found, ask for the number.
If the order system is not available, say sorry and that our team will check.
Never guess the status.
Performance: be warm, clear and honest.

Output only the reply itself.

Skills you can load:
{list_skills()}"""


def run_agent(client, question, model=MODEL, show=True, steps=None):
    """The agent loop: the AI asks for a tool, we run it, repeat until done.

    Pass a list as steps to keep a record of every tool call.
    """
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
            raise RuntimeError(f"The AI stopped early: {response.stop_reason}")

        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                result = run_tool(block.name, block.input)
                if steps is not None:
                    steps.append((block.name, block.input, result))
                if show:
                    print(f"  [agent asks]    {block.name}({block.input})")
                    shown = "skill steps loaded" if "steps" in result else result
                    print(f"  [our code runs] {shown}")
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": results})
    raise RuntimeError("The agent used too many steps, so we stopped it")


def draft_reply(client, question, show=True, steps=None):
    """Draft a reply. If the AI fails, our offline agent takes over.

    Returns the draft, the tokens used, and the error (empty if there was none).
    """
    try:
        return *run_agent(client, question, show=show, steps=steps), ""
    except Exception as error:  # for example, no internet or a wrong API key
        if isinstance(client, OfflineClient):
            raise
        if steps is not None:
            steps.clear()
        draft, tokens = run_agent(OfflineClient(), question, show=show, steps=steps)
        return draft, tokens, f"{type(error).__name__}: {error}"


def save_reply(draft):
    """Save a reply that a person approved. No email is sent.

    DILIGENCE: we say that AI helped, and a person owns the result.
    """
    with open(APPROVED_FILE, "a", encoding="utf-8") as file:
        file.write(f"{draft}\n(Drafted with AI, checked by our team)\n\n")
