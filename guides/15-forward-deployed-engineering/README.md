# Digital Veil — Guide 15: Practise forward-deployed engineering with a fictional customer

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-30 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/15-forward-deployed-engineering/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/15-forward-deployed-engineering

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 19 of 19 · Permanent guide ID 15.

Requirements: Python 3.10+ and basic terminal skills. Optional local model for customer role-play; use fictional records.

Recommended preparation: [Why LLMs changed the product, not just the model](https://digitalveil.co.uk/guides/13-ai-as-a-product/), [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/), [Capstone: build a local personal admin assistant](https://digitalveil.co.uk/guides/12-local-personal-admin-capstone/).

Previous lesson: [Capstone: build a local personal admin assistant](https://digitalveil.co.uk/guides/12-local-personal-admin-capstone/)

## Short answer

**Forward-deployed engineering (FDE)** starts with observing real user workflows and defining a measurable outcome before writing code — often discovering that a small deterministic fix beats a chatbot. This 30-minute Python 3.10+ exercise (£0; optional local model for role-play) walks through discovery, scoping, a minimal safe fix and an evidence-based handover for a fictional customer. Main limit: uses a fictional customer scenario and automated tests, with no measured real staff or customer outcomes.

## Evidence

- Primary references: [OpenAI London FDE role overview](https://openai.com/careers/forward-deployed-engineer-london-london-uk/), [Palantir architecture overview](https://www.palantir.com/docs/foundry/architecture-center/overview) and [Model Context Protocol documentation](https://modelcontextprotocol.io/), reviewed 31 December 2026.
- Tested here: network-free unit tests for the minimal workflow fix on fictional customer records. Not tested: no measured real-world staff or customer outcomes.


A customer asks for an AI chatbot. What if the real problem is a spreadsheet that sends staff to the wrong place?

Forward-deployed engineering is a way of working close to the people who use software. [OpenAI's London FDE role](https://openai.com/careers/forward-deployed-engineer-london-london-uk/) describes customer discovery, technical scoping, implementation and production rollout. [Palantir's architecture overview](https://www.palantir.com/docs/foundry/architecture-center/overview) describes engineers working closely with operational problems and feeding what they learn back into products. Those are examples of employers' stated responsibilities, not proof of a universal role definition or labour-market growth.

The useful skill is not the ability to ship AI in a meeting. It is discovering the real operational constraint, building an appropriate solution and owning the outcome through testing, handover and safe deployment. Sometimes the smallest solution needs no language model at all.

**Time:** plan for 45–60 minutes for a first practice session; implementation time varies. **Requirements:** Python 3.10+, basic terminal skills. A locally installed model is optional for the role-play; there is no paid API or internet requirement to run the fixture. This is a fictional training exercise, not a customer engagement, certification or promise of employment.

## 1. What does a forward-deployed AI engineer actually do?

Choose a project that can plausibly solve a real workflow problem. Work in an isolated copy with invented data. Do not connect a customer's production systems, disclose their records to a model, or make changes on their behalf.

The fictional opening brief:

> Our turnover list is causing headaches. I think we need an AI chatbot to manage it. Staff are annoyed and I don't know where we're losing time.

Do not accept the chatbot as the requirement. The customer is describing a symptom and proposing a solution; you need to find the underlying failure.

Clone the public repository and run the offline customer:

```bash
git clone https://github.com/alexanderkustov/guides.git
cd guides/guides/15-forward-deployed-engineering
python3 drill.py
```

The scripted owner reveals facts only when you select a discovery question. It remembers which topics you asked about and reports omissions when you submit your problem statement. It is deliberately not a free-text AI judge. Avoid reading the [facilitator card](https://github.com/alexanderkustov/guides/blob/master/guides/15-forward-deployed-engineering/customer-card.md) and reference solution until after discovery.

## 2. Ask until the real problem is clear

Ask questions in your own words first. What happens from the first input to the last staff action? Who is affected? When was the last failure? Which system is authoritative? What is the acceptable output? Who can approve a pilot? How is the baseline measured? What are you not allowed to access or change?

Try to understand one normal case, one exception and one failure before discussing implementation. Write the problem in three plain lines. The scripted debrief shows unasked topics, but asking every question does not establish that you understood the answers.

For a less structured drill, ask a colleague to role-play the customer using the private facilitator card. Alternatively, use an already installed local model in a clean chat, with cloud features disabled as in [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/). Paste the facilitator card as context, then send this instruction:

```text
You play the fictional business owner in the supplied card.
Begin with its opening line. Answer my discovery questions one at a
time, using only those facts. Do not volunteer the diagnosis or propose
software until I present a problem statement. If the card is silent,
say it is unknown. Do not use tools or modify files.

When I present the statement, point out missed constraints and ask
for clarification. After we build a preview and check its tests, ask
me to explain it in plain language for the staff. Do not claim real
approval, measured savings, or production results.
```

An AI role-player can reveal too much or invent a convincing detail. Compare what it said with the card; ungrounded replies are not customer evidence. No real user data or credentials are needed. Keep the answer key away from the learner and the implementation agent where possible; in solo practice this is an honour-system exercise.

## 3. Agree on a problem and a measurable outcome

After discovery, compare your interpretation against the fictional specification. The owner needs a reliable daily housekeeping preview, not a conversational interface. The export contains repeated and amended booking records; a cancellation should not create a clean, and an ambiguous booking must be reviewed rather than guessed.

Write an acceptance contract before code:

- Input: a CSV snapshot with booking ID, revision, unit, local checkout date and status.
- Output: one reviewable cleaning task for each uniquely confirmed departure on the selected date.
- Latest revision supersedes older ones; exact repeated rows are deduplicated.
- Conflicting latest revisions are flagged; conflicting claims for a unit/date are withheld for human review.
- No live schedule edits, guest messages, assignments, payments or write-back.
- Baseline preparation time and actual error costs are unknown. Do not manufacture them.

In a real pilot, agree how to measure missed tasks, incorrect tasks, time spent preparing and reviewing the list, and unresolved cases. Measure the old process and the proposed process on comparable days; do not count a fast but wrong outcome as a success.

## 4. Implement the smallest safe fix

Use the [synthetic booking fixture](https://github.com/alexanderkustov/guides/blob/master/guides/15-forward-deployed-engineering/bookings.csv). Build your own preview first, with ordinary Python. The exact rules are small enough to be deterministic. Asking a general language model to infer cancellations and revisions from structured records adds avoidable uncertainty.

When ready, compare with our [reference implementation](https://github.com/alexanderkustov/guides/blob/master/guides/15-forward-deployed-engineering/reference.py):

```bash
python3 reference.py --date 2027-01-04
python3 -m unittest -v test_reference
```

The reference selects the latest revision per booking ID, holds ambiguous records for review, groups confirmed departures by unit and prints JSON. It refuses invalid rows rather than silently issuing a partial preview. It neither connects to any service nor sends the results.

The actual checked-in fixture produced two tasks, Studio-A (B001) and Studio-E (B006). It withheld Studio-D because B004 and B005 both claimed it, and flagged B007 because its latest revision contained contradictory statuses. The moved and cancelled stays did not become tasks. See the [recorded output](https://github.com/alexanderkustov/guides/blob/master/guides/15-forward-deployed-engineering/example-output.json).

Eight tests passed, covering the fixture, duplicates, cancellations and moved bookings, contradictory revisions, collisions, row ordering, invalid input and a date with no departures. These are deterministic synthetic tests, not a production accuracy benchmark. The fixture has no measured customer savings or real operational usage.

A real export may have changing schemas, missing identifiers, midnight boundaries, booking merges and service-specific cancellation semantics. The example assumes the stated fictional data contract. It is not a drop-in Airbnb or booking-system integration.

## 5. Learn just in time

When a gap appears, pause the drill and solve that specific problem. You do not need to binge every course first.

- Requirements unclear? Return to [The Prompting Playbook](https://digitalveil.co.uk/guides/04-prompting-playbook/) and express the outcome, evidence, constraints and acceptance checks.
- Unsure whether an agent is needed? Read [What an agent actually is](https://digitalveil.co.uk/guides/06-what-an-agent-is/).
- Need a safe file boundary? Use [Set up a local agent workspace](https://digitalveil.co.uk/guides/07-local-agent-workspace/).
- Need an integration? Read [Build your first MCP connector](https://digitalveil.co.uk/guides/09-first-mcp-connector/) and the [official MCP documentation](https://modelcontextprotocol.io/).
- Need to measure quality and failures? Return to [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/).

[Claude Academy](https://academy.claude.com/courses) also lists relevant vendor-specific material on coding agents, MCP, skills and evals. Use its catalogue to select a lesson when it solves a real gap; there is no requirement to use Claude or buy a subscription for this exercise. Course availability and length can change. Vendor tutorials are references, not dependencies.

## 6. Explain it in staff language and earn approval

Ask the fictional owner to imagine a busy housekeeping coordinator. Explain what to do without words like agent, orchestration, embeddings or JSON unless staff need them.

An example handover:

> Open the booking export and choose today's date. The preview shows the units that have a confirmed departure. If a row is marked for review, check the original booking before arranging any cleaning. If the export looks wrong or the tool fails, use the original spreadsheet and ask the coordinator.

Have the person repeat the workflow back: what happens when a booking is moved, when there is a review flag, and when the tool fails? Revise the explanation until they can operate it. Simulated acceptance is only a rehearsal. A real owner and staff must review the pilot, permissions, operating procedure and rollback path themselves.

## People and outcomes: a real pilot acceptance check

Before scaling a real deployment, have the housekeeping staff agree on the workflow and review the pilot with the owner. Measure the baseline and pilot together: minutes spent preparing lists, reviewing exceptions and correcting mistakes; missed or duplicate cleans; and time shifted onto cleaners rather than returned to them. Ask staff what they want to do with the time recovered. Run an unseen booking-change exercise with the tool off so a newcomer can still explain and operate the manual fallback. Record concerns, training needs and a stopping rule. No claimed staff benefit or savings without measuring it. The fictional lab cannot supply those real-world results.

## 7. Measure before claiming a business result

For a pilot with real consent, record two baselines: preparation time including review and corrections, and correctness on independently checked departures and exceptions. Compare with the existing process over comparable runs. Track missed, duplicate and incorrect tasks separately, not just an aggregate accuracy figure.

A useful economic calculation is minutes saved × actual labour cost per minute, minus the costs of hardware, maintenance, human review, and mistakes. Include one-time integration cost separately. If the old process took 20 minutes and a tested new process took 8 minutes including review, the difference would be 12 minutes per comparable run. Those numbers are hypothetical arithmetic, not observed performance.

Start with a read-only shadow pilot. Compare previews against the existing list without acting on them. Define who approves progression and when to stop, for example on a missed or duplicate task in an agreed acceptance set, a schema change, or an unresolved conflict. Do not automatically substitute a model or enable write access to hide a failure.

## 8. Write the one-pager

Complete the [delivery record template](https://github.com/alexanderkustov/guides/blob/master/guides/15-forward-deployed-engineering/ONE-PAGER.md). The deliverable is not a code screenshot. It is a short document that states:

- The problem in three plain lines, and who experiences it.
- What you asked, what you initially missed, and which facts remain unknown.
- The smallest fix, source code and its boundaries.
- The acceptance cases, measured synthetic results and unresolved risks.
- The staff explanation, manual fallback and what to validate next with a real owner.

Keep an evidence trail with the fixture, tests, observed output and dated notes. Label a fictional exercise as fictional even when you show it in an interview. It is a practice portfolio, not a claim of customer work or proven cost reduction.

**The forward-deployed principle:** get close enough to the problem that you can choose not to use AI. Then demonstrate the outcome, not the model.

### References

- [OpenAI — Forward Deployed Engineer, London](https://openai.com/careers/forward-deployed-engineer-london-london-uk/), role responsibilities checked 30 December 2026.
- [Palantir — Architecture overview](https://www.palantir.com/docs/foundry/architecture-center/overview), vendor description of forward-deployed methodology.
- [Claude Academy — Course catalogue](https://academy.claude.com/courses), optional references for just-in-time learning.

The role-play idea was inspired by a public social-media practice drill supplied by a reader. The fictional scenario, reference code and tests are original to this guide. We do not use the post's hiring-growth or salary claims because we have not independently verified them.
