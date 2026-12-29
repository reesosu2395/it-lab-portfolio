# Lab 11 — Linux Systems Administration

**Status:** Reference run completed 2026-12-29 — personal host build pending (see `../../RUN-REPORT.md`)  
**Build anytime; pairs with Lab 10.** This lab proves Linux depth — systemd, logs, SSH hardening, users/sudo, patching, storage, and shell scripting — in the RHCSA task style employers use to screen Linux-capable administrators.

## Objective

Administer a Linux server end to end: manage services and timers with systemd, read journald logs to diagnose failures, harden SSH, manage users/groups/sudo least-privilege, patch safely, understand disk/LVM layout, and automate routine work with shell scripts that include rotation and error handling.

## Design

```mermaid
flowchart TB
    subgraph Host["Linux lab VM (Rocky/Alma or Ubuntu)"]
        SYS["systemd<br/>services · timers · targets"]
        LOG["journald + rsyslog<br/>journalctl analysis"]
        SSH["OpenSSH<br/>key-only, no root login"]
        USERS["Users / groups / sudoers<br/>least privilege"]
        PKG["dnf / apt<br/>patching + reboot policy"]
        DISK["Disks / LVM<br/>PV → VG → LV, filesystems"]
        SCRIPTS["Shell automation<br/>backup + rotation + logging"]
    end
    SYS --> LOG
    SSH --> USERS
    SCRIPTS --> DISK
```

| Area | Skills exercised |
|---|---|
| systemd | Unit files, enable/start/status, timers replacing cron, `systemd-analyze`, targets/runlevels |
| Logging | `journalctl -u`, `-p err`, `--since`, persistent journal, log rotation |
| SSH | Key-only auth, `PermitRootLogin no`, fail2ban concepts, config audit |
| Identity | Users/groups, sudoers drop-ins, password aging, account lockout |
| Patching | `dnf update`/`apt upgrade`, security-only updates, reboot-required handling |
| Storage | Partitions, LVM extend, filesystem checks, disk-usage triage (`df`, `du`, `lsblk`) |
| Scripting | Backup script with rotation, exit codes, `set -euo pipefail`, logging |

## Build runbook (personal host build)

Use a Rocky Linux/AlmaLinux VM for RHCSA alignment or Ubuntu Server if that is your daily driver — concepts transfer; note package-manager differences.

1. Install the VM, update fully (`sudo dnf update` or `sudo apt update && sudo apt upgrade`), reboot if the kernel changed, and snapshot it clean.
2. Create users/groups mirroring Lab 05 departments; grant sudo via a drop-in in `/etc/sudoers.d/` (validate with `visudo -c`), never by editing the main file blindly.
3. Harden SSH: key-only authentication, `PermitRootLogin no`, `MaxAuthTries 3`, then `sudo sshd -t` before restarting sshd. Keep a second session open while testing so you cannot lock yourself out.
4. Write a custom systemd service (e.g. a small Python HTTP service) plus a `.timer` unit that runs a health check every 5 minutes; prove with `systemctl status`, `systemctl list-timers`, and `journalctl -u <unit>`.
5. Break and diagnose: stop a service, corrupt a unit's ExecStart path in a copy, and use `journalctl -p err --since "-1h"` to find the failure before fixing it.
6. Storage drill: add a virtual disk, create PV/VG/LV, format and mount via `/etc/fstab` (UUID, `nofail` for lab safety), extend the LV online, and verify with `df -h`.
7. Deploy [scripts/lab-backup.sh](scripts/lab-backup.sh) via a systemd timer; prove rotation keeps the configured number of archives and old ones are pruned.
8. Run [scripts/audit-linux.sh](scripts/audit-linux.sh) and save the output as your hardening evidence; fix anything it flags.

## Validation checklist

- [ ] Custom service + timer enabled, running, and visible in journald
- [ ] SSH key-only login works; password and root login refused
- [ ] Sudo granted via validated drop-in; non-admin user denied
- [ ] Log analysis finds a planted service failure by unit/priority/time
- [ ] LVM volume created, mounted by UUID, extended online
- [ ] Backup script creates timestamped archives and rotates old ones
- [ ] Patching applied with reboot decision documented
- [ ] Audit script output saved to `evidence/` with findings addressed

## Interview talking points

- systemd units declare dependencies and restart policy — `systemctl cat`, `journalctl -u`, and `systemd-analyze blame` are the first three commands for "service won't start / boot is slow."
- SSH hardening order matters: keys working first, `sshd -t` to validate, second session open, then restart.
- LVM buys online growth; snapshots are not backups (same lesson as Lab 07, now on Linux).
- A production shell script has `set -euo pipefail`, quoted variables, exit codes, and logs — otherwise it is a liability with a shebang.
