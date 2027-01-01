# Digital Veil — Guide 22: Local multimodal workflows (images, receipts and PDFs)

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-31 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/22-local-multimodal-workflows/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/22-local-multimodal-workflows

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 13 of 19 · Permanent guide ID 22.

Requirements: Python 3.9+ and a terminal. Install Poppler utilities for real single-page PDF extraction/rendering. The simulated demo uses only the Python standard library. Optional live image extraction requires Ollama (`OLLAMA_NO_CLOUD=1` on the server) and an installed local vision-capable model that fits your memory.

Recommended preparation: [Build your first MCP connector](https://digitalveil.co.uk/guides/09-first-mcp-connector/), [Least privilege and safe tool use](https://digitalveil.co.uk/guides/21-least-privilege-safe-tools/).

Previous lesson: [Least privilege and safe tool use](https://digitalveil.co.uk/guides/21-least-privilege-safe-tools/) · Next lesson: [Routines and scheduling](https://digitalveil.co.uk/guides/23-routines-and-scheduling/)

## Short answer

For **local multimodal workflows** (PDF bills, scanned receipts and phone photos), extract selectable text deterministically first (e.g. with Poppler) and route only scans or images to a local vision model — then reconcile line totals with Python `Decimal` arithmetic before human approval. This 35-minute Python 3.9+ lesson (£0; Poppler for real PDFs; Ollama vision optional) keeps sensitive household records local. Main limit: real single-page PDF extraction and rasterisation are tested, while vision-model outputs are mocked.

## Evidence

- Primary references: [Ollama vision capabilities](https://docs.ollama.com/capabilities/vision), [Ollama local-only FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) and [Poppler utilities](https://poppler.freedesktop.org/), reviewed 31 December 2026.
- Tested here: actual single-page PDF text extraction, rasterisation and `Decimal` reconciliation tests. Not tested: vision-model output is mocked; no live vision benchmark.


Real household and small-business admin rarely arrives as clean JSON. It arrives as PDF utility bills, crumpled paper receipts, and quick phone photos.

Sending every file straight to a vision model is slow, noisy and unnecessary. A reliable local multimodal workflow **routes clean digital text to deterministic code first**, calls a local vision-language model only when visual layout or scanned pixels actually require it, and checks every extracted number outside the model before anyone approves a record.

## 1. How do you process receipts and PDFs with local AI reliably?

Before calling a vision model, ask one question: *does this file already contain clean selectable text?*

- **Digital PDFs with embedded text** (energy statements, train tickets, invoices): extract text deterministically (for example with `pdftotext` or a PDF parser) and parse fixed fields in Python. Fast and repeatable on supported layouts; unfamiliar PDF structure can still cause missing or wrong fields, so review the source.
- **Photos and scanned PDFs** (paper shop receipts, handwritten whiteboard notes, photographed letters): when text is absent, render the PDF page to a bounded PNG and send it to an explicitly selected local vision-language model. Validate JSON fields, totals and calendar dates in code.
- **Unreadable or ambiguous captures**: instruct the model to return `null` rather than guess, and hold the record for human review.

## 2. Four fictional documents to test the pipeline

Download [multimodal_intake.py](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/multimodal_intake.py), [test_multimodal_intake.py](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/test_multimodal_intake.py), [README.txt](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/README.txt) and [LICENSE.txt](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/LICENSE.txt) (MIT licence) into a practice folder.

Download [make_fixture.py](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/make_fixture.py) as well to generate real synthetic PDFs for integration tests.

The offline demo runs four fictional intake fixtures; the first is pre-extracted text, and the images are simulated vision responses rather than actual image inference:

1. `thameside-energy-jan.pdf` — a digital PDF with selectable text (£18.40 + £130.00 = £148.40). Routed to `deterministic_text`; no vision model called.
2. `hardware-receipt-clean.png` — a paper receipt (£4.50 + £14.00 = £18.50). Routed to `local_vision_model`; arithmetic reconciles cleanly.
3. `hardware-receipt-smudged.png` — same receipt, but the simulated vision model misreads the printed total `18.50` as `13.50`. Python sums the line items using exact `Decimal` arithmetic (`18.50 != 13.50`) and flags `needs_human_review`.
4. `cafe-receipt-blurry.jpg` — the date is unreadable (`null`). Validation catches `missing_or_invalid_date` and holds the record instead of inventing a date.

## 3. Run the offline tests and demonstration

Run both commands in your terminal. No GPU, API key or third-party package is needed:

```bash
python3 -m unittest -v test_multimodal_intake.py
python3 multimodal_intake.py --demo
```

The offline demo prints each routing decision, exact computed total and any validation issues, then writes a create-only `intake-draft.json` marked `PENDING_HUMAN_REVIEW`:

```text
- thameside-energy-jan.pdf [deterministic_text] -> ready_for_human_approval (computed=148.40, issues=[])
- hardware-receipt-clean.png [local_vision_model] -> ready_for_human_approval (computed=18.50, issues=[])
- hardware-receipt-smudged.png [local_vision_model] -> needs_human_review (computed=18.50, issues=['total_mismatch:items=18.50,reported=13.50'])
- cafe-receipt-blurry.jpg [local_vision_model] -> needs_human_review (computed=3.60, issues=['missing_or_invalid_date'])
```

The suite contains 15 tests. Eight original tests verify routing, deterministic parsing, exact `Decimal` reconciliation, missing-date handling, suspicious instruction detection, create-only drafts and local endpoint checks. Seven additional tests cover real single-page PDF extraction via the CLI, image-only PDF rendering with a mocked vision response, invalid/multipage inputs, missing Poppler, oversize inputs, strict date/currency/money validation, and refusal of cloud model tags. PDF integration tests skip explicitly if the required local Poppler tools are absent. All 15 passed in the recorded Linux/Python 3.12/Poppler 25.03.0 run; no vision model was run.

## 4. Open a real PDF locally

Install Poppler command-line utilities (`pdfinfo`, `pdftotext`, `pdftoppm`) and check that all three are on your PATH:

```bash
# Debian / Ubuntu
sudo apt install poppler-utils
# macOS with Homebrew
brew install poppler
# Windows: install a trusted local Poppler distribution and add its bin directory to PATH
```

Generate a new single-page fictional bill, process it, and explicitly save a review-only draft:

```bash
python3 make_fixture.py fictional-bill.pdf
python3 multimodal_intake.py --pdf fictional-bill.pdf --output bill-draft.json
```

The CLI calls local `pdfinfo` and `pdftotext` on a temporary snapshot of the PDF. The measured synthetic result is `deterministic_text`, computed and reported total `148.40`, status `ready_for_human_approval`. No model is involved, and the output JSON remains `PENDING_HUMAN_REVIEW`. Existing output files are never overwritten.

This teaching lab supports only single-page PDFs up to 10 MiB. Text extraction is capped at 256 KiB; subprocess output and execution time are bounded, stderr is not collected, and commands are invoked without a shell. Malformed, encrypted or multipage PDFs that the tools cannot process are held rather than guessed. Split multipage PDFs locally, preserving originals and reviewing all pages separately; this version does not combine multi-page totals. Keep Poppler patched: limits are not a security sandbox for malicious documents.

If a PDF contains selectable text, it is parsed deterministically; an unfamiliar or partial/OCR text layer may yield missing fields and requires human review, not an automatic vision fallback. If no selectable text exists, the command holds the input until you explicitly choose an installed local model:

```bash
python3 multimodal_intake.py --pdf path/to/one-page-scan.pdf --model qwen2.5vl:3b --output scan-draft.json
```

This uses local `pdftoppm` to render a PNG of at most 1600 pixels on the longest side, limited to 10 MiB, before asking the local vision model. The test suite verifies actual PNG rendering from a generated image-only PDF, with a mocked model response; it does **not** measure OCR/vision accuracy. For a plain UTF-8 text bill use `--text bill.txt`. Input paths and output drafts are explicit.

## 5. Try a real local vision model on a practice photo

If you have Ollama installed with local-only mode enabled (`OLLAMA_NO_CLOUD=1`, see [Guide 05](https://digitalveil.co.uk/guides/05-first-local-model/)), pull a vision-capable model that fits your memory and test it on a non-sensitive practice photo (for example, a mock receipt you write on paper):

```bash
# 8–16 GB RAM laptops (smaller vision model)
ollama pull qwen2.5vl:3b
python3 multimodal_intake.py --image path/to/fictional-receipt.png --model qwen2.5vl:3b

# 16 GB+ RAM machines (higher visual detail)
ollama pull qwen2.5vl:7b
python3 multimodal_intake.py --image path/to/fictional-receipt.png --model qwen2.5vl:7b
```

`call_local_vision_ollama()` refuses any non-loopback host by default, disables client proxy and redirect handling, rejects cloud-tag names and sends only to the configured loopback HTTP endpoint. It uses base64, `temperature: 0` and `format: "json"`, with bounded response bytes, and validates the returned object outside the model. The endpoint check cannot guarantee what a misconfigured server does: verify Ollama server local-only mode and installed model tags before processing private data. Local vision models use more memory and take longer per image than text-only models, and local inference still costs hardware and electricity.

## 6. Why arithmetic and injection checks belong in code

Two failure modes show up quickly with real receipts and PDFs:

- **Confident digit misreads:** a creased `8` looks like `3` or `6`. Summing `line_items` in Python with `Decimal` catches discrepancies without trusting the model's arithmetic. A matching total is not proof every field is correct. Impossible calendar dates, missing currency and malformed or sub-cent amounts are held rather than guessed or silently rounded.
- **Visual prompt injection:** promotional footers, QR labels or adversarial text printed on a document can contain instructions aimed at the model. Treating all extracted text as untrusted data, flagging instruction-like patterns, and keeping outputs create-only ensures this lab exposes no payment or email action. Pattern matching detects only limited examples; it is not a general prompt-injection defence.

## 7. Customise the intake pipeline for your own files

- Keep real receipts, bank statements and personal PDFs in a private local folder outside any public repository.
- Extend `parse_clean_bill_text()` for recurring suppliers whose digital PDFs always follow the same layout, reserving the vision model for one-off paper receipts.
- Track your real review rate over 20–30 documents: record how often the validator caught a misread versus how often you had to correct a field manually.

**Next:** Continue to [Routines and scheduling](https://digitalveil.co.uk/guides/23-routines-and-scheduling/) to run weekly briefings on a schedule with lockfiles, idempotency and quiet hours.

### References & licences

- Digital Veil example code ([multimodal_intake.py](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/multimodal_intake.py), [test_multimodal_intake.py](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/test_multimodal_intake.py)) is released under the [MIT licence](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/LICENSE.txt).
- [Ollama vision documentation](https://docs.ollama.com/capabilities/vision) and [local-only mode FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features).
- Poppler utilities are separately licensed and maintained; see [Poppler](https://poppler.freedesktop.org/).
- Third-party vision models (`Qwen 2.5 VL`, `Ministral 3`) retain their own licences on [Ollama](https://ollama.com/library).
