"""Run the browser tests and make a report: python e2e/run_tests.py

The report opens by itself. Add --no-open to only save it.
"""
import os
import shutil
import sys
import time
import unittest
import webbrowser
from datetime import datetime
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / "playwright-output"
PICTURES = OUTPUT / "pictures"

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f4f5f8;color:#1d2430;font:17px/1.5 Inter,"Segoe UI",Arial,sans-serif}
main{max-width:1200px;margin:auto;padding:32px 20px}h1{margin:0;font-size:30px}h2{font-size:19px;margin:0}p{margin:6px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:18px;margin-top:22px;align-items:start}
.test{background:#fff;border:1px solid #d5dae2;border-radius:12px;padding:16px}.test.bad{border:2px solid #b3261e}
.ok{color:#23653f;font-weight:600}.no{color:#b3261e;font-weight:600}
img{width:100%;height:300px;object-fit:cover;object-position:top;border:1px solid #d5dae2;border-radius:8px;margin-top:8px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#fde8e6;border-radius:8px;padding:10px;font-size:14px}
"""


class Report(unittest.TextTestResult):
    """Remember the result and the time of every test."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tests = []

    def startTest(self, test):
        self.started = time.time()
        super().startTest(test)

    def remember(self, test, problem=""):
        name = getattr(test, "_testMethodName", str(test))
        self.tests.append((name, problem, time.time() - self.started
                           if hasattr(self, "started") else 0))

    def addSuccess(self, test):
        super().addSuccess(test)
        self.remember(test)

    def addFailure(self, test, error):
        super().addFailure(test, error)
        self.remember(test, self.failures[-1][1])

    def addError(self, test, error):
        super().addError(test, error)
        self.remember(test, self.errors[-1][1])


def save_report(tests):
    cards = []
    for name, problem, seconds in tests:
        title = name.removeprefix("test_").replace("_", " ").capitalize()
        picture = f"pictures/{name}.png"
        cards.append(
            f'<section class="test{" bad" if problem else ""}"><h2>{escape(title)}</h2>'
            f'<p class="{"no" if problem else "ok"}">{"Failed" if problem else "Passed"}'
            f' in {seconds:.1f} seconds</p>'
            + (f"<pre>{escape(problem[-1500:])}</pre>" if problem else "")
            + (f'<a href="{picture}"><img src="{picture}" alt="The page at the end of: '
               f'{escape(title)}"></a>' if (OUTPUT / picture).exists() else "")
            + "</section>")
    passed = sum(not problem for _, problem, _ in tests)
    page = OUTPUT / "report.html"
    page.write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Playwright report</title><style>{STYLE}</style></head><body><main>
<h1>Playwright report</h1>
<p class="{"ok" if passed == len(tests) else "no"}">{passed} of {len(tests)} browser tests passed</p>
<p>Run on {datetime.now():%d %b %Y, %H:%M}. Each picture shows the page at the end of the test. Click one to see it in full.</p>
<div class="grid">{"".join(cards)}</div></main></body></html>""", encoding="utf-8")
    return page


def main():
    shutil.rmtree(PICTURES, ignore_errors=True)
    PICTURES.mkdir(parents=True)
    os.environ["TEST_PICTURES"] = str(PICTURES)
    sys.path.insert(0, str(HERE.parent))
    tests = unittest.defaultTestLoader.discover(str(HERE))
    result = unittest.TextTestRunner(resultclass=Report, verbosity=2).run(tests)
    page = save_report(result.tests)
    print(f"\nReport saved: {page}")
    if "--no-open" not in sys.argv:
        webbrowser.open(page.as_uri())
    sys.exit(not result.wasSuccessful())


if __name__ == "__main__":
    main()
