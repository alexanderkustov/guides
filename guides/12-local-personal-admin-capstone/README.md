# Capstone: build a local personal admin assistant

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/12-local-personal-admin-capstone/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/12-local-personal-admin-capstone

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 18 of 19 · Permanent guide ID 12.

Requirements: Python 3.11+ and MCP SDK; local model optional for draft wording.

Recommended preparation: [Build your own personal admin agent](https://digitalveil.co.uk/guides/02-personal-admin-agent/), [Set up a local agent workspace](https://digitalveil.co.uk/guides/07-local-agent-workspace/), [Build your first MCP connector](https://digitalveil.co.uk/guides/09-first-mcp-connector/), [Context engineering and memory](https://digitalveil.co.uk/guides/10-context-engineering-memory/), [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/), [Turn messy notes into to-do lists with local AI](https://digitalveil.co.uk/guides/01-model-routing/), [No single-vendor lock-in: build a tested local AI fallback](https://digitalveil.co.uk/guides/16-no-vendor-lock-in/).

Previous lesson: [Pentest your own app with an AI agent: evidence before release](https://digitalveil.co.uk/guides/26-ai-assisted-pentesting/) · Next lesson: [Practise forward-deployed engineering with a fictional customer](https://digitalveil.co.uk/guides/15-forward-deployed-engineering/)

## Short answer

This capstone combines **scoped JSON memory, a real local MCP receipt connector, a deterministic weekly briefing and optional local-model draft wording** into one Python 3.11+ personal admin assistant (£0 API cost). Every external fact is retrieved via bounded read-only MCP tools and every outgoing draft requires human review before sending. Main limit: verified with a real local MCP subprocess and one local-model example on fictional household data, not a production inbox.

## Evidence

- Integrates the real local MCP subprocess (`stdio`) from Guide 09, scoped JSON memory from Guide 10 and create-only draft boundaries from Guide 07.
- Tested here: real local MCP integration tests and one local-model example run on fictional records. Not tested: no live email/calendar integration or multi-user deployment.


It's Monday morning. You have an insurance renewal to review, an electrician appointment to confirm, a broken washing machine, and a broadband contract whose end date you need to check.

Instead of opening half a dozen apps, imagine opening one local assistant. It shows what needs your attention this week, pulls the receipt relevant to a task you choose, and drafts a message you can review. It never sends anything, pays a bill or books an appointment.

This capstone combines the previous lessons into a working application. It is intentionally a small, review-first personal admin system, not an unrestricted autonomous agent.

**Time:** 30–45 minutes. **Requirements:** Python 3.11+, MCP SDK 2.4.1. Optional Ollama or llama.cpp with an installed local model. No paid API or third-party account.

## 1. How do memory, MCP tools and drafts fit together in a local assistant?

```text
Approved memory → current scope and review window
                             ↓
Local MCP catalogue → verified notices and receipts
                             ↓
Python planner → overdue / due / missing dates
                             ↓
User chooses one task → relevant evidence only
                             ↓
Optional local LLM → message draft for review
```

We use deterministic code for date arithmetic, permissions, filtering and source retrieval. We use a language model only for the optional wording.

Why? In [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/), even models returning valid structured commands failed ordinary receipt lookup decisions. The answer is not always more AI. Use reliable software for what software can already do, and add the model where flexible language is useful.

## 2. Run your local assistant

Download [admin.py](https://github.com/alexanderkustov/guides/blob/master/guides/12-local-personal-admin-capstone/admin.py), [server.py](https://github.com/alexanderkustov/guides/blob/master/guides/12-local-personal-admin-capstone/server.py), [records.json](https://github.com/alexanderkustov/guides/blob/master/guides/12-local-personal-admin-capstone/records.json), [memory.json](https://github.com/alexanderkustov/guides/blob/master/guides/12-local-personal-admin-capstone/memory.json), [requirements.txt](https://github.com/alexanderkustov/guides/blob/master/guides/12-local-personal-admin-capstone/requirements.txt) and [test_admin.py](https://github.com/alexanderkustov/guides/blob/master/guides/12-local-personal-admin-capstone/test_admin.py) into one directory, or clone this public repository and enter the capstone directory.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python admin.py
python -m unittest -v
```

On Windows use py to create the environment, then .venv/Scripts/python.exe to install and run the code, or activate the virtual environment first.

The first run launches a real local MCP subprocess. No LLM is required. Both sample files contain fictional data. The default date is deliberately fixed at 4 January 2027 for a reproducible example, not the current date.

The output lists:

```text
Review window: 4–10 January 2027

OVERDUE  3 Jan  Review car insurance renewal
DUE      6 Jan  Confirm electrician visit
DUE      8 Jan  Ask about washing machine repair
REVIEW   ?      Check when broadband contract ends
```

Completed tasks, later deadlines and unrelated work notes are excluded. Undated tasks are shown for review rather than quietly discarded.

To explore another date:

```bash
python admin.py --as-of 2027-01-11
```

## 3. Retrieve evidence and create a draft

Pick the exact ID of the washing machine repair task:

```bash
python admin.py --draft washer
```

Now the host calls a second MCP tool to retrieve the receipt reference, recorded warranty end and purchase date. It uses only the ID recorded on the selected task, never a model-generated path.

The output includes the verified notice, receipt, tool calls and a simple template message. No external action occurs. The [baseline output](https://github.com/alexanderkustov/guides/blob/master/guides/12-local-personal-admin-capstone/baseline-example.json) is the recorded result for the fictional example.

## 4. Add your local model

With Ollama configured for local-only inference as in [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/), choose an installed model:

```bash
python admin.py --draft washer --model ministral-3:3b
```

The program sends only the washing machine notice, relevant receipt and current approved writing preference to the model. It asks for a JSON object with the selected task ID and message. It rejects a wrong ID, malformed output or an incomplete response.

The actual message still requires review. A model can introduce a claim that is not in the receipt, misread a warranty condition or promise something you don't want. The software validates the shape and task reference, not the truth of every sentence.

We ran the complete workflow with Ministral 3B Q4_K_M locally on CPU, through llama.cpp. Here is the recorded draft:

```text
Could you kindly provide information regarding the repair status of our washing machine? We’d appreciate any updates on potential issues or next steps.
```

It passed task-ID validation, but the wording asks for the repair status rather than simply asking how to arrange a repair. That distinction may matter, so the user should edit it before sending. This is exactly why we call it a draft. [Full recorded output](https://github.com/alexanderkustov/guides/blob/master/guides/12-local-personal-admin-capstone/model-example.json).

For a local llama.cpp server, use --backend llama with its served model alias. The reference test used the same verified CPU runtime and Ministral 3B Q4_K_M GGUF from [Guide 11](https://digitalveil.co.uk/guides/11-evaluate-local-agents/). The default model adapter uses loopback only. No cloud fallback exists.

## 5. Give it memory without handing it the keys

In the sample memory, the approved review window was originally 14 days and then changed to seven. The planner reads the highest revision in the household scope and ignores unrelated work settings.

Try appending a new household horizon_days revision with a new ID and value 14. The review window changes. The model doesn't decide what to remember or modify the file. For this exercise you maintain the JSON yourself.

Use the same idea for notices: add your own explicitly approved records, preserving their scope, source and date. Keep real private material outside public repositories. The sample is a stable local fixture, not a secure multi-user data store.

## 6. Save only when you choose

```bash
python admin.py --draft washer --save
```

This creates drafts/brief.json. It refuses to overwrite an existing file. Run without --save for a dry run; use --model to generate a model-authored message in the saved draft if desired.

There are only two allowlisted read-only MCP tools. Neither can send email, alter memory, make payments, read arbitrary files or invoke a shell. The host selects the tool calls; the model receives a small, verified context and can only produce the optional draft.

These restrictions are inside the application, not an operating-system sandbox. Before using real household or company documents, isolate the process, protect its local data, enforce access control and test the deployment. Nothing here polls your accounts or performs automatic external actions.

## 7. What is tested?

Twelve tests verify the date window, overdue ordering, scope separation, duplicate and missing memory, source retrieval through a real local MCP connection, exclusion of completed and future tasks, undated review, rejected tool requests, create-only output and the optional model adapter.

The baseline output verifies the task selection against the fixture. The real local generation is an example of wording, not a broad accuracy score. For a production version, add held-out task cases, actual user review, per-task success and failure logging, and multiple local model trials.

Congratulations: you now have the foundations of an assistant you can run on your own hardware, inspect, modify and test. Next, practise [forward-deployed engineering](https://digitalveil.co.uk/guides/15-forward-deployed-engineering/): discover a fictional customer's problem and test the smallest safe fix. Apply the scheduling, monitoring and failure-handling habits already practised in earlier lessons.
