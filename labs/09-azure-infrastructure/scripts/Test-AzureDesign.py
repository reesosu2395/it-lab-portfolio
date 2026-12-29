#!/usr/bin/env python3
"""Validate the Lab 09 Azure design tables: CIDR plan, NSG flows, cost total."""
import csv, ipaddress, pathlib, sys
base = pathlib.Path(__file__).resolve().parent.parent
vnet = ipaddress.ip_network("10.20.0.0/16")
subnets = {"snet-web":"10.20.1.0/24","snet-app":"10.20.2.0/24",
           "snet-data":"10.20.3.0/24","snet-mgmt":"10.20.4.0/24"}
nets = {k: ipaddress.ip_network(v) for k, v in subnets.items()}
ok = all(n.subnet_of(vnet) for n in nets.values())
items = list(nets.values())
ok &= all(not a.overlaps(b) for i, a in enumerate(items) for b in items[i+1:])
print("PASS CIDR plan: 4 subnets inside 10.20.0.0/16, no overlaps" if ok else "FAIL CIDR plan")
rows = list(csv.DictReader(open(base/"nsg-rules.csv")))
def flow(src, dst_subnet, port):
    for r in sorted((r for r in rows if r["destination"] == dst_subnet),
                    key=lambda r: int(r["priority"])):
        ports = r["port"]
        port_ok = ports == "Any" or str(port) in ports.split("/")
        if port_ok and r["source"] in (src, "Any"):
            return r["action"]
    return "Deny (default)"
tests = [("Internet","snet-web",443,"Allow"),("Internet","snet-data",1433,"Deny"),
         ("snet-web","snet-data",1433,"Deny"),("snet-app","snet-data",1433,"Allow"),
         ("Internet","snet-mgmt",22,"Deny"),("AdminIP","snet-mgmt",22,"Allow")]
for src, dst, port, want in tests:
    got = flow(src, dst, port)
    print(f"{'PASS' if got==want else 'FAIL'} NSG {src} -> {dst}:{port} = {got} (want {want})")
    ok &= got == want
cost = sum(float(r["estimated_usd_month"]) for r in csv.DictReader(open(base/"cost-estimate.csv")))
print(f"PASS cost estimate total ${cost:.2f}/month (budget alert recommended at $25)" if cost < 50 else "FAIL cost over budget")
sys.exit(0 if ok and cost < 50 else 1)
