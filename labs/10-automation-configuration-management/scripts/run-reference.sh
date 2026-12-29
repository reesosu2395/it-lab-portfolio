#!/usr/bin/env bash
# Run the baseline playbook three times: check mode, apply, apply again.
# The third run must report changed=0 (idempotency proof).
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== Check mode (no changes applied) =="
ansible-playbook -i localhost, playbooks/lab-baseline.yml --check --diff
echo "== First apply =="
ansible-playbook -i localhost, playbooks/lab-baseline.yml
echo "== Second apply (expect changed=0) =="
ansible-playbook -i localhost, playbooks/lab-baseline.yml
