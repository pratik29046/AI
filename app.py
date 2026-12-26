"""Order help assistant.

  python app.py             our own offline agent (no internet, no key, no cost)
  python app.py --claude    use Claude, with the offline agent as a backup
"""
import sys

from order_helper.agent import draft_reply
from order_helper.offline import model
from order_helper.offline.client import OfflineClient


def teach(question):
    """After a rejected draft, a person can teach the model the right answer."""
    print("\nWhat was the question about?")
    kinds = list(model.KINDS)
    for number, kind in enumerate(kinds, 1):
        print(f"{number}. {model.KINDS[kind]}")
    choice = input("Type a number, or press Enter to skip: ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(kinds):
        model.add_example(question, kinds[int(choice) - 1])
        print("Saved. Run python train.py to teach our agent.")


def main():
    offline = "--claude" not in sys.argv
    if offline:
        client = OfflineClient()
        print("OFFLINE: our own agent. Nothing leaves this computer.")
    else:
        import anthropic
        client = anthropic.Anthropic()  # reads the ANTHROPIC_API_KEY variable
        print("CLAUDE: questions are sent to the Claude API.")

    question = input("\nCustomer question: ").strip()
    if not question:
        print("Please type a question.")
        return
    if offline:
        kind, sure = model.classify(question)
        print(f"\nOur model thinks: {model.KINDS[kind]} ({sure:.0%} sure)")
    draft, tokens, problem = draft_reply(client, question)
    if problem:
        print(f"\nClaude did not work: {problem}\nOur offline agent wrote this draft instead.")
    print(f"\n--- DRAFT ---\n{draft}\n-------------")
    if tokens:
        print(f"Tokens used: {tokens}")

    # DISCERNMENT: a person checks the draft against the tool results above.
    if input("\nIs this correct? Approve it? (y/n): ").strip().lower() != "y":
        print("Rejected. No reply was saved.")
        if offline:
            teach(question)
        return

    # DILIGENCE: we say that AI helped, and a person owns the result.
    with open("approved_replies.txt", "a", encoding="utf-8") as file:
        file.write(f"{draft}\n(Drafted with AI, checked by our team)\n\n")
    print("Approved and saved to approved_replies.txt. No email was sent.")


if __name__ == "__main__":
    main()
