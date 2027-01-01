# What an agent actually is

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/06-what-an-agent-is/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/06-what-an-agent-is

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 1 of 19 · Permanent guide ID 06.

Requirements: Python 3.10+ for the offline demo; a local model is optional.

Recommended preparation: [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/), [The Prompting Playbook](https://digitalveil.co.uk/guides/04-prompting-playbook/).

Next lesson: [Build your own personal admin agent](https://digitalveil.co.uk/guides/02-personal-admin-agent/)

## Short answer

An **AI agent** is a program that runs in a loop — observing state, choosing a permitted tool or action, reading the tool’s result and repeating until a goal or step limit is reached — rather than answering in a single chat turn. This 25-minute Python 3.10+ lesson (£0 for local tests; local Ollama model optional) builds a dinner-planning agent that checks a fictional pantry and shop prices under a £3 budget. Main limit: automated tests verify deterministic and mocked model routes, not a live LLM benchmark.

## Evidence

- Primary reference: [Ollama structured outputs documentation](https://docs.ollama.com/capabilities/structured-outputs), reviewed 31 December 2026.
- Tested here: network-free unit tests covering deterministic pantry/budget logic and mocked model tool loops. Not tested: no live model benchmark.


It's 6 pm. You have food at home, £3 to spend on anything missing, and no idea what to cook.

Ask a chatbot and you might get a recipe which sounds delicious but assumes you have Parmesan. Ask an agent with access to your pantry and prices and it can check what you actually have, discover that Parmesan would exceed your budget, and investigate another option. The important difference isn't the conversational interface. It's whether the system can take a permitted action, observe the result and use it to decide what to do next.

**Time:** 15 minutes. **Requirements:** Python 3.10+ for the offline exercise; Ollama and an installed local model only for the optional AI run. No paid API, Python packages, accounts or shopping integrations required.

## What is an AI agent (and how does the loop work)?

- Chatbot: you ask for a dinner idea; the model generates an answer from the context it was given.
- Workflow: code always checks the pantry, computes all three recipe costs and selects the cheapest. Predictable and excellent for a well-defined job.
- Agent: a model chooses the next permitted action based on previous observations. It can inspect one recipe, see that it doesn't work and choose another. Code controls the actual actions and validates the result.

These aren't rigid industry definitions. The useful distinction is where the decision happens. If you already know every step, a workflow is usually cheaper, faster and easier to test. Add agentic decisions when the next step genuinely depends on what you discover.

## The loop under the hood

```text
Goal → model chooses an action
           ↓
       check permission
           ↓
       execute the tool
           ↓
       return observation
           ↓
       finish or repeat
```

There is no magic "agent model". A normal language model generates a proposed next action. Your program owns the tools, supplies observations to the next model call, decides when a result is acceptable and enforces a stopping condition.

The model's output is a request, not authorisation.

## Try it: dinner for £3

Our small test fixture has pasta, tomatoes, rice, beans and onion at home. Imagine three recipes and these fictional costs for the ingredients you would need to buy:

- Tomato pasta: Parmesan costs £3.50. Over budget.
- Bean and rice bowl: lemon costs £0.65. Within budget.
- Omelette: eggs and cheese cost £4.00. Over budget.

These are invented prices for a programming exercise, not a real meal plan. We treat a missing ingredient as one pack; quantities, nutrition, allergies and food safety are outside this toy example.

Download [agent.py](https://github.com/alexanderkustov/guides/blob/master/guides/06-what-an-agent-is/agent.py) and [test_agent.py](https://github.com/alexanderkustov/guides/blob/master/guides/06-what-an-agent-is/test_agent.py) into the same directory. Run:

```bash
python3 agent.py
python3 -m unittest -v
```

On Windows, use `py` instead of `python3` if needed. The default run uses a scripted stand-in for the model, so it works on any machine with Python, without downloads or internet access. It demonstrates this actual recorded sequence:

```text
list_recipes
  → tomato_pasta, bean_rice, omelette
check_recipe tomato_pasta
  → missing Parmesan; 350p; within budget: false
check_recipe bean_rice
  → missing lemon; 65p; within budget: true
finish bean_rice
  → recommendation: Bean and rice bowl
```

The JSON report includes the verified recommendation and the tool observations. The scripted demo is not proof of model intelligence. It shows what the control loop should do before we introduce an unpredictable model.

## Replace the script with a local model

If you completed [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/), keep Ollama configured with cloud functionality disabled and check your exact installed model tag using `ollama list`.

```bash
python3 agent.py --model qwen3.5:4b
```

Use a different already installed local tag if your hardware or model preference differs. A smaller model may need fewer resources, but may also make more tool-selection errors. Qwen, Ministral, Gemma and Inkling 2 Mini are candidates, not guaranteed winners; use the same task and measure their actual behaviour.

The script talks only to `127.0.0.1:11434`, checks that the chosen tag is listed locally and asks Ollama for a JSON response. It rejects cloud-labelled models, doesn't download anything, and has no remote endpoint override. Configure the Ollama server itself for local-only inference as in Guide 05; a loopback API address alone isn't a complete privacy guarantee.

The actual model is free to choose another sequence. It does not need to check the expensive recipe first. Any verified result within the budget is accepted. Local inference uses your hardware and electricity; there is no per-call API charge in this setup.

## How tools work

We use a simple JSON command rather than native tool calling. The model receives a menu of permitted actions and returns exactly two string fields:

```json
{"action": "check_recipe", "recipe": "bean_rice"}
```

Ordinary Python looks up the recipe, compares ingredients to the pantry and calculates the cost in integer pence. It returns an observation that the model can use in its next turn. The model cannot change the pantry, the prices or the budget.

```json
{
  "recipe": "bean_rice",
  "name": "Bean and rice bowl",
  "missing": ["lemon"],
  "cost_pence": 65,
  "within_budget": true
}
```

The observation, not a fluent explanation, is the evidence for the final result. This loop is deliberately tiny. In a real application tools could read a calendar, search documents or query a database; the same permission checks still belong outside the LLM.

See [Ollama's structured output documentation](https://docs.ollama.com/capabilities/structured-outputs) for the JSON response mechanism. Native tool calling and MCP are useful interfaces, but neither is necessary to understand this architecture.

## What keeps it from going wrong?

- Allowlist: only list recipes, check a known recipe, finish with a verified recipe, or stop.
- Validation: malformed JSON causes a review; unknown commands and unverified or over-budget finishes are refused.
- Budget: the program calculates costs, not the model. Missing prices cannot be presented as free.
- Stop: at most six model decisions; repeated attempts end in review. Requests also have a network timeout.
- Read-only: no payments, messages, arbitrary file reads, terminal commands or account permissions.

Notice that the model is never given a tool called "run anything". Real tools need separate permission and confirmation for consequential actions. If external recipes or messages are later added, treat their content as untrusted data rather than instructions; the toy example doesn't ingest them.

## Test the decisions, not the demo video

Run the test suite again after changing the fixture. Try increasing the lemon price to 400 pence. The scripted attempt must now be refused, instead of approving a £4 shop.

Try a model that attempts to finish without checking anything. It should fail the permission check. Try a model that keeps repeating the same request. It must hit the step limit.

Nine automated tests cover valid results, malformed requests, forbidden actions, unverified and over-budget finishes, missing prices, step limits, observation feedback and a mock Ollama API integration. The offline route and mock integration are verified; this lesson does not claim measured success or latency for any real model. When you run your own models, log the percentage of valid recommendations, invalid tool calls, calls per task and wall-clock time. Count failures too.

In this simple three-recipe problem, a deterministic loop can inspect every recipe more efficiently. That is exactly the point: understand the extra complexity before introducing it into a real business.

## Where we go next

You have seen the smallest useful pieces of an agent: a goal, a model, tools, state, a decision loop and a stop rule. Next we will build a first personal assistant, then give it a real local workspace with explicit read/write boundaries.

Continue with [Build your own personal admin agent](https://digitalveil.co.uk/guides/02-personal-admin-agent/). Its weekly briefing uses a defined workflow, which is often the better engineering choice.
