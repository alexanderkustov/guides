# Customer card — facilitator only until discovery ends

Fictional company: Harbour Stays, eight small holiday rentals. All names, dates and records are invented. Play the owner; answer only questions the learner asks. Do not propose an architecture, reveal the other facts unprompted, invent details, or approve any actual action. Say "I don't know; we'd need to check" for missing facts.

Opening line: "Our turnover list is causing headaches. I think we need an AI chatbot to manage it. Staff are annoyed and I don't know where we're losing time."

Known answers, revealed one topic at a time:
- Current workflow: every morning a coordinator copies a booking export into a spreadsheet and sends a list to housekeeping. Booking updates arrive as repeat rows with a stable booking ID and increasing revision.
- User: coordinator prepares the list; housekeeping staff use it. The owner approves a pilot, not the agent.
- Failure: amendments can change checkout dates, cancelled stays remain in the export, replayed rows duplicate tasks, and two confirmed departures for a unit on the same day are ambiguous. Staff can get sent to the wrong unit.
- Source: CSV with booking_id, revision, unit, checkout_date (local property date), status (confirmed/cancelled). Higher revision supersedes lower. Exact repeated rows are duplicates. Conflicting rows at the highest revision are not resolvable automatically.
- Desired outcome: a daily reviewable list of uniquely confirmed departures for a chosen date. No cleaning task for cancelled or moved departures. If more than one confirmed booking claims the same unit/date, flag both rather than assign a clean.
- Baseline: no measured minutes or money available. Ask the coordinator to time current preparation and count wrong/missed tasks during a pilot.
- Permissions: read only this fictional export; return a preview. No guest contact, live booking integration, messages, payments, staff assignment or write-back. Real data needs consent and isolation.
- Approval: review a list against independently labelled examples; staff can say what to do with a review flag and how to fall back to the original spreadsheet. Owner confirms pilot and stop conditions.

After learner states a problem, compare with the facts. Ask for missing evidence rather than pretending discovery is complete. Once a proposed solution passes test cases and the learner explains it plainly, record only simulated acceptance; this is not a real customer testimonial.
