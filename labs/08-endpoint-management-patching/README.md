# Lab 08 — Endpoint Management & Patching

**Status:** Reference run completed 2026-12-29 — personal tenant build pending (see `../../RUN-REPORT.md`)  
**Build after Lab 06** (it uses the same tenant and identities).

## Objective

Manage endpoints the modern way with Microsoft Intune: enrollment, compliance policies, configuration profiles, staged Windows Update rings, and app deployment — and understand co-management with MECM/SCCM, which bridges the on-prem imaging world (already on Rees's resume) to cloud management.

## Design

```mermaid
flowchart TB
    Entra["Entra ID<br/>users / groups / devices"] --> Intune["Microsoft Intune"]
    Intune --> Enroll["Enrollment<br/>Autopilot / hybrid join / BYOD"]
    Intune --> Comp["Compliance policies<br/>encryption, OS, firewall, AV"]
    Intune --> Config["Configuration profiles<br/>security baseline, Wi-Fi, certs"]
    Intune --> Rings["Update rings<br/>Pilot 5% → Broad 25% → Production 100%"]
    Intune --> Apps["App deployment<br/>required vs available"]
    Comp --> CA["Conditional Access<br/>(Lab 06 CA03)"]
    MECM["MECM / SCCM<br/>(existing skill)"] <-->|"co-management<br/>workload slider"| Intune
```

| Item | Value |
|---|---|
| Tenant | Same dev/trial tenant as Lab 06 (Intune included in M365 E3/E5 dev licensing) |
| Devices | Lab Windows VM(s) + optionally a personal device as BYOD test |
| Compliance | BitLocker on, minimum OS build, firewall on, Defender healthy |
| Update rings | Pilot → Broad → Production with deferrals and failure halt (see [update-rings.csv](update-rings.csv)) |
| Apps | One required app (e.g. Company Portal), one available app, one Win32 package |

## Free/trial path

Intune is included in the Microsoft 365 Developer Program E5 tenant from Lab 06, or in M365 Business Premium / E3 trials. You need at least one Windows 10/11 VM (evaluation ISO) to enroll; a spare laptop or your Lab 05 workstation VM works. Do not enroll a work-managed device. If you test BYOD enrollment with a personal phone, understand what your tenant admin (you) can see and wipe, and remove it afterward.

## Build runbook (personal tenant build)

1. In the Intune admin center, set the MDM authority to Intune and configure automatic enrollment for your lab users.
2. Enroll the lab Windows VM (Entra join or hybrid join from Lab 06). Confirm the device object, ownership, and primary user.
3. Create the compliance policy in [compliance-matrix.csv](compliance-matrix.csv); assign to a pilot group. Deliberately make the VM noncompliant (e.g. pause Defender or set an old OS requirement) and watch the status flip; fix it and watch it recover.
4. Link compliance to Conditional Access (Lab 06 CA03) so a noncompliant device is blocked from M365 — prove it with a sign-in attempt.
5. Deploy a configuration profile (security baseline or a simple restriction) and verify it lands on the device.
6. Create the update rings in [update-rings.csv](update-rings.csv) with quality/feature deferrals and deadlines; assign pilot first.
7. Deploy one required app and one available app; verify install status reporting.
8. Co-management concepts: if you have MECM available, document the workload slider plan (compliance, updates, apps) even if you only simulate the decision; otherwise write the migration plan as the deliverable.
9. Screenshot: device list with compliance states, update ring assignments, app install status. Redact device serials/usernames if real.

## Validation checklist

- [ ] Device enrolled and visible with correct ownership/primary user
- [ ] Compliance policy evaluates correctly (compliant → noncompliant → compliant)
- [ ] Noncompliant device blocked from M365 by Conditional Access
- [ ] Configuration profile applied and verified on device
- [ ] Update rings created with staged rollout and deferrals
- [ ] Required app installs silently; available app appears in Company Portal
- [ ] Co-management workload plan documented

## Interview talking points

- Compliance policy vs configuration profile: evaluation vs enforcement.
- Update rings as risk management: pilot rings catch bad updates before the fleet does.
- Autopilot and zero-touch provisioning vs traditional imaging (PXE/MECM) — and when each still wins.
- Co-management as a migration path, workload by workload.
- BYOD privacy boundaries: what Intune can and cannot see/wipe on personal devices.

## Reference run

The reference run exercised compliance evaluation across a device inventory, staged update-ring rollout with a failure halt, and app deployment targeting logic. See `evidence/` and `../../RUN-REPORT.md`. It does not replace enrolling a real device in a tenant.
