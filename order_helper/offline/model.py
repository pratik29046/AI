"""Our small AI model. It learns what a customer question is about.

It is a softmax classifier (logistic regression) in plain Python.
It only sorts questions into kinds. It does not write text.
"""
import csv
import json
import math
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRAINING_FILE = HERE / "training_data.csv"
MODEL_FILE = HERE / "model.json"
MY_EXAMPLES = HERE.parent.parent / "my_examples.csv"  # corrections from your team

KINDS = {
    "order": "Where is my order? (also when it is late)",
    "not_received": "Lost, missing or wrong delivery",
    "refund": "Refund or return",
    "cancel_change": "Cancel or change the order",
    "complaint": "Complaint",
    "other": "Something else",
}


def features(text):
    """Turn text into clues: words, word pairs, and 3-letter parts.

    The 3-letter parts help with spelling mistakes.
    """
    words = re.findall(r"[^\W\d_]+", text.lower().replace("'", ""))
    clues = {f"w:{word}" for word in words}
    clues |= {f"p:{a} {b}" for a, b in zip(words, words[1:], strict=False)}
    for word in words:
        padded = f"<{word}>"
        clues |= {f"c:{padded[i:i + 3]}" for i in range(len(padded) - 2)}
    return sorted(clues)


def read_examples(path):
    with open(path, encoding="utf-8", newline="") as file:
        rows = [(row["question"], row["kind"]) for row in csv.DictReader(file)]
    unknown = {kind for _, kind in rows} - set(KINDS)
    if unknown:
        raise ValueError(f"Unknown kind in {path}: {sorted(unknown)}")
    return rows


def scores(weights, clues):
    """The chance of each kind, from 0 to 1."""
    known = [weights[clue] for clue in clues if clue in weights]
    size = math.sqrt(len(known)) or 1
    totals = [sum(column) / size for column in zip(*known, strict=True)] if known else [0.0] * len(KINDS)
    top = max(totals)
    powers = [math.exp(total - top) for total in totals]
    return [power / sum(powers) for power in powers]


def train(examples, rounds=60, speed=0.5, shrink=0.0005):
    """Learn from examples: guess, measure the mistake, correct, repeat."""
    names = list(KINDS)
    rows = [(features(question), names.index(kind)) for question, kind in examples]
    weights = {clue: [0.0] * len(names) for clues, _ in rows for clue in clues}
    shuffle = random.Random(7).shuffle  # fixed, so training gives the same result
    for _ in range(rounds):
        shuffle(rows)
        for clues, answer in rows:
            chances = scores(weights, clues)
            size = math.sqrt(len(clues)) or 1
            for clue in clues:
                row = weights[clue]
                for i, chance in enumerate(chances):
                    mistake = chance - (i == answer)
                    row[i] -= speed * (mistake / size + shrink * row[i])
    return {clue: [round(value, 3) for value in row] for clue, row in weights.items()}


def classify(question, weights=None):
    """Return the kind of question and how sure the model is."""
    chances = scores(weights or load(), features(question))
    best = max(range(len(chances)), key=chances.__getitem__)
    return list(KINDS)[best], chances[best]


def accuracy(weights, examples):
    right = sum(classify(question, weights)[0] == kind for question, kind in examples)
    return right / len(examples)


def cross_check(examples, parts=5):
    """Test on questions that were kept out of training."""
    rows = examples[:]
    random.Random(7).shuffle(rows)
    results = []
    for part in range(parts):
        held_out = rows[part::parts]
        learn = [row for i, row in enumerate(rows) if i % parts != part]
        results.append(accuracy(train(learn), held_out))
    return sum(results) / parts


def save(weights):
    MODEL_FILE.write_text(json.dumps({"kinds": list(KINDS), "weights": weights},
                                     ensure_ascii=False, separators=(",", ":")),
                          encoding="utf-8")
    load.cache = None


def load():
    if load.cache is None:
        data = json.loads(MODEL_FILE.read_text(encoding="utf-8"))
        if data["kinds"] != list(KINDS):
            raise ValueError("The kinds changed. Run: python train.py")
        load.cache = data["weights"]
    return load.cache


load.cache = None


def add_example(question, kind):
    """Keep a correction from your team for the next training."""
    if kind not in KINDS:
        raise ValueError(f"Unknown kind: {kind}")
    is_new = not MY_EXAMPLES.exists()
    with open(MY_EXAMPLES, "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        if is_new:
            writer.writerow(["kind", "question"])
        writer.writerow([kind, question])
