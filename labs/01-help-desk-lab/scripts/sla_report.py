#!/usr/bin/env python3
"""Summarize help-desk ticket SLA performance from a CSV export."""
import argparse, csv
from collections import Counter

TARGETS = {"P1": (15, 4), "P2": (60, 8), "P3": (240, 48), "P4": (1440, 120)}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file")
    args = parser.parse_args()
    with open(args.csv_file, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    print(f"Tickets: {len(rows)}")
    print("By priority:", dict(sorted(Counter(r["priority"] for r in rows).items())))
    print("By category:", dict(sorted(Counter(r["category"] for r in rows).items())))
    breaches = []
    for row in rows:
        response_target, resolution_target = TARGETS[row["priority"]]
        response = float(row["response_minutes"] or 0)
        resolution = row["resolution_hours"]
        if response > response_target or (resolution and float(resolution) > resolution_target):
            breaches.append(row["ticket_id"])
    print("SLA breaches:", ", ".join(breaches) if breaches else "none")

if __name__ == "__main__":
    main()
