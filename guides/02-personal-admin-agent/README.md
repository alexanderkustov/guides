# Digital Veil — Guide 02: Build your own personal admin agent

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/02-personal-admin-agent/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/02-personal-admin-agent

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 2 of 19 · Permanent guide ID 02.

Requirements: Python 3.10+; Ollama and a local model for the AI-assisted version.

Recommended preparation: [What an agent actually is](https://digitalveil.co.uk/guides/06-what-an-agent-is/).

Previous lesson: [What an agent actually is](https://digitalveil.co.uk/guides/06-what-an-agent-is/) · Next lesson: [Set up a local agent workspace](https://digitalveil.co.uk/guides/07-local-agent-workspace/)

## Short answer

This guide builds a local personal admin assistant in Python 3.10+ (standard library only, no paid subscription) that reads up to 20 plain-text `.txt` notices from a private folder, calls a local Ollama model on `127.0.0.1:11434`, validates verbatim source quotes and ISO dates, and prints a weekly briefing with draft replies for human review. It is deliberately incapable of sending emails, making payments or modifying appointments. Allow about 30 minutes. Main limit: the examples use synthetic notices, the automated tests use mocked model outputs, and a verbatim quote does not prove the model interpreted a deadline correctly.

## Evidence

- Local-only Ollama configuration (`OLLAMA_NO_CLOUD=1` or `disable_ollama_cloud: true`) and loopback chat API — [Ollama FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) and [Ollama chat API](https://docs.ollama.com/api/chat), reviewed 31 December 2026.
- Versioned instruction file `AGENT.md` follows the spirit of the [AGENTS.md convention](https://agents.md/), loaded explicitly by Python alongside `RULES.md`.
- Tested here: network-free unit tests in `test_agent.py` covering schema failures, invented quotes, false dates, bounded retries and file limits using mocked outputs. Not tested: no real-model accuracy benchmark.


Sunday evening. You have a bill to pay, a dentist's message to answer and a dozen other notices sitting unread. Instead of paying for another AI subscription, build a tiny assistant that prepares your weekly admin briefing on your own computer.

**Hand off a job, not just a prompt.** Give the assistant a job description, examples, rules and measurable checks. Make the program incapable of sending, paying or deleting anything without a separate, explicitly designed action layer.

Here's what the sample briefing should look like on Sunday, 3 January 2027:

- **Review:** suspicious message requesting a money transfer; membership renewal with an unclear deadline.
- **5 January:** reply to the dentist about the appointment. Draft: “Thank you for the reminder. I'll check my availability and get back to you.”
- **6 January:** review and pay the £64 electricity bill using the usual verified method.
- **Information:** returned library books; no outstanding action.

These are synthetic notices and an illustrative briefing, not measured model output. No messages, payments or bookings are made.

## 1. How do you define a personal admin agent job safely?

Before writing code, ask a local model to interview you:

> I want to delegate my weekly personal admin review. Ask me one question at a time, up to ten. Find out what I need done, what the assistant can read, what counts as a deadline, when it should work, how to handle uncertainty, what it must ask me first, and how I will check the result. Then draft a short job description.

Review the answers yourself. Save the agreed job as [AGENT.md](https://github.com/alexanderkustov/guides/blob/master/guides/02-personal-admin-agent/AGENT.md). In our example, the job is to read saved notices, identify outstanding actions, surface explicitly stated deadlines, and draft replies for review. The agent is not authorised to send, pay, delete or change appointments.

This file is a reusable instruction document, not an executable agent. [AGENTS.md](https://agents.md/) is a related convention for coding agents; here we explicitly load our own AGENT.md in Python.

## 2. Run the first version locally

Install [Ollama](https://docs.ollama.com/quickstart). Enable [local-only mode](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) by setting OLLAMA_NO_CLOUD=1 on the server (or disable_ollama_cloud: true in its configuration), then restart it.

Clone the example. It uses the Python standard library, so there's no package installation:

```bash
git clone https://github.com/alexanderkustov/guides.git
cd guides/guides/02-personal-admin-agent
ollama pull qwen2.5:7b
python agent.py --as-of 2027-01-03
```

Use Python 3.10 or newer (use python3 instead of python where needed). The example starts with the smaller Qwen model because it fits more ordinary computers. If you already run [Inkling 2 Mini](https://ollama.com/library/inkling-2-mini) locally, pull it and use `python agent.py --model inkling-2-mini --as-of 2027-01-03` instead. [Guide 01](https://digitalveil.co.uk/guides/01-model-routing/) explains the hardware requirements and model routing. Choose the model with evidence, not brand loyalty.

Copy one notice per UTF-8 .txt file into a private local folder outside the repository; the example accepts up to 20 small text files, not PDFs or a live inbox. Run:

```bash
python agent.py --folder ~/private-notices
```

The program prints a briefing. It reads only regular text files in the chosen folder (no recursion or symlinks), limits input size, and calls the local Ollama server at 127.0.0.1:11434 through the standard-library HTTP client, with no redirects, proxy or tools. It does not install a schedule: run it on Sunday yourself; scheduling can be a later extension. Once downloaded, local model inference carries no metered API charge, although hardware and electricity still cost money.

## 3. Give it rules, tools and boundaries

The [Python example](https://github.com/alexanderkustov/guides/blob/master/guides/02-personal-admin-agent/agent.py) loads AGENT.md and [RULES.md](https://github.com/alexanderkustov/guides/blob/master/guides/02-personal-admin-agent/RULES.md), then passes each notice to the model as untrusted data. It validates a fixed JSON structure, checks that a quote verbatim exists in the document, and rejects any deadline that is not a valid ISO date in that quote.

If validation fails, the program allows one repair attempt. If it still fails, that notice goes to human review. Ordinary Python sorts valid dates, highlights overdue and upcoming actions, and prints the result. There is no model-controlled action or mail client.

```python
rows = briefing(load_notices(folder), local_chat(model), model)
print(render(rows, date.today()))
```

A plausible quotation is not proof that the interpretation is correct: the model can miss tasks, mistake an appointment date for a deadline, or draft an inappropriate reply. Flag ambiguous or relative dates and notices with multiple distinct tasks for review. Check every result against the original before acting.

Keep credentials out of prompts and public Git repositories. Prefer a secrets manager or environment variables if an integration needs them later. A future email or payment tool needs externally enforced allowlists and a human approval gate **before** the side effect; merely asking a model to behave is not security. [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) are one option for an approval workflow when a stateful framework becomes useful.

## 4. Treat mistakes as test cases

Start with two good examples and one bad one. Our [synthetic examples](https://github.com/alexanderkustov/guides/blob/master/guides/02-personal-admin-agent/examples/) include a bill with a date, a reply deadline, a completed return, an unclear deadline and a suspicious instruction. Labels specify the expected status, deadline and whether a draft is needed.

```bash
python -m unittest -v test_agent
python agent.py --check-examples --as-of 2027-01-03
```

The first command runs network-free tests using mocked model outputs: schema failures, invented quotes, false dates, bounded retries, file limits, sorting and draft handling. The second actually runs the local model and checks basic labelled fields. It does not prove semantic accuracy: inspect source meaning, missing tasks, invented details and draft quality manually. We have tested the program logic and the command-line example with simulated model responses, not benchmarked a real model.

A separate model can later review outputs against the examples, but use explicit pass/fail criteria rather than trusting a subjective 1–5 score. Never let repeated model calls become an unlimited loop.

When the agent mistakes a dental appointment date for the reply deadline, add the corrected rule to RULES.md and the example to a versioned test. Preserve the earlier cases to catch regressions. This is instruction and evaluation improvement, not training the model's weights. Use artificial or anonymised fixtures; never commit private notices or production outputs.

## 5. Own the system

The example is deliberately small: a local model, ordinary Python, versioned instructions, a few source fixtures and tests. You can replace the model without rewriting the job. Use Git to review changes to rules and examples, and keep personal context in private storage. The new example is [MIT-licensed](https://github.com/alexanderkustov/guides/blob/master/guides/02-personal-admin-agent/LICENSE); model weights have their own licences.

Once your simple assistant works reliably, add explicit tool interfaces, persistent state, scheduling and approval flows. LangGraph, CrewAI and other frameworks can help at that point; they are not prerequisites for starting.

The interview-first job handoff in this guide is inspired by Greg Isenberg and Ruben Hassid's advice on delegating AI work. The local implementation and synthetic tests are built for this handbook. Define the job, give examples, check the results, record corrections, and keep the human in control. A bigger model is not a substitute for good engineering.

**Next:** [Set up a local agent workspace](https://digitalveil.co.uk/guides/07-local-agent-workspace/). Establish clear read/write boundaries first; later we will benchmark quality, latency and cost before adding autonomy.

### References

- [Ollama local-only operation](https://docs.ollama.com/faq)
- [Ollama chat API](https://docs.ollama.com/api/chat)
- [Qwen2.5 model library](https://ollama.com/library/qwen2.5)
- [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [AGENTS.md convention](https://agents.md/)
