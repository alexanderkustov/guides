# Context engineering and memory

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/10-context-engineering-memory/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/10-context-engineering-memory

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 5 of 19 · Permanent guide ID 10.

Requirements: Python 3.10+; optional local model for the draft exercise.

Recommended preparation: [Set up a local agent workspace](https://digitalveil.co.uk/guides/07-local-agent-workspace/), [Build your first MCP connector](https://digitalveil.co.uk/guides/09-first-mcp-connector/).

Previous lesson: [Build your first MCP connector](https://digitalveil.co.uk/guides/09-first-mcp-connector/) · Next lesson: [Build an AI that reasons](https://digitalveil.co.uk/guides/08-build-ai-that-reasons/)

## Short answer

**Context engineering** means selecting only the current, relevant facts that fit a strict context budget — instead of dumping an entire chat history into the prompt. This 25-minute Python 3.10+ lesson (£0 for local tests; local model optional) stores preferences in ordinary JSON with explicit revisions and provenance so a changed £85 Lisbon hotel budget supersedes an older £120 note without leaking unrelated trips. Main limit: tests verify deterministic memory selection and a simulated local adapter, not live model recall.

## Evidence

- Primary reference: [Anthropic: Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), reviewed 31 December 2026.
- Tested here: network-free unit tests for deterministic JSON memory selection, revision precedence, provenance and context-budget pruning with a simulated adapter. Not tested: no live model benchmark.


Last week you told your AI that a hotel in Lisbon could cost £120 per night. Yesterday your budget changed to £85. You also have an unrelated Edinburgh trip with a £200 allowance.

Today you ask for a hotel search brief. A useful assistant needs the £85 budget, the Lisbon dates and your transport preferences. It doesn't need every conversation you have ever had.

**Time:** 20 minutes. **Requirements:** Python 3.10+, no packages. Optional Ollama with an installed local model.

## 1. How is agent memory different from the context window?

- **Memory** is information stored outside a model call, such as approved preferences, project decisions and source records.
- **Context** is the information supplied to the model for this particular call: instructions, the task, relevant memory, tool results and conversation history.
- **Context engineering** is the work of selecting, organising and limiting that information so the next decision is well supported.

A larger context window isn't permission to send everything. Older information can contradict a decision you just made. Unrelated records add noise, and unnecessary input consumes memory and computation. Persistent memory does not require retraining a model.

The practical rule is to store information deliberately and retrieve only what is needed.

## 2. Start with ordinary JSON

Download [memory.json](https://github.com/alexanderkustov/guides/blob/master/guides/10-context-engineering-memory/memory.json), [context.py](https://github.com/alexanderkustov/guides/blob/master/guides/10-context-engineering-memory/context.py) and [test_context.py](https://github.com/alexanderkustov/guides/blob/master/guides/10-context-engineering-memory/test_context.py) into the same folder. All the travel details are fictional.

Each memory record has a unique ID, a scope, a key, an explicit revision, a value and its source. Here is the approved budget correction:

```json
{
  "id": "l4",
  "scope": "lisbon-weekend",
  "key": "hotel_budget",
  "revision": 2,
  "value": "£85 per night",
  "source": "User explicitly reduced the budget"
}
```

The older £120 record is still stored for audit, but it is no longer active. The Edinburgh budget has a different scope, so it cannot override Lisbon's. If you withdraw a preference, append a new revision with value null. The app must not fall back to the previous value.

A revision is an explicit approved change, not a decision made by the language model. For this exercise you edit the JSON yourself. Don't automatically save facts extracted from untrusted documents or allow model-generated text to create permissions.

## 3. Compose the smallest useful context

```bash
python3 context.py
python3 -m unittest -v
```

On Windows use py instead of python3 if necessary. The program does four things:

- Retrieves records for the selected scope only.
- Resolves each key to its highest approved revision.
- Requires the budget, dates, location and transport before constructing a brief.
- Includes an optional hotel preference only if active and within a size limit.

Here's the actual selected result in human-readable form:

```text
Hotel budget  £85 per night
Dates         12–14 March 2027
Location      Near a metro station
Transport     Public transport; no rental car
```

The old budget, the withdrawn pool requirement and the work trip are absent. The program retains source IDs and source labels alongside the four values.

In this fictional dataset, the compact JSON representation of all 12 records contains 1,557 characters. The four selected records use 534 characters, about 66% less. This is a measured character comparison, not a measured token reduction or inference speedup. Actual token counts depend on the tokeniser and full prompt.

## 4. Don't silently remove important constraints

Try giving the selected facts a very small character budget:

```bash
python3 context.py --limit 100
```

The application refuses to produce a ready context if the required facts are missing or exceed the limit. It does not silently drop the budget or use an older preference. The character budget applies to the selected facts only, not the entire prompt or the model's token context.

Now append a third revision for the Lisbon hotel budget to memory.json, with a new unique ID and value £95 per night. Run the script again. Only that active budget should be selected. If the value is null, the program stops and asks for review instead of guessing.

This is why a basic key-value store can be more useful than an indiscriminate vector search for facts such as budget, deadlines and permissions. Semantic retrieval is useful when you need to find documents or fuzzy matches, but it doesn't automatically resolve contradictions.

## 5. Feed the curated facts to your local model

Follow [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/) and keep Ollama configured for local-only inference. Try an installed model:

```bash
python3 context.py --model qwen3.5:4b
```

Only selected records and the task instructions go to the model. The adapter requests a draft and the IDs of the facts it used. The application rejects unknown or missing reference IDs and keeps the original facts visible for review.

A correct list of IDs does not prove that the draft correctly stated every fact. It could still claim the wrong budget or invent hotel availability. Review the wording. Don't let an unverified draft make a booking or update stored memory.

The model and server must actually run locally; a loopback endpoint by itself doesn't guarantee that. The code accepts only installed, non-cloud-labelled Ollama tags. You can try another local model using the same context, then measure accuracy, latency and memory usage.

## 6. What belongs in durable memory?

Record durable preferences, decisions and facts with explicit context and provenance. Keep temporary observations in the current session. Don't store passwords, raw confidential messages or unnecessary sensitive details.

For evolving records, use explicit supersession and review. A null value prevents future retrieval in this example, but it does not erase the old value from disk. If someone asks you to delete information, you must actually remove it from the store and consider backups, logs and derived records. This exercise does not implement secure deletion or multiple-user access control.

Nine tests check current revisions, scope isolation, withdrawn preferences, required facts, size limits, duplicate records, order independence and the simulated local-model adapter. The selection is deterministic and verified; there is no claim of measured real-model quality or latency.

This approach is informed by the broader ideas in [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), implemented here without a vendor-specific memory service.

**Next:** [Build an AI that reasons](https://digitalveil.co.uk/guides/08-build-ai-that-reasons/). Learn to verify the outcome of a small reasoning task before we evaluate the whole assistant.
