# Reference-run harness

These Python-stdlib scripts produced the evidence in each lab's `evidence/`
folder during the 2026-12-29 reference run (see `../RUN-REPORT.md`).
They run real protocol/service equivalents on loopback — they are not
pfSense, Windows Server, osTicket, or Zabbix, and they do not replace
building the labs on a personal Linux host.

Run order: `lab02_05.py`, `lab01.py`, `lab04.py`, `lab03.py`.
Requires Python 3.12 + Pillow, `dig`, `curl`, and `openssl`.

Addendum (2026-12-29): `lab06_08.py` covers labs 06–08 (hybrid
identity/M365, virtualization/DR, endpoint management) — identity sync
and Conditional Access evaluation, capacity/retention math plus a real
backup/restore drill, and compliance/update-ring/app-targeting logic.
Same honesty rules: equivalents, not a real tenant or hypervisor.

Addendum 2 (2026-12-29): `lab09_11.py` covers labs 09–11 (Azure
design logic, real Ansible idempotency against localhost, Linux admin
audits/scripts in sandbox dirs). Requires `ansible-core` for Lab 10
(`pip install ansible-core`). Same honesty rules: equivalents and
sandbox runs, not a real Azure subscription or production fleet.
