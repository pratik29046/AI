"""Automation: test tricky messages and drafts against the four AI limits.

  python check_limits.py

An empty "draft" in tests/limit_cases.csv means our offline agent writes it.
"expected" is the limit that must be warned about. Empty means no warning.
"""
import csv
import sys
from html import escape
from pathlib import Path

from order_helper.agent import draft_reply
from order_helper.checks import check_draft, check_reply
from order_helper.offline.client import OfflineClient

ROOT = Path(__file__).resolve().parent
CASES = ROOT / "tests" / "limit_cases.csv"
REPORT = ROOT / "limits-output" / "report.html"


def run_case(case):
    draft = case["draft"]
    if draft:
        warnings = check_draft(case["question"], draft)
    else:
        steps = []
        draft, _, _ = draft_reply(OfflineClient(), case["question"],
                                  show=False, steps=steps)
        warnings = check_reply(case["question"], draft, steps)
    limits = {one["property"] for one in warnings}
    passed = case["expected"] in limits if case["expected"] else not limits
    return {**case, "draft": draft, "warnings": warnings, "passed": passed}


def save_report(results):
    cards = []
    for one in results:
        notes = "".join(f"<li><b>{escape(w['property'])}:</b> {escape(w['problem'])} "
                        f"<i>{escape(w['fix'])}</i></li>" for w in one["warnings"])
        cards.append(
            f'<section class="{"" if one["passed"] else "bad"}">'
            f'<h2>{escape(one["title"])}: {"PASS" if one["passed"] else "FAIL"}</h2>'
            f'<p><b>Customer:</b> {escape(one["question"])}</p>'
            f'<p><b>Draft:</b> {escape(one["draft"])}</p>'
            f'<ul>{notes or "<li>No warning</li>"}</ul></section>')
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>AI limits report</title><style>'
        'body{font:16px/1.5 "Segoe UI",Arial,sans-serif;background:#f4f5f8;color:#1d2430;'
        'max-width:860px;margin:auto;padding:24px}h2{font-size:18px;margin:0 0 8px}'
        'section{background:#fff;border:1px solid #d5dae2;border-radius:10px;'
        'padding:16px;margin-top:14px;overflow-wrap:anywhere}'
        'section.bad{border:2px solid #b3261e}</style></head><body>'
        f'<h1>AI limits report</h1><p>{sum(r["passed"] for r in results)} of '
        f'{len(results)} cases passed.</p>{"".join(cards)}</body></html>',
        encoding="utf-8")


def main():
    with open(CASES, encoding="utf-8", newline="") as file:
        results = [run_case(case) for case in csv.DictReader(file)]
    for one in results:
        limits = ", ".join(dict.fromkeys(w["property"] for w in one["warnings"]))
        print(f"{'PASS' if one['passed'] else 'FAIL'}  {one['title']:20} "
              f"{limits or 'no warning'}")
    save_report(results)
    passed = sum(one["passed"] for one in results)
    print(f"\n{passed} of {len(results)} cases passed.\nReport: {REPORT}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
