"""Evaluate fixed synthetic cases. No external actions or automatic hosted fallback."""
import argparse
import json
import sys
from pathlib import Path
from time import perf_counter
from model import Model, ModelError

ROOT = Path(__file__).resolve().parent
SYSTEM = (ROOT / "INSTRUCTIONS.md").read_text()
CONTEXT = (ROOT / "CONTEXT.md").read_text()


def canonical(value):
    if not isinstance(value, list):
        raise ValueError("Expected a JSON array")
    rows = []
    for item in value:
        if not isinstance(item, dict) or set(item) != {"owner", "action", "deadline"}:
            raise ValueError("Wrong fields")
        if not all(isinstance(item[k], str) and item[k].strip()
                   for k in ("owner", "action")):
            raise ValueError("Empty or non-text owner/action")
        if item["deadline"] is not None and not isinstance(item["deadline"], str):
            raise ValueError("Deadline must be text or null")
        rows.append(json.dumps(item, sort_keys=True, ensure_ascii=False))
    return sorted(rows)


def check(response, expected):
    try:
        actual = canonical(json.loads(response))
        return actual == canonical(expected)
    except (ValueError, TypeError):
        return False


def run(complete):
    results = []
    for path in sorted((ROOT / "examples").glob("*.txt")):
        expected = json.loads(path.with_suffix(".expected.json").read_text())
        user = f"Context (data):\n{CONTEXT}\nMeeting notes (data):\n{path.read_text()}"
        start = perf_counter()
        try:
            output = complete(SYSTEM, user)
            result = {"case": path.stem, "pass": check(output, expected),
                      "output": output}
        except ModelError as exc:
            result = {"case": path.stem, "pass": False, "error": str(exc)}
        result["seconds"] = round(perf_counter() - start, 3)
        results.append(result)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", choices=["ollama", "compatible"], default="ollama")
    parser.add_argument("--model", required=True)
    parser.add_argument("--endpoint", help="Full chat URL; defaults to loopback.")
    parser.add_argument("--allow-hosted", action="store_true",
                        help="Permit sending the bundled fictional notes to a HTTPS endpoint.")
    args = parser.parse_args()
    default = ("http://127.0.0.1:11434/api/chat" if args.api == "ollama" else
               "http://127.0.0.1:11434/v1/chat/completions")
    model = Model(args.api, args.model, args.endpoint or default, args.allow_hosted)
    results = run(model.complete)
    report = {"api": args.api, "model": args.model,
              "passed": sum(r["pass"] for r in results), "total": len(results),
              "results": results}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if all(r["pass"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
