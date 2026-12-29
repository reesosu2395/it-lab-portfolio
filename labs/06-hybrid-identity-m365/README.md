# Lab 06 — Hybrid Identity & Microsoft 365

**Status:** Reference run completed 2026-12-29 — personal tenant build pending (see `../../RUN-REPORT.md`)  
**Build after Lab 05** (it extends the on-prem domain into the cloud).

## Objective

Extend the Lab 05 Active Directory domain into Microsoft Entra ID and Microsoft 365: sync identities, protect sign-ins with MFA and Conditional Access, manage the M365 user lifecycle and licensing, and understand hybrid join — the hybrid-identity stack most systems administrator postings now require.

## Design

```mermaid
flowchart LR
    subgraph OnPrem["On-prem lab (Labs 02/05)"]
        DC["DC01<br/>lab.local AD + DNS"]
        WS["Domain-joined<br/>workstation"]
    end
    subgraph Cloud["Microsoft cloud tenant"]
        Sync["Entra Cloud Sync<br/>(or Entra Connect)"]
        Entra["Microsoft Entra ID<br/>users / groups / CA policies"]
        M365["Microsoft 365<br/>Exchange / Teams / SharePoint"]
        MFA["MFA + Conditional Access<br/>compliant device required"]
    end
    DC -->|"identity sync<br/>(users, groups, password hash)"| Sync --> Entra
    Entra --> M365
    WS -->|"hybrid join"| Entra
    MFA --> Entra
```

| Item | Value |
|---|---|
| On-prem domain | `lab.local` (Lab 05), DC01 at 192.168.10.10 |
| Cloud tenant | Personal dev/trial tenant (see free path below) |
| Sync engine | Entra Cloud Sync preferred for a small lab; Entra Connect Sync if you want password writeback / device writeback practice |
| Sign-in protection | MFA for all users, block legacy authentication, compliant/hybrid-joined device for M365 apps |
| Licensing | Group-based licensing by department (see [license-matrix.csv](license-matrix.csv)) |

## Free-tier path (do this yourself — no cost)

You need a Microsoft cloud tenant. Two legitimate free routes:

**Option A — Microsoft 365 Developer Program (recommended).** Join at developer.microsoft.com/microsoft-365/dev-program with a personal Microsoft account. It provides a free, renewable 90-day E5 developer tenant (25 user licenses, Entra ID P2 features such as Conditional Access) for development/testing. Note: eligibility and instant-sandbox availability have tightened over time — if the instant sandbox isn't offered, use Option B. The tenant is for dev/test only, not production or personal email hosting.

**Option B — Microsoft 365 trial + Azure free account.** Start a Microsoft 365 Business Premium or E3/E5 trial (typically 30 days) and an Azure free account; add an Entra ID P1/P2 trial for Conditional Access. Trials expire — calendar the end date and export your config notes before it lapses.

Either way you need: a personal Microsoft account, a phone for MFA, and (for a custom domain) a domain you control — optional; the default `*.onmicrosoft.com` domain is fine for this lab. Never sync a production domain or real user passwords into a dev tenant; use the fictional Lab 05 users.

## Build runbook (personal tenant build)

1. Create the dev/trial tenant (above). Create a dedicated break-glass global admin, store its credentials in a password manager, and exclude it from Conditional Access.
2. In Entra ID, add your lab domain (or use `*.onmicrosoft.com`) and create the department security groups from Lab 05 (`GG-Office-Users`, `GG-Sales-Users`, `GG-Helpdesk`).
3. On DC01 (or a member server), install the Entra Cloud Sync provisioning agent (or Entra Connect), scope sync to `OU=Lab`, and run an initial sync. Verify the six fictional users appear in Entra ID as synced identities.
4. Enable password hash sync. Test: change a lab user's password on-prem, confirm cloud sign-in follows after sync.
5. Assign licenses by group per [license-matrix.csv](license-matrix.csv); verify Exchange mailbox, Teams, and SharePoint provisioning for one Office and one Sales user.
6. Register MFA for a test user. Create the Conditional Access policies in [conditional-access-matrix.csv](conditional-access-matrix.csv) in **report-only** first, review sign-in logs, then enforce.
7. Hybrid-join the Lab 05 workstation (Entra hybrid join via Group Policy / Cloud Sync device sync) and confirm the device object appears in Entra ID.
8. Lifecycle drill: disable a leaver on-prem, confirm sign-in is blocked in the cloud after sync; re-enable and document the timing.
9. Screenshot: synced users, CA policy list, a blocked legacy-auth sign-in log entry, license assignment. Redact tenant IDs and any real email addresses.

## Validation checklist

- [ ] Six lab users synced from on-prem AD to Entra ID
- [ ] Password change on-prem propagates to cloud sign-in
- [ ] Group-based licensing provisions mailbox/Teams/SharePoint
- [ ] MFA enforced for test users; break-glass account excluded and tested
- [ ] Legacy authentication blocked (sign-in log evidence)
- [ ] Noncompliant/unknown device blocked or challenged per CA policy
- [ ] Hybrid-joined device visible in Entra ID
- [ ] Leaver disable on-prem blocks cloud sign-in

## Interview talking points

- Cloud Sync vs Connect Sync: footprint, password writeback, device options, and when each fits.
- Why Conditional Access goes report-only first, and why a break-glass account exists.
- Group-based licensing vs direct assignment, and what happens on group removal.
- Hybrid join vs Entra join, and which you'd choose for a new fleet today.
- The identity lifecycle as one system: joiner/mover/leaver across AD, Entra ID, and M365.

## Reference run

The reference run exercised the same logic without a tenant: identity sync from `users.csv`, a Conditional Access evaluation engine over test sign-ins, and the license matrix. See `evidence/` and `../../RUN-REPORT.md`. It does not replace building this in a real dev tenant.
