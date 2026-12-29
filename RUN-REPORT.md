# Reference Run Report — 2026-12-29

## What this is (and is not)

On 2026-12-29, Dash executed a **reference run** of all five labs on the
Muse VM (Ubuntu 24.04, 4 vCPU, ~7.8 GB RAM with under 1 GB available,
no `/dev/kvm`) at Rees's request, capturing screenshot evidence as it went.

This is **not** Rees's personal VM build. The original design (pfSense,
Windows Server domain controller, Windows clients, osTicket, Zabbix on
KVM) cannot run on this VM: there is no KVM device, and a timeboxed
attempt to install a container runtime (podman via apt, 240 s) did not
complete, so osTicket/MariaDB, Zabbix, and Samba AD containers were not
feasible within the memory available.

Instead, each lab was run as a **functional equivalent** built on Python
stdlib and system tools, exercising the same designs, data files, and
validation logic from this repo. Every result below came from actually
running the test; raw output is saved beside each screenshot. Screenshots
are terminal/dashboard captures rendered with Pillow from the real output
of the run (no headless browser was available), and each is labeled as a
reference run.

Sandbox constraints that shaped the run:

- UDP sends and ICMP are blocked, so DNS ran as real DNS-over-TCP
  (verified with `dig +tcp`), DHCP protocol payloads ran over TCP, and
  monitoring used TCP service checks instead of ping.
- No network-admin rights, so segments were loopback addresses
  (127.10.0.x / 127.20.0.x) standing in for 192.168.10.0/24 etc.
- External DNS was verified over DNS-over-HTTPS.

## Results by lab

### Lab 01 — Help Desk — 6/6 checks passed

Ran a real HTTP ticket application (stdlib `http.server` + sqlite) at the
help-desk address. All 12 tickets from `ticket-deck.csv` were filed in the
requesters' wording via the API, triaged by priority, resolved with root
cause and requester verification recorded, and 4 knowledge-base articles
were published. The repo's `sla_report.py` ran against the exported ticket
data: 12 tickets, no SLA breaches.

Evidence: `labs/01-help-desk-lab/evidence/01-ticket-workflow-sla.png`,
`02-ticket-queue.png`, `reference-run-output.txt`, `ticket-queue.txt`.

Still requires Rees's host: osTicket (or GLPI) on an Ubuntu VM, DNS record
on the real DC, tickets worked against domain-joined clients.

### Lab 02 — Small Business Network — 12/12 checks passed

Ran real DHCP and DNS protocol services on loopback. Office and Sales
clients completed DISCOVER/OFFER/REQUEST/ACK exchanges and received leases
in the correct .100–.199 pools with the correct gateway and DNS (DC01)
options. The DNS server answered A records for dc01/helpdesk/mon01,
NXDOMAIN for an unknown host, and the `_ldap._tcp` SRV record; an
independent `dig +tcp` client resolved through it, and external resolution
was verified via DoH. The firewall rule table was evaluated, including the
WAN-inbound block.

Evidence: `labs/02-small-business-network/evidence/01-dhcp-dns-validation.png`,
`02-ip-plan-topology.png`, `reference-run-output.txt`, `ip-plan-summary.txt`.

Still requires Rees's host: pfSense VM, isolated virtual networks, real
client VMs, cross-segment ping, invalid-DNS failure test on a client.

### Lab 03 — Network Monitoring — 5/5 checks passed

Ran a poller against four real local TCP services (DC, help desk,
monitoring frontend, branch client) for 16 one-second polls, collecting
host memory/disk/load from `/proc`. The repo's `health_check.py` reported
all services up. A deliberate branch outage was injected at t=6 s: the
host-down alert fired after two failed polls, recovery was detected on
restart, and availability math reflected the outage (branch 68.8%, core
services 100%).

Evidence: `labs/03-network-monitoring/evidence/01-monitoring-alert-recovery.png`,
`02-monitoring-dashboard.png`, `reference-run-output.txt`,
`availability-summary.txt`.

Still requires Rees's host: Zabbix server/agents, pfSense SNMP, dashboards,
7-day availability report.

### Lab 04 — Troubleshooting + Enterprise Networking — 14/14 checks passed

Evaluated the enterprise firewall matrix: department-to-DC access allowed,
Sales→Finance, Sales→HR, Finance→HR, HR→Finance, Branch→Finance, and
WAN→LAN all denied as designed. Built a real TLS tunnel (openssl-generated
certificate) from the branch side to HQ and resolved DC01 through it, then
reproduced the tunnel-down failure mode. Ran 8 of the 12 fault-deck cases
automatically (wrong DNS, DHCP down, duplicate-IP inventory check, segment
isolation, GPO scope, ICMP-blocked-but-service-up, tunnel-down DNS, wrong
gateway), each with planted fault, evidence, fix, and verification.

Evidence: `labs/04-troubleshooting-enterprise-networking/evidence/01-enterprise-policy-tunnel.png`,
`02-fault-injection.png`, `reference-run-output.txt`, `fault-deck-summary.txt`.

Still requires Rees's host: pfSense HQ + branch, VLAN segments,
IPsec/WireGuard site-to-site VPN, remaining 4 fault cases that need real
VMs/switching/firewall logs.

### Lab 05 — Active Directory / Identity — 10/10 checks passed

Ran a directory-service equivalent (sqlite) seeded from the repo's
`users.csv`: 6 OUs, 3 security groups, 6 users with department group
memberships. Passwords were PBKDF2-HMAC-SHA256 hashes of a throwaway
runtime secret (never written to disk or screenshots). Verified: correct
logon, lockout after 5 failed attempts, locked account rejecting the
correct password, help-desk unlock, disabled leaver account, new-hire
provisioning with forced password change, and drive-map GPO scope applying
to the Office user only. An LDIF export (no password hashes) was written
as evidence.

Evidence: `labs/05-active-directory-identity/evidence/01-directory-auth-lockout.png`,
`02-gpo-matrix.png`, `reference-run-output.txt`, `directory-export.ldif`,
`gpo-summary.txt`.

Still requires Rees's host: Windows Server DC promotion, domain join, real
Group Policy with `gpresult` proof, ADUC account management.

## Totals

47 automated checks, 47 passed. 10 screenshots (2 per lab), raw output
text for every lab, harness scripts preserved in `reference-run/` so the
run is reproducible.

## Status after this run

Each lab is now **reference-run verified**: the design, data, and
validation logic demonstrably work. The **personal VM build remains
pending** on Rees's Linux host, which is where pfSense, Windows Server,
osTicket, and Zabbix evidence should replace/augment these captures.
Nothing in this report should be read as claiming that build is done.
