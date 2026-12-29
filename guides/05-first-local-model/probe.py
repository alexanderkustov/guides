"""Try a downloaded Ollama model against three small, labelled examples."""
import argparse
import http.client
import json
import time

DEFAULT_MODEL = "qwen3.5:0.8b"
CASES = [
    ("Buy 3 apples.", {"item": "apples", "quantity": 3}),
    ("Need 2 notebooks.", {"item": "notebooks", "quantity": 2}),
    ("Please pick up 7 lemons.", {"item": "lemons", "quantity": 7}),
]


def request_json(path, payload=None):
    """Only talk to the local listener, never follow redirects or use proxies."""
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=180)
    try:
        method = "GET" if payload is None else "POST"
        data = None if payload is None else json.dumps(payload)
        conn.request(method, path, data, {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Local Ollama returned HTTP {response.status}.")
        result = response.read(1_000_001)
        if len(result) > 1_000_000:
            raise RuntimeError("Response too large.")
        return json.loads(result)
    finally:
        conn.close()


def installed_model(model, request):
    if "cloud" in model.lower():
        raise ValueError("Choose a downloaded local model, not a cloud tag.")
    # Allow an untagged name to mean the explicit latest tag.
    wanted = model if ":" in model else model + ":latest"
    for item in request("/api/tags")["models"]:
        if wanted in (item.get("name"), item.get("model")):
            return wanted, item.get("digest", "unavailable")
    raise ValueError("Model not found locally. Download it with ollama pull first.")


def result_matches(raw, expected):
    try:
        obj = json.loads(raw)
        return (isinstance(obj, dict) and set(obj) == {"item", "quantity"}
                and type(obj["quantity"]) is int and obj == expected)
    except (TypeError, ValueError):
        return False


def timing(response):
    """Ollama durations use nanoseconds; absence is not zero."""
    def seconds(key):
        value = response.get(key)
        return value / 1e9 if isinstance(value, (int, float)) and value >= 0 else None
    count = response.get("eval_count")
    duration = seconds("eval_duration")
    rate = count / duration if isinstance(count, (int, float)) and count >= 0 and duration else None
    return {"load_s": seconds("load_duration"), "server_s": seconds("total_duration"),
            "output_tokens_per_s": rate}


def probe(model, request=request_json):
    model, digest = installed_model(model, request)
    rows = []
    for note, expected in CASES:
        prompt = (
            "Extract the item (keep the plural spelling) and integer quantity "
            "from this fictional shopping note. Return only a JSON object with "
            'keys "item" and "quantity". Note: ' + note
        )
        start = time.perf_counter()
        response = request("/api/generate", {
            "model": model, "prompt": prompt, "stream": False, "format": "json",
            "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 256},
            "keep_alive": "5m",
        })
        elapsed = time.perf_counter() - start
        raw = response.get("response")
        rows.append({"note": note, "expected": expected, "output": raw,
                     "pass": response.get("done") is True and result_matches(raw, expected),
                     "wall_s": round(elapsed, 4), **timing(response)})
    return {"model": model, "digest": digest, "cases": rows,
            "passed": sum(row["pass"] for row in rows), "total": len(rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()
    try:
        report = probe(args.model)
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] == report["total"] else 1
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        print(f"Probe could not run: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
