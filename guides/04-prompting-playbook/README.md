# Digital Veil — Guide 04: The Prompting Playbook

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/04-prompting-playbook/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/04-prompting-playbook

Learning path: [AI foundations](https://digitalveil.co.uk/guides/#track-ai-fluency) · Lesson 3 of 4 · Permanent guide ID 04.

Requirements: No code. An installed local model is useful for the prompt exercises.

Recommended preparation: [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/).

Previous lesson: [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/) · Next lesson: [A practical productivity stack](https://digitalveil.co.uk/guides/20-practical-productivity-stack/)

## Short answer

Effective prompting does not rely on magic phrases — it specifies a **clear goal, grounded facts, explicit constraints, output format and a way to check the answer**. This no-code lesson takes about 20 minutes (£0; an installed local Ollama model is optional) and walks through a fictional morning train-booking decision with concrete answer keys so you can spot omissions and invented assumptions. Main limit: the lesson supplies answer keys and worked examples rather than measured model accuracy scores.

## Evidence

- Primary references: [Ollama quickstart](https://docs.ollama.com/quickstart), [Ollama local-only FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) and [Mistral prompting documentation](https://docs.mistral.ai/inference/prompting), reviewed 31 December 2026.
- Tested here: worked prompt templates and checkable answer keys on a fictional travel scenario. Not tested: no measured live model benchmark.


You do not need a collection of magic phrases to use AI well. You need to describe the work clearly enough that you can tell whether the result is right.

Suppose you need to choose a train for a morning appointment. If you ask, “What's the cheapest train?”, you might get a cheap journey that arrives too late. The problem is not always the model. It may be that you never stated the actual requirements.

**A useful prompt is a small specification: a goal, the relevant facts, constraints, output format and a way to check the answer.**

## 1. Start with a real problem

Here is a fictional timetable. You must be at the venue by 09:45, the station is a 10-minute walk away, and the maximum fare is £25.

- A: arrives at the station at 09:22, £21.
- B: arrives at 09:40, £15.
- C: arrives at 09:05, £29.
- D: arrives at 09:30, £24.

The cheapest fare is B, but it only gets you to the venue at 09:50. The cheapest **eligible** option is A. It costs £21 and arrives at the venue at 09:32. D is also eligible; C is over budget.

This is an exercise, not a real train timetable. The answer comes from the supplied facts and simple arithmetic, not an AI prediction.

## 2. How do you write a checkable AI prompt?

Try this exact [copyable prompt](https://github.com/alexanderkustov/guides/blob/master/guides/04-prompting-playbook/travel-prompt.txt). The structure makes the decision boundary visible.

```prompt
GOAL
Choose the cheapest eligible train for my fictional morning appointment.

FACTS
I must arrive at the venue by 09:45. The station is a 10-minute walk from the venue. My maximum fare is £25.
These are the only available trains:
A: 08:10–09:22, £21
B: 08:30–09:40, £15
C: 07:50–09:05, £29
D: 08:15–09:30, £24
The second time is station arrival.

RULES
Calculate venue arrival for each option. Reject any fare above £25 or arrival after 09:45. Among eligible trains, choose the cheapest. If several have the same price, choose the earlier venue arrival. If none qualify, say so; do not silently relax constraints. If a required fact is missing, ask one specific question. Use only the supplied facts; do not search for or invent trains.

OUTPUT
Recommended train, fare, venue arrival, and one short reason. Then list all rejected options with reasons. Keep the answer under 120 words.
```

A desirable answer (written by us, not measured model output) would be:

- Recommended: A, £21, venue arrival 09:32. It is the cheapest option meeting both constraints.
- B: rejected, venue arrival 09:50.
- C: rejected, over budget.
- D: eligible but costs £24.

Notice the difference between constraints and preferences. A hard deadline is not a preference the model can trade away. A preference such as “minimise price” is applied only after the hard conditions are met.

## 3. Test it using your own local model

Use any local chat interface, or try [Ollama](https://docs.ollama.com/quickstart). If you already have Ollama running, choose a model appropriate for your computer. A few candidates:

```bash
ollama run qwen3.5:4b
ollama run ministral-3:3b
```

Run one command, not both at once. These are downloaded local-model tags, not cloud-only endpoints. Enable [local-only mode](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) on the Ollama server before using sensitive inputs. Paste the prompt into the chat. No paid inference API is required; local inference still uses your hardware and electricity. Larger models and context windows need more memory.

Compare the structured prompt with the vague prompt, but give both the same timetable and constraints so you are testing wording rather than information. Start fresh chats, keep model and settings fixed, and verify the answer yourself. We have provided expected answers, not claimed that any listed model has passed.

## 4. Check what the model actually does

Change the problem and see whether the behaviour survives. The [practice cases](https://github.com/alexanderkustov/guides/blob/master/guides/04-prompting-playbook/practice-cases.md) supply explicit expected responses:

- Normal case: choose A and compute 09:32.
- Lower budget: change £25 to £18 everywhere in the prompt. Correct answer: no eligible train.
- Missing information: remove the transfer-time fact. Correct response: ask for it, rather than invent an arrival time.

For each case, check the decision, arithmetic, constraints and unsupported claims. Repeat on different inputs rather than optimising one example until it looks good. This is the beginning of evaluation: judge work against an expected outcome, not the fluency of an answer.

Show examples when the output format is difficult to describe, but do not overload a small model with irrelevant background. Break complex tasks into stages: extract facts, compute or look up the answer using trusted tools, then explain the result. For exact calculations, ordinary code is usually a better tool than hoping the model gets the arithmetic right.

## 5. Make your best prompts reusable

Use the [plain-text template](https://github.com/alexanderkustov/guides/blob/master/guides/04-prompting-playbook/prompt-template.txt) for other everyday tasks: choosing between quotes, analysing your own notes, or preparing a shopping list.

```prompt
GOAL
What should the answer accomplish?

FACTS
What does the model know? Paste the relevant inputs, using fictitious or anonymised data where appropriate.

RULES
What is mandatory? What should it never assume? What should it do if the information is missing?

OUTPUT
What exact format and length would make the answer usable?

CHECK
What would make the result correct? Verify against the original facts yourself.
```

Keep versions of instructions and examples so a later change can be tested against earlier mistakes. Use fresh examples with independently checked answers to measure whether a revision is actually better. When integrating a model into software, validate structured output in code instead of relying on an instruction to produce valid JSON.

A well-written prompt is not a security boundary or a guarantee of truth. An agent given tools still needs permissions enforced outside the model. Do not paste passwords or private information into a service you have not verified; a local model does not automatically make every attached connector local.

That's the useful skill: explain the task, make the constraints explicit, and inspect the output. It transfers across model families, although precise prompt behaviour differs between models.

**Next:** Continue to [A practical productivity stack](https://digitalveil.co.uk/guides/20-practical-productivity-stack/) to turn these prompting habits into a calm, local-first weekly workflow.

### References

- [Mistral prompting documentation](https://docs.mistral.ai/inference/prompting) — examples and prompt iteration.
- [Ollama quickstart](https://docs.ollama.com/quickstart) and [structured outputs](https://docs.ollama.com/capabilities/structured-outputs).
- [Qwen 3.5 model library](https://ollama.com/library/qwen3.5) and [Ministral 3 model library](https://ollama.com/library/ministral-3).
