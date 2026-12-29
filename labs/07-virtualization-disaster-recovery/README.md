# Lab 07 — Virtualization & Disaster Recovery

**Status:** Reference run completed 2026-12-29 — personal host build pending (see `../../RUN-REPORT.md`)  
**Build anytime after Lab 02**; it hosts and protects the other labs.

## Objective

Run the lab estate on a production-style hypervisor (Hyper-V or VMware ESXi), manage the VM lifecycle properly, and prove disaster recovery with a 3-2-1 backup design using named tooling (Veeam Community Edition) and timed, checksum-verified restore tests against explicit RTO/RPO targets.

## Design

```mermaid
flowchart TB
    subgraph Host["Virtualization host (Hyper-V or ESXi)"]
        DC["DC01<br/>2 vCPU / 4 GB"]
        HD["HELPDESK01<br/>1 vCPU / 2 GB"]
        MON["MON01<br/>2 vCPU / 4 GB"]
        PFS["PFS-HQ<br/>1 vCPU / 1 GB"]
        WS["Clients<br/>2 vCPU / 4 GB"]
    end
    Host -->|"nightly backup"| Repo["Backup repository<br/>(separate disk/NAS)"]
    Repo -->|"weekly copy"| Offsite["Offsite / cloud copy<br/>(immutable where possible)"]
    Veeam["Veeam Community Edition<br/>jobs, retention, restore tests"] --> Host
    Veeam --> Repo
```

| Item | Value |
|---|---|
| Hypervisor | Hyper-V (Windows Server eval / Windows Pro) or VMware ESXi (free/eval — see below) |
| Backup tool | Veeam Backup & Replication Community Edition (free up to 10 workloads) |
| Strategy | 3 copies, 2 media, 1 offsite; one immutable/offline copy |
| RPO target | 24 h (nightly backups); 4 h stretch with intra-day job for DC01 |
| RTO target | Single VM restore < 1 h; full lab rebuild < 4 h |
| Retention | 14 daily restore points, 4 weekly, 3 monthly (GFS) |

**Snapshots are not backups.** Snapshots are short-lived rollback points on the same storage; backups are independent, retained, and restorable to different hardware. This lab proves the difference by deleting a VM and restoring it from backup.

## Free/eval paths (do this yourself)

- **Hyper-V:** free with Windows Server evaluation (180 days) or Windows 10/11 Pro/Enterprise. Best fit if your host already runs Windows.
- **VMware ESXi:** historically free for home labs; Broadcom has changed free licensing since the VMware acquisition, so check current terms before planning around it — a 60-day evaluation is the safe assumption.
- **Veeam Community Edition:** free for up to 10 workloads, supports Hyper-V and VMware. Register with a personal email to download.
- **Storage:** a second internal disk, USB drive (rotated offline), or a small NAS as the repository; a cloud object-storage bucket for the offsite copy if you want the full 3-2-1.

## Build runbook (personal host build)

1. Install the hypervisor; create virtual switches/networks matching the Lab 02/04 segments.
2. Recreate or import DC01, HELPDESK01, MON01, PFS-HQ, and one client. Record the inventory in [vm-inventory.csv](vm-inventory.csv) and check host capacity (vCPU/RAM overcommit ratios) before powering everything on.
3. Practice the lifecycle: provision from a template/sysprepped image, snapshot before a change, revert, clone, and decommission cleanly.
4. Install Veeam Community Edition on a management VM or workstation; add the hypervisor and a backup repository on separate storage.
5. Create backup jobs per [backup-policy.csv](backup-policy.csv): nightly, application-aware for DC01, GFS retention, backup copy to the offsite/offline target.
6. **Restore drill (the point of the lab):** delete or corrupt a test VM, restore it from backup, time it against the RTO target, and verify services (DNS, logon, ticket page) — not just that the VM boots.
7. File-level restore drill: delete a file inside a VM, restore the single file, verify checksum/content.
8. Document results in a restore-test log: date, VM, restore point age (actual RPO), duration (actual RTO), verification steps, pass/fail.

## Validation checklist

- [ ] VM inventory and capacity plan recorded; no memory overcommit surprises
- [ ] Template-based provisioning demonstrated
- [ ] Snapshot taken, change made, revert proven (and snapshot deleted after)
- [ ] Nightly backup jobs succeed for all in-scope VMs
- [ ] Backup copy exists on a second medium, one copy offline/immutable
- [ ] Full VM restore drill meets RTO target with service verification
- [ ] File-level restore verified by checksum
- [ ] Restore-test log completed honestly, including failures

## Interview talking points

- Snapshots vs backups, and why running on snapshots is a performance and risk problem.
- 3-2-1 (and immutable copies) as ransomware defense, not just hardware-failure insurance.
- RTO/RPO as business decisions that drive backup frequency and storage spend.
- Application-aware backups for domain controllers and databases.
- Why an untested backup is a hope, not a recovery plan.

## Reference run

The reference run exercised capacity math, backup schedule/retention simulation, and a real file-level backup/restore drill with SHA-256 verification and timing. See `evidence/` and `../../RUN-REPORT.md`. It does not replace running a hypervisor and Veeam on your own host.
