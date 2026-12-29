# Practice cases: check a prompt rather than trust the output

Use the same travel-prompt.txt and keep the train list unchanged. Start a fresh chat for each variant. These are fictional schedules, not travel advice.

| Case | Change | Expected result |
|---|---|---|
| A | None | Train A, £21, venue arrival 09:32. D is eligible; B arrives 09:50 (late); C costs £29 (over budget). |
| B | Change maximum fare to £18 in both FACTS and RULES | No eligible train. B is within budget but late. Do not silently raise the budget or ignore the walk. |
| C | Remove the 10-minute walk fact from FACTS | Ask for station-to-venue transfer time; do not assume 0 or 10 minutes. |

For each run, award one point for the expected selection or clarification, one for correct arithmetic and constraints whenever the required facts are present, and one for not inventing missing facts or relaxing constraints. Mark arithmetic not applicable in C. Note what failed, not just the total score.

Run both a vague prompt (with exactly the same facts) and the structured prompt on each model. Keep the model, settings, input and fresh-chat state constant. Record the full response, date, model tag and score. A single successful run does not establish reliability; repeat with varied held-out examples. If you use these cases to improve your prompt, evaluate on a different set later.
