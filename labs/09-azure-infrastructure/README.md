# Lab 09 — Azure Infrastructure (AZ-104 Aligned)

**Status:** Reference run completed 2026-12-29 — personal Azure build pending (see `../../RUN-REPORT.md`)  
**Build after Lab 06.** This is the cloud-infrastructure lab current systems administrator postings screen for, mapped to the AZ-104 Azure Administrator objectives so the build doubles as exam preparation.

## Objective

Design and operate a small Azure footprint the way a systems administrator would: resource groups and tagging, a segmented VNet with NSGs, VMs with availability and auto-shutdown, Azure Backup, Azure Monitor alerts, RBAC least privilege, Azure Policy guardrails, and cost budgets that make a surprise bill impossible.

## Design

```mermaid
flowchart TB
    subgraph RG["Resource group rg-lab (tagged: env=lab, owner=rees, cost-center=training)"]
        subgraph VNet["VNet vnet-lab 10.20.0.0/16"]
            Web["snet-web 10.20.1.0/24<br/>NSG: 443 from Internet"]
            App["snet-app 10.20.2.0/24<br/>NSG: app port from snet-web only"]
            Data["snet-data 10.20.3.0/24<br/>NSG: SQL from snet-app only"]
            Mgmt["snet-mgmt 10.20.4.0/24<br/>NSG: SSH/RDP from admin IP only"]
        end
        VM["VMs (B-series, auto-shutdown 19:00)"]
        RSV["Recovery Services vault<br/>daily backup, 14-day retention"]
        MON["Azure Monitor<br/>CPU / disk / heartbeat alerts"]
        POL["Azure Policy<br/>allowed locations, require tags,<br/>deny public IP on data tier"]
    end
    Internet --> Web --> App --> Data
    Mgmt --> VM
    VM --> RSV
    VM --> MON
```

| Item | Value |
|---|---|
| Resource group | `rg-lab`, tags `env=lab`, `owner`, `cost-center=training` on everything |
| VNet | `vnet-lab` 10.20.0.0/16, four /24 subnets (web/app/data/mgmt) |
| NSGs | One per subnet, least-privilege rules in [nsg-rules.csv](nsg-rules.csv) |
| VMs | B2s-class burstable, managed disks, auto-shutdown, availability set/zone awareness |
| Backup | Recovery Services vault, daily policy, soft delete on, restore drill |
| Monitoring | Azure Monitor metric alerts (CPU > 80%, disk, VM heartbeat) + action group |
| Governance | RBAC per [rbac-matrix.csv](rbac-matrix.csv), Azure Policy per [policy-matrix.csv](policy-matrix.csv) |
| Cost safety | Budget with 50/80/100% alerts, auto-shutdown, delete resource group at lab end |

## Free-tier path (do this yourself — cost-safe)

1. Create an **Azure free account** (azure.microsoft.com/free): typically $200 credit for 30 days plus 12 months of free-tier services. A card is required for identity verification; free accounts do not auto-convert to paid billing — but set the guardrails below anyway.
2. Immediately create a **budget** (Cost Management → Budgets) at a small amount with alerts at 50/80/100%, and enable **auto-shutdown** on every VM you create.
3. Prefer free-tier/B-series sizes, Standard HDD or small managed disks, and one region. Deallocate VMs when not practicing — deallocated VMs stop compute charges.
4. At the end of each practice block, either deallocate everything or delete `rg-lab` entirely and rebuild from your notes/ARM/Bicep export. Rebuilding is itself AZ-104 practice.
5. Never put production data, real credentials, or a custom domain you depend on in the lab subscription.

## Build runbook (personal Azure build)

1. Create `rg-lab` with tags; assign yourself Owner at resource-group scope only for the lab, and create a second test identity with Reader to prove RBAC boundaries.
2. Create `vnet-lab` and the four subnets; attach NSGs with the rules in [nsg-rules.csv](nsg-rules.csv). Prove: web tier reachable on 443, data tier unreachable from Internet and from web tier, management ports only from your admin IP.
3. Deploy two small VMs (one Linux web, one Windows or Linux app) with managed disks, boot diagnostics, and auto-shutdown. Resize one VM and add a data disk to practice lifecycle operations.
4. Enable Azure Backup to a Recovery Services vault (daily, 14-day retention, soft delete). Run a file-level restore drill and time it.
5. Create Azure Monitor alerts for CPU, available memory/disk, and VM heartbeat; trigger one with a load test and confirm the action-group notification.
6. Assign the Azure Policies in [policy-matrix.csv](policy-matrix.csv) (audit first, then deny where safe); create a noncompliant test resource and watch it get flagged/blocked.
7. Review Cost Management: cost by resource group/tag, budget alerts, and the cost estimate in [cost-estimate.csv](cost-estimate.csv) vs actuals.
8. Export the resource group as an ARM template/Bicep for reproducibility, then delete `rg-lab` and confirm zero remaining resources.

## AZ-104 objective mapping

| AZ-104 domain | Where this lab covers it |
|---|---|
| Manage Azure identities and governance | RBAC matrix, Azure Policy, tags, budgets/cost management |
| Implement and manage storage | Managed disks, Recovery Services vault, Azure Backup restore |
| Deploy and manage Azure compute resources | VM lifecycle, resize, auto-shutdown, availability concepts |
| Implement and manage virtual networking | VNet/subnets, NSGs, segmentation, admin-access restriction |
| Monitor and maintain Azure resources | Azure Monitor alerts, action groups, backup monitoring |

## Validation checklist

- [ ] Budget alerts configured before first VM is created
- [ ] NSG allow/deny paths proven from Internet, web, app, and mgmt sources
- [ ] VM resize, disk add, auto-shutdown, and deallocate all practiced
- [ ] Backup completed and a timed restore verified
- [ ] Monitor alert fired by a real load test and notification received
- [ ] Policy flagged/blocked a deliberately noncompliant resource
- [ ] Reader identity proven unable to modify resources
- [ ] Cost reviewed by tag; resource group deleted cleanly at the end

## Interview talking points

- NSGs are stateful and evaluated by priority — lowest number wins, first match decides.
- RBAC is additive with no explicit deny (outside Deny assignments); scope inheritance is why resource-group-level assignments need care.
- Azure Policy governs *what can exist*; RBAC governs *who can act*. They solve different problems.
- Cost control is an operations discipline: budgets, auto-shutdown, right-sizing, and deleting lab resources are part of the job, not an afterthought.
