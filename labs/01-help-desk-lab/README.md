# Lab 01 — Help Desk Lab

**Status:** Reference run completed 2026-12-29 — personal VM build pending (see `../../RUN-REPORT.md`)  
**Build third**, after the network and Active Directory labs.

## Objective

Run a complete help-desk loop: intake, triage, troubleshooting, resolution, user verification, and a knowledge-base article another technician could reuse.

## Design

| Item | Value |
|---|---|
| Server | `HELPDESK01`, `192.168.10.20` |
| Platform | Ubuntu Server + osTicket (GLPI is an acceptable substitute) |
| DNS name | `helpdesk.lab.local` |
| Requesters | Fictional AD users from Lab 05 |
| Departments | Office, Sales |
| Help topics | Password & Accounts, Network, Hardware, Software, Email, Security |

## Build runbook

1. Create an Ubuntu Server VM on the Office segment with a static address of `192.168.10.20`, gateway `192.168.10.1`, and DNS `192.168.10.10`.
2. Install the web/database/PHP stack required by the current osTicket release and create a dedicated database and database user.
3. Complete the osTicket web installer, remove the setup directory, and restrict configuration-file permissions.
4. Create departments, help topics, SLA plans, and one agent account. Use a separate help-desk admin identity rather than a Domain Admin account for daily ticket work.
5. Add the DNS record `helpdesk.lab.local → 192.168.10.20` on DC01.
6. Create requester accounts matching the fictional Lab 05 users.
7. Work the 12-ticket deck in [ticket-deck.csv](ticket-deck.csv). File each ticket in the user's vague wording first; do not put the root cause in the initial request.
8. For every ticket, record: impact, urgency, priority, tests performed, root cause, fix, verification with the requester, and follow-up prevention.
9. Turn the best resolutions into KB articles using [kb-template.md](kb-template.md).

## Priority and SLA model

| Priority | Example | First response | Resolution target |
|---|---|---:|---:|
| P1 | Multiple users cannot work / security incident | 15 min | 4 hours |
| P2 | One user blocked, no workaround | 1 hour | 8 hours |
| P3 | One user affected, workaround exists | 4 hours | 2 business days |
| P4 | Request or how-to question | 1 business day | 5 business days |

Impact and urgency set priority; the requester's volume does not.

## Troubleshooting method

**Identify → gather information → form a hypothesis → test one change → fix → verify with the user → document.**

## Included tools

- `ticket-deck.csv` — 12 realistic scenarios with hidden causes for practice.
- `sample-tickets.csv` — a small dataset for reporting practice.
- `scripts/sla_report.py` — summarizes ticket counts and SLA breaches from CSV.
- `kb-template.md` and two example KB articles.
- `onboarding-checklist.md` — new-hire provisioning checklist.

Run the report:

```bash
python3 scripts/sla_report.py sample-tickets.csv
```

## Validation checklist

- [ ] osTicket reachable by IP and by `helpdesk.lab.local`
- [ ] Setup directory removed and config permissions restricted
- [ ] Departments, topics, agent, requesters, and SLA plans configured
- [ ] All 12 tickets worked with root cause and verification recorded
- [ ] At least four KB articles published
- [ ] SLA report generated from exported ticket data
- [ ] Screenshots of queue, one resolved ticket, and one KB article in `evidence/`

## Interview talking points

- How impact and urgency differ.
- When to escalate: security risk, repeated failure, access beyond your rights, or SLA risk.
- Why verification with the requester is part of resolution, not an optional courtesy.
- How a good KB article reduces repeat tickets and onboarding time.
