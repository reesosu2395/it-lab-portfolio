# Lab 04 — Network Troubleshooting + Enterprise Networking

**Status:** Reference run completed 2026-12-29 — personal VM build pending (see `../../RUN-REPORT.md`)  
**Build fourth.** This lab scales the small-business network into a segmented multi-site design, then uses controlled faults to prove systematic diagnosis.

## Part A — Enterprise network

### Objective

Add Finance and HR segments, a branch office, a site-to-site VPN, and least-privilege firewall policy while preserving the existing Office/Sales addressing and domain.

### Design

| Segment | VLAN label | Subnet | Gateway | Purpose |
|---|---:|---|---|---|
| Office | 10 | 192.168.10.0/24 | 192.168.10.1 | Core servers/domain |
| Sales | 20 | 192.168.20.0/24 | 192.168.20.1 | Sales clients |
| Finance | 30 | 192.168.30.0/24 | 192.168.30.1 | Restricted department |
| HR | 40 | 192.168.40.0/24 | 192.168.40.1 | Restricted department |
| Branch | — | 10.10.0.0/24 | 10.10.0.1 | Branch office |
| WAN transit | — | 172.16.0.0/30 | HQ .1 / Branch .2 | Simulated ISP link |

In KVM, each segment can begin as an isolated virtual network with pfSense routing between them. The routing/firewall behavior matches the design; real 802.1Q tagging through Open vSwitch or a managed switch is the stretch goal and should be labeled as such.

```mermaid
flowchart TB
    HQ["PFS-HQ"] --> Office["Office VLAN 10"]
    HQ --> Sales["Sales VLAN 20"]
    HQ --> Finance["Finance VLAN 30"]
    HQ --> HR["HR VLAN 40"]
    HQ <-->|"IPsec or WireGuard VPN<br/>over 172.16.0.0/30"| BranchFW["PFS-BRANCH"]
    BranchFW --> Branch["Branch 10.10.0.0/24"]
    Office --> DC["DC01<br/>AD + DNS"]
```

### Build runbook

1. Snapshot pfSense and DC01 before changing the working lab.
2. Create isolated networks for Finance, HR, branch LAN, and WAN transit.
3. Add Finance/HR interfaces to PFS-HQ at `.1`, enable DHCP `.100–.199`, and point DNS to DC01.
4. Create PFS-BRANCH with WAN `172.16.0.2/30` and LAN `10.10.0.1/24`. Give PFS-HQ `172.16.0.1/30` on the transit network.
5. Enable branch DHCP `.100–.199` with DNS `192.168.10.10`.
6. Build an IPsec or WireGuard site-to-site tunnel. Document the choice, encryption, and why it fits the lab.
7. Apply the least-privilege policy in [firewall-matrix.csv](firewall-matrix.csv). Default to deny between departments; explicitly allow only required services.
8. Prove allowed and denied paths. A denied Sales → Finance test is as important as a successful Branch → DC01 DNS test.
9. Test tunnel failure: branch internet behavior, DNS failure mode, alerting, and recovery.
10. Optional stretch goals: second domain controller, redundant gateway design, real 802.1Q tagging, and config backup/restore.

## Part B — Controlled troubleshooting

### Method

1. **Define the symptom:** who is affected, what fails, and what still works?
2. **Capture the baseline:** addressing, gateway, DNS, route, and successful tests.
3. **Test layer by layer:** link → IP/DHCP → gateway → routing → DNS → firewall → application/identity.
4. **Change one thing at a time.**
5. **Verify the original symptom is gone.**
6. **Document root cause and prevention.**

### Fault deck

Work the 12 cases in [fault-deck.csv](fault-deck.csv). Snapshot before each fault, plant one fault only, diagnose without reading the cause column, and finish with the baseline green again.

Use [case-template.md](case-template.md) for each write-up. Save baseline output with:

```bash
bash scripts/network-baseline.sh > evidence/baseline-linux.txt
```

```powershell
powershell -ExecutionPolicy Bypass -File scripts\network-baseline.ps1 |
  Tee-Object evidence\baseline-windows.txt
```

## Validation checklist

- [ ] Finance and HR clients receive correct DHCP/DNS settings
- [ ] Required department-to-server access works
- [ ] Sales → Finance and Sales → HR denied paths are proven
- [ ] Branch client reaches DC01 DNS through the VPN
- [ ] Tunnel-down behavior and recovery documented
- [ ] Firewall matrix matches the implemented rules
- [ ] Baseline evidence captured before fault injection
- [ ] At least 8 of 12 fault cases completed with full case notes
- [ ] Every completed case ends with the baseline restored

## Interview talking points

- Segmentation limits lateral movement and accidental access.
- A firewall rule should name source, destination, service, business reason, and owner.
- Branch DNS through HQ is simple but creates a dependency; a local DC/DNS replica is the production trade-off.
- Troubleshooting is evidence elimination, not random rebooting or changing several settings at once.
