# Reference-run harness

These Python-stdlib scripts produced the evidence in each lab's `evidence/`
folder during the 2026-12-29 reference run (see `../RUN-REPORT.md`).
They run real protocol/service equivalents on loopback — they are not
pfSense, Windows Server, osTicket, or Zabbix, and they do not replace
building the labs on a personal Linux host.

Run order: `lab02_05.py`, `lab01.py`, `lab04.py`, `lab03.py`.
Requires Python 3.12 + Pillow, `dig`, `curl`, and `openssl`.
