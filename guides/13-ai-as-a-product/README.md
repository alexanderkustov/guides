# Digital Veil — Guide 13: Why LLMs changed the product, not just the model

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/13-ai-as-a-product/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/13-ai-as-a-product

Learning path: [AI foundations](https://digitalveil.co.uk/guides/#track-ai-fluency) · Lesson 1 of 4 · Permanent guide ID 13.

Requirements: No code. Read first; the optional local-model exercise can wait until Lesson 2.

Next lesson: [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/)

## Short answer

Large language models changed software products because one general text interface can draft, classify and structure messy inputs without training a separate bespoke model for every task — but **the model is only one component**. A dependable AI product requires clear user outcomes, deterministic validation, fallback paths and measurement of real task success and review time. This no-code lesson takes about 15 minutes (£0, no subscription). Main limit: it uses illustrative product calculations rather than a customer benchmark.

## Evidence

- Primary references: [Google Cloud Vision API launch](https://cloud.google.com/blog/products/gcp/google-cloud-vision-api-available-to-all), [GPT-3 few-shot learners paper](https://openai.com/index/language-models-are-few-shot-learners/) and [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents), reviewed 29 December 2026.
- Tested here: worked conceptual and product-framing example. Not tested: illustrative product calculation only; no customer benchmark.


Machine learning was commercially useful long before chatbots. The important shift was that language models made intelligence easier to access and reuse. Agents now face a similar challenge: turning a capability into a dependable product.

## Machine learning was already a business

Spam filtering, search ranking, fraud detection, recommendations, speech recognition and translation were not waiting for LLMs to become valuable. Often customers paid for a useful service, not the algorithm inside it.

But it is wrong to say that ML could *only* be sold inside another product. In February 2016, [Google Cloud's Vision API](https://cloud.google.com/blog/products/gcp/google-cloud-vision-api-available-to-all) was already offering image recognition as a reusable service. Translation and speech products were also accessible to users directly. Some models were reusable; some projects needed bespoke training and integration.

The change is best understood as a reduction in the friction between a capability and a useful first experience, rather than the invention of commercial AI.

## What did language models change about software products?

- **Interface:** ordinary language became a general-purpose way to request work, rather than a different form or API for every task.
- **Generality:** a pretrained model can often handle multiple language tasks using instructions and examples, without retraining for each. The [GPT-3 research](https://openai.com/index/language-models-are-few-shot-learners/) demonstrated this in 2020, alongside important failures. Generality is not universal competence.
- **Time to first value:** paste a paragraph into a local chat and try summarising it, extracting actions or rewriting it. You can test an idea before integrating a database, email or calendar. Moving from a demo to reliable production still requires data access, integration, evaluation and support.

A language model is itself machine learning. The old and new approaches are complementary. A trained classifier may be a better spam filter; an ordinary program is better for exact invoice totals. A language model shines where the input is messy language or the user needs a flexible interface.

## Try it on your hardware

Imagine you run a small property business or manage a household. You receive these fictional maintenance notes:

```text
Kitchen tap leaking. Plumber can visit Thursday.
Boiler inspection booked for Friday. No repair confirmed.
Ask landlord about access to the storage room.
```

Open a locally installed model in Ollama with cloud functionality disabled, as in [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/). Use any suitable installed model; Qwen and Ministral are examples. Try:

```text
Make a checklist from these notes. Group items as:
needs arranging, already booked, or needs clarification.
Preserve the original facts; don't invent dates or confirm bookings.
If something is unclear, mark it for review.
```

Paste the fictional notes underneath. A useful answer should not turn the plumber's availability into a confirmed appointment; Friday's inspection is already booked, not a completed repair; and storage-room access needs clarification. The first category may need follow-up to arrange the plumber. There is no calendar date or year in the fixture: preserve weekday words without inventing dates.

This is a manual exercise with expected checks, not a reported model evaluation. A convincing answer in one trial proves very little. Repeat with ambiguous variations before relying on it.

## The next packaging problem: agents

The demo above is conversational access. A real maintenance assistant needs to deliver a repeatable outcome, not merely produce plausible text.

A useful first version accepts a bounded folder of notes, reads only approved files, extracts tasks with source references, produces a reviewable checklist and flags uncertainty. A later version can check appointment availability through a read-only calendar connector; it must not book or message anyone without permission.

The difference between a model, a workflow, and an agent is worth keeping clear:

- Model: interprets a note.
- Workflow: reads selected notes, extracts proposed tasks, validates them and produces a consistent report.
- Agent: can decide which permitted tool to call next based on what it observes; it has an explicit stopping condition and a review path.

Start with the workflow when the steps are predictable. Add model-led decisions only when flexibility justifies extra complexity. [Building effective agents](https://www.anthropic.com/research/building-effective-agents) explains the design trade-off; [What an agent actually is](https://digitalveil.co.uk/guides/06-what-an-agent-is/) implements it locally.

## Package the outcome, not the intelligence

For a founder or team, write down one small product contract:

- **Customer and task:** identify the person doing repetitive work and the exact result they need.
- **Inputs and permissions:** specify what the system may read, what it must ignore, and who approves changes.
- **Output:** make the result immediately usable, with evidence and uncertainties visible.
- **Failure path:** send ambiguous or invalid results to review, rather than quietly guessing.
- **Economics:** compare with the current manual or deterministic workflow. Measure cost per successfully completed task, including compute, setup, maintenance and human review, not just the price per token.

Here is an illustrative calculation: 100 notes take three minutes each manually (300 minutes). If AI-assisted review averages one minute across all 100 notes, and setup takes another 60 minutes, the first batch takes 160 minutes, saving 140. If errors and rework consume another 140 minutes, the saving disappears. These are hypothetical inputs, not a measured result or a promise about AI productivity.

Local execution can avoid mandatory per-call bills and reduce unnecessary data transfer. Hardware, power and maintenance still have costs. Check model licences, disable cloud features and scope tools carefully; running a model locally does not make remote connectors automatically private.

## Why this matters for Digital Veil

The hard part of adopting AI is not always obtaining more intelligence. It is choosing the right tool, exposing it through a useful interface, proving it works on the task and allowing the user to remain in control.

If a spreadsheet, rules or a small classifier solve the job, use them. If a language model earns its place, choose the smallest one that meets your measured needs. If an agent is justified, give it bounded tools and repeatable tests.

**Next:** [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/), then [The Prompting Playbook](https://digitalveil.co.uk/guides/04-prompting-playbook/). Once these foundations are in place, follow Build useful local AI to move from a first successful local interaction to a measured, reliable product.

**The principle: the model is a component. The product is the outcome a user can reliably achieve.**
