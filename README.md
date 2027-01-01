# Digital Veil — The AI Engineering Handbook

Learn AI without subscription dependency or vendor lock-in. [Live academy](https://digitalveil.co.uk/guides/) · [Curriculum](guides/CURRICULUM.md) · [Machine-readable catalogue](guides/catalogue.json) · [Core mission and publication criteria](GUIDES_CRITERIA.md)

## Path 1: AI foundations

Understand why LLMs matter, run a model on your own hardware, and learn to ask for checkable results.

1. [Why LLMs changed the product, not just the model](guides/13-ai-as-a-product/README.md) — Understand what changed from traditional ML to language models, and turn a local AI demo into a useful, measurable product.
2. [Your First Local Model](guides/05-first-local-model/README.md) — Install Ollama, choose a model for your hardware, run it locally and compare quality and latency with a small labelled probe.
3. [The Prompting Playbook](guides/04-prompting-playbook/README.md) — Make useful prompts with clear goals, facts, constraints and checkable answers, using a fictional travel decision.
4. [A practical productivity stack](guides/20-practical-productivity-stack/README.md) — Build a calm, local-first daily workflow with plain-text files, reusable prompts and clear rules for when not to use AI.

## Path 2: Build useful local AI

Build a local assistant from first principles, then add tools, memory, measurable reliability and cost optimisation.

1. [What an agent actually is](guides/06-what-an-agent-is/README.md) — Build a tiny dinner-planning agent that checks your pantry, adapts to tool observations and stays within a budget.
2. [Build your own personal admin agent](guides/02-personal-admin-agent/README.md) — Prepare a weekly briefing from bills, appointments and notices, with versioned instructions, tests and draft replies.
3. [Set up a local agent workspace](guides/07-local-agent-workspace/README.md) — Turn meeting notes into reviewable tasks with a bounded local workspace, source evidence and create-only drafts.
4. [Build your first MCP connector](guides/09-first-mcp-connector/README.md) — Connect a read-only household receipt catalogue to an MCP client and a local tool-capable language model.
5. [Context engineering and memory](guides/10-context-engineering-memory/README.md) — Give a local AI only the current, relevant memory it needs, with explicit revisions, provenance and a context budget.
6. [Build an AI that reasons](guides/08-build-ai-that-reasons/README.md) — Build a small symbolic reasoner, verify its decisions and give a local language model feedback to improve its answers.
7. [Evaluate your local AI agent](guides/11-evaluate-local-agents/README.md) — Benchmark local models on six labelled tool-use tasks, measuring correctness, invalid calls, latency and failures.
8. [Turn messy notes into to-do lists with local AI](guides/01-model-routing/README.md) — Build a small personal to-do assistant with Qwen and Inkling 2 Mini.
9. [No single-vendor lock-in: build a tested local AI fallback](guides/16-no-vendor-lock-in/README.md) — Keep prompts, context and checks in files you own; swap model APIs and rehearse a local fallback with a reproducible meeting-notes task.
10. [Rent a cloud GPU without giving up control of your AI](guides/18-cloud-gpu-inference/README.md) — Run large open-weight models on rented GPUs, compare UK costs, and rehearse a controlled migration between providers using a local fixture.
11. [Run local models in parallel and build your own harness](guides/19-model-harnesses/README.md) — Compare popular AI harnesses, then build a Python harness for Qwen, Inkling and Ministral. Test concurrent requests, disagreement and timeouts before approving a draft.
12. [Least privilege and safe tool use](guides/21-least-privilege-safe-tools/README.md) — Harden a local agent outside the model with tool allowlists, canonical path confinement, argument schemas, step budgets and JSONL audit logs.
13. [Local multimodal workflows (images, receipts and PDFs)](guides/22-local-multimodal-workflows/README.md) — Extract selectable text from real single-page PDFs, route scanned pages and photos to local vision, reconcile totals and keep drafts subject to human approval.
14. [Routines and scheduling](guides/23-routines-and-scheduling/README.md) — Schedule a persistent local weekly briefing with an OS-held lock, timezone-aware periods, create-only drafts and auditable run logs.
15. [Empirical red-teaming and adversarial testing](guides/24-empirical-red-teaming/README.md) — Measure simulated attack outcomes, harmful proposal blocks and exact trusted-task success independently, including inconclusive failures.
16. [Your own AI stack in one evening: n8n, Ollama, Qdrant, PostgreSQL](guides/25-self-hosted-ai-stack/README.md) — Build a local automation stack with Docker, run an Ollama chat workflow, and retrieve evidence from your own documents using Qdrant and PostgreSQL.
17. [Pentest your own app with an AI agent: evidence before release](guides/26-ai-assisted-pentesting/README.md) — Use Shannon-style evidence-led application security testing, written scope and a local regression lab to verify fixes without exposing real systems.
18. [Capstone: build a local personal admin assistant](guides/12-local-personal-admin-capstone/README.md) — Combine scoped memory, real MCP tools, a verified weekly briefing and optional local-model drafts in one application.
19. [Practise forward-deployed engineering with a fictional customer](guides/15-forward-deployed-engineering/README.md) — Discover the real business problem before building, test a minimal local solution, explain it to staff and write an evidence-based handover.

## Path 3: Build an LLM from scratch

Explore foundational research, train a tiny statistical model, then progress through tokenisation, neural prediction, attention and scaling.

1. [Five foundational AI research papers: a guided reading path from Turing to Transformers](guides/17-foundational-ai-papers/README.md) — An optional academic reading route through Turing, AlexNet, scaling laws, Transformers and backpropagation, with Chinchilla as an essential follow-up.
2. [Train your first language model from scratch](guides/03-train-first-language-model/README.md) — Predict characters, fit a tiny probability model, save it and evaluate on held-out text. CPU only, no packages.
3. [Inside your first language model: from counts to text](guides/14-how-a-language-model-works/README.md) — A visual, interactive walkthrough of Guide 03: tokenisation, transition counts, smoothing, cross-entropy, sampling and the path to GPT.
4. [Build a subword tokeniser](guides/27-subword-tokeniser/README.md) — Trace byte-pair encoding on fictional notes and measure token counts on unseen text.
5. [Open weights and how to inspect a model file](guides/29-open-weights-and-inspection/README.md) — Inspect binary model headers and verify artefact digests with Python.


[AI for human flourishing](guides/ai-for-human-flourishing/README.md) is our standalone statement of principles. The public repository contains the lesson Markdown, code and tests; integration limitations are recorded in the catalogue and each lesson.

Automated publication and [security checks](SECURITY-QA.md) run in GitHub Actions. Security reports redact candidate secret values and never upgrade dependencies automatically.

[Book edition](https://digitalveil.co.uk/book/) is generated from this same source. Run `node scripts/build_book.mjs --public-source` with Node 24 to create a local searchable book in `book-dist/`; the builder verifies the pinned mdBook release. Run `python scripts/check_british_english.py` for a prose report, or `--strict` for CI. Code, links, quotations and technical terms are deliberately excluded where appropriate.


[Accessibility statement](https://digitalveil.co.uk/accessibility/) describes our voluntary WCAG 2.2 AA target and feedback route.

## Workflow maintenance

The independent Workflow policy check enforces explicit read-only defaults, narrowly reviewed job-level write permissions and immutable remote action references. Dependabot proposes grouped, bounded weekly updates; review the diffs and full CI results before merging. No automatic merging or issue closure. CodeQL runs only in the public source repository. These checks do not by themselves configure branch protection or prevent the independent production host from deploying.
