#!/usr/bin/env bash
set -u
PEER="${1:-}"
echo "== Address and routes =="; ip -brief address; ip route
echo; echo "== DNS =="; cat /etc/resolv.conf
GATEWAY="$(ip route | awk '/default/ {print $3; exit}')"
[ -n "$GATEWAY" ] && { echo; echo "== Gateway $GATEWAY =="; ping -c 3 "$GATEWAY"; }
[ -n "$PEER" ] && { echo; echo "== Peer $PEER =="; ping -c 3 "$PEER"; }
echo; echo "== Name resolution =="; getent hosts example.com || nslookup example.com
echo; echo "== HTTPS =="; curl -I --max-time 10 https://example.com
