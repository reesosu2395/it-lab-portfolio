#!/usr/bin/env bash
# Read-only Linux hardening audit. Optional $1 = sshd_config path to audit
# (defaults to the system file). Makes no changes.
set -u
SSHD_CONFIG="${1:-/etc/ssh/sshd_config}"
echo "== SSH hardening ($SSHD_CONFIG) =="
for setting in PermitRootLogin PasswordAuthentication MaxAuthTries; do
  value="$(grep -Ei "^[[:space:]]*${setting}[[:space:]]+" "$SSHD_CONFIG" 2>/dev/null | tail -1 | awk '{print $2}')"
  echo "${setting}: ${value:-<default>}"
done
echo; echo "== Accounts with UID 0 =="
awk -F: '$3==0 {print $1}' /etc/passwd
echo; echo "== Users with login shells =="
awk -F: '$7 ~ /(bash|sh|zsh)$/ {print $1" ("$7")"}' /etc/passwd
echo; echo "== World-writable files under /etc (top 10) =="
find /etc -perm -0002 -type f 2>/dev/null | head -10 || true
echo; echo "== Disk usage =="
df -h / /home 2>/dev/null | head -5
