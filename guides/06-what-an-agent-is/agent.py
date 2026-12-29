"""Tiny local dinner agent. No writes, orders, web search or shell access."""
import argparse
import http.client
import json
import sys

PANTRY = {"pasta", "tomatoes", "rice", "beans", "onion"}
RECIPES = {
    "tomato_pasta": ("Tomato pasta", ["pasta", "tomatoes", "parmesan"]),
    "bean_rice": ("Bean and rice bowl", ["rice", "beans", "onion", "lemon"]),
    "omelette": ("Omelette", ["eggs", "cheese"]),
}
PRICES = {"parmesan": 350, "lemon": 65, "eggs": 180, "cheese": 220}
BUDGET = 300  # pence; invented prices, one pack per missing ingredient
MAX_STEPS = 6

SYSTEM = """Find one dinner requiring at most 300 pence of extra shopping.
You have a read-only mock pantry and recipe-checking tool.
Reply ONLY with one JSON object containing keys action and recipe.
Actions: list_recipes (recipe is empty string); check_recipe (recipe is an ID);
finish (recipe is an ID previously checked and within budget);
stop (recipe is empty string if no suitable recipe).
List recipes before checking. Use observations to decide your next action.
Never invent IDs, ingredients, prices, or permissions. If blocked, stop."""

def check_recipe(recipe):
    name, ingredients = RECIPES[recipe]
    missing = [item for item in ingredients if item not in PANTRY]
    if any(item not in PRICES for item in missing):
        return {"recipe": recipe, "name": name, "missing": missing,
                "cost_pence": None, "within_budget": False}
    cost = sum(PRICES[item] for item in missing)
    return {"recipe": recipe, "name": name, "missing": missing,
            "cost_pence": cost, "within_budget": cost <= BUDGET}

def run(decide):
    """The model suggests a command; ordinary code owns permissions and truth."""
    history = [{"role": "system", "content": SYSTEM},
               {"role": "user", "content": "What can I cook tonight spending at most £3?"}]
    trace, checked, listed = [], {}, False
    for step in range(MAX_STEPS):
        raw = decide(history)
        try:
            cmd = json.loads(raw)
            if (not isinstance(cmd, dict) or set(cmd) != {"action", "recipe"}
                or not all(isinstance(v, str) for v in cmd.values())):
                raise ValueError("expected two string fields")
        except (TypeError, ValueError):
            return {"status": "needs_review", "reason": "Invalid command", "trace": trace}
        action, recipe = cmd["action"], cmd["recipe"]
        if action == "list_recipes" and recipe == "":
            listed = True
            observation = {"recipes": {k: v[0] for k, v in RECIPES.items()}}
        elif action == "check_recipe" and listed and recipe in RECIPES:
            observation = checked[recipe] = check_recipe(recipe)
        elif action == "finish" and recipe in checked and checked[recipe]["within_budget"]:
            return {"status": "recommendation", **checked[recipe], "trace": trace}
        elif action == "stop" and recipe == "":
            return {"status": "needs_review", "reason": "Agent stopped", "trace": trace}
        else:
            observation = {"error": "Command refused: not allowed or not verified"}
        trace.append({"action": action, "recipe": recipe, "observation": observation})
        history.extend([{"role": "assistant", "content": raw},
                        {"role": "user", "content": "Tool observation: " + json.dumps(observation)}])
    return {"status": "needs_review", "reason": "Step limit reached", "trace": trace}

def local_json(path, payload=None):
    """Use loopback HTTP only; no redirects and no remote endpoint option."""
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120)
    try:
        conn.request("POST" if payload is not None else "GET", path,
                     body=json.dumps(payload) if payload is not None else None,
                     headers={"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Ollama returned HTTP {response.status}")
        return json.loads(response.read(2_000_000))
    finally:
        conn.close()

def ollama_decider(model, request=local_json):
    tags = request("/api/tags")
    if ":" not in model or "cloud" in model.lower() or model not in {
        row["name"] for row in tags.get("models", [])
    }:
        raise ValueError("Use the exact tag of an installed non-cloud model")
    def decide(history):
        reply = request("/api/chat", {
            "model": model, "messages": history, "stream": False,
            "format": "json", "options": {"temperature": 0, "num_predict": 256},
        })
        if reply.get("done") is not True:
            raise RuntimeError("Incomplete model response")
        return reply["message"]["content"]
    return decide

def scripted_demo():
    commands = iter([("list_recipes", ""), ("check_recipe", "tomato_pasta"),
                     ("check_recipe", "bean_rice"), ("finish", "bean_rice"), ("stop", "")])
    return run(lambda _: json.dumps(dict(zip(("action", "recipe"), next(commands)))))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="Installed local Ollama tag; omit for scripted demo")
    args = parser.parse_args()
    try:
        report = run(ollama_decider(args.model)) if args.model else scripted_demo()
        print(json.dumps({"mode": args.model or "scripted (no model)", **report}, indent=2))
        return 0 if report["status"] == "recommendation" else 1
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        print(f"Needs review: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
