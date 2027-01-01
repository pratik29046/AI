"""The security gate. It runs before any text goes to an LLM.

scrub()    removes card numbers, OTPs and passwords before anything is saved.
mask()     swaps personal data for tokens such as PHONE_1.
blockers() lists data that must never be sent.
leaks()    is the last check. If it finds anything, nothing is sent.

These are pattern rules. A name or address that is not in the customer records
and is not introduced ("I am ...") can be missed.
"""
import re
import unicodedata

CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")
SECRET_WORD = re.compile(
    r"\b(otp|password|passcode|pin|cvv)\b(\s*(?:is\b|:|=)\s*|\s+(?=\d))(\S+)", re.IGNORECASE)
AADHAAR = re.compile(r"(?<!\d)[2-9]\d{3}[ .-]?\d{4}[ .-]?\d{4}(?!\d)")
PAN = re.compile(r"\b[A-Z]{5}[ .-]?\d{4}[ .-]?[A-Z]\b", re.IGNORECASE)
NUMBER_WORD = r"(?:zero|one|two|three|four|five|six|seven|eight|nine|double|triple)"
SPOKEN = re.compile(rf"\b{NUMBER_WORD}(?:[\s,-]+{NUMBER_WORD}){{3,}}\b", re.IGNORECASE)
# Seven or more digits, even with spaces, dots or brackets between them.
SPLIT_NUMBER = re.compile(r"(?<![\d_])\(?\d(?:[ ().-]{0,2}\d){6,}")
HOME = re.compile(r"(?i:\b(?:flat|house|plot)\b)\s*(?i:no\.?\s*)?\d+[^.?!\n]{0,60}")
SAID_NAME = re.compile(r"(?i:\bmy name is)\s+([A-Za-z]+(?: (?!and\b)[A-Za-z]+)?)")
ISO_DATE = re.compile(r"\b20\d\d-\d\d-\d\d\b")
API_KEY = re.compile(r"sk-[A-Za-z0-9_-]{16,}|\b(api[_ -]?key|secret|token)\s*[:=]\s*\S{8,}",
                     re.IGNORECASE)
EMAIL = re.compile(r"[\w.+-]+(?:@|\s*[\[(]\s*at\s*[\])]\s*)[\w-]+(?:\.[\w-]+)+", re.IGNORECASE)
UPI = re.compile(r"[\w.-]{2,}@[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<![\w])(?:\+?91[ -]?|0)?[6-9](?:[ -]?\d){9}(?!\d)")
ADDRESS = re.compile(r"(?i:\b(?:address is|address:|i live at|deliver to|staying at))\s*"
                     r"([^.?!\n]{5,120})")
STREET = re.compile(r"(?<!\d)\d{1,4}[A-Za-z]?,? (?:[A-Z][a-z]+ ){1,3}"
                    r"(?:Road|Street|Lane|Nagar|Colony|Society|Marg|Chowk)\b(?:, [A-Z][a-z]+)?")
NAME = re.compile(r"(?i:\b(?:my name is|i am|i'm|this is|regards,|thanks,))[ \t\n]*"
                  r"([A-Z][a-z]+(?: [A-Z][a-z]+){0,2})")
ORDER = re.compile(r"(?<!\d)\d{4,6}(?!\d)")
LONG_NUMBER = re.compile(r"(?<!\d)\d{7,}(?!\d)")
TOKEN = re.compile(r"\b(?:NAME|ADDRESS|PHONE|EMAIL|UPI|ORDER|NUMBER)_\d+\b")
NOT_NAMES = {"Not", "Still", "Very", "Really", "Writing", "Waiting", "Looking", "Sorry",
             "Here", "Also", "Just", "The", "Your", "Going"}


def normal(text):
    """Make look-alike digits and letters ordinary, so they cannot hide data."""
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")  # invisible marks
    return re.sub(r"\d", lambda m: str(unicodedata.digit(m.group())), text)


def scrub(text):
    """Remove what must not even be saved."""
    text = normal(text)
    text = SECRET_WORD.sub(lambda m: f"{m.group(1)} [REMOVED]", text)
    return CARD.sub("[CARD REMOVED]", text)


def blockers(text):
    found = []
    for label, pattern in (("Aadhaar number", AADHAAR), ("PAN", PAN), ("secret key", API_KEY),
                           ("number written in words", SPOKEN)):
        if pattern.search(normal(text)):
            found.append(label)
    return found


def mask(text, known=(), keep_dates=False):
    """Return the masked text and a {token: real value} list.

    known is a list of (kind, value) pairs from the customer records.
    """
    tokens, counts = {}, {}

    def token(kind, value):
        for name, old in tokens.items():
            if old.lower() == value.lower() and name.startswith(kind + "_"):
                return name
        counts[kind] = counts.get(kind, 0) + 1
        name = f"{kind}_{counts[kind]}"
        tokens[name] = value
        return name

    def swap(pattern, kind, group=0, value_text=None):
        def change(match):
            value = match.group(group)
            if kind == "NAME" and value.split()[0] in NOT_NAMES:
                return match.group()
            start, end = match.span(group)
            whole, offset = match.group(), match.start()
            return whole[:start - offset] + token(kind, value) + whole[end - offset:]
        return pattern.sub(change, value_text)

    text = scrub(text)
    dates = ISO_DATE.findall(text) if keep_dates else []
    for number, date in enumerate(dates):  # our own due dates stay readable
        text = text.replace(date, f"<date{chr(65 + number)}>", 1)
    for kind, value in sorted(known, key=lambda pair: -len(pair[1])):
        if value:
            text = swap(re.compile(rf"(?<!\w){re.escape(value)}(?!\w)", re.IGNORECASE),
                        kind, 0, text)
    for pattern, kind, group in ((EMAIL, "EMAIL", 0), (UPI, "UPI", 0), (PHONE, "PHONE", 0),
                                 (ADDRESS, "ADDRESS", 1), (STREET, "ADDRESS", 0),
                                 (HOME, "ADDRESS", 0), (SAID_NAME, "NAME", 1),
                                 (NAME, "NAME", 1), (SPLIT_NUMBER, "NUMBER", 0),
                                 (LONG_NUMBER, "NUMBER", 0), (ORDER, "ORDER", 0)):
        text = swap(pattern, kind, group, text)
    for number, date in enumerate(dates):
        text = text.replace(f"<date{chr(65 + number)}>", date)
    return text, tokens


def unmask(text, tokens):
    return TOKEN.sub(lambda m: tokens.get(m.group(), m.group()), text)


def order_token(masked, tokens):
    """The order the customer means: the one written after "order", else the first."""
    after = re.search(r"\border\b\D{0,20}?(ORDER_\d+)", masked, re.IGNORECASE)
    if after:
        return after.group(1)
    return next((name for name in tokens if name.startswith("ORDER_")), "")


def without_personal_data(masked, tokens):
    """The text our own rules work on: tokens removed, only the order number kept."""
    chosen = order_token(masked, tokens)
    return TOKEN.sub(lambda m: tokens[chosen] if m.group() == chosen else "", masked)


def leaks(masked, known=()):
    """The last check before sending. An empty list means nothing was found."""
    text = TOKEN.sub(" ", normal(masked))
    found = blockers(text)
    if EMAIL.search(text) or UPI.search(text):
        found.append("email or UPI ID")
    # Digits split by spaces or dots still count.
    if re.search(r"\d(?:[\s.()/_-]{0,3}\d){6,}", text) or ORDER.search(text):
        found.append("number")
    for _, value in known:
        if value and re.search(rf"(?<!\w){re.escape(value)}(?!\w)", text, re.IGNORECASE):
            found.append("customer detail")
            break
    return found
