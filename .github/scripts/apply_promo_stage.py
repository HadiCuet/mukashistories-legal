#!/usr/bin/env python3
"""Put the sale message that is due into promo.json. Usage: apply_promo_stage.py [auto|1|2|3|4]"""
import datetime as dt
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMO = ROOT / "promo.json"
STAGES = ROOT / ".github" / "promo"

# Switch times in UTC: message 2 after the price drop is live everywhere,
# message 3 before the price rise reaches any country.
SCHEDULE = [
    ("2026-11-29T00:00:00+00:00", "1-holiday-season.json"),
    ("2026-12-16T18:00:00+00:00", "2-year-end.json"),
    ("2027-01-01T08:00:00+00:00", "3-new-year.json"),
    ("2027-02-01T12:00:00+00:00", "4-off.json"),
]
LAST_RUN = "2027-02-15T00:00:00+00:00"


def stage(index):
    return json.loads((STAGES / SCHEDULE[index][1]).read_text(encoding="utf-8"))


def title(entry):
    return entry.get("reason", {}).get("default")


def when(text):
    return dt.datetime.fromisoformat(text)


def main():
    choice = sys.argv[1] if len(sys.argv) > 1 else "auto"
    promo = json.loads(PROMO.read_text(encoding="utf-8"))
    live = promo["lifetime"]

    if choice == "auto":
        now = when(os.environ["PROMO_NOW"]) if os.environ.get("PROMO_NOW") else dt.datetime.now(dt.timezone.utc)
        due = [i for i, (at, _) in enumerate(SCHEDULE) if now >= when(at)]
        if not due or now >= when(LAST_RUN):
            print("Outside the sale schedule.")
            return
        index = due[-1]
        # Only move forward from a message this schedule wrote, so hand edits are never overwritten.
        if not live["active"] or title(live) not in [title(stage(i)) for i in range(index)]:
            print("Nothing to change: already current, switched off, or edited by hand.")
            return
    else:
        index = int(choice) - 1

    updated = {**live, **stage(index)}
    if updated == live:
        print("Already up to date.")
        return
    promo["lifetime"] = updated
    PROMO.write_text(json.dumps(promo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Applied", SCHEDULE[index][1])


main()
