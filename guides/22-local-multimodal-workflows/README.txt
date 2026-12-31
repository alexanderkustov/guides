Digital Veil — Guide 22: Local multimodal workflows (images, receipts and PDFs)
Licence: MIT (see LICENSE.txt)

Python 3.9+; install Poppler utilities (pdfinfo, pdftotext, pdftoppm) on PATH
for real single-page PDFs. On Debian/Ubuntu use poppler-utils; on macOS use
brew install poppler. On Windows install a trusted Poppler distribution.

Offline demo (pre-extracted text and simulated vision responses):
  python3 multimodal_intake.py --demo

Test suite:
  python3 -m unittest -v test_multimodal_intake.py
Real PDF tests skip explicitly when Poppler is unavailable.

Real, fictional digital PDF to a persistent review-only draft:
  python3 make_fixture.py fictional-bill.pdf
  python3 multimodal_intake.py --pdf fictional-bill.pdf --output bill-draft.json

Optional local Ollama vision model (install model and verify local-only server mode):
  python3 multimodal_intake.py --pdf one-page-scan.pdf --model qwen2.5vl:3b --output scan-draft.json
  python3 multimodal_intake.py --image fictional-photo.png --model qwen2.5vl:3b
  python3 multimodal_intake.py --text bill.txt

PDF scope is single-page only. Input bytes, local subprocess timing and stdout
are bounded. Unknown layouts, unreadable/invalid fields and unsupported inputs
are held for review. No cloud request or model benchmark was run in testing;
the real raster test verifies PNG generation with a simulated vision response.
The client rejects redirects, proxies and cloud-tag names, but verify the server
itself is configured local-only before supplying private documents.
Outputs are create-only and no payment/email action exists. Always review
record values against the original file.
