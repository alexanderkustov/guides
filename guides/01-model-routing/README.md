# Digital Veil — Guide 01: Stop using expensive AI for everything

Most AI applications send every request to the same powerful model. But a routine classification task doesn't need the same intelligence as complex reasoning.

**Run AI locally. Use the smallest model that can do the job reliably. Escalate the rest.**

This is a simple local-first model router: one lightweight model handles routine tickets and a more capable candidate reviews ambiguous cases. No paid inference API or API key is required.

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

## 2. Build a simple AI router

The example classifies a fictional customer-support ticket. The 1.5B model tries first. A `review` response, malformed JSON, or an unknown label triggers exactly one second attempt using Inkling 2 Mini, still running locally.

```mermaid
flowchart LR
    A[Ticket] --> B[Small local model]
    B --> C{Valid accepted label?}
    C -- Yes --> D[Return category]
    C -- No --> E[Inkling 2 Mini locally]
    E --> F{Valid accepted label?}
    F -- Yes --> D
    F -- No --> G[Human review]
```

The entire runnable implementation is in [router.py](router.py). The essential routing logic:

```python
def route(ticket, chat, fast_model=FAST_MODEL, review_model=REVIEW_MODEL):
    label = classify(fast_model, ticket, chat)
    if label == "review":
        label = classify(review_model, ticket, chat)
    return label
```

The script connects to the Ollama endpoint on `127.0.0.1:11434` and limits the generated output. Keep the server in local-only mode and use downloaded models, not cloud tags. Run it from this guide's directory:

```bash
python router.py "I was charged twice this month."
python router.py "My app crashes and the payment didn't go through."
```

Expected categorisation of the first example is `billing`; the ambiguous second case may require review. Actual outputs depend on the models. The script does not take any actions on tickets.

## 3. Understand the economics

Assume the hardware is already owned and the models are running locally. Per-request **metered API charges are zero**. Local compute still consumes electricity and hardware capacity, so cost is not literally zero.

For illustration, processing 10,000 requests through a hosted model at $0.01 per request would incur $100 in API charges. The local router incurs no such charge. If a measured local run were to take 10 hours at an average incremental 100 W, that would consume 1 kWh, or $0.25 at an assumed tariff of $0.25/kWh. This is a calculation with hypothetical inputs, **not a measured performance or savings claim**. At scale, include hardware depreciation, utilisation, cooling, maintenance, and the cost of retries and human review.

A smaller-first router can also reduce compute time compared with running Inkling on every request, but only if the cost of routing and escalation is lower than the avoided heavier inference. Measure it before claiming savings.

## 4. Prove it before scaling

Run the same labeled dataset through the small model alone, Inkling alone, and the router. Compare category accuracy, unresolved cases, escalation rate, wall-clock latency, throughput, and energy or compute cost.

Valid JSON and a model's own `review` label are not reliable measures of semantic correctness. A production system needs task-specific validation, measured error rates, an explicit policy for high-risk cases, and human oversight.

The included [network-free tests](test_router.py) verify the routing branches, including malformed responses:

```bash
python -m unittest -v test_router
```

They do not test model quality, real inference speed, or savings.

The objective isn't to use more AI. It's to get the same useful outcome with less compute and more control.

*Next guide: benchmarking a real multi-model orchestration pipeline.*

### References

- [Inkling 2 Mini model card](https://thinkingmachines.ai/model-card/inkling-2-mini/)
- [Inkling 2 Mini in Ollama](https://ollama.com/library/inkling-2-mini)
- [Qwen2.5 model library](https://ollama.com/library/qwen2.5)
- [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
