#!/usr/bin/env python3
"""Evaluate a device inventory CSV against the lab compliance matrix."""
import argparse, csv, sys

def compliant(row):
    reasons = []
    if row["bitlocker"].lower() != "on": reasons.append("BitLocker off")
    if row["os_build"] < "22631": reasons.append("OS build below 23H2")
    if row["firewall"].lower() != "on": reasons.append("Firewall off")
    if row["defender"].lower() != "healthy": reasons.append("Defender unhealthy")
    return reasons

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inventory"); args = ap.parse_args()
    rows = list(csv.DictReader(open(args.inventory, newline="", encoding="utf-8")))
    bad = 0
    for r in rows:
        reasons = compliant(r)
        status = "COMPLIANT" if not reasons else "NONCOMPLIANT: " + "; ".join(reasons)
        bad += bool(reasons)
        print(f"{r['device']:<16} {status}")
    print(f"\n{len(rows)-bad}/{len(rows)} compliant")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
