# Lab 10 — Automation & Configuration Management

**Status:** Reference run completed 2026-12-29 — personal host build pending (see `../../RUN-REPORT.md`)  
**Build after Labs 02/05/11.** This lab turns one-off administration into repeatable, idempotent automation — the Ansible/PowerShell-DSC language senior systems administrator postings screen for.

## Objective

Use Ansible to provision users, apply hardening, and manage patching across lab machines from one control node, with inventory design, check mode/diff before every change, Vault-protected secrets, and proof that a second run changes nothing. PowerShell DSC concepts are mapped alongside for Windows targets.

## Design

```mermaid
flowchart LR
    subgraph Control["Linux control node"]
        INV["inventory.ini<br/>groups: linux, windows, web, db"]
        PB["playbooks/<br/>users.yml · hardening.yml · patching.yml"]
        VAULT["Ansible Vault<br/>secrets encrypted at rest"]
    end
    Control -->|"SSH (Linux)"| L1["Linux VMs"]
    Control -->|"WinRM / PSRemoting (Windows)"| W1["Windows VMs"]
    PB -->|"check mode --check --diff first"| Control
```

| Item | Value |
|---|---|
| Control node | Any Linux VM/host with Ansible installed |
| Targets | Lab Linux VMs over SSH; Windows VMs over WinRM (DSC as the Windows-native alternative) |
| Inventory | Grouped by OS and role — see [inventory.example.ini](inventory.example.ini) |
| Playbooks | [playbooks/lab-baseline.yml](playbooks/lab-baseline.yml) (reference-run playbook), user provisioning, hardening, patching task lists in [task-matrix.csv](task-matrix.csv) |
| Secrets | Ansible Vault only; never plaintext passwords in Git |
| Safety | `--check --diff` before every real run; second run must report `changed=0` |

## Build runbook (personal host build)

1. Install Ansible on the control node: `sudo apt install ansible` (Debian/Ubuntu) or `pip install ansible-core` in a venv. Confirm `ansible --version`.
2. Build the inventory from [inventory.example.ini](inventory.example.ini) with your lab VM addresses; test reachability with `ansible all -m ping` (Linux) and `ansible windows -m win_ping` (Windows, after enabling WinRM on targets).
3. Store any lab passwords in Ansible Vault: `ansible-vault create group_vars/all/vault.yml`. Reference secrets as variables; commit only the encrypted file.
4. Run the baseline playbook in check mode first and read the diff:
   `ansible-playbook -i inventory.ini playbooks/lab-baseline.yml --check --diff`
5. Apply it for real, then **run it again immediately**. The second run reporting `changed=0` is your idempotency proof — screenshot both runs.
6. Extend to the user-provisioning playbook: create department users/groups from a variables file (mirroring Lab 05's `users.csv`), then remove a leaver by changing one variable and re-running.
7. Add the hardening tasks (SSH settings, firewall, fail2ban-style protections) and patching tasks (package updates with reboot handling) from [task-matrix.csv](task-matrix.csv), each behind tags so you can run `--tags hardening` alone.
8. Windows path: enable PSRemoting on a lab Windows VM, run a `win_user`/`win_feature` task, and compare with a PowerShell DSC configuration achieving the same state — note where each tool fits.

## Validation checklist

- [ ] `ansible all -m ping` succeeds for every inventory host
- [ ] Check mode shows the planned diff before any change is applied
- [ ] First real run reports changes; second run reports `changed=0`
- [ ] User created, modified, and removed purely by variable changes
- [ ] Secrets only in Vault; `grep` of the repo finds no plaintext password
- [ ] Hardening and patching task lists run independently via tags
- [ ] One Windows target managed over WinRM or DSC, compared in notes

## Interview talking points

- Idempotency is the whole point: describe desired state, let the tool converge — safe to re-run, safe to schedule.
- Check mode + diff is change control for automation; it is how you avoid a playbook becoming an outage.
- Inventory groups (OS, role, environment) are how one playbook serves a fleet without per-host snowflakes.
- Ansible is agentless (SSH/WinRM); DSC is Windows-native desired-state with a local configuration manager. Knowing both is the senior answer.
