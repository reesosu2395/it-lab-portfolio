# IT Lab Portfolio — Rees Nelson

Eleven connected, virtual IT labs that build one environment in stages: a small-business network, an Active Directory domain, a working help desk, an enterprise network with controlled troubleshooting faults, and monitoring that catches failures before users report them — then extended into hybrid identity/Microsoft 365, virtualization/disaster recovery, and endpoint management/patching, and finally Azure infrastructure, Ansible automation/configuration management, and Linux systems administration — the areas current systems administrator postings screen for hardest.

> **Status:** Reference run completed 2026-12-29 — personal VM/tenant build pending. Each lab was executed as a functional equivalent on a cloud VM (90/90 automated checks passed across all eleven labs, screenshot evidence in each lab's `evidence/` folder; see [RUN-REPORT.md](RUN-REPORT.md)). The pfSense/Windows Server build on a personal Linux host and the Entra ID/Intune build in a personal dev tenant are still to come — labs are not marked complete until that validation passes.

## The labs

| # | Lab | What it proves | Status |
|---|---|---|---|
| 01 | [Help Desk Lab](labs/01-help-desk-lab/README.md) | Ticket triage, account support, SLA practice, knowledge-base writing | Reference run completed — personal VM build pending |
| 02 | [Small Business Network](labs/02-small-business-network/README.md) | pfSense routing, DHCP, DNS, segmentation, firewall basics | Reference run completed — personal VM build pending |
| 03 | [Network Monitoring](labs/03-network-monitoring/README.md) | Zabbix, SNMP, agents, dashboards, tested alerts | Reference run completed — personal VM build pending |
| 04 | [Network Troubleshooting + Enterprise Networking](labs/04-troubleshooting-enterprise-networking/README.md) | VLAN-style segmentation, branch VPN, least-privilege rules, fault diagnosis | Reference run completed — personal VM build pending |
| 05 | [Active Directory / Identity](labs/05-active-directory-identity/README.md) | Domain services, OUs, groups, GPOs, DNS, account lifecycle | Reference run completed — personal VM build pending |
| 06 | [Hybrid Identity & Microsoft 365](labs/06-hybrid-identity-m365/README.md) | Entra ID sync, Conditional Access, MFA, M365 licensing/lifecycle | Reference run completed — personal tenant build pending |
| 07 | [Virtualization & Disaster Recovery](labs/07-virtualization-disaster-recovery/README.md) | Hyper-V/ESXi, VM lifecycle, Veeam 3-2-1 backups, restore drills | Reference run completed — personal host build pending |
| 08 | [Endpoint Management & Patching](labs/08-endpoint-management-patching/README.md) | Intune enrollment, compliance, update rings, app deployment, co-management | Reference run completed — personal tenant build pending |
| 09 | [Azure Infrastructure](labs/09-azure-infrastructure/README.md) | VNets/NSGs, Azure VMs, Backup, Monitor, RBAC, Policy, cost budgets (AZ-104 aligned) | Reference run completed — personal Azure build pending |
| 10 | [Automation & Configuration Management](labs/10-automation-configuration-management/README.md) | Ansible playbooks, idempotency, check mode, Vault, inventory design, DSC concepts | Reference run completed — personal host build pending |
| 11 | [Linux Systems Administration](labs/11-linux-systems-administration/README.md) | systemd, journald, SSH hardening, users/sudo, patching, LVM, shell scripting | Reference run completed — personal host build pending |

## Recommended build order

The folders keep the portfolio order above. Build them in dependency order:

**02 Small Business Network → 05 Active Directory → 01 Help Desk → 04 Enterprise + Troubleshooting → 03 Monitoring → 06 Hybrid Identity/M365 → 08 Endpoint Management → 07 Virtualization/DR → 09 Azure → 11 Linux Admin → 10 Automation** (07 can move earlier — it hosts and protects the rest; 10 automates everything before it)

## Shared lab design

```mermaid
flowchart TB
    Internet --> PFS["pfSense HQ<br/>router / firewall / DHCP"]
    PFS --> Office["Office VLAN 10<br/>192.168.10.0/24"]
    PFS --> Sales["Sales VLAN 20<br/>192.168.20.0/24"]
    PFS --> Finance["Finance VLAN 30<br/>192.168.30.0/24"]
    PFS --> HR["HR VLAN 40<br/>192.168.40.0/24"]
    PFS <-->|"site-to-site VPN"| Branch["Branch<br/>10.10.0.0/24"]
    Office --> DC["DC01<br/>192.168.10.10<br/>AD + DNS"]
    Office --> HD["HELPDESK01<br/>192.168.10.20<br/>osTicket"]
    Office --> MON["MON01<br/>192.168.10.30<br/>Zabbix"]
```

Full addressing is in [shared/ip-plan.csv](shared/ip-plan.csv). The monitoring server uses `.30` so it does not collide with the help-desk server at `.20`.

## Skills demonstrated

- Windows Server, Active Directory, Group Policy, DNS, DHCP
- pfSense routing, segmentation, firewall policy, site-to-site VPN
- Help-desk intake, prioritization, escalation, documentation, and KB writing
- Systematic troubleshooting across physical, addressing, routing, DNS, DHCP, firewall, and identity layers
- Zabbix monitoring, SNMP, agents, triggers, dashboards, and incident response
- Microsoft Entra ID hybrid identity, Conditional Access, MFA, Microsoft 365 licensing and lifecycle
- Hyper-V/VMware virtualization, VM lifecycle, Veeam backup design, 3-2-1 strategy, RTO/RPO restore testing
- Microsoft Intune enrollment, compliance policies, configuration profiles, staged update rings, co-management
- Microsoft Azure infrastructure: VNets/NSGs, VM lifecycle, Azure Backup/Monitor, RBAC, Azure Policy, cost management (AZ-104 aligned)
- Ansible automation and configuration management: idempotent playbooks, check mode/diff, Vault, inventory design; PowerShell DSC concepts
- Linux systems administration: systemd services/timers, journald analysis, SSH hardening, users/sudo, patching, LVM, shell scripting
- PowerShell, Bash, and Python automation for repeatable setup and validation

## Host

Designed for a Linux host running KVM/QEMU + virt-manager. It also adapts to VirtualBox or VMware Workstation by recreating the same isolated networks.

| Host RAM | Practical approach |
|---|---|
| 8 GB | Run pfSense plus one or two VMs at a time |
| 16 GB | Run the core network, DC, help desk, monitoring, and clients together |
| 32 GB | Run the full enterprise version, including branch and optional second DC |

Budget roughly 140 GB of thin-provisioned disk for the full set.

## Evidence standard

Every lab has an `evidence/` folder. Add:

1. A diagram or screenshot of the finished configuration.
2. Command output proving the validation tests passed.
3. One short write-up: what was built, what broke, how it was diagnosed, and what would be done differently.
4. No passwords, product keys, public IP addresses, or personal data.

See [docs/evidence-guide.md](docs/evidence-guide.md).

## Safety

This is an isolated home-lab design. Use evaluation/trial software only under its license terms, keep lab networks isolated from production systems, and never reuse real passwords in scripts or screenshots.
