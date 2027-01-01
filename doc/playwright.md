# Web page and Playwright

[Back to the main guide](../README.md)

**Playwright** controls a real browser. It types, clicks and checks the page by itself, like a person who never gets tired.

Our agent used to run only in the terminal. Now it also has a web page, and Playwright tests it.

## 1. Open the web page

```
python web.py
```

Or start `run.bat` (Windows) or `python3 run.py` and choose **6**. It needs no internet and nothing to install.

![The web page: a question, every agent step, and the draft](images/09-web-page.png)

It uses the same offline agent as `python app.py`. A person still approves every reply.

## 2. Install Playwright (once)

This step needs internet. After that, everything works offline.

```
pip install -r requirements-dev.txt
python -m playwright install chromium
```

## 3. Watch the browser demo

```
python e2e/show_demo.py
```

Or choose **7** in the menu. A browser opens, asks 4 questions by itself, and approves or rejects each draft. It saves no replies, only a video. This is good for a meeting.

## 4. Run the browser tests

```
python e2e/run_tests.py
```

Or choose **8** in the menu. The browser works in the background, then the report opens by itself.

| Test | What Playwright checks |
|---|---|
| Late order | Question, both tools, draft, approve, saved |
| Reject and teach | A person corrects the agent |
| Example buttons | One click asks a question |
| Refund | It is never promised, a person decides |
| Unknown order | The error shows, and the draft asks to check the number |
| Order system down | The agent does not guess |
| Customer text | Code inside a question is never run |
| Offline | The page contacts no other website |
| Phone | It fits a small screen |
| Agent stopped | The page shows a clear message |
| Saved demo page | All 8 cases are there |

![When the order system is down](images/10-web-page-error.png)

GitHub runs these tests on Windows and Linux for every pull request and every change to `main`.

## 5. Where to check the output

Everything is saved in the `playwright-output` folder of the project:

| File | What you see | Made by |
|---|---|---|
| `report.html` | Every test: passed or failed, with a picture | Menu **8** |
| `pictures/` | The page at the end of each test | Menu **8** |
| `demo.webm` | Video of the browser demo. Open it in Chrome | Menu **7** |

![The Playwright report](images/11-playwright-report.png)

A failed test has a red border and shows the error. Each new run replaces the old files, and the folder is not saved in Git.

**On GitHub:** open the [Actions tab](https://github.com/pratik29046/AI/actions), choose a run, and scroll down to **Artifacts**. Download `playwright-output-windows-latest` or `playwright-output-ubuntu-latest`, unzip it, and open `report.html`. You must be signed in to GitHub. They are kept for 14 days.

## 6. Write your own test

Add this to `e2e/test_web_page.py`:

```python
def test_cancel_goes_to_a_person(self):
    self.ask("Please cancel order 1001")
    expect(self.page.locator("#draft")).to_contain_text("team member")
```

Use labels and button names, such as `get_by_role("button", name="Approve")`. They keep working when the design changes.

## 7. Safety

- The page opens only on your own computer. Other computers cannot reach it.
- Other websites cannot send questions to it or approve replies.
- The server keeps the draft, so the page cannot change what is saved.
- It has **no login**. Do not put it on the internet.
- Use Playwright only on your own site, or where you have permission.
