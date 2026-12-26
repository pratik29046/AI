"""Made-up shop orders. Replace this file with a real database later."""
from datetime import date, timedelta

TODAY = date.today()

# All of this is fake. "due" is counted from today, so the demo always works.
ORDERS = {
    "1001": {"item": "Laptop stand", "status": "Shipped",
             "due": TODAY + timedelta(days=2), "email": "asha@example.com"},
    "1002": {"item": "Wireless mouse", "status": "Delayed in transit",
             "due": TODAY - timedelta(days=5), "email": "ravi@example.com"},
    "1003": {"item": "Keyboard", "status": "Delivered",
             "due": TODAY - timedelta(days=1), "email": "meera@example.com"},
}
