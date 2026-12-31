"""Read-only smoke checks for the fictional Guide 25 lab (loopback only).

These checks cannot prove semantic retrieval quality or network isolation.
No connections occur until main() is explicitly invoked.
"""
import argparse
import http.client
import json
import sys

MAX_BODY = 1048576
HOST = "127.0.0.1"


def get(port, path):
    # Fixed bound host; no environment proxy or redirect handling.
    conn = http.client.HTTPConnection(HOST, port, timeout=5)
    try:
        conn.request("GET", path, headers={"Accept": "application/json"})
        response = conn.getresponse()
        body = response.read(MAX_BODY + 1)
        if len(body) > MAX_BODY:
            raise ValueError("Response exceeds one-megabyte limit")
        if response.status != 200:
            raise ValueError("HTTP " + str(response.status))
        return body
    finally:
        conn.close()


def check_stack(getter, chat_tag, embed_tag, fixture=False):
    outcomes = {}

    def run(name, fn):
        try:
            fn()
        except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException):
            # Do not print response bodies; they may contain private data.
            outcomes[name] = "FAIL"
        else:
            outcomes[name] = "PASS"

    run("n8n readiness / database connectivity",
        lambda: getter(5678, "/healthz/readiness"))
    run("Qdrant readiness", lambda: getter(6333, "/readyz"))

    def models():
        data = json.loads(getter(11434, "/api/tags"))
        tags = {v["name"] for v in data["models"]}
        if not {chat_tag, embed_tag} <= tags:
            raise ValueError("Requested model tags are not both installed")

    run("Ollama requested model tags", models)

    def collection():
        data = json.loads(getter(6333, "/collections/warranty_lab"))
        if data["status"] != "ok" or data["result"]["points_count"] < 1:
            raise ValueError("Fixture collection is empty/missing")

    if fixture:
        run("Qdrant nonempty fictional warranty collection", collection)
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", required=True,
                        help="Explicitly allow GET requests to the existing local lab")
    parser.add_argument("--chat-tag", default="qwen3.5:0.8b")
    parser.add_argument("--embed-tag", default="nomic-embed-text:latest")
    parser.add_argument("--fixture", action="store_true",
                        help="Check the fictional warranty collection after ingestion")
    args = parser.parse_args()
    results = check_stack(get, args.chat_tag, args.embed_tag, args.fixture)
    print(json.dumps(results, indent=2))
    print("Readiness only; compare actual workflow answers and inspect egress separately.")
    return 0 if all(v == "PASS" for v in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

