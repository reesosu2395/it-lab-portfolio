#!/usr/bin/env python3
"""TCP reachability checker for lab services."""
import argparse, json, socket, sys

def check(host, port, timeout=3):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("inventory")
    args = parser.parse_args()
    with open(args.inventory, encoding="utf-8") as handle:
        services = json.load(handle)
    failed = 0
    for service in services:
        ok = check(service["host"], int(service["port"]))
        print(f"{'UP  ' if ok else 'DOWN'} {service['name']} {service['host']}:{service['port']}")
        failed += 0 if ok else 1
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
