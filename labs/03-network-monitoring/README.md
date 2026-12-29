# Lab 03 — Network Monitoring

**Status:** Reference run completed 2026-12-29 — personal VM build pending (see `../../RUN-REPORT.md`)  
**Build last**, so it watches the finished enterprise lab.

## Objective

Deploy Zabbix monitoring that answers three questions for every lab device: **Is it up? Is it healthy? Is it getting worse?** Alerts must be tested with deliberate failures, not merely configured.

## Design

| Item | Value |
|---|---|
| Server | `MON01`, `192.168.10.30` |
| Platform | Ubuntu/Debian + Zabbix server, frontend, database |
| Baseline check | ICMP every 60 seconds |
| Firewall data | SNMP from pfSense |
| Host data | Zabbix agents on DC01 and clients |
| Alerting | Dashboard + email or another test notification channel |

```mermaid
flowchart LR
    PFS["pfSense<br/>SNMP"] --> MON["MON01<br/>Zabbix<br/>192.168.10.30"]
    DC["DC01<br/>agent"] --> MON
    HD["HELPDESK01<br/>agent / HTTP"] --> MON
    Clients["Office / Sales / Branch clients<br/>ICMP + agent"] --> MON
    MON --> Dash["Dashboards"]
    MON --> Alerts["Triggers / alerts"]
```

## Build runbook

1. Create `MON01` on the Office segment: 2 vCPU, 4 GB RAM, 30 GB disk, static `192.168.10.30`, gateway `192.168.10.1`, DNS `192.168.10.10`.
2. Install a currently supported Zabbix release using its official package instructions for the chosen distro. Record the exact version installed.
3. Add every device from [monitored-hosts.csv](monitored-hosts.csv) with ICMP first. Do not add agents until the ping baseline is green.
4. Enable SNMP on pfSense with a lab-only community/credential. Restrict SNMP access to `MON01` where the platform allows it.
5. Install Zabbix agents on DC01, HELPDESK01, and representative clients. Point them to `192.168.10.30` and open only the required agent ports from MON01.
6. Build three dashboards: availability, pfSense interface traffic, and host health.
7. Configure the triggers in [alert-matrix.csv](alert-matrix.csv).
8. Test every alert deliberately and record trigger, investigation, fix, and recovery.
9. Export a 7-day availability report after the lab has run long enough to make the data meaningful.

## Included lightweight checker

`scripts/health_check.py` performs TCP reachability checks from a JSON inventory. It does not replace Zabbix; it is a quick validation tool and a small Python automation sample.

```bash
python3 scripts/health_check.py monitored-services.json
```

## Validation checklist

- [ ] All hosts green on ICMP before agents are added
- [ ] pfSense SNMP traffic graphs respond to real client traffic
- [ ] DC01 and clients report CPU, memory, disk, and uptime
- [ ] Help-desk web service monitored by HTTP/TCP check
- [ ] Deliberate host shutdown fires a host-down alert
- [ ] Deliberate disk/CPU threshold test fires and clears
- [ ] Recovery notifications received
- [ ] Availability dashboard/report and incident write-up in `evidence/`

## Production improvements

Use SNMPv3 where supported, TLS/PSK for agents, separate monitoring credentials, alert escalation/on-call routing, log aggregation, config backup monitoring, and retention sized to reporting requirements.
