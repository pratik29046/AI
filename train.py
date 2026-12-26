"""Train our own offline model. No internet, no Claude: python train.py"""
from order_helper.offline import model


def main():
    examples = model.read_examples(model.TRAINING_FILE)
    print(f"Training questions: {len(examples)}")
    if model.MY_EXAMPLES.exists():
        extra = model.read_examples(model.MY_EXAMPLES)
        examples += extra
        print(f"Corrections from your team: {len(extra)}")
    print("Checking on questions kept out of training...")
    print(f"Correct: {model.cross_check(examples):.0%}")
    model.save(model.train(examples))
    print(f"Saved: {model.MODEL_FILE.name}")


if __name__ == "__main__":
    main()
