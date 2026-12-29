"""Symbolic reasoning + an optional local LLM proposing routes."""
import argparse
import http.client
from itertools import permutations
import json
import sys

# Minutes after 16:00. These are invented, fixed travel times and deadlines.
STOPS = {"pharmacy": {"duration": 5, "closes": 25},
         "post": {"duration": 8, "closes": 40},
         "grocer": {"duration": 10, "closes": 60}}
EDGES = [("home", "pharmacy", 12), ("home", "post", 6),
         ("home", "grocer", 4), ("pharmacy", "post", 10),
         ("pharmacy", "grocer", 9), ("post", "grocer", 8)]
TRAVEL = {(a, b): m for a, b, m in EDGES}
TRAVEL.update({(b, a): m for a, b, m in EDGES})
DEADLINE = 60

def clock(minutes):
    total = 16*60 + minutes
    return f"{total//60:02d}:{total%60:02d}"

def verify(route, start=0):
    """Compute actual times, rather than accepting the proposed plan's claims."""
    if (not isinstance(route, (list, tuple)) or len(route) != len(STOPS)
            or not all(isinstance(x, str) for x in route)
            or set(route) != set(STOPS)):
        return {"ok": False, "reason": "Visit each known stop exactly once"}
    t, location, evidence = start, "home", []
    for stop in route:
        t += TRAVEL[location, stop]
        arrival = t
        t += STOPS[stop]["duration"]
        evidence.append({"stop": stop, "arrive": clock(arrival),
                         "finish": clock(t), "closes": clock(STOPS[stop]["closes"])})
        if t > STOPS[stop]["closes"]:
            return {"ok": False, "reason": f"{stop} finishes {clock(t)}, after closing",
                    "schedule": evidence}
        location = stop
    t += TRAVEL[location, "home"]
    if t > DEADLINE:
        return {"ok": False, "reason": "Return home after 17:00", "schedule": evidence}
    return {"ok": True, "route": list(route), "schedule": evidence,
            "home_at": clock(t), "finish_minute": t}

def search(start=0):
    """A complete search here: all 3! permutations, each checked independently."""
    candidates = [(list(route), verify(route, start)) for route in permutations(STOPS)]
    valid = [result for _, result in candidates if result["ok"]]
    return {"status": "solved" if valid else "no_feasible_route",
            "checked": len(candidates), "valid": len(valid),
            "best": min(valid, key=lambda r: r["finish_minute"]) if valid else None,
            "candidates": [{"route": route, "check": result} for route, result in candidates]}

def repair(propose, start=0, attempts=3):
    """An LLM proposes; the verifier decides. No execution or external actions."""
    trace = []
    for _ in range(attempts):
        raw = propose(trace)
        try:
            answer = json.loads(raw)
            route = answer["route"] if isinstance(answer, dict) and set(answer) == {"route"} else None
        except (TypeError, ValueError):
            route = None
        result = verify(route, start)
        trace.append({"route": route, "check": result})
        if result["ok"]:
            return {"status": "verified", "plan": result, "attempts": trace}
    # Bounded search is not proof of impossibility.
    return {"status": "unverified", "attempts": trace}

def local_json(path, payload=None):
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120)
    try:
        conn.request("POST" if payload is not None else "GET", path,
                     body=json.dumps(payload) if payload is not None else None,
                     headers={"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Ollama HTTP {response.status}")
        return json.loads(response.read(2_000_000))
    finally:
        conn.close()

def model_proposer(model, start=0, request=local_json):
    tags = request("/api/tags")
    if ":" not in model or "cloud" in model.lower() or model not in {
        row["name"] for row in tags.get("models", [])
    }:
        raise ValueError("Use an installed local, non-cloud model tag")
    facts = {"start_minutes": start, "back_home_by": DEADLINE,
             "stops": STOPS, "symmetric_travel_minutes": EDGES,
             "units": "minutes after 16:00"}
    def propose(trace):
        response = request("/api/chat", {
            "model": model, "stream": False, "format": "json",
            "messages": [
                {"role": "system", "content": 'Propose a route visiting every stop exactly once and returning home by the deadline. Complete each visit before or at its closing time. Use travel/service durations and verifier feedback. Return ONLY {"route":["stop1","stop2","stop3"]}. Return only the route, with no explanation.'},
                {"role": "user", "content": json.dumps({"facts": facts, "previous_checks": trace})}],
            "options": {"temperature": 0, "num_predict": 512, "num_ctx": 4096}
        })
        if response.get("done") is not True or response.get("done_reason") == "length":
            raise ValueError("Incomplete model output")
        return response["message"]["content"]
    return propose

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", type=int, default=0, help="Minutes after 16:00 (0–60)")
    p.add_argument("--model", help="Optional installed local Ollama tag")
    p.add_argument("--attempts", type=int, choices=range(1,4), default=3)
    args = p.parse_args()
    if not 0 <= args.start <= 60:
        p.error("start must be 0–60")
    try:
        result = (repair(model_proposer(args.model, args.start), args.start, args.attempts)
                  if args.model else search(args.start))
        print(json.dumps(result, indent=2))
        return 0 if result["status"] in {"solved", "verified"} else 1
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        print(f"Unverified: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
