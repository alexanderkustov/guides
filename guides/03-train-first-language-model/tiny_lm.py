"""Train a tiny character bigram language model with Python 3.10+."""
import argparse
import json
import math
import random
from collections import Counter
from pathlib import Path

UNK = "<UNK>"
ROOT = Path(__file__).resolve().parent


def tokens(text, vocab):
    """One character per token; unseen characters become a single UNK token."""
    known = set(vocab)
    return [char if char in known else UNK for char in text]


def train(text, alpha=1.0):
    """Fit transition counts using only the training text."""
    if len(text) < 2:
        raise ValueError("Training text needs at least two characters.")
    if not math.isfinite(alpha) or alpha <= 0:
        raise ValueError("Smoothing alpha must be positive.")
    vocab = sorted(set(text)) + [UNK]
    counts = {}
    for left, right in zip(text, text[1:]):
        counts.setdefault(left, Counter())[right] += 1
    return {"vocab": vocab, "counts": counts, "alpha": alpha}


def probabilities(model, previous):
    """Add-alpha smoothing makes every possible next token nonzero."""
    vocab, alpha = model["vocab"], model["alpha"]
    row = model["counts"].get(previous, {})
    total = sum(row.values()) + alpha * len(vocab)
    return [(row.get(char, 0) + alpha) / total for char in vocab]


def evaluate(model, held_out):
    """Average next-token negative log likelihood, in natural-log units."""
    seq = tokens(held_out, model["vocab"])
    if len(seq) < 2:
        raise ValueError("Evaluation text needs at least two characters.")
    ids = {char: i for i, char in enumerate(model["vocab"])}
    loss = -sum(math.log(probabilities(model, left)[ids[right]])
                for left, right in zip(seq, seq[1:])) / (len(seq) - 1)
    return loss, math.exp(loss)


def generate(model, prompt, length=80, seed=7):
    """Sample one token at a time, feeding it back as the next context."""
    if not prompt or not 1 <= length <= 1000:
        raise ValueError("Give a nonempty prompt and length from 1 to 1000.")
    vocab = model["vocab"]
    previous = tokens(prompt, vocab)[-1]
    rng = random.Random(seed)
    output = [prompt]
    for _ in range(length):
        previous = rng.choices(vocab, weights=probabilities(model, previous), k=1)[0]
        output.append("?" if previous == UNK else previous)
    return "".join(output)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    t = sub.add_parser("train")
    t.add_argument("--train", type=Path, default=ROOT / "data/train.txt")
    t.add_argument("--valid", type=Path, default=ROOT / "data/valid.txt")
    t.add_argument("--output", type=Path, default=Path("model.json"))
    t.add_argument("--alpha", type=float, default=1.0)
    g = sub.add_parser("generate")
    g.add_argument("--model", type=Path, default=Path("model.json"))
    g.add_argument("--prompt", default="make ")
    g.add_argument("--length", type=int, default=80)
    g.add_argument("--seed", type=int, default=7)
    args = p.parse_args()
    if args.command == "train":
        text = args.train.read_text(encoding="utf-8")
        valid = args.valid.read_text(encoding="utf-8")
        if text == valid:
            p.error("Use separate text for training and evaluation.")
        model = train(text, args.alpha)
        loss, ppl = evaluate(model, valid)
        args.output.write_text(json.dumps(model, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
        print(f"Training characters: {len(text)}")
        print(f"Held-out next-token targets: {len(valid) - 1}")
        print(f"Vocabulary size (including UNK): {len(model['vocab'])}")
        print(f"Uniform baseline perplexity: {len(model['vocab']):.2f}")
        print(f"Held-out cross-entropy (nats): {loss:.4f}")
        print(f"Held-out perplexity: {ppl:.2f}")
        print(f"Saved model: {args.output}")
    else:
        model = json.loads(args.model.read_text(encoding="utf-8"))
        print(generate(model, args.prompt, args.length, args.seed))


if __name__ == "__main__":
    main()
