# Digital Veil — Guide 01: Turn messy notes into to-do lists with local AI

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/01-model-routing/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/01-model-routing

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 8 of 19 · Permanent guide ID 01.

Requirements: Python 3.10+ and Ollama with two installed local models. Choose a fallback model your hardware can run, rather than assuming Inkling will fit.

Recommended preparation: [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/), [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/).

Previous lesson: [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/) · Next lesson: [No single-vendor lock-in: build a tested local AI fallback](https://digitalveil.co.uk/guides/16-no-vendor-lock-in/)

## Short answer

**Model routing** sends simple, routine inputs to a fast small local model and escalates only genuinely harder cases to a larger local model — keeping personal notes off paid cloud APIs. This 25-minute Python 3.10+ lesson (£0 API cost; hardware/electricity apply) builds a messy-notes-to-to-do router using Ollama with two local models (such as Qwen and a larger fallback your hardware supports). Main limit: automated unit tests verify the routing logic, not live model quality or cost savings.

## Evidence

- Primary references: [Ollama quickstart](https://docs.ollama.com/quickstart), [Ollama local-only FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) and [Inkling 2 Mini model card](https://thinkingmachines.ai/model-card/inkling-2-mini/), reviewed 31 December 2026.
- Tested here: network-free unit tests validating routing rules and fallback selection. Not tested: no measured live inference speed, accuracy or monetary savings claimed.


Ever have a note on your phone full of things to remember? Imagine turning that jumble into a neat to-do list without sending your personal notes to a paid AI service.

**Run AI locally. Use the smallest model that can do the job reliably. Escalate the rest.**

In this guide, we'll build a tiny personal assistant that runs on your own computer. One lightweight model turns everyday notes into tasks; Inkling 2 Mini handles cases the first model flags or fails to format. No paid inference API or API key is required.

**Example input:** Pick up eggs and coffee on the way home. Call Mum on Sunday. Book a dentist appointment next week.

An illustrative output:

```text
- [ ] Pick up eggs and coffee on the way home
- [ ] Call Mum on Sunday
- [ ] Book a dentist appointment next week
```

This is a sample of the desired output, not a measured model result.

## 1. Run the models locally

Install [Ollama](https://docs.ollama.com/quickstart). Enable [local-only mode](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) by setting `OLLAMA_NO_CLOUD=1` for the server (or `disable_ollama_cloud: true` in its configuration), then restart it. Pull the local model weights:

```bash
ollama pull qwen2.5:1.5b
ollama pull inkling-2-mini
python -m venv .venv
source .venv/bin/activate
python -m pip install ollama
```

[Inkling 2 Mini](https://thinkingmachines.ai/model-card/inkling-2-mini/) is an Apache 2.0-licensed open-weights model from Thinking Machines Lab. Its roughly 20 GB checkpoint is supported on Apple silicon with at least 32 GB unified memory (or suitable GPU hardware). This is an example of a capable model that can run without a metered cloud inference API. The two models' quality and speed still need benchmarking for this task.

On a machine with less memory, try `ollama pull qwen2.5:7b` and run the example with `--review-model qwen2.5:7b` instead. Use models and context sizes appropriate for your hardware.

## 2. How does local AI model routing work?

The 1.5B model first extracts tasks and an exact supporting quote from the original note for each task. The program checks that the JSON has the expected structure and that each quote really appears in the note. A review flag, malformed output or unsupported quote triggers exactly one second attempt using Inkling 2 Mini, still running locally.

```mermaid
flowchart LR
    A[Messy note] --> B[Small local model]
    B --> C{Valid tasks and source quotes?}
    C -- Yes --> D[Show to-do list]
    C -- No --> E[Inkling 2 Mini locally]
    E --> F{Valid tasks and source quotes?}
    F -- Yes --> D
    F -- No --> G[Human review]
```

The entire runnable implementation is in [router.py](https://github.com/alexanderkustov/guides/blob/master/guides/01-model-routing/router.py). The essential routing logic:

```python
def route(note, chat, fast_model=FAST_MODEL, review_model=REVIEW_MODEL):
    tasks = extract(fast_model, note, chat)
    if tasks is None:
        tasks = extract(review_model, note, chat)
    return tasks
```

The script connects to the Ollama endpoint on `127.0.0.1:11434` and limits the generated output. Keep the server in local-only mode and use downloaded models, not cloud tags. Run it from this guide's directory:

```bash
python router.py
python router.py "Buy milk tomorrow. Call the dentist next week."
```

Run without arguments to try the built-in example. To avoid putting private text in your shell history, use `python router.py --stdin < note.txt` with a local text file instead. The script prints Markdown checkboxes, or asks for manual review if both models fail. It never creates reminders, changes your calendar or sends messages.

## 3. Understand the economics

Assume the hardware is already owned and the models are running locally. Per-request **metered API charges are zero**. Local compute still consumes electricity and hardware capacity, so cost is not literally zero.

For illustration, processing 10,000 notes through a hosted model at $0.01 per request would incur $100 in API charges. The local router incurs no such charge. If a measured local run were to take 10 hours at an average incremental 100 W, that would consume 1 kWh, or $0.25 at an assumed tariff of $0.25/kWh. This is a calculation with hypothetical inputs, **not a measured performance or savings claim**. At scale, include hardware depreciation, utilisation, cooling, maintenance, and the cost of retries and human review.

A smaller-first router can also reduce compute time compared with running Inkling on every request, but only if the cost of routing and escalation is lower than the avoided heavier inference. Measure it before claiming savings.

## 4. Prove it before scaling

Run the same labelled dataset through the small model alone, Inkling alone, and the router. Compare task accuracy, missed tasks, invented details, unresolved cases, escalation rate, wall-clock latency, throughput, and energy or compute cost.

Valid JSON, a matching source quote, and a model's own review flag are not reliable measures of semantic correctness: a model can still omit a task, paraphrase it incorrectly or attach a misleading quote. Dates and conditions must be checked against the original. A production system needs task-specific validation, measured error rates, an explicit policy for high-risk cases, and human oversight.

The included [network-free tests](https://github.com/alexanderkustov/guides/blob/master/guides/01-model-routing/test_router.py) verify the routing branches, including malformed responses and invented source quotes:

```bash
python -m unittest -v test_router
```

They do not test model quality, real inference speed, or savings.

The objective isn't to use more AI. It's to get the same useful outcome with less compute and more control.

**Next:** [No single-vendor lock-in: build a tested local AI fallback](https://digitalveil.co.uk/guides/16-no-vendor-lock-in/). Verify portability before combining the pieces in the capstone.

### References

- [Inkling 2 Mini model card](https://thinkingmachines.ai/model-card/inkling-2-mini/)
- [Inkling 2 Mini in Ollama](https://ollama.com/library/inkling-2-mini)
- [Qwen2.5 model library](https://ollama.com/library/qwen2.5)
- [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
