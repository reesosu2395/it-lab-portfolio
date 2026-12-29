# Lab 05 — Active Directory / Identity

**Status:** Reference run completed 2026-12-29 — personal VM build pending (see `../../RUN-REPORT.md`)  
**Build second**, immediately after the small-business network.

## Objective

Create a Windows domain with organized users, groups, Group Policy, DNS, and a repeatable account lifecycle. This domain becomes the identity system for the help-desk tickets in Lab 01.

## Design

| Item | Value |
|---|---|
| Domain | `lab.local` (lab-only name) |
| Domain controller | `DC01` |
| DC address | `192.168.10.10/24`, static |
| Gateway | `192.168.10.1` |
| Client DNS after promotion | `192.168.10.10` |
| DNS forwarder | `192.168.10.1` |

```text
lab.local
└── OU=Lab
    ├── OU=Departments
    │   ├── OU=Office
    │   └── OU=Sales
    ├── OU=Workstations
    └── OU=Admins
```

> **The DNS rule:** domain clients must use DC01 for DNS. Pointing them at pfSense or a public resolver will break domain discovery even when general internet access appears to work.

## Build runbook

1. Create a Windows Server evaluation VM on `lan-office` (2 vCPU, 4 GB RAM, 50 GB disk is a practical starting point).
2. Rename it `DC01` before promotion and set the static address above.
3. Install AD DS and DNS, then promote it as the first domain controller for `lab.local`. Store the DSRM password in a password manager, never in this repo.
4. Set DNS forwarders to pfSense (`192.168.10.1`).
5. In pfSense, change the Office DHCP DNS option to `192.168.10.10`.
6. Renew the Windows client's lease, confirm DNS is DC01, and join it to the domain.
7. Move the computer object to `OU=Workstations`.
8. Run [scripts/New-LabDirectory.ps1](scripts/New-LabDirectory.ps1) on DC01 to create OUs, groups, and the fictional users in [users.csv](users.csv). The script prompts for the initial password; no password is stored in Git.
9. Apply the policies in [gpo-matrix.csv](gpo-matrix.csv), one at a time, and prove each with `gpresult /r` or `gpresult /h`.
10. Snapshot DC01 as `dc01-post-promotion-clean`.

## Account lifecycle exercises

- Create a new hire from the CSV pattern and place them in the correct OU/group.
- Reset a password and require change at next logon.
- Unlock an account after deliberate failed attempts.
- Disable a leaver account, remove group memberships, and document the change.
- Add a user to `GG-Helpdesk` and verify only the intended rights are granted.

## Validation checklist

- [ ] `nslookup lab.local 192.168.10.10` succeeds from a client
- [ ] Client `ipconfig /all` shows DNS `192.168.10.10`
- [ ] Domain logon works for an Office and a Sales user
- [ ] OUs, groups, and users match `users.csv`
- [ ] Lockout policy and at least one user/workstation GPO are proven with `gpresult`
- [ ] Password reset, unlock, new-hire, and leaver exercises documented
- [ ] `scripts/Test-LabDirectory.ps1` output saved to `evidence/`

## Security notes

- Use separate daily and administrative accounts.
- Keep Domain Admins membership minimal; delegate help-desk tasks instead.
- In production, use a registered domain namespace, at least two domain controllers, tested backups, MFA for privileged access, and centralized audit logging.
