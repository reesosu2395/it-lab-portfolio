#!/usr/bin/env bash
set -u
echo "Date: $(date -Is)"; echo "Host: $(hostname)"
echo; echo "== Addresses =="; ip -brief address
echo; echo "== Routes =="; ip route
echo; echo "== DNS configuration =="; cat /etc/resolv.conf
for target in 192.168.10.1 192.168.10.10 192.168.20.1 10.10.0.1; do
  echo; echo "== Ping $target =="; ping -c 2 -W 2 "$target" || true
done
echo; echo "== DNS checks =="
nslookup lab.local 192.168.10.10 || true
nslookup example.com 192.168.10.10 || true
