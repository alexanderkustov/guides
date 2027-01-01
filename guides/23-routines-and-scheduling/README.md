# Digital Veil — Guide 23: Routines and scheduling

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-31 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/23-routines-and-scheduling/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/23-routines-and-scheduling

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 14 of 19 · Permanent guide ID 23.

Requirements: Python 3.9+, Linux or macOS, a private local filesystem and a system timezone database. The offline demo and tests use only the standard library. Optional live draft wording requires Ollama in local-only mode and an installed model that fits your memory.

Recommended preparation: [Least privilege and safe tool use](https://digitalveil.co.uk/guides/21-least-privilege-safe-tools/), [Local multimodal workflows (images, receipts and PDFs)](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/).

Previous lesson: [Local multimodal workflows (images, receipts and PDFs)](https://digitalveil.co.uk/guides/22-local-multimodal-workflows/) · Next lesson: [Empirical red-teaming and adversarial testing](https://digitalveil.co.uk/guides/24-empirical-red-teaming/)

## Short answer

Scheduling a local AI agent with `cron` or `launchd` requires **idempotent period tracking, an OS-held lock file** (preventing overlapping runs), **timezone-aware schedules, create-only drafts and auditable run logs**. This 30-minute Python 3.9+ standard-library lesson (£0; Linux/macOS) builds a guarded weekly briefing runner that degrades safely when a laptop wakes from sleep. Main limit: tested via persistent CLI and concurrent subprocess tests, without an installed live OS scheduler or live LLM inference.

## Evidence

- Primary references: [Ollama local-only FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) and [Apple launchd Scheduled Jobs documentation](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/ScheduledJobs.html), reviewed 31 December 2026.
- Tested here: persistent CLI state, timezone-aware period keys and concurrent subprocess OS-lock tests. Not tested: no installed OS scheduler daemon or live model inference.


Running a local assistant on demand is easy. Running it **on a schedule**—every Sunday at 19:00 while your laptop might be asleep, on battery, or already busy—exposes problems that never appear in a manual demo.

A safe scheduled routine **prepares a draft for human review and stops**. It never sends emails, pays bills, overwrites an approved file, or silently falls back to an unapproved cloud API when your local model is unavailable. A model is optional; the structured list of deadlines remains the source of truth.

## 1. How do you schedule a local AI agent safely with cron or launchd?

Before touching cron or launchd, design the runner around these failure modes:

1. **Overlapping runs:** a slow local model takes longer than expected and the next trigger fires before the first finishes. Do not assume a lock has expired merely because it is old.
2. **Duplicate triggers after sleep:** a laptop wakes on Monday and replays the missed Sunday job, or you test the script manually after it already ran. Without **idempotency**, it creates duplicate drafts or overwrites your edits.
3. **Late-night alert spam:** a missed job catches up at 23:30. The draft should still be prepared, but a notification should not wake anyone.
4. **Offline or timed-out local model:** Ollama may be stopped or slow on battery. The deterministic briefing should still save with a clear degraded status rather than losing the week's deadlines.

## 2. Guarded local routine in plain Python

Download [routine_runner.py](https://digitalveil.co.uk/guides/23-routines-and-scheduling/routine_runner.py), [test_routine_runner.py](https://digitalveil.co.uk/guides/23-routines-and-scheduling/test_routine_runner.py), [items.example.json](https://digitalveil.co.uk/guides/23-routines-and-scheduling/items.example.json), [README.txt](https://digitalveil.co.uk/guides/23-routines-and-scheduling/README.txt) and [LICENSE.txt](https://digitalveil.co.uk/guides/23-routines-and-scheduling/LICENSE.txt) (MIT licence) into a practice folder.

The runner enforces operational safeguards outside the model:

- **Kernel-held lock:** Linux/macOS's `flock` locks a persistent file descriptor. Only one cooperating process holds the lock, regardless of how old the filename is. The operating system releases the lock if the holder exits, including a crash. We never delete the lock inode to recover it.
- **Per-slot idempotency:** the latest intended Sunday 19:00 in the configured IANA timezone (for example Europe/London) determines the ISO week in the filename. A Monday wake still belongs to Sunday's slot. The code stages complete JSON in the same folder, then uses a create-only hard link to publish it; an existing file is never replaced.
- **Local quiet hours (22:00–07:00):** the actual local time, not the scheduled slot, determines the `notify` eligibility flag. No notification is actually sent.
- **Graceful degradation:** the optional model may fail, but the deterministic items still save as a draft with a null model introduction and a `degraded:...` flag.
- **Dry-run and persistent JSONL log:** `--dry-run` reads and validates inputs, previews the destination and performs no writes or model calls. Completed and skipped invocations, plus runtime failures after the lock is acquired, are recorded in `runs.jsonl` using a separate short-held log lock. Early configuration errors are reported to stderr.

Keep the workspace private and on a normal local filesystem supporting advisory locks and hard links, not a shared network drive or synced folder. Do not delete either lock file while any runner may be active. If upgrading from the older example, stop the old scheduler and ensure any old process has exited first. A hard crash can leave a staging file or an incomplete log tail; examine them afterwards. A lock is not a backup or a guarantee against power loss. Native Windows is outside this example's tested platform scope.

## 3. Run the offline tests and demonstration

No GPU, API key or third-party package is needed:

```bash
python3 -m unittest -v test_routine_runner.py
python3 routine_runner.py --demo
```

The **disposable offline demonstration** has three outcomes, using fictional household items. The Monday replay shares the previous evening's intended Sunday slot:

```text
Sunday 19:00      -> completed (2026-W02, notify: true)
Monday 09:00      -> skipped_already_completed (2026-W02, notify: false)
Next Sunday 23:30 -> completed (2026-W03, notify: false,
                               model_status: degraded:RuntimeError)
```

Thirteen offline tests passed in a Linux/Python 3.12 environment. They check persistent CLI execution, input rejection, dry-run, timezone and summer-time behaviour, Monday catch-up, preservation of human edits, create-only publication, graceful degradation, two simultaneously started processes, recovery after killing a real lock holder (even an old still-held lock blocks a second process), and restrictions on optional local-model requests. These tests are evidence about the wrapper, not real model quality. We have not installed an actual cron job or tested a real Ollama model for this lesson.

## 4. Run a real persistent routine before scheduling

The sample JSON file contains fictional data. Copy it to a new local file and replace the entries with your own reviewed IDs, ISO dates (YYYY-MM-DD) and titles. The runner accepts a bounded list of already structured items; it does not fetch or interpret your inbox or filter dates for you. Update that input before the next run, and do not include secrets.

Choose a private practice workspace and the timezone in which Sunday 19:00 should occur. Here is a reproducible dry run followed by two real invocations:

```bash
cp items.example.json items.json
python3 routine_runner.py --items items.json --workspace ./weekly --timezone Europe/London --dry-run
python3 routine_runner.py --items items.json --workspace ./weekly --timezone Europe/London
python3 routine_runner.py --items items.json --workspace ./weekly --timezone Europe/London
ls weekly/drafts
cat weekly/runs.jsonl
```

Use a fresh folder for this rehearsal. The dry run reports a planned destination but creates no directory. The first real run saves a JSON file and appends a completed record; the second logs a duplicate skip. Manual invocations use the latest Sunday 19:00 slot. If the machine was off through multiple weeks, this example does not backfill every missed slot. It processes only the latest one. Keep the same timezone and one workspace per routine.

If you want optional model-generated wording, follow [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/) and set `OLLAMA_NO_CLOUD=1` on the Ollama **server process** before restarting it; verify its local-only configuration and installed non-cloud model tag. Setting this variable in the scheduled client alone does not configure an already-running server. Only then opt in with:

```bash
python3 routine_runner.py --items items.json --workspace ./weekly-model --timezone Europe/London --model qwen3.5:0.8b --confirm-local-ollama
```

The sample tag must already be installed. Use your exact installed local tag instead if needed. The example connects directly to numeric loopback on port 11434, rejects remote/cloud tags and never follows redirects or uses HTTP proxy environment variables. The confirmation flag records your acknowledgement, not independent proof of your server's configuration. The model can only return optional text; no tools or consequential actions are exposed. Keep the original structured items and review the introduction against them. No model is required.

## 5. Wire it to your operating system scheduler

Run the persistent CLI manually before adding a scheduler. Use an absolute Python executable and absolute input/output paths. For Linux/macOS cron, set the trigger to match the configured timezone: the example below assumes the machine's cron timezone is Europe/London. Adjust both if needed; don't assume the cron timezone is the same as the script's timezone.

```cron
0 19 * * 0 /usr/bin/python3 "/path/to/routine_runner.py" --items "/path/to/items.json" --workspace "/path/to/weekly" --timezone Europe/London >> "/path/to/cron.log" 2>&1
```

Create the parent folder for cron.log before scheduling and verify the selected interpreter actually has Python 3.9 or newer. This example deliberately schedules the deterministic version, without model access. A conventional cron job does not catch up automatically if the machine was sleeping; rerun the same persistent command manually when it wakes. On macOS, a user LaunchAgent with StartCalendarInterval (Sunday, hour 19, minute 0) can run a missed event after waking from sleep; use the same absolute arguments in ProgramArguments and scope it to a user account. See Apple's documentation below. The runner makes even an accidental duplicate safe for cooperating processes.

Remember that local inference consumes electricity and battery; do not schedule large models every few minutes on a laptop. If a run hangs, inspect or stop the actual process. Removing a lock file is not a safe way to stop it.

## 6. Monitor the run log and keep actions human-led

Check the persistent `runs.jsonl` and draft once a week:

- Repeated `skipped_locked` entries mean a process may still be working or hanging.
- Repeated `degraded:...` entries mean optional wording failed. Inspect the runtime and continue with the deterministic draft.
- A duplicate skip means an earlier draft already exists. The runner will not overwrite your edits.
- `external_actions_taken: false` is an invariant of this example; `notify` only indicates whether a reader could notify you. There is no notification sender.

Compare this routine with your manual process. Record minutes spent preparing and checking the briefing, missing or inaccurate items you corrected, quiet-hours failures, and whether you can still perform the task when automation is turned off. Keep the fallback and skill; don't add the model if it only creates extra review work.

**Next:** Continue to [Empirical red-teaming and adversarial testing](https://digitalveil.co.uk/guides/24-empirical-red-teaming/) to attack your own assistant with reproducible adversarial and benign control cases.

### References & licences

- Digital Veil example code ([routine_runner.py](https://digitalveil.co.uk/guides/23-routines-and-scheduling/routine_runner.py), [test_routine_runner.py](https://digitalveil.co.uk/guides/23-routines-and-scheduling/test_routine_runner.py)) is released under the [MIT licence](https://digitalveil.co.uk/guides/23-routines-and-scheduling/LICENSE.txt).
- [Ollama local-only mode FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features).
- [Apple launchd documentation](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/ScheduledJobs.html), `man 5 crontab` and `man 2 flock`.
