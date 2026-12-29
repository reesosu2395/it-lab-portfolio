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

---

## Addendum — Labs 06–08 reference run (2026-12-29)

Three labs were added after a market comparison identified the gaps
current systems administrator postings screen for: cloud/hybrid identity
(Azure, Entra ID, Microsoft 365, Intune), production virtualization
(VMware/Hyper-V), and named backup/DR tooling with restore testing.
They were reference-run the same day, under the same rules as labs
01–05: functional equivalents on the Muse VM, real tests, honest
labels, no tenant or hypervisor involved. Harness:
`reference-run/lab06_08.py`.

### Lab 06 — Hybrid Identity & Microsoft 365 — 7/7 checks passed

Identity-sync simulation seeded from Lab 05's `users.csv`: six users
provisioned to a simulated Entra ID with department groups, password
hash sync and leaver-disable propagation verified. A Conditional Access
evaluation engine mirroring `conditional-access-matrix.csv` decided six
test sign-ins correctly (allow compliant+MFA; block legacy auth; block
unknown device; challenge for MFA, admin portal, and medium sign-in
risk). Group-based licensing assigned Microsoft 365 to all synced
users; the break-glass account is unlicensed and CA-excluded by design.

Evidence: `labs/06-hybrid-identity-m365/evidence/01-identity-sync-licensing.png`,
`02-conditional-access.png`, `reference-run-output.txt`.

Still requires Rees's tenant: a real Microsoft 365 Developer Program or
trial tenant, Entra Cloud Sync/Connect against DC01, CA policies
enforced (report-only first), hybrid join, sign-in log evidence. The
lab README includes the exact free-tier setup path and tenant
requirements.

### Lab 07 — Virtualization & Disaster Recovery — 7/7 checks passed

Capacity math over `vm-inventory.csv` (6 VMs, 10 vCPU, 19 GB RAM,
188 GB thin disk): fits a 32 GB host with hypervisor headroom, vCPU
overcommit within 2:1 on 8 cores. GFS retention simulation over 90
days produced 21 restore points (14 daily + 4 weekly + 3 monthly).
The backup policy defines a 3-2-1 offsite/offline copy job and RPO/RTO
targets for every job. A real file-level drill archived three payload
files (tar.gz), deleted the source, restored it, and verified SHA-256
checksums on every file, timed well under the 1-hour RTO target.

Evidence: `labs/07-virtualization-disaster-recovery/evidence/01-capacity-backup-policy.png`,
`02-restore-drill.png`, `reference-run-output.txt`.

Still requires Rees's host: Hyper-V or ESXi, VM template/lifecycle
practice, Veeam Community Edition jobs to separate storage, and a
full-VM restore drill with service verification. Free/eval paths are
documented in the lab README (note: Broadcom-era ESXi free licensing
has changed — check current terms).

### Lab 08 — Endpoint Management & Patching — 7/7 checks passed

The lab's own `Test-DeviceCompliance.py` evaluated a five-device
inventory and flagged exactly the three planted violations (BitLocker
off, OS build below 23H2, firewall off + Defender unhealthy); the two
clean devices passed, and the worst device would be blocked by Lab
06's CA03 policy. A staged update-ring simulation over a 200-device
fleet halted correctly at the pilot ring (2/10 failures = 20% vs a 10%
halt threshold), protecting Broad/Production, with deferrals
increasing by stage. App deployment targeting verified required vs
group-scoped assignment.

Evidence: `labs/08-endpoint-management-patching/evidence/01-device-compliance.png`,
`02-update-rings.png`, `reference-run-output.txt`.

Still requires Rees's tenant: Intune enrollment of a real Windows VM
in the Lab 06 dev/trial tenant, compliance flip/recovery, CA block
proof, update ring and app install status, co-management plan.

### Updated totals

Labs 06–08: 21 automated checks, 21 passed, 6 screenshots.
Portfolio total: **68/68 checks, 16 screenshots**, raw output for
every lab. Status wording is unchanged in spirit: reference-run
verified, personal VM/tenant/host builds pending, nothing marked
simply "Completed."

## Addendum — Labs 09–11 reference run (2026-12-29)

Three Tier-1 labs were added the same day, targeting the next screening
keywords: Azure infrastructure (AZ-104 aligned), Ansible automation/
configuration management, and Linux systems administration. Same rules:
functional equivalents, real tests, honest labels. Harness:
`reference-run/lab09_11.py`.

### Lab 09 — Azure Infrastructure — 7/7 checks passed

CIDR plan validated (four /24 subnets inside 10.20.0.0/16, no overlaps).
NSG evaluation engine mirroring `nsg-rules.csv` decided 6/6 flows
correctly (public 443 allowed; data tier denied from Internet and web
tier; management only from admin IP). RBAC logic verified Reader and
VM Contributor boundaries. Azure Policy evaluation flagged exactly the
planted noncompliant resource (wrong region, missing tags, public IP
on data tier, no backup). Cost estimate totals $42.25/month with
auto-shutdown discipline, under the $50 guardrail. The lab's own
`Test-AzureDesign.py` exits 0.

Still requires Rees's Azure free account: real VNet/NSG/VM deployment,
Azure Backup restore, Monitor alert firing, Policy enforcement, cost
review, and clean resource-group deletion — exact cost-safe steps in
the lab README.

### Lab 10 — Automation & Configuration Management — 7/7 checks passed

**Real Ansible** (ansible-core 2.21.7, pip-installed for the run)
executed `playbooks/lab-baseline.yml` against localhost in a sandbox
directory: check mode predicted changes without applying them, first
apply converged state (changed=5), **second apply reported changed=0
— idempotency proven**. Deployed artifacts (banner, SSH hardening
fragment, user manifest, home directories) verified. Ansible Vault
encrypt/decrypt round-trip with a throwaway secret (deleted after).
Example inventory parses with linux/windows/web/db groups.

Still requires Rees's host: control node targeting real lab VMs over
SSH/WinRM, user provisioning against real accounts, hardening/patching
task lists, DSC comparison on a Windows target.

### Lab 11 — Linux Systems Administration — 8/8 checks passed

Run on this Ubuntu VM, sandbox-only, no system config changed:
systemd unit-file validation (`systemctl is-system-running` reported
running), log analysis locating 7 planted failed logins and the
service-failure lines, the lab's `audit-linux.sh` distinguishing weak
vs hardened sshd_config and reporting UID-0 accounts, a
world-writable-file permission audit, and `lab-backup.sh` executed
five times with rotation correctly retaining 3 archives, latest
archive verified readable.

Still requires Rees's host: Rocky/Alma/Ubuntu VM build — custom
service + timer, SSH key-only enforcement, sudoers drop-in, LVM
create/extend, patching with reboot decision.

### Updated totals

Labs 09–11: 22 automated checks, 22 passed, 6 screenshots.
Portfolio total: **90/90 checks, 22 screenshots** across eleven labs.
Status wording unchanged: reference-run verified, personal
VM/tenant/host/Azure builds pending, nothing marked simply "Completed."
