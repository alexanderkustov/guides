# Digital Veil AI Engineering Handbook: curriculum

Learn AI without subscription dependency or vendor lock-in.

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Updated 2026-12-30 · Edition 2026-12-30.5.

The handbook has three learning paths. Guide IDs and URLs remain permanent references, not lesson positions. Follow the numbered lessons within each path. AI foundations leads into the local AI application path; model engineering is independent. Planned lessons are proposals, not confirmed releases or paid course enrolments.

**Our position:** [AI for human flourishing](ai-for-human-flourishing/README.md) is a standalone statement, not a numbered lesson or prerequisite.

## Path 1: AI foundations

Understand why LLMs matter, run a model on your own hardware, and learn to ask for checkable results.

**Starting point:** Start here · no programming required.

### Available now

1. [Why LLMs changed the product, not just the model](13-ai-as-a-product/README.md) — No code. Read first; the optional local-model exercise can wait until Lesson 2.
2. [Your First Local Model](05-first-local-model/README.md) — No programming required. Install Ollama and choose a model that fits your hardware.
3. [The Prompting Playbook](04-prompting-playbook/README.md) — No code. An installed local model is useful for the prompt exercises.

### Planned lessons

- A practical productivity stack
- AI adoption maturity self-assessment

## Path 2: Build useful local AI

Build a local assistant from first principles, then add tools, memory, measurable reliability and cost optimisation.

**Starting point:** Practical Python · start after Foundations or equivalent.

### Available now

1. [What an agent actually is](06-what-an-agent-is/README.md) — Python 3.10+ for the offline demo; a local model is optional.
2. [Build your own personal admin agent](02-personal-admin-agent/README.md) — Python 3.10+; Ollama and a local model for the AI-assisted version.
3. [Set up a local agent workspace](07-local-agent-workspace/README.md) — Python 3.10+; optional Ollama for real model calls.
4. [Build your first MCP connector](09-first-mcp-connector/README.md) — Python 3.11+ and MCP SDK; optional tool-capable local model.
5. [Context engineering and memory](10-context-engineering-memory/README.md) — Python 3.10+; optional local model for the draft exercise.
6. [Build an AI that reasons](08-build-ai-that-reasons/README.md) — Python 3.10+; optional local model for the proposal-and-repair loop.
7. [Evaluate your local AI agent](11-evaluate-local-agents/README.md) — Python 3.10+; Ollama or llama.cpp for real inference benchmarks.
8. [Turn messy notes into to-do lists with local AI](01-model-routing/README.md) — Python 3.10+ and Ollama with two installed local models. Choose a fallback model your hardware can run, rather than assuming Inkling will fit.
9. [No single-vendor lock-in: build a tested local AI fallback](16-no-vendor-lock-in/README.md) — Python 3.10+; no packages for offline tests. Optional installed local models and Ollama or other compatible runtime for real inference.
10. [Rent a cloud GPU without giving up control of your AI](18-cloud-gpu-inference/README.md) — Python 3.10+ for the offline calculator. Optional paid cloud deployment needs a cloud account, GPU quota and CLI access; skip it if local inference is enough.
11. [Capstone: build a local personal admin assistant](12-local-personal-admin-capstone/README.md) — Python 3.11+ and MCP SDK; local model optional for draft wording.
12. [Practise forward-deployed engineering with a fictional customer](15-forward-deployed-engineering/README.md) — Python 3.10+ and basic terminal skills. Optional local model for customer role-play; use fictional records.

### Planned lessons

- Local agents 101
- Routines and scheduling
- Reusable skills
- Agent teams and when to use them
- Working with agents day to day
- Least privilege and safe tool use
- Local multimodal workflows (images, receipts and PDFs)
- Empirical red-teaming and adversarial testing

## Path 3: Build an LLM from scratch

Explore foundational research, train a tiny statistical model, then progress through tokenisation, neural prediction, attention and scaling.

**Starting point:** Independent path · optional reading, then basic Python.

### Available now

1. [Five foundational AI research papers: a guided reading path from Turing to Transformers](17-foundational-ai-papers/README.md) — No code. Optional guided reading, not a prerequisite for the practical language-model lab. Suggested reading time 150–190 minutes, plus the Chinchilla follow-up.
2. [Train your first language model from scratch](03-train-first-language-model/README.md) — Python 3.10+; no packages, pretrained model or GPU.
3. [Inside your first language model: from counts to text](14-how-a-language-model-works/README.md) — Read Train your first language model from scratch (Guide 03) first. Browser exercises need no installation; Python is optional.

### Planned lessons

- Build a subword tokenizer
- Train a neural next-token predictor
- Implement attention from scratch
- Build a miniature GPT-style Transformer
- Pretraining, evaluation and checkpoints
- Instruction tuning and fine-tuning
- Quantisation, inference and serving
- Scaling to distributed training
- Train a reasoning model with a verifier and rewards

## Future specialisation: Local Build

Use local models to plan, implement, test and review software. No published lessons yet.

- Local coding 101
- How coding agents work
- Your first coding session
- Planning before editing
- Subagents, reusable skills and hooks
- Testing, context and escalation
- Local AI engineering for teams

## Model choices

Start with small local models appropriate to the task and device. Compare by measured quality, latency and memory, not hype. Candidates include [Qwen 3.5](https://ollama.com/library/qwen3.5), [Ministral 3](https://ollama.com/library/ministral-3), [Gemma 4](https://ollama.com/library/gemma4), [GPT-OSS](https://ollama.com/library/gpt-oss), and [Inkling 2 Mini](https://ollama.com/library/inkling-2-mini). These are not measured rankings. Individual model licences and actual runtime memory requirements vary.

The Under the Hood track starts without any pretrained model.


## Publishing a new lesson

Add the guide README and code to its permanent guide directory. Update catalogue.json with the new path, scoped lesson position, requirements, recommended prerequisites, and neighbouring lessons. Update the path's guide_ids and lesson counts; never reuse or rename published IDs. Mark a topic published only when its guide exists.

From this repository, render the machine-readable versions and navigation into the site's public directory (after writing the new guide page):

```bash
python3 guides/build_site_text.py /path/to/site/public
python3 guides/build_site_navigation.py /path/to/site/public
```

The navigation generator updates the handbook catalogue, all published guide headers and Previous/Next links, and shared catalogue assets. It preserves article prose and interactive widgets. Keep the homepage path entries, Courses page and sitemap aligned with published paths.
