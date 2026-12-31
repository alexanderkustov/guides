Digital Veil — Guide 23: Routines and scheduling
Licence: MIT (see LICENSE.txt)
Requirements: Python 3.9+, Linux/macOS, kernel POSIX locks, a private local
filesystem supporting hard links and an IANA timezone database.
The native Windows runtime is not supported by this example.

Offline tests and disposable fictional demonstration:
  python3 -m unittest -v test_routine_runner.py
  python3 routine_runner.py --demo
  python3 routine_runner.py --demo --dry-run

Persistent practice run on fictional items:
  cp items.example.json items.json
  python3 routine_runner.py --items items.json --workspace ./weekly --timezone Europe/London --dry-run
  python3 routine_runner.py --items items.json --workspace ./weekly --timezone Europe/London
  python3 routine_runner.py --items items.json --workspace ./weekly --timezone Europe/London

Inspect weekly/drafts/ and weekly/runs.jsonl. The second run is skipped for
the same Sunday 19:00 local slot. The newest missed Sunday is used after a
late start; older weeks are not backfilled. Dry-run writes nothing and never
calls a model. Do not delete persistent lock files while runners are active.
Use a private local workspace, not a shared or synced folder.

An optional model is allowed only after verifying OLLAMA_NO_CLOUD=1 on the
Ollama SERVER process, restarting it and checking the exact installed local
model tag. With such a setup (substitute a tag actually installed):
  python3 routine_runner.py --items items.json --workspace ./weekly-model --timezone Europe/London --model qwen3.5:0.8b --confirm-local-ollama

No real scheduled job, external action, notification or Ollama inference was
performed in the offline tests. The notify flag is only eligibility; review
the draft yourself. Claims about actual model quality require your own test.
