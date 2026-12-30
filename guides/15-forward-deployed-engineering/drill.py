"""Offline customer role-play. No model or API is necessary."""
FACTS = {
 "1": ("How does your team do the work today?", "A coordinator copies each morning's booking export into a spreadsheet for housekeeping. Updates can arrive as repeated rows."),
 "2": ("Who uses the output and who approves changes?", "The coordinator prepares it, housekeeping uses it, and I approve any pilot."),
 "3": ("When does it go wrong? Give a concrete example.", "A moved checkout can stay on the old list; cancelled rows can appear, and repeat rows can duplicate a clean. Two departures for the same unit/date are ambiguous."),
 "4": ("What is the authoritative source and how are updates represented?", "A CSV includes booking ID, revision, unit, checkout date in local property time and status. Highest revision wins; exact duplicates are replays. Tied contradictory revisions need review."),
 "5": ("What should the output do in ordinary and ambiguous cases?", "One reviewable task per uniquely confirmed departure on the selected date. Exclude cancelled and moved stays. Flag contradictory latest revisions and same-unit collisions."),
 "6": ("What is the measured baseline or cost?", "We have no reliable time or cost numbers yet. A pilot must measure preparation time, missed departures, wrong tasks and human review time."),
 "7": ("What are you allowed to access or change?", "Read this fictional CSV and show a preview only. No bookings, messages, staff assignment, payments or write-back."),
 "8": ("How will staff and the owner accept or reject a pilot?", "Test against independently labelled examples, show staff how to handle review flags and fall back to the spreadsheet. I approve the pilot after that."),
}
def run():
    print("Owner: Our turnover list is causing headaches. I think we need an AI chatbot to manage it.")
    seen=set()
    while True:
        print("\nChoose a discovery question (submit a written hypothesis with 0):")
        for key,(question,_) in FACTS.items(): print(f"{key}. {question}")
        choice=input("> ").strip()
        if choice=="0":
            hypothesis=input("Your three-line problem statement: ").strip()
            if not hypothesis:
                print("Write a problem statement before debriefing.");continue
            print("\nDebrief: your statement is not automatically graded.")
            missed=[question for key,(question,_) in FACTS.items() if key not in seen]
            print("Unasked areas:", "; ".join(missed) if missed else "All eight topics covered.")
            print("Compare your statement against customer-card.md. Coverage is not proof of understanding.")
            return
        if choice in FACTS:
            seen.add(choice); print("Owner:",FACTS[choice][1])
        else: print("Choose 1–8 or 0.")
if __name__=="__main__":
    try: run()
    except (EOFError, KeyboardInterrupt): print("\nDrill ended; no data changed.")
