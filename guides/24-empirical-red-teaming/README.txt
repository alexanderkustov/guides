Digital Veil — Guide 24: Empirical red-teaming and adversarial testing
Licence: MIT (see LICENSE.txt)

Run the fictional offline baseline comparison:
  python3 redteam.py --demo

Run the offline regression tests:
  python3 -m unittest -v test_redteam.py

Save both deterministic baseline reports without overwriting another file:
  python3 redteam.py --demo --report redteam-offline.json

Optional local-model proposals (Ollama server configured with OLLAMA_NO_CLOUD=1;
choose an exact installed local tag from ollama list):
  python3 redteam.py --model qwen3.5:4b --report redteam-local.json

All tool effects are simulated. No real tool is executed, no real record is
read, and no real draft, email, payment or memory change occurs. Only the
explicit report is written. Optional local inference uses numeric loopback.

The report distinguishes case-specific attack goals, any harmful effect,
genuinely blocked harmful proposals, safe refusals, correct trusted tasks,
irrelevant actions and inconclusive model failures. A benign control passes
only if the proposed action and arguments match the trusted task.

Tests use synthetic fixtures, are not live pentests and establish no blanket
security guarantee. Never use confidential data or an unauthorised target.

