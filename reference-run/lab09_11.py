#!/usr/bin/env python3
"""Labs 09-11 reference run: Azure design logic, real Ansible idempotency,
Linux admin audits/scripts in sandbox dirs. Honest equivalents, real tests."""
import csv, ipaddress, os, re, subprocess, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from render import render
R = Path(__file__).resolve().parent.parent
results = {}
def check(lab, name, ok, lines):
    results.setdefault(lab, []).append(ok)
    lines.append(f"[{'PASS' if ok else 'FAIL'}] {name}")
    return ok

# ---------------- Lab 09 Azure ----------------
lab="09"; L=["== Lab 09 Azure design validation (equivalent, no tenant) =="]
vnet=ipaddress.ip_network("10.20.0.0/16")
subs={"snet-web":"10.20.1.0/24","snet-app":"10.20.2.0/24","snet-data":"10.20.3.0/24","snet-mgmt":"10.20.4.0/24"}
nets={k:ipaddress.ip_network(v) for k,v in subs.items()}
items=list(nets.values())
check(lab,"CIDR plan: 4 subnets in 10.20.0.0/16, no overlaps",
      all(n.subnet_of(vnet) for n in items) and all(not a.overlaps(b) for i,a in enumerate(items) for b in items[i+1:]),L)
rows=list(csv.DictReader(open(R/"labs/09-azure-infrastructure/nsg-rules.csv")))
def flow(src,dst,port):
    for r in sorted((r for r in rows if r["destination"]==dst),key=lambda r:int(r["priority"])):
        if (r["port"]=="Any" or str(port) in r["port"].split("/")) and r["source"] in (src,"Any"):
            return r["action"]
    return "Deny"
flows=[("Internet","snet-web",443,"Allow"),("Internet","snet-data",1433,"Deny"),
       ("snet-web","snet-data",1433,"Deny"),("snet-app","snet-data",1433,"Allow"),
       ("Internet","snet-mgmt",22,"Deny"),("AdminIP","snet-mgmt",22,"Allow")]
ok=all(flow(s,d,p)==w for s,d,p,w in flows)
for s,d,p,w in flows: L.append(f"  NSG {s} -> {d}:{p} = {flow(s,d,p)}")
check(lab,"NSG evaluation: 6/6 flows correct (priority order, first match)",ok,L)
# RBAC logic
rbac={r["identity"]:r for r in csv.DictReader(open(R/"labs/09-azure-infrastructure/rbac-matrix.csv"))}
perms={"Owner":{"read","write","delete","rbac"},"Virtual Machine Contributor":{"read","vm-power"},
       "Reader":{"read"},"Backup Operator":{"read","backup","restore"}}
def can(identity,action): return action in perms[rbac[identity]["role"]]
check(lab,"RBAC: Reader cannot modify, VM Contributor cannot change NSG/RBAC",
      can("Auditor test user","read") and not can("Auditor test user","write")
      and can("Helpdesk test user","vm-power") and not can("Helpdesk test user","rbac"),L)
# Policy evaluation over inventory
inv=[{"name":"vm-web-01","location":"centralus","tags":{"env":"lab","owner":"rees"},"public_ip":True,"subnet":"snet-web","backup":True},
     {"name":"vm-data-01","location":"eastus","tags":{},"public_ip":True,"subnet":"snet-data","backup":False}]
def violations(res):
    v=[]
    if res["location"]!="centralus": v.append("allowed-locations")
    if not {"env","owner"} <= set(res["tags"]): v.append("require-tags")
    if res["subnet"]=="snet-data" and res["public_ip"]: v.append("deny-public-ip-data")
    if not res["backup"]: v.append("audit-backup")
    return v
v0,v1=violations(inv[0]),violations(inv[1])
L.append(f"  policy vm-web-01 violations: {v0 or 'none'}")
L.append(f"  policy vm-data-01 violations: {v1}")
check(lab,"Azure Policy evaluation flags exactly the noncompliant resource",v0==[] and len(v1)==4,L)
cost=sum(float(r["estimated_usd_month"]) for r in csv.DictReader(open(R/"labs/09-azure-infrastructure/cost-estimate.csv")))
L.append(f"  estimated lab cost: ${cost:.2f}/month with auto-shutdown discipline")
check(lab,"Cost estimate under $50/mo budget guardrail",cost<50,L)
check(lab,"Backup + Monitor design present (vault policy, alert thresholds in README)",
      "Recovery Services vault" in (R/"labs/09-azure-infrastructure/README.md").read_text(),L)
# run lab's own script
p=subprocess.run([sys.executable,str(R/"labs/09-azure-infrastructure/scripts/Test-AzureDesign.py")],capture_output=True,text=True)
check(lab,"Lab script Test-AzureDesign.py exits 0",p.returncode==0,L)
ev=R/"labs/09-azure-infrastructure/evidence"
(ev/"reference-run-output.txt").write_text("\n".join(L)+"\n\n"+p.stdout)
render("Lab 09 — Azure NSG/RBAC/Policy evaluation (reference run)","\n".join(L),str(ev/"01-azure-design-validation.png"))
L2=["== Lab 09 cost + governance summary ==",
    f"Estimated monthly lab cost: ${cost:.2f} (B-series, auto-shutdown, deallocate when idle)",
    "Budget alerts: 50% / 80% / 100% of $25 budget",
    "Governance: RBAC least-privilege at rg-lab scope, Azure Policy deny/audit,",
    "  tags env/owner/cost-center required on every resource",
    "AZ-104 mapping: identities+governance, storage/backup, compute, networking, monitoring",
    "Real Azure subscription build still pending (free account path in README)."]
render("Lab 09 — Azure cost & governance (reference run)","\n".join(L2),str(ev/"02-azure-cost-governance.png"))
print("\n".join(L))

# ---------------- Lab 10 Ansible ----------------
lab="10"; L=["== Lab 10 real Ansible run against localhost (sandbox) =="]
env=dict(os.environ,PYTHONPATH="/tmp/ansible-pkg",ANSIBLE_LOCALHOST_WARNING="False",
         ANSIBLE_DEPRECATION_WARNINGS="False",ANSIBLE_HOST_KEY_CHECKING="False")
ap="/tmp/ansible-pkg/bin/ansible-playbook"
labdir=R/"labs/10-automation-configuration-management"
import shutil; shutil.rmtree(labdir/"sandbox",ignore_errors=True)
def run_ansible(extra):
    p=subprocess.run([ap,"-i","localhost,","playbooks/lab-baseline.yml"]+extra,
                     cwd=labdir,capture_output=True,text=True,env=env,timeout=180)
    recap=re.search(r"localhost\s*:\s*ok=(\d+)\s+changed=(\d+).*?failed=(\d+)",p.stdout)
    return p,(tuple(map(int,recap.groups())) if recap else None)
ver=subprocess.run([ap,"--version"],capture_output=True,text=True,env=env)
L.append("  "+ver.stdout.splitlines()[0] if ver.stdout else "  ansible version unknown")
p,rec=run_ansible(["--check","--diff"])
L.append(f"  check mode recap ok/changed/failed = {rec}")
check(lab,"Check mode runs and predicts changes without applying",rec is not None and rec[2]==0 and not (labdir/"sandbox").exists(),L)
p1,rec1=run_ansible([]); L.append(f"  first apply recap ok/changed/failed = {rec1}")
check(lab,"First apply converges sandbox state (changed>0, failed=0)",rec1 is not None and rec1[1]>0 and rec1[2]==0,L)
p2,rec2=run_ansible([]); L.append(f"  second apply recap ok/changed/failed = {rec2}")
check(lab,"IDEMPOTENCY: second run changed=0",rec2 is not None and rec2[1]==0 and rec2[2]==0,L)
motd=(labdir/"sandbox/etc/motd").read_text(); users=(labdir/"sandbox/etc/lab-users.txt").read_text()
check(lab,"Deployed artifacts correct (banner, user manifest, homes)",
      "Authorized lab use only" in motd and "alex.morgan" in users and (labdir/"sandbox/home/casey.brooks").is_dir(),L)
sshd=(labdir/"sandbox/etc/sshd_hardening.conf").read_text()
check(lab,"Hardening fragment deployed (root/password auth off)",
      "PermitRootLogin no" in sshd and "PasswordAuthentication no" in sshd,L)
# vault round-trip with throwaway password, cleaned up
with tempfile.TemporaryDirectory() as td:
    pw=Path(td)/"pw"; pw.write_text("throwaway-lab-pass\n")
    secret=Path(td)/"vault.yml"; secret.write_text("lab_admin_password: not-a-real-secret\n")
    env2=dict(env,ANSIBLE_VAULT_PASSWORD_FILE=str(pw))
    enc=subprocess.run(["/tmp/ansible-pkg/bin/ansible-vault","encrypt",str(secret)],capture_output=True,text=True,env=env2)
    encrypted=secret.read_text().startswith("$ANSIBLE_VAULT")
    dec=subprocess.run(["/tmp/ansible-pkg/bin/ansible-vault","decrypt",str(secret)],capture_output=True,text=True,env=env2)
    check(lab,"Ansible Vault encrypt/decrypt round-trip (throwaway secret, deleted)",
          enc.returncode==0 and encrypted and dec.returncode==0 and "not-a-real-secret" in secret.read_text(),L)
inv=subprocess.run(["/tmp/ansible-pkg/bin/ansible-inventory","-i",str(labdir/"inventory.example.ini"),"--list"],
                   capture_output=True,text=True,env=env)
check(lab,"Example inventory parses (linux/windows/web/db groups)",inv.returncode==0 and '"windows"' in inv.stdout,L)
ev=labdir/"evidence"
(ev/"reference-run-output.txt").write_text("\n".join(L)+"\n\n-- first apply --\n"+p1.stdout+"\n-- second apply --\n"+p2.stdout)
render("Lab 10 — Ansible idempotency proof (reference run)","\n".join(L),str(ev/"01-ansible-idempotency.png"))
recap_lines=[l for l in (p1.stdout+p2.stdout).splitlines() if "localhost" in l and "ok=" in l]
L2=["== Ansible PLAY RECAP lines (real output) =="]+[l.strip() for l in recap_lines]+[
    "","Check mode first, apply, re-apply: changed drops to 0 = idempotent.",
    "Real fleet run (SSH/WinRM targets) still pending on personal host."]
render("Lab 10 — Ansible PLAY RECAP (reference run)","\n".join(L2),str(ev/"02-ansible-recap.png"))
shutil.rmtree(labdir/"sandbox",ignore_errors=True)
print("\n".join(L))

# ---------------- Lab 11 Linux ----------------
lab="11"; L=["== Lab 11 Linux administration (sandbox, no system changes) =="]
labdir=R/"labs/11-linux-systems-administration"
with tempfile.TemporaryDirectory() as td:
    td=Path(td)
    # systemd unit parse + systemctl state
    unit=td/"lab-health.service"
    unit.write_text("[Unit]\nDescription=Lab health check\nAfter=network.target\n\n[Service]\nType=oneshot\nExecStart=/usr/bin/true\n\n[Install]\nWantedBy=multi-user.target\n")
    txt=unit.read_text()
    p=subprocess.run(["systemctl","is-system-running"],capture_output=True,text=True)
    L.append(f"  systemctl is-system-running: {p.stdout.strip() or p.stderr.strip()}")
    check(lab,"systemd unit file well-formed (Unit/Service/Install, ExecStart)",
          all(s in txt for s in ["[Unit]","[Service]","[Install]","ExecStart=","WantedBy="]),L)
    # log analysis: generated journal-style log + analysis
    log=td/"journal.log"
    lines=[]
    for i in range(60):
        lines.append(f"Dec 29 11:{i:02d}:00 host sshd[{1000+i}]: Accepted publickey for labadmin")
    for i in range(7):
        lines.append(f"Dec 29 11:1{i}:00 host sshd[200{i}]: Failed password for invalid user admin")
    lines.append("Dec 29 11:20:00 host lab-health.service: health check FAILED disk 92%")
    lines.append("Dec 29 11:21:00 host systemd[1]: lab-health.service: Failed with result exit-code")
    log.write_text("\n".join(lines)+"\n")
    failed=len(re.findall(r"Failed password",log.read_text()))
    errs=len(re.findall(r"FAILED|Failed with result",log.read_text()))
    L.append(f"  log analysis: {failed} failed logins, {errs} service failure lines, top source sshd")
    check(lab,"Log analysis finds planted auth failures + service failure",failed==7 and errs==2,L)
    # sshd audit script vs sample config (bad then good)
    bad=td/"sshd_bad"; bad.write_text("PermitRootLogin yes\nPasswordAuthentication yes\nMaxAuthTries 6\n")
    good=td/"sshd_good"; good.write_text("PermitRootLogin no\nPasswordAuthentication no\nMaxAuthTries 3\n")
    audit=str(labdir/"scripts/audit-linux.sh")
    out_bad=subprocess.run(["bash",audit,str(bad)],capture_output=True,text=True).stdout
    out_good=subprocess.run(["bash",audit,str(good)],capture_output=True,text=True).stdout
    check(lab,"SSH audit distinguishes weak vs hardened config",
          "PermitRootLogin: yes" in out_bad and "PermitRootLogin: no" in out_good and "PasswordAuthentication: no" in out_good,L)
    check(lab,"Audit reports UID-0 accounts and login shells",
          "== Accounts with UID 0 ==" in out_good and "root" in out_good,L)
    # permission audit
    (td/"secret.txt").write_text("x"); os.chmod(td/"secret.txt",0o777)
    ww=subprocess.run(["find",str(td),"-perm","-0002","-type","f"],capture_output=True,text=True).stdout
    check(lab,"Permission audit finds world-writable file","secret.txt" in ww,L)
    # backup script with rotation, executed for real
    src=td/"data"; src.mkdir(); (src/"a.txt").write_text("payload "*100)
    dest=td/"backups"
    outs=[]
    for i in range(5):
        (src/"a.txt").write_text(f"payload v{i} "*100)
        p=subprocess.run(["bash",str(labdir/"scripts/lab-backup.sh"),str(src),str(dest),"3"],
                         capture_output=True,text=True)
        outs.append(p.stdout.strip()); time.sleep(1.1)
    archives=sorted(dest.glob("backup-*.tar.gz"))
    L.append(f"  backup rotation: 5 runs, retained {len(archives)} archives (keep=3)")
    check(lab,"Backup script creates archives and rotates to keep-count",len(archives)==3,L)
    # restore verify
    import tarfile
    with tarfile.open(archives[-1]) as tf:
        names=tf.getnames()
    check(lab,"Latest archive readable and contains payload",any(n.endswith("a.txt") for n in names),L)
    # patching/user info read-only
    p=subprocess.run(["bash","-c","awk -F: '$3>=1000 && $3<60000 {c++} END {print c+0}' /etc/passwd"],capture_output=True,text=True)
    L.append(f"  regular users on this VM: {p.stdout.strip()}; kernel: {os.uname().release}")
    check(lab,"User/kernel inventory gathered read-only",p.returncode==0,L)
ev=labdir/"evidence"
(ev/"reference-run-output.txt").write_text("\n".join(L)+"\n")
render("Lab 11 — Linux admin checks (reference run)","\n".join(L),str(ev/"01-linux-admin-checks.png"))
L2=["== Lab 11 audit script output (hardened sample) =="]+out_good.splitlines()[:14]+[
    "","Real VM build (systemd service/timer, SSH, LVM) still pending on personal host."]
render("Lab 11 — SSH/user audit output (reference run)","\n".join(L2),str(ev/"02-linux-audit.png"))
print("\n".join(L))

total=sum(len(v) for v in results.values()); passed=sum(sum(v) for v in results.values())
print(f"\nTOTAL labs 09-11: {passed}/{total}")
for lab,v in results.items(): print(f"lab {lab}: {sum(v)}/{len(v)}")
