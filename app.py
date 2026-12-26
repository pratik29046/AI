"""Order help assistant.

  python app.py --practice    rehearse with scripted replies (no key, no cost)
  python app.py               use the real Claude API
"""
import sys

from order_helper.agent import run_agent


def main():
    if "--practice" in sys.argv:
        from order_helper.practice import PracticeClient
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
    try:
        draft, tokens = run_agent(client, question)
    except Exception as error:  # for example, no internet or a wrong API key
        print(f"No draft was made: {type(error).__name__}: {error}")
        print("A person should answer this customer.")
        return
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
