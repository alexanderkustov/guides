# Build an AI that reasons

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/08-build-ai-that-reasons/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/08-build-ai-that-reasons

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 6 of 19 · Permanent guide ID 08.

Requirements: Python 3.10+; optional local model for the proposal-and-repair loop.

Recommended preparation: [What an agent actually is](https://digitalveil.co.uk/guides/06-what-an-agent-is/).

Previous lesson: [Context engineering and memory](https://digitalveil.co.uk/guides/10-context-engineering-memory/) · Next lesson: [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/)

## Short answer

In practical software, **reasoning** combines proposing candidate plans with an **independent verifier** that checks constraints and feeds errors back for repair. This 25-minute Python 3.10+ lesson (£0 for local tests; local model optional) solves a timed errands route with a small symbolic solver and verifier before inviting a local language model into a bounded proposal-and-repair loop. Main limit: the symbolic solver is measured and verified locally, while live LLM inference is not benchmarked.

## Evidence

- Primary research references: [Scaling LLM Test-Time Compute Optimally (Snell et al., 2024)](https://arxiv.org/abs/2408.03314) and [DeepSeek-R1 (2025)](https://arxiv.org/abs/2501.12948), reviewed 31 December 2026.
- Tested here: network-free unit tests verifying the symbolic solver, constraint checker and bounded repair loop. Not tested: real local LLM inference is not benchmarked.


It's four in the afternoon. You need to collect something from the pharmacy, visit the post office, buy groceries and get home by five. The nearest shop isn't necessarily the right place to go first.

This is a small reasoning problem: your answer must respect facts, time constraints and the consequences of earlier decisions. A convincing explanation is not enough.

**Time:** 15 minutes. **Requirements:** Python 3.10+, no packages or model needed for the first exercise. Optional Ollama and an installed local model for the second.

## 1. What does AI reasoning actually mean in code?

There are at least three different things you can build:

- A **symbolic reasoner** searches possible decisions and checks them against formal rules. It can run without a language model.
- An **LLM reasoning system** gives a language model extra opportunities to propose, check and revise an answer at inference time. The model's weights need not change.
- A **trained reasoning model** changes the model's behaviour through training, for example by learning from solved problems or rewards for correct answers.

None of these establishes that a machine is conscious. For engineering, we need a testable definition: can the system find a correct answer under constraints, recognise a mistake and revise it?

We will build the first two, with a verifier that does not rely on an LLM.

## 2. Give the reasoner a problem

This is a fictional neighbourhood with fixed walking times. All shops are open at 16:00.

- Pharmacy: closes 16:25; takes 5 minutes.
- Post office: closes 16:40; takes 8 minutes.
- Grocer: closes 17:00; takes 10 minutes.
- Rule: finish each visit by closing and return home no later than 17:00.

Walking times in minutes (both directions):

```text
home → pharmacy    12
home → post          6
home → grocer        4
pharmacy → post     10
pharmacy → grocer    9
post → grocer        8
```

A nearest-first strategy sends you to the grocer. You finish there at 16:14, reach the pharmacy at 16:23 and finish at 16:28. Too late.

A reasoner should not accept that plan. It should find a different one.

## 3. Search and verify

Download [reason.py](https://github.com/alexanderkustov/guides/blob/master/guides/08-build-ai-that-reasons/reason.py) and [test_reason.py](https://github.com/alexanderkustov/guides/blob/master/guides/08-build-ai-that-reasons/test_reason.py) into the same folder, or clone the public repository and enter this guide's directory.

```bash
python3 reason.py
python3 -m unittest -v
```

On Windows use py in place of python3 if needed. The program constructs all six possible orders, verifies each, and chooses the valid route that returns home earliest. This is a simple form of symbolic search.

Here is the actual result from the program:

```text
6 candidate orders checked
1 valid order

Pharmacy    arrive 16:12, finish 16:17
Post office arrive 16:27, finish 16:35
Grocer      arrive 16:43, finish 16:53
Home        arrive 16:57
```

Notice the machine-checkable schedule. The verifier calculates the times itself; it doesn't trust a candidate's claims. Try starting later:

```bash
python3 reason.py --start 15
```

Now it proves there is no feasible order in this tiny problem. Because it enumerates all six, "no solution" is justified for the stated inputs. For larger problems, exhaustive search becomes expensive: ten stops already have 3,628,800 possible orders.

## 4. Give a local language model a chance to reason

A bigger model isn't the only way to improve an answer. You can give a smaller model feedback and another attempt. The basic pattern is:

```text
Propose → Check → Accept
              ↓
        Explain the failed constraint
              ↓
           Propose again
```

After configuring Ollama for local-only inference as in [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/), try an installed model:

```bash
python3 reason.py --model qwen3.5:4b --attempts 3
```

The same adapter can use another installed local model. Qwen, Ministral, Gemma and Inkling 2 Mini are candidates; choose based on your hardware and measured results.

The LLM receives the fictional facts and returns a proposed route in JSON. Python verifies the route, calculates its times and returns the first failing constraint when necessary. If the verifier accepts a valid candidate, we stop. After three failed proposals we report unverified, not impossible.

The local model might get it right on attempt one, or fail all three attempts. Unlike the exhaustive search above, a valid LLM route isn't generally a proof of optimality.

## 5. Measure reasoning instead of the length of an explanation

Run the same problem with one attempt and then three attempts. Repeat across different start times and note:

- Valid solution rate on solvable cases.
- Invalid plans accepted (the target is zero).
- Time and number of model calls per valid answer.
- Cases where the model fails even though the exhaustive solver succeeds.

The verifier is only as accurate as its rules and data. A real route planner would need actual closing hours, distances, uncertainty and delays. This example does not access a live map or book anything.

Eight tests verify the search, impossible cases, exact deadlines, failed proposals, feedback and the simulated local API. The symbolic result is measured. The example has not benchmarked real local-model performance.

## 6. How to train a reasoning model later

The loop we just built improves the system at inference time, not the model itself. To train a model that becomes better at these problems, we can generate many new problems, use the solver or verifier to label correct answers, and train on those examples. A later reinforcement-learning exercise could use success or failure as a reward. Keep held-out problems separate so the evaluation measures generalisation, not memorisation.

**Next:** [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/). Apply the same idea of checking outcomes to tool-using models.

This is the same broad distinction explored in [Scaling LLM Test-Time Compute Optimally](https://arxiv.org/abs/2408.03314) and [DeepSeek-R1](https://arxiv.org/abs/2501.12948): spending more computation during inference and changing behaviour during training are different engineering choices. Neither guarantees correct reasoning.

A good first step is to make correctness measurable. Then you can improve the search, the model or both. If the small deterministic solver is faster and more reliable than an LLM, use the solver.
