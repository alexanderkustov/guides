"""Compute transparent monthly scenarios. No cloud credentials or network calls."""
import argparse
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "prices.json").read_text(), parse_float=Decimal)
D = Decimal


def estimate(plan, hours, fx=None, vat=None, extras=0):
    """extras is monthly pre-tax USD; compute hours include startup and idle."""
    hours = D(str(hours))
    fx = D(str(DATA["gbp_per_usd_assumption"] if fx is None else fx))
    vat = D(str(DATA["vat_assumption"] if vat is None else vat))
    extras = D(str(extras))
    month = D(DATA["month_hours"])
    if not all(v.is_finite() for v in (hours, fx, vat, extras)):
        raise ValueError("Use finite numbers.")
    if hours < 0 or hours > month or fx <= 0 or vat < 0 or extras < 0:
        raise ValueError("Hours must be 0–730; FX positive; VAT and extras nonnegative.")
    hourly = (D(str(plan["compute_usd_per_hour"])) +
              D(str(plan["ipv4_usd_per_hour"])) +
              D(str(plan["running_container_gb"])) *
              D(str(plan["container_usd_per_gb_month"])) / month)
    fixed = (D(str(plan["persistent_gb"])) *
             D(str(plan["persistent_usd_per_gb_month"])) + extras)
    gbp = (fixed + hours * hourly) * fx * (1 + vat)
    return {"gbp": gbp, "fixed_gbp": fixed * fx * (1 + vat),
            "hourly_gbp": hourly * fx * (1 + vat)}


def parity_hours(plan, subscription, fx=None, vat=None, extras=0):
    result = estimate(plan, 0, fx, vat, extras)
    budget = D(str(subscription)) - result["fixed_gbp"]
    if budget < 0:
        return None
    return budget / result["hourly_gbp"]


def money(value):
    return str(value.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--hours", type=D, nargs="+", default=[D(0), D(5), D(20), D(80), D(730)])
    p.add_argument("--fx", type=D, default=DATA["gbp_per_usd_assumption"], help="GBP per USD")
    p.add_argument("--vat", type=D, default=DATA["vat_assumption"], help="0.20 for 20% assumed VAT")
    p.add_argument("--extras-usd", type=D, default=D(0), help="Other monthly USD costs before VAT")
    args = p.parse_args()
    try:
        print("| Scenario | " + " | ".join(f"{h} h" for h in args.hours) + " | £20 spend parity |")
        print("|---|" + "---:|" * (len(args.hours) + 1))
        for plan in DATA["scenarios"].values():
            cells = [f"£{money(estimate(plan, h, args.fx, args.vat, args.extras_usd)['gbp'])}" for h in args.hours]
            parity = parity_hours(plan, 20, args.fx, args.vat, args.extras_usd)
            p_text = "Storage already exceeds £20" if parity is None else f"{money(parity)} h"
            print("| " + plan["label"] + " | " + " | ".join(cells) + " | " + p_text + " |")
    except ValueError as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
