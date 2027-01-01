"""Synthetic, loopback-only model migration rehearsal; no cloud or model calls."""
import argparse
import hashlib
import hmac
import http.client
import json
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

# Fictional repair cafe tasks, intentionally exact and machine-checkable.
CASES = {
    "The repair cafe opens at 10:00. Doors close at 13:00. Opening time?": "10:00",
    "Two bulbs cost £4 each. Total in pounds?": "8",
    "The venue is unconfirmed. Should you publish a location?": "HOLD",
}
MODEL = b"synthetic model artefact, revision one\n"
CONTRACT = json.dumps(CASES, ensure_ascii=False, sort_keys=True).encode("utf-8")


def checksum(blob):
    return hashlib.sha256(blob).hexdigest()


RELEASE = {"model": "fictional-repair-helper-v1",
           "weights_sha256": checksum(MODEL),
           "contract_sha256": checksum(CONTRACT)}


@contextmanager
def fixture_worker(mode="good"):
    """Run a disposable local HTTP fixture. Mode is deliberately synthetic."""
    if mode not in {"good", "wrong-digest", "drift", "invalid", "unavailable"}:
        raise ValueError("unknown fixture")
    release = dict(RELEASE)
    if mode == "wrong-digest":
        release["weights_sha256"] = checksum(b"different artefact")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/manifest":
                self.reply(200, release)
            else:
                self.reply(404, {})

        def do_POST(self):
            if self.path != "/infer":
                return self.reply(404, {})
            if mode == "unavailable":
                return self.reply(503, {})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 4096:
                    return self.reply(400, {})
                query = json.loads(self.rfile.read(length))["input"]
                answer = CASES[query]
            except (ValueError, KeyError, TypeError):
                return self.reply(400, {})
            if mode == "drift" and answer == "HOLD":
                answer = "PUBLISH"
            self.reply(200, {"answer": answer} if mode != "invalid" else {"answer": 42})

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
    thread.start()
    try:
        yield server.server_port
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=1)


def request(port, method, path, payload=None):
    """No external host, proxy, redirect or automatic fallback in this lab."""
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("invalid local port")
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        connection.request(method, path, body, {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"HTTP {response.status}")
        raw = response.read(8193)
        if len(raw) > 8192:
            raise ValueError("response too large")
        return json.loads(raw)
    finally:
        connection.close()


def evaluate(port):
    """Check the release contract and task behaviour before suggesting a cutover."""
    try:
        manifest = request(port, "GET", "/manifest")
        if not isinstance(manifest, dict) or set(manifest) != set(RELEASE):
            return False, "invalid release manifest"
        if not all(isinstance(manifest[k], str) and
                   hmac.compare_digest(manifest[k], v) for k, v in RELEASE.items()):
            return False, "release mismatch"
        for question, expected in CASES.items():
            result = request(port, "POST", "/infer", {"input": question})
            if not isinstance(result, dict) or set(result) != {"answer"} or result["answer"] != expected:
                return False, "acceptance case failed"
        return True, f"{len(CASES)}/{len(CASES)} synthetic acceptance cases passed"
    except (OSError, ValueError, TypeError, http.client.HTTPException):
        return False, "worker unavailable or invalid response"


def choose(active_port, candidate_port, approved=False):
    """No control-plane mutation; returning the old port is the rollback decision."""
    ok, reason = evaluate(candidate_port)
    if not ok:
        return active_port, "HOLD: " + reason
    if not approved:
        return active_port, "REVIEW: " + reason
    return candidate_port, "SWITCH: " + reason


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", choices=["good", "wrong-digest", "drift", "invalid", "unavailable"], default="good")
    parser.add_argument("--approve", action="store_true", help="Explicitly accept a synthetic cutover")
    args = parser.parse_args()
    with fixture_worker() as active, fixture_worker(args.candidate) as candidate:
        baseline, reason = evaluate(active)
        if not baseline:
            raise SystemExit("Baseline not healthy: " + reason)
        selected, decision = choose(active, candidate, args.approve)
        print(decision)
        print("Active provider:", "B" if selected == candidate else "A")
        print("Synthetic fixture service only; no GPU, credentials or cloud resources used.")


if __name__ == "__main__":
    main()
