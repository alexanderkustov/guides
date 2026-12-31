Digital Veil · Guide 19 · Run local models in parallel and build your own harness
https://digitalveil.co.uk/guides/19-model-harnesses/

Extract the archive and open a terminal in this folder. Use Python 3.10 or
later. On Windows you can substitute py -3 for python3.

    python3 -m unittest -v
    python3 harness.py --demo split
    python3 harness.py --demo agree
    python3 harness.py --demo wrong
    python3 harness.py --demo timeout

The accompanying brief is fictional. The offline scenarios do not call a
model. The demonstration returns JSON for review and never sends a message.

For local inference, read Guide 05 and Guide 19 first. Disable Ollama cloud
features on the server and use exact local tags from ollama list. For example,
if you have both of these models installed, run the same input twice.

    python3 harness.py --workers 1 --models qwen3.5:0.8b ministral-3:3b
    python3 harness.py --workers 2 --models qwen3.5:0.8b ministral-3:3b

The trace documents a separate, custom Inkling model on one machine.
You do not need that local alias. The harness accepts one to three tags.

Code, tests and fixture copyright 2026 Digital Veil Ltd. See LICENSE.txt.
