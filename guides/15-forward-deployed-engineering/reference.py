"""Reference solution for the fictional discovery drill. Python 3.10+, stdlib only."""
import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

FIELDS = {"booking_id","revision","unit","checkout_date","status"}
ROOT = Path(__file__).resolve().parent

def parse_rows(rows):
    out=[]
    for i,row in enumerate(rows,2):
        try:
            if set(row)!=FIELDS or any(not isinstance(row[x],str) or not row[x].strip() for x in FIELDS):
                raise ValueError("missing or unexpected field")
            revision=int(row["revision"])
            day=date.fromisoformat(row["checkout_date"])
            if revision<1 or row["checkout_date"]!=day.isoformat() or row["status"] not in {"confirmed","cancelled"}:
                raise ValueError("invalid revision, date or status")
            out.append((row["booking_id"].strip(),revision,row["unit"].strip(),day.isoformat(),row["status"]))
        except (ValueError, TypeError, KeyError) as exc:
            raise ValueError(f"Row {i}: {exc}; no preview produced") from exc
    return out

def preview(rows, as_of):
    if date.fromisoformat(as_of).isoformat()!=as_of:
        raise ValueError("Use an ISO date YYYY-MM-DD")
    revisions=defaultdict(list)
    for entry in parse_rows(rows): revisions[entry[0]].append(entry)
    bookings=defaultdict(list)
    review=[]
    blocked_units=set()
    for booking, history in sorted(revisions.items()):
        latest=max(x[1] for x in history)
        records={x for x in history if x[1]==latest}
        if len(records)!=1:
            review.append({"reason":"conflicting_latest_revision","booking_ids":[booking]})
            # Withhold other tasks for any units claimed by a conflicting
            # latest record on this date; they may be the same departure.
            blocked_units.update(x[2] for x in records if x[3]==as_of)
            continue
        _, _, unit, checkout, status=next(iter(records))
        if checkout==as_of and status=="confirmed":
            bookings[unit].append(booking)
    tasks=[]
    for unit, ids in sorted(bookings.items()):
        if len(ids)>1:
            review.append({"reason":"same_unit_collision","unit":unit,"booking_ids":sorted(ids)})
        elif unit in blocked_units:
            review.append({"reason":"unit_has_unresolved_revision","unit":unit,"booking_ids":ids})
        else:
            tasks.append({"unit":unit,"booking_id":ids[0]})
    return {"date":as_of,"tasks":tasks,"review":review}

def read_csv(path):
    with open(path,encoding="utf-8",newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames is None or set(reader.fieldnames)!=FIELDS or len(reader.fieldnames)!=len(FIELDS):
            raise ValueError("Unexpected CSV headers; no preview produced")
        return list(reader)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=ROOT/"bookings.csv")
    p.add_argument("--date",default="2027-01-04")
    args=p.parse_args()
    try: print(json.dumps(preview(read_csv(args.input),args.date),indent=2))
    except (OSError, ValueError) as exc: p.error(str(exc))

if __name__=="__main__": main()
