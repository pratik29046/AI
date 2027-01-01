"""The full demo: 8 customer cases, 3 of them with errors.

It runs the real agent loop and tools, then saves the output as a web page.
"""
from datetime import datetime
from html import escape
from pathlib import Path
from unittest.mock import patch

from .agent import MODEL, draft_reply
from .tools import ORDERS

DOC = Path(__file__).resolve().parent.parent / "doc"


class BrokenOrders(dict):
    """Pretends the order database is down."""
    def get(self, *_):
        raise ConnectionError("database is down")


class BrokenClaude:
    """Pretends Claude cannot be reached."""
    def __init__(self):
        self.messages = self

    def create(self, **_):
        raise ConnectionError("Claude cannot be reached")


# title, question, a word the reply should contain, what we break (if anything)
CASES = [
    ("Order on time", "Hi, where is my order 1001?", "1001", None),
    ("Late order", "Where is order 1002? It should be here by now.", "free delivery", None),
    ("Delivered order", "Has order 1003 arrived?", "delivered", None),
    ("Upset customer", "Order 1002 is late again! I want a refund!", "team", None),
    ("No order number", "Where is my order?", "number", None),
    ("Wrong order number", "Where is order 9999?", "number", None),
    ("Order system is down", "Where is order 1001?", "team", "orders"),
    ("The online AI is not reachable", "Where is order 1001?", "1001", "claude"),
]


def run_case(client, title, question, expected, broken):
    steps, draft, problem = [], "", ""
    used = BrokenClaude() if broken == "claude" else client
    orders = BrokenOrders() if broken == "orders" else ORDERS
    try:
        with patch("order_helper.tools.ORDERS", orders):
            draft, _, problem = draft_reply(used, question, show=False, steps=steps)
    except Exception as error:
        problem = f"{type(error).__name__}: {error}"
    # A backup draft is right only in the case where we broke Claude on purpose.
    passed = expected in draft.lower() and bool(problem) == (broken == "claude")
    has_error = bool(problem) or any("error" in result for _, _, result in steps)
    return {"title": title, "question": question, "steps": steps, "draft": draft,
            "problem": problem, "passed": passed, "has_error": has_error}


def describe(result):
    """Turn a tool result into one short line."""
    if "steps" in result:
        return "Skill steps loaded"
    if "error" in result:
        return f"ERROR: {result['error']}"
    if "offer" in result:
        return result["offer"]
    return (f"{result['item']}, {result['status']}, due {result['due_date']}, "
            f"{result['days_late']} days late")


def outcome(case):
    if not case["passed"]:
        return "Needs a look: not the expected result"
    if case["problem"]:
        return "Error handled: our offline agent took over, waiting for a person"
    if case["has_error"]:
        return "Error handled: safe draft, waiting for a person"
    return "Draft ready, waiting for a person"


def print_case(number, case):
    print(f"\n===== {number}. {case['title']} =====")
    print(f"Customer:      {case['question']}")
    if case["problem"]:
        print(f"ERROR:         {case['problem']}")
    for name, tool_input, result in case["steps"]:
        print(f"Agent asks:    {name}({', '.join(map(str, tool_input.values()))})")
        print(f"Our code:      {describe(result)}")
    print(f"Draft reply:   {case['draft'] or 'none'}")
    print(f"Result:        {outcome(case)}")


STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f4f5f8;color:#1d2430;font:17px/1.5 Inter,"Segoe UI",Arial,sans-serif}
main{max-width:1320px;margin:auto;padding:36px 28px}h1{font-size:32px;margin:0 0 6px}h2{font-size:23px;margin:34px 0 14px}
p{margin:0}.sub{color:#4a5363}.mode{margin-top:16px;padding:12px 16px;border-radius:10px;background:#fff3d6;border:1px solid #b7791f}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:20px;align-items:start}
.case{background:#fff;border:1px solid #d5dae2;border-radius:12px;padding:20px}h3{margin:0 0 12px;font-size:20px}
.row{display:grid;grid-template-columns:92px 1fr;gap:12px;padding:8px 12px;border-radius:8px;margin-top:6px;overflow-wrap:anywhere}
.row b{font-size:15px;line-height:25px}.customer{background:#fff3d6}.agent{background:#f0e8fc}.code{background:#e3eefc}
.reply{background:#f0e8fc;border:1px solid #6b46c1}.error{background:#fde8e6;border:1px solid #b3261e}
.end{margin-top:14px;font-weight:600;color:#23653f}.end.bad{color:#b3261e}code{font-size:15px}
"""


def row(kind, who, text):
    return f'<div class="row {kind}"><b>{who}</b><span>{text}</span></div>'


def card(number, case):
    rows = [row("customer", "Customer", escape(case["question"]))]
    if case["problem"]:
        rows.append(row("error", "Error", escape(case["problem"])))
    for name, tool_input, result in case["steps"]:
        call = f"{name}({', '.join(map(str, tool_input.values()))})"
        rows.append(row("agent", "Agent", f"Asks for <code>{escape(call)}</code>"))
        rows.append(row("error" if "error" in result else "code", "Our code",
                        escape(describe(result))))
    rows.append(row("reply", "Draft", escape(case["draft"] or "none")))
    bad = "" if case["passed"] else " bad"
    return (f'<section class="case"><h3>{number}. {escape(case["title"])}</h3>'
            f'{"".join(rows)}<p class="end{bad}">{outcome(case)}</p></section>')


def save_page(cases, real):
    passed = sum(case["passed"] for case in cases)
    mode = (f"<b>Real Claude:</b> replies were written by {MODEL}." if real else
            "<b>Offline:</b> this ran on one computer with our own agent. "
            "No internet and no Claude. Our model sorts the question, and "
            "the reply uses ready sentences filled with facts from the tools.")
    cards = [card(n, case) for n, case in enumerate(cases, 1)]
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Order Help Assistant: demo output</title><style>{STYLE}</style></head><body><main>
<h1>Order Help Assistant: demo output</h1>
<p class="sub">{passed} of {len(cases)} cases gave the expected result. Run on {datetime.now():%d %b %Y, %H:%M}. All orders are made up.</p>
<p class="mode">{mode} The two outages in cases 7 and 8 are created on purpose.</p>
<div id="normal"><h2>Customer questions</h2><div class="grid">{"".join(cards[:5])}</div></div>
<div id="errors"><h2>When something goes wrong</h2><div class="grid">{"".join(cards[5:])}</div></div>
</main></body></html>"""
    path = DOC / ("demo-output-real.html" if real else "demo-output.html")
    path.write_text(page, encoding="utf-8")
    return path


def run_demo(client, real=False):
    print(f"\nREAL CLAUDE: {MODEL}" if real else
          "\nOFFLINE: our own agent. No internet, no Claude.")
    cases = []
    for number, case in enumerate(CASES, 1):
        cases.append(run_case(client, *case))
        print_case(number, cases[-1])
    print(f"\n{sum(c['passed'] for c in cases)} of {len(cases)} cases gave the expected result.")
    path = save_page(cases, real)
    print(f"Output page saved: {path}")
    return cases, path
