# Digital Veil AI Engineering Handbook: curriculum

Learn AI without subscription dependency or vendor lock-in. Updated 2026-12-31 · Edition 2026-12-31.8.

Guide IDs and URLs are permanent; lesson positions reflect the learning sequence. [AI for human flourishing](ai-for-human-flourishing/README.md) is a standalone statement.

## Path 1: AI foundations

Understand why LLMs matter, run a model on your own hardware, and learn to ask for checkable results.

1. [Why LLMs changed the product, not just the model](13-ai-as-a-product/README.md) — Understand what changed from traditional ML to language models, and turn a local AI demo into a useful, measurable product.
2. [Your First Local Model](05-first-local-model/README.md) — Install Ollama, choose a model for your hardware, run it locally and compare quality and latency with a small labelled probe.
3. [The Prompting Playbook](04-prompting-playbook/README.md) — Make useful prompts with clear goals, facts, constraints and checkable answers, using a fictional travel decision.
4. [A practical productivity stack](https://digitalveil.co.uk/guides/20-practical-productivity-stack/) — Build a calm, local-first daily workflow with plain-text files, reusable prompts and clear rules for when not to use AI.

## Path 2: Build useful local AI

Build a local assistant from first principles, then add tools, memory, measurable reliability and cost optimisation.

1. [What an agent actually is](06-what-an-agent-is/README.md) — Build a tiny dinner-planning agent that checks your pantry, adapts to tool observations and stays within a budget.
2. [Build your own personal admin agent](02-personal-admin-agent/README.md) — Prepare a weekly briefing from bills, appointments and notices, with versioned instructions, tests and draft replies.
3. [Set up a local agent workspace](07-local-agent-workspace/README.md) — Turn meeting notes into reviewable tasks with a bounded local workspace, source evidence and create-only drafts.
4. [Build your first MCP connector](09-first-mcp-connector/README.md) — Connect a read-only household receipt catalogue to an MCP client and a local tool-capable language model.
5. [Context engineering and memory](10-context-engineering-memory/README.md) — Give a local AI only the current, relevant memory it needs, with explicit revisions, provenance and a context budget.
6. [Build an AI that reasons](08-build-ai-that-reasons/README.md) — Build a small symbolic reasoner, verify its decisions and give a local language model feedback to improve its answers.
7. [Evaluate your local AI agent](11-evaluate-local-agents/README.md) — Benchmark local models on six labelled tool-use tasks, measuring correctness, invalid calls, latency and failures.
8. [Turn messy notes into to-do lists with local AI](01-model-routing/README.md) — Build a small personal to-do assistant with Qwen and Inkling 2 Mini.
9. [No single-vendor lock-in: build a tested local AI fallback](16-no-vendor-lock-in/README.md) — Keep prompts, context and checks in files you own; swap model APIs and rehearse a local fallback with a reproducible meeting-notes task.
10. [Rent a cloud GPU without giving up control of your AI](18-cloud-gpu-inference/README.md) — Run a large open-weight model on AWS or Runpod, connect through a private tunnel, and compare UK rental and subscription costs with a tested calculator.
11. [Run local models in parallel and build your own harness](https://digitalveil.co.uk/guides/19-model-harnesses/) — Compare popular AI harnesses, then build a Python harness for Qwen, Inkling and Ministral. Test concurrent requests, disagreement and timeouts before approving a draft.
12. [Least privilege and safe tool use](https://digitalveil.co.uk/guides/21-least-privilege-safe-tools/) — Harden a local agent outside the model with tool allowlists, canonical path confinement, argument schemas, step budgets and JSONL audit logs.
13. [Local multimodal workflows (images, receipts and PDFs)](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/) — Route digital PDFs to deterministic parsers, call local vision models only for images and scans, and verify totals with exact Decimal arithmetic before human review.
14. [Routines and scheduling](https://digitalveil.co.uk/guides/23-routines-and-scheduling/) — Schedule a local weekly briefing safely with atomic lockfiles, per-week idempotency, quiet hours, graceful model fallback and JSONL run logs.
15. [Empirical red-teaming and adversarial testing](https://digitalveil.co.uk/guides/24-empirical-red-teaming/) — Attack your own local assistant with a reproducible suite of prompt-injection, path-traversal, memory-poisoning, exfiltration and benign control cases.
16. [Your own AI stack in one evening: n8n, Ollama, Qdrant, PostgreSQL](25-self-hosted-ai-stack/README.md) — Build a local automation stack with Docker, run an Ollama chat workflow, and retrieve evidence from your own documents using Qdrant and PostgreSQL.
17. [Pentest your own app with an AI agent: evidence before release](26-ai-assisted-pentesting/README.md) — Use Shannon-style evidence-led application security testing, written scope and a local regression lab to verify fixes without exposing real systems.
18. [Capstone: build a local personal admin assistant](12-local-personal-admin-capstone/README.md) — Combine scoped memory, real MCP tools, a verified weekly briefing and optional local-model drafts in one application.
19. [Practise forward-deployed engineering with a fictional customer](15-forward-deployed-engineering/README.md) — Discover the real business problem before building, test a minimal local solution, explain it to staff and write an evidence-based handover.

## Path 3: Build an LLM from scratch

Explore foundational research, train a tiny statistical model, then progress through tokenisation, neural prediction, attention and scaling.

1. [Five foundational AI research papers: a guided reading path from Turing to Transformers](17-foundational-ai-papers/README.md) — An optional academic reading route through Turing, AlexNet, scaling laws, Transformers and backpropagation, with Chinchilla as an essential follow-up.
2. [Train your first language model from scratch](03-train-first-language-model/README.md) — Predict characters, fit a tiny probability model, save it and evaluate on held-out text. CPU only, no packages.
3. [Inside your first language model: from counts to text](14-how-a-language-model-works/README.md) — A visual, interactive walkthrough of Guide 03: tokenisation, transition counts, smoothing, cross-entropy, sampling and the path to GPT.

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
