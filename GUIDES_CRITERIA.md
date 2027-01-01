# Digital Veil — AI Engineering Handbook: Core Mission & Central Criteria

This document defines the core mission and editorial/engineering criteria for every guide in **The AI Engineering Handbook**. Use it when authoring new lessons and when auditing existing ones.

---

## Core Mission

Digital Veil exists to make AI systems **more widely understood, customisable, and practically useful** — without subscription dependency or vendor lock-in.

1. **Knowledge is better when shared**
   Understanding of modern AI systems lags behind their capabilities. Every guide opens up how systems work — from running a local model to building language models from scratch — with free, transparent, reproducible code, tests, and clear licences.

2. **Human-AI collaboration, not blind autonomy**
   Build systems that work *with* people across everyday domains (household admin, notes, travel, receipts, research), not only coding or mathematics. Make systems adaptable to a person's own rules, context, and values, with explicit review boundaries and human approval before consequential actions.

3. **Solid foundations over shortcuts**
   Treat reliability, bounded permissions, clear interfaces (such as MCP), and local infrastructure quality as first-class engineering concerns. Use deterministic code where it is better, and introduce language models — including multimodal inputs where they capture real-world context better — only where they earn their place.

4. **Learn by doing, and measure what truly matters**
   Ground every lesson in a concrete, relatable task. Take an empirical, iterative approach to safety and quality: test failure modes and misuse directly, separate synthetic examples from measured runs, and evaluate real-world task outcomes instead of proxy metrics or fluent text.

---

## Editorial approach

Begin with a recognisable problem and the trade-off a reader actually faces. Explain the architecture with a small, accessible diagram before commands where it helps. Prefer candid accounts of tested failures, recovery steps and measured costs over flawless demos; label fictional examples and avoid turning a personal anecdote into a universal claim. A little humour is welcome when it clarifies rather than distracts. For infrastructure choices, show the exit strategy.

## Central Criteria Checklist (Per Guide)

### 1. Local-First & Independence
- [ ] Runs on the reader's own hardware with no mandatory paid AI subscription or API key.
- [ ] When using Ollama (or another local runtime), instructs the reader to disable cloud features (`OLLAMA_NO_CLOUD=1` or `disable_ollama_cloud: true`) or links to [Guide 05](https://digitalveil.co.uk/guides/05-first-local-model/) for local-only setup.
- [ ] Does not claim that local inference equals zero cost (acknowledges hardware and electricity) or automatic privacy (external tools, connectors, and logs still require care).
- [ ] States realistic hardware requirements and offers smaller fallback models where large checkpoints (such as Inkling 2 Mini) may not fit.

### 2. Human-AI Collaboration, Adaptability & Safety
- [ ] Framed around a concrete real-world task with clear inputs, rules, outputs, and failure paths.
- [ ] Enforces permissions and validation *outside* the model (allowlists, schema checks, step limits, timeouts, create-only drafts); treats external content and model outputs as untrusted data.
- [ ] Preserves human review/approval before any consequential external action.
- [ ] Shows how the reader can adapt or customise the system to their own rules, fixtures, or domain without committing private data to public repos.

### 3. Honest Evidence & Empirical Evaluation
- [ ] Explicitly labels fictional fixtures, synthetic data, illustrative outputs, and hypothetical cost calculations.
- [ ] Never presents simulated/mock tests or expected outputs as measured real-model benchmarks.
- [ ] When real measurements are reported, includes exact hardware, runtime, model/quantisation, settings, and raw traces/reproduction notes.
- [ ] Evaluates real task outcomes (correctness, refusals, invalid calls, latency, review rate) rather than relying on valid JSON or fluent wording alone.

### 4. Reproducibility & Code Quality
- [ ] Runnable code and automated offline/unit tests are linked in the public source repository with explicit licence notices (MIT for Digital Veil examples; third-party model/library licences noted separately).
- [ ] Commands and file paths are exact, self-contained, and match between HTML and Markdown (including clone/setup steps and cross-platform notes where relevant).

### 5. Handbook Parity & Discoverability
- [ ] Metadata matches across `public/guides/catalogue.json`, `public/guides/index.html`, `public/llms.txt`, `public/llms-full.txt`, `public/sitemap.xml`, and the guide's own HTML and Markdown files (title, summary, edition, dates, permanent ID, track name, lesson number).
- [ ] Track names match the current learning paths (`AI foundations`, `Build useful local AI`, `Build an LLM from scratch`).
- [ ] Prose "Next:" transitions and `LESSON-NAV` previous/next links match `learning_paths[].guide_ids` in `catalogue.json`.
- [ ] Mentoring CTA states accurately that guides are free, mentoring is a 30-minute remote call by email enquiry with price and availability confirmed before booking, and no scheduled paid cohorts are open.
- [ ] UK English spelling is used consistently (`customise`, `personalise`, `optimise`, `behaviour`, `licence`, `tokenisation`, `quantisation`).

## Publication gate (required before release)

- Keep the public guides repository authoritative for Markdown, runnable examples, tests, fixture data and licence notices; the website mirrors these exactly. Record the public commit that contains each guide's source in the catalogue.
- Run the public source QA and website publication QA before release. The build must reject missing linked downloads, mismatched lesson metadata, stale complete text, and broken internal built-page links. Review external link-health failures separately; transient 403/429/timeouts are warnings, confirmed 404/410 must be fixed.
- Every guide declares its evidence level and limitations in the catalogue. Offline tests are evidence only for the component exercised, never an unexecuted end-to-end integration. Untested optional integrations require readiness/verification instructions and explicit limitations.
- For workflow or workplace examples, include a human-outcome acceptance check: quality and total review/correction time, workload shifted or returned, staff input on the use of recovered time, and ability to operate a manual fallback. Fictional fixtures cannot establish real worker outcomes.
- Review build and QA status before deployment. The website build hooks enforce local checks. Required status checks on the branch are a separate repository setting for third-party hosting; Actions alone does not automatically block deployment.
