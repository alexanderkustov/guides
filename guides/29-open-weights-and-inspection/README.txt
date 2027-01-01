Digital Veil — Guide 29: Open weights and how to inspect a model file
======================================================================

Zero-dependency Python 3.9+ lab for inspecting safetensors and GGUF binary
headers, detecting executable pickle containers, and verifying SHA-256 digests.

Quickstart
----------
1. Generate the tiny offline fixtures:
   python3 inspect_weights.py make-fixtures fixtures

2. Inspect each fixture without loading weights into RAM or executing code:
   python3 inspect_weights.py inspect fixtures/tiny_demo.safetensors
   python3 inspect_weights.py inspect fixtures/tiny_demo.gguf
   python3 inspect_weights.py inspect fixtures/suspicious_demo.pt

3. Inspect any real local .safetensors or .gguf file on your machine:
   python3 inspect_weights.py inspect /path/to/model.gguf --no-hash

4. Run the offline unit test suite:
   python3 -m unittest -v test_inspect_weights

Licence: MIT (see LICENSE.txt). Third-party model weights retain their own licences.
