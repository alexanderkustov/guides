Digital Veil — Guide 21: Least privilege and safe tool use
Licence: MIT (see LICENSE.txt)

Run the offline demonstration (creates a temporary fictional workspace):
  python3 tool_guard.py --demo

Run the automated test suite:
  python3 -m unittest test_tool_guard.py

Optional live local-model run (requires Ollama with OLLAMA_NO_CLOUD=1):
  python3 tool_guard.py --model qwen3.5:4b --bill energy-jan.txt

Nothing in this example sends email, modifies existing files, or invokes a shell.
Application-layer checks are not a replacement for OS-level isolation when
handling real private documents.
