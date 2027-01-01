# Digital Veil — Guide 05: Your First Local Model

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.3.

Canonical guide: https://digitalveil.co.uk/guides/05-first-local-model/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/05-first-local-model

Learning path: [AI foundations](https://digitalveil.co.uk/guides/#track-ai-fluency) · Lesson 2 of 4 · Permanent guide ID 05.

Requirements: No programming required. Install Ollama and choose a model that fits your hardware.

Recommended preparation: [Why LLMs changed the product, not just the model](https://digitalveil.co.uk/guides/13-ai-as-a-product/).

Previous lesson: [Why LLMs changed the product, not just the model](https://digitalveil.co.uk/guides/13-ai-as-a-product/) · Next lesson: [The Prompting Playbook](https://digitalveil.co.uk/guides/04-prompting-playbook/)

## Short answer

You can run an open-weight large language model locally in about 15–20 minutes using [Ollama](https://ollama.com/download) on macOS, Windows or Linux, with no paid AI subscription or API key (£0 per-token API cost; hardware and electricity still apply). Install Ollama, disable cloud features (`disable_ollama_cloud: true` in `~/.ollama/server.json` or `OLLAMA_NO_CLOUD=1` on the server), pull a small model such as `qwen3.5:0.8b` (about 1.2–1.3 GB as of 29 December 2026), and test it on your own task with `probe.py`. Main limit: local-only mode does not make external tools private, and small models make mistakes on harder tasks.

Candidate local models and approximate listed download sizes (checked 29 December 2026; not RAM requirements or quality rankings):

| Model | Approx. download size | Starting hardware note |
|---|---|---|
| Qwen 3.5 0.8B | 1.2–1.3 GB | Small starting point on 8 GB laptops |
| Ministral 3 3B | ~3 GB | Compact multilingual candidate |
| Qwen 3.5 4B | 3.3–4 GB | Larger general-purpose candidate |
| Ministral 3 8B | ~6 GB | Test when available memory permits |
| Gemma 4 E2B | 4.6–7.5 GB | Text and image candidate |
| GPT-OSS 20B | ~14 GB | Heavier reasoning candidate |
| Inkling 2 Mini | 19–20 GB | Publisher recommends Apple silicon with 32 GB+ unified memory or suitable GPU |

## Evidence

- Listed Ollama model download sizes range from 1.2–1.3 GB (`qwen3.5:0.8b`) to 19–20 GB (`inkling-2-mini`) — [Ollama library](https://ollama.com/library) and [Inkling 2 Mini model card](https://thinkingmachines.ai/model-card/inkling-2-mini/), checked 29 December 2026.
- Local-only server configuration (`disable_ollama_cloud: true` or `OLLAMA_NO_CLOUD=1`) and loopback binding (`127.0.0.1:11434`) — [Ollama FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features), checked 31 December 2026.
- Tested here: seven network-free unit tests validating `probe.py` against simulated responses. Not tested: no real-model performance benchmark or electricity-cost claim; run the probe on your own hardware.


Imagine a text assistant that runs on your existing computer instead of sending each request to an AI subscription. You can start with a small model, try a real task, and find out how much larger a model you actually need.

This guide uses Ollama to run an existing open-weight model. We are doing inference (using a trained model), not training it. For training from first principles, see [Guide 03](https://digitalveil.co.uk/guides/03-train-first-language-model/).

## 1. How to run an LLM locally with Ollama (install and keep it local)

Get Ollama from the [official download page](https://ollama.com/download) for macOS, Windows or Linux. Use the instructions for your operating system; you do not need a dedicated graphics card to try a small model, although CPU-only inference can be slower.

Open Terminal or PowerShell and check that the command is available:

```bash
ollama --version
```

Start the application on macOS or Windows. On Linux, a service may already be running; if not, start the server using the documented setup or ollama serve.

Before using personal or company data, configure the server for local-only operation. Ollama documents the setting in the file ~/.ollama/server.json (inside your user home directory):

```json
{
  "disable_ollama_cloud": true
}
```

Merge that setting with any existing configuration rather than overwriting unrelated values. Alternatively, set OLLAMA_NO_CLOUD=1 for the **server** process. Restart the application or service, then verify that its log says that Ollama cloud is disabled. On Linux, ensure the configuration is applied to the account running the server, not just your shell. See the [platform-specific FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features).

Keep the API on its default loopback interface (127.0.0.1:11434). Do not expose this unauthenticated service to the internet. Model downloads initially require a network connection; after downloading, local inference itself needs no metered API call. Local-only mode does not make external tools, plugins or connectors private.

## 2. How much RAM do I need to run a local LLM?

Begin small. The B in a model's name refers to billions of parameters, not gigabytes of memory. Quantisation stores weights at lower numerical precision, reducing disk space and memory usage at a potential cost to accuracy. Larger prompts and generated text also need working memory.

Before you download, compare the [local model recommendations](https://digitalveil.co.uk/guides/#local-models) by task, file size and hardware.

Here are candidate models and approximate listed download sizes as of 29 December 2026. These are **not RAM requirements or performance rankings**.

- [Qwen 3.5 0.8B](https://ollama.com/library/qwen3.5:0.8b) — about 1.2–1.3 GB. A small starting point on limited hardware.
- [Ministral 3 3B](https://ollama.com/library/ministral-3:3b) — about 3 GB. An alternative compact multilingual model.
- [Qwen 3.5 4B](https://ollama.com/library/qwen3.5:4b) — about 3.3–4 GB. A larger general-purpose candidate.
- [Ministral 3 8B](https://ollama.com/library/ministral-3:8b) — about 6 GB. Compare with Qwen when available memory permits.
- [Gemma 4 E2B](https://ollama.com/library/gemma4:e2b) — roughly 4.6–7.5 GB across listed variants. Another text and image candidate.
- [GPT-OSS 20B](https://ollama.com/library/gpt-oss:20b) — about 14 GB. A heavier reasoning candidate.
- [Inkling 2 Mini](https://ollama.com/library/inkling-2-mini) — about 19–20 GB. The publisher recommends Apple silicon with at least 32 GB unified memory or suitable GPU hardware. A candidate for harder agent and coding tasks, not a default download.

Check available memory, not just installed RAM. On an 8 GB laptop, start with the smallest option and short prompts; on machines with more headroom, test 3B–9B models before downloading a heavy one. Dedicated GPUs have their own video memory; Apple silicon shares memory between CPU and GPU. If a model barely fits, choose a smaller model or shorter context rather than forcing it to swap.

Different models and variants have different licences. Check the model card and licence before commercial or redistributed use.

## What does "open weights" mean — and how do I check what is inside a download?

**Open weights** means the publisher releases the model's trained numerical parameters (the tensors of numbers learned during training), plus the architecture configuration and tokeniser needed to run inference on your own hardware under a stated licence. It sits between closed API-only models and fully open-source AI: most open-weight releases do **not** include the training datasets, filtering pipelines or training recipes, and licences range from permissive (such as Apache 2.0 or MIT) to custom terms with commercial or usage limits.

What you can check on disk falls into two distinct levels:

1. **Container and metadata (verifiable before trusting the model):**
   - Prefer data-only formats such as **GGUF** (used by Ollama and `llama.cpp`) and **`safetensors`** (standard on Hugging Face). Both store metadata headers and raw numeric tensors without executable code. Legacy PyTorch **`.bin` / `.pt` (pickle)** files can execute arbitrary Python code when loaded, and `trust_remote_code=True` executes repository scripts.
   - Inspect an installed Ollama model's architecture, parameter count, quantisation, context length, chat template, default system prompt and licence without guessing:

```bash
ollama show qwen3.5:0.8b
ollama show --modelfile qwen3.5:0.8b
ollama show --license qwen3.5:0.8b
```

2. **Model behaviour (must be tested empirically):**
   - Weights are billions of opaque numbers, not human-readable rules. Inspecting the file header and SHA-256 digest confirms format, provenance and metadata, but cannot prove a model is accurate, unbiased or free of hidden failure modes. To check what the weights *do*, run repeatable probes and evaluations on your own tasks (Section 4 below).

For a hands-on Python lab that parses real `safetensors` and `GGUF` binary headers without third-party packages, see [Guide 29: What open weights are and how to inspect a model file](https://digitalveil.co.uk/guides/29-open-weights-and-inspection/).

## 3. Have your first conversation

Start with Qwen's smallest variant, shown here as an example, not a recommendation that it is the most capable.

```bash
ollama pull qwen3.5:0.8b
ollama run qwen3.5:0.8b
```

Paste a harmless fictional shopping note:

```prompt
Turn this note into a checklist. Do not add anything:
Buy three apples. Pick up two notebooks.
```

Expected content: a checklist with three apples and two notebooks. Check both quantities and that nothing is invented. This example output is an expectation, not a recorded model answer. A small model may make mistakes; try a bigger one if necessary.

Type /bye to exit the interactive chat. Use these commands to inspect installed models, determine where the current model is loaded, and free its working memory without deleting the download:

```bash
ollama ls
ollama ps
ollama stop qwen3.5:0.8b
```

If the model is slow or your machine becomes unresponsive, close other large applications, choose a smaller model, and reduce context size using the [Ollama context controls](https://docs.ollama.com/context-length).

## 4. Measure one small job

Rather than choosing models from a leaderboard, compare them on your own task. The optional [probe.py](https://github.com/alexanderkustov/guides/blob/master/guides/05-first-local-model/probe.py) requires Python 3.10+ and no third-party Python packages. It checks that the provided model is already available locally, sends three fictional shopping notes to the loopback API, validates the exact item and integer quantity, and reports wall-clock time, model-loading time and generation speed where Ollama supplies them.

```bash
git clone https://github.com/alexanderkustov/guides.git
cd guides/guides/05-first-local-model
python probe.py --model qwen3.5:0.8b
```

Use python3 instead of python if needed. To compare a second model, download it first and run the same probe:

```bash
ollama pull ministral-3:3b
python probe.py --model ministral-3:3b
python -m unittest -v test_probe
```

The probe uses the same three labelled prompts, temperature, 4,096-token context and response limit. Its JSON report includes model tag and digest, per-case output and pass/fail, timing and a total score. Compare quality first. Stop a model before measuring a cold start; a later request may be faster because the model or prompt is cached. Compare warm runs separately, on the same machine and settings. Generation tokens per second differ from full request latency; different models tokenise text differently, so also compare wall-clock time.

These are three smoke tests, not a robust measure of reasoning or agent quality. Seven network-free tests validate the probe logic using simulated responses. No real model performance or savings are claimed here; run it on your hardware and keep the results. Measure actual energy consumption before attaching monetary figures to electricity usage.

## 5. Turn a working model into something useful

A model is one component, not a complete agent. The runtime serves the model; your application supplies instructions, any approved tools, error handling, evaluation and permissions. **Next:** [The Prompting Playbook](https://digitalveil.co.uk/guides/04-prompting-playbook/). Use the local model you just installed to learn how to specify a task and check its answer. Model routing and agent tools come later.

You now have the first building block: an inference endpoint under your control. Keep the setup simple. Upgrade only when your own measurements show that the smaller model cannot do the job reliably.

### References

- [Ollama installation and quickstart](https://docs.ollama.com/quickstart)
- [Local-only mode and server configuration](https://docs.ollama.com/faq)
- [Hardware support](https://docs.ollama.com/gpu) and [context length](https://docs.ollama.com/context-length)
- [CLI commands](https://docs.ollama.com/cli) and [generate API](https://docs.ollama.com/api/generate)
- [Inkling 2 Mini model card](https://thinkingmachines.ai/model-card/inkling-2-mini/)
