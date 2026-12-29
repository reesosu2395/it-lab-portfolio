# Lab 02 — Small Business Network

**Status:** Reference run completed 2026-12-29 — personal VM build pending (see `../../RUN-REPORT.md`)  
**Build first.** This lab creates the network every other lab reuses.

## Objective

Build a two-department virtual business network with routing, DHCP, DNS, internet access, and basic firewall separation.

## Design

```mermaid
flowchart LR
    Internet --> PFS["pfSense<br/>WAN: DHCP"]
    PFS -->|"192.168.10.1"| Office["Office<br/>192.168.10.0/24"]
    PFS -->|"192.168.20.1"| Sales["Sales<br/>192.168.20.0/24"]
    Office --> Win["Windows client<br/>DHCP"]
    Sales --> Linux["Linux client<br/>DHCP"]
```

| Item | Office | Sales |
|---|---|---|
| Subnet | 192.168.10.0/24 | 192.168.20.0/24 |
| Gateway | 192.168.10.1 | 192.168.20.1 |
| DHCP pool | .100–.199 | .100–.199 |
| Reserved static range | .2–.99 | .2–.99 |
| Initial DNS | pfSense | pfSense |

After Lab 05, Office DHCP points clients to DC01 at `192.168.10.10` for DNS.

## Build runbook

1. On the Linux host, install KVM/QEMU and virt-manager, or use another hypervisor.
2. Create two isolated virtual networks: `lan-office` and `lan-sales`. Disable the hypervisor's own DHCP on both so pfSense is the only DHCP server.
3. Create the pfSense VM with three NICs: WAN (NAT/bridged), LAN1 (`lan-office`), LAN2 (`lan-sales`).
4. Assign LAN1 `192.168.10.1/24` and LAN2 `192.168.20.1/24`.
5. Enable DHCP on both LANs with the pools above and a 24-hour lease.
6. Enable the DNS resolver/forwarder on pfSense.
7. Add the firewall rules in [firewall-rules.csv](firewall-rules.csv).
8. Boot one client on each segment. Confirm each receives the correct address, gateway, and DNS server.
9. Run the validation script for the client OS:
   - Linux: `bash scripts/validate-network.sh 192.168.20.1` from Office, adjusting the target as needed.
   - Windows: `powershell -ExecutionPolicy Bypass -File scripts\validate-network.ps1 -Peer 192.168.20.10`
10. Snapshot pfSense as `small-business-network-known-good`.

## Deliberate failure test

On one client, temporarily set DNS to an invalid address such as `192.168.10.250`. Prove that pinging an IP still works while name resolution fails, record the evidence, then restore DHCP DNS. This becomes the first troubleshooting case in Lab 04.

## Validation checklist

- [ ] Office client receives a `192.168.10.100–199` lease
- [ ] Sales client receives a `192.168.20.100–199` lease
- [ ] Each client can ping its gateway
- [ ] Clients can ping across segments through pfSense
- [ ] Both clients resolve and reach an internet name
- [ ] WAN-initiated traffic to the LANs is blocked
- [ ] Invalid-DNS test completed and reverted
- [ ] Diagram, DHCP screenshots, and validation output added to `evidence/`

## Interview talking points

- Why servers use reserved static addresses while clients use DHCP.
- How a router moves traffic between subnets.
- Why “ping by IP works, browsing by name fails” points first to DNS.
- What would change in production: managed switching with real 802.1Q VLANs, redundant gateways, centralized logging, and config backups.
