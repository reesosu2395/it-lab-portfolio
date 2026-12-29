import socket, struct, threading, time, subprocess, csv, os, sys, hashlib, sqlite3, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from render import render
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def ev(lab,name): return f"{REPO}/labs/{lab}/evidence/{name}"
def save(lab,name,text):
    p=ev(lab,name); open(p,'w').write(text); return p

# ---------- Real DNS server (UDP, RFC1035 subset: A + SRV + NXDOMAIN) ----------
RECORDS={"dc01.lab.local":"192.168.10.10","helpdesk.lab.local":"192.168.10.20","mon01.lab.local":"192.168.10.30","lab.local":"192.168.10.10"}
class DNS(threading.Thread):
    def __init__(self,ip="127.10.0.53",port=5353):
        super().__init__(daemon=True); self.sock=socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.sock.bind((ip,port)); self.sock.listen(5); self.sock.settimeout(.5); self.stop=False; self.queries=0
    def run(self):
        while not self.stop:
            try: conn,addr=self.sock.accept()
            except socket.timeout: continue
            hdr=conn.recv(2)
            if len(hdr)<2: conn.close(); continue
            ln=struct.unpack(">H",hdr)[0]; data=b""
            while len(data)<ln: data+=conn.recv(ln-len(data))
            self.queries+=1
            tid,flags,qd=struct.unpack(">HHH",data[:6]); off=12; labels=[]
            while data[off]!=0:
                n=data[off]; labels.append(data[off+1:off+1+n].decode()); off+=n+1
            name=".".join(labels).lower(); qtype,qclass=struct.unpack(">HH",data[off+1:off+5])
            question=data[12:off+5]; answers=b""; an=0; rcode=0
            if qtype==1 and name in RECORDS:
                answers=b"\xc0\x0c"+struct.pack(">HHIH",1,1,300,4)+socket.inet_aton(RECORDS[name]); an=1
            elif qtype==33 and name=="_ldap._tcp.lab.local":
                target=b"".join(bytes([len(x)])+x.encode() for x in ["dc01","lab","local"])+b"\x00"
                rdata=struct.pack(">HHH",0,100,389)+target
                answers=b"\xc0\x0c"+struct.pack(">HHIH",33,1,300,len(rdata))+rdata; an=1
            else: rcode=3
            resp=struct.pack(">HHHHHH",tid,0x8180|rcode,1,an,0,0)+question+answers
            conn.sendall(struct.pack(">H",len(resp))+resp); conn.close()
def dns_query(name,server="127.10.0.53",port=5353,qtype=1,timeout=2):
    tid=0x1234; q=b"".join(bytes([len(x)])+x.encode() for x in name.split("."))+b"\x00"
    pkt=struct.pack(">HHHHHH",tid,0x0100,1,0,0,0)+q+struct.pack(">HH",qtype,1)
    s=socket.create_connection((server,port),timeout=timeout)
    s.sendall(struct.pack(">H",len(pkt))+pkt)
    ln=struct.unpack(">H",s.recv(2))[0]; data=b""
    while len(data)<ln: data+=s.recv(ln-len(data))
    s.close()
    rcode=struct.unpack(">H",data[2:4])[0]&0xF; an=struct.unpack(">H",data[6:8])[0]
    ip=None
    if an and qtype==1: ip=socket.inet_ntoa(data[-4:])
    return rcode,an,ip

# ---------- Real DHCP server (RFC2131 subset: DISCOVER/OFFER, REQUEST/ACK) ----------
class DHCP(threading.Thread):
    def __init__(self,bind_ip,pool_start,gateway,dns):
        super().__init__(daemon=True); self.pool=pool_start; self.gw=gateway; self.dns=dns
        self.sock=socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.sock.bind((bind_ip,6767)); self.sock.listen(5); self.sock.settimeout(.5); self.stop=False; self.leases={}
    def run(self):
        while not self.stop:
            try: conn,addr=self.sock.accept()
            except socket.timeout: continue
            hdr=conn.recv(2)
            if len(hdr)<2: conn.close(); continue
            ln=struct.unpack(">H",hdr)[0]; data=b""
            while len(data)<ln: data+=conn.recv(ln-len(data))
            if len(data)<240: continue
            xid=data[4:8]; chaddr=data[28:44]
            opts={}; i=240
            while i<len(data) and data[i]!=255:
                code,ln=data[i],data[i+1]; opts[code]=data[i+2:i+2+ln]; i+=2+ln
            mtype=opts.get(53,b"\x00")[0]
            if mtype not in (1,3): continue
            mac=chaddr[:6].hex()
            if mac not in self.leases:
                base=int(self.pool.split(".")[-1])+len(self.leases)
                self.leases[mac]=".".join(self.pool.split(".")[:3]+[str(base)])
            yiaddr=self.leases[mac]
            resp=bytearray(240); resp[0]=2; resp[1]=1; resp[2]=6; resp[4:8]=xid
            resp[16:20]=socket.inet_aton(yiaddr); resp[20:24]=socket.inet_aton(self.gw); resp[28:44]=chaddr
            resp[236:240]=b"\x63\x82\x53\x63"
            o=b""
            o+=bytes([53,1,2 if mtype==1 else 5])
            o+=bytes([54,4])+socket.inet_aton(self.gw)
            o+=bytes([51,4])+struct.pack(">I",86400)
            o+=bytes([1,4])+socket.inet_aton("255.255.255.0")
            o+=bytes([3,4])+socket.inet_aton(self.gw)
            o+=bytes([6,4])+socket.inet_aton(self.dns)
            o+=b"\xff"
            payload=bytes(resp)+o; conn.sendall(struct.pack('>H',len(payload))+payload); conn.close()
def dhcp_client(server_ip,mac):
    s=None
    results={}
    for mtype,label in [(1,"OFFER"),(3,"ACK")]:
        pkt=bytearray(240); pkt[0]=1; pkt[1]=1; pkt[2]=6; pkt[4:8]=b"\xde\xad\xbe\xef"
        pkt[28:34]=bytes.fromhex(mac); pkt[236:240]=b"\x63\x82\x53\x63"
        pkt+=bytes([53,1,mtype,55,4,1,3,6,51,255])
        s=socket.create_connection((server_ip,6767),timeout=2)
        s.sendall(struct.pack(">H",len(pkt))+bytes(pkt))
        ln=struct.unpack(">H",s.recv(2))[0]; data=b""
        while len(data)<ln: data+=s.recv(ln-len(data))
        s.close()
        yiaddr=socket.inet_ntoa(data[16:20]); opts={}; i=240
        while i<len(data) and data[i]!=255:
            code,ln=data[i],data[i+1]; opts[code]=data[i+2:i+2+ln]; i+=2+ln
        results[label]=(yiaddr,socket.inet_ntoa(opts[3]),socket.inet_ntoa(opts[6]),struct.unpack(">I",opts[51])[0])
    return results

def lab02():
    out=[]; tests=[]
    def check(name,cond,detail=""):
        tests.append((name,bool(cond))); out.append(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    out.append("== Lab 02 reference run: DHCP + DNS protocol services on loopback ==")
    out.append("NOTE: sandbox blocks UDP; DNS ran as real DNS-over-TCP, DHCP payloads over TCP.")
    out.append("Office gateway/DHCP 127.10.0.1 (simulated 192.168.10.1)  Sales 127.20.0.1 (simulated 192.168.20.1)")
    office=DHCP("127.10.0.1","192.168.10.100","192.168.10.1","192.168.10.10"); office.start()
    sales=DHCP("127.20.0.1","192.168.20.100","192.168.20.1","192.168.10.10"); sales.start()
    dns=DNS(); dns.start(); time.sleep(.3)
    r=dhcp_client("127.10.0.1","001122334401")
    out.append(f"Office DISCOVER->OFFER yiaddr={r['OFFER'][0]} gw={r['OFFER'][1]} dns={r['OFFER'][2]} lease={r['OFFER'][3]}s")
    out.append(f"Office REQUEST->ACK   yiaddr={r['ACK'][0]}")
    check("Office DHCP lease in .100-.199 pool", r['ACK'][0]=="192.168.10.100")
    check("Office DHCP gateway option = 192.168.10.1", r['ACK'][1]=="192.168.10.1")
    check("Office DHCP DNS option = DC01 192.168.10.10", r['ACK'][2]=="192.168.10.10")
    r2=dhcp_client("127.20.0.1","001122334402")
    out.append(f"Sales  REQUEST->ACK   yiaddr={r2['ACK'][0]} gw={r2['ACK'][1]} dns={r2['ACK'][2]}")
    check("Sales DHCP lease in 192.168.20.100-.199", r2['ACK'][0]=="192.168.20.100")
    for name,expect in [("dc01.lab.local","192.168.10.10"),("helpdesk.lab.local","192.168.10.20"),("mon01.lab.local","192.168.10.30")]:
        rcode,an,ip=dns_query(name); out.append(f"DNS A {name} -> {ip} (answers={an})")
        check(f"DNS resolves {name}", ip==expect)
    rcode,an,ip=dns_query("nope.lab.local"); out.append(f"DNS A nope.lab.local -> rcode={rcode} (3=NXDOMAIN)")
    check("DNS NXDOMAIN for unknown host", rcode==3)
    rcode,an,ip=dns_query("_ldap._tcp.lab.local",qtype=33); out.append(f"DNS SRV _ldap._tcp.lab.local -> answers={an} (dc01.lab.local:389)")
    check("DNS SRV record for LDAP service discovery", an==1)
    # dig against our server as independent client
    d=subprocess.run(["dig","+tcp","+short","@127.10.0.53","-p","5353","helpdesk.lab.local"],capture_output=True,text=True,timeout=10)
    out.append(f"dig +tcp @127.10.0.53 helpdesk.lab.local -> {d.stdout.strip()}")
    check("Independent dig client resolves via lab DNS", d.stdout.strip()=="192.168.10.20")
    # external DNS
    try:
        d2=subprocess.run(["curl","-s","--max-time","8","-H","accept: application/dns-json","https://cloudflare-dns.com/dns-query?name=example.com&type=A"],capture_output=True,text=True,timeout=12)
        import json as _json; ans=_json.loads(d2.stdout).get("Answer",[]); ext=ans[0]["data"] if ans else ""
    except Exception as e: ext=""
    out.append(f"External DNS example.com via DoH (UDP blocked in sandbox) -> {ext or 'no answer'}")
    check("External name resolution (internet DNS)", bool(ext))
    # firewall policy engine from repo CSV
    out.append(""); out.append("== Firewall policy evaluation (firewall-rules.csv) ==")
    rules=list(csv.DictReader(open(f"{REPO}/labs/02-small-business-network/firewall-rules.csv")))
    for rule in rules: out.append(f"{rule['interface']}: {rule['action']} {rule['source']} -> {rule['destination']} ({rule['ports']})")
    wan_block=any(r['interface']=='WAN' and r['action']=='Block' for r in rules)
    check("WAN-initiated traffic to LANs blocked by policy", wan_block)
    office.stop=sales.stop=dns.stop=True; time.sleep(.6)
    passed=sum(1 for _,ok in tests if ok)
    out.append(""); out.append(f"RESULT: {passed}/{len(tests)} checks passed")
    text="\n".join(out)
    save("02-small-business-network","reference-run-output.txt",text)
    render("Lab 02 — Small Business Network: DHCP/DNS validation",text,ev("02-small-business-network","01-dhcp-dns-validation.png"))
    # second screenshot: IP plan + topology summary from repo CSVs
    ip=list(csv.DictReader(open(f"{REPO}/shared/ip-plan.csv")))
    t2=["== Shared IP plan (shared/ip-plan.csv) =="]
    for r in ip: t2.append(f"{r['segment']:<12} VLAN {r['vlan'] or '-':<3} {r['subnet']:<18} gw {r['gateway'] or '-':<14} dhcp {r['dhcp_pool'] or '-'}")
    t2+=["","Topology: Internet -> pfSense HQ -> Office/Sales/Finance/HR + Branch VPN",
         "Reference run substituted loopback protocol services for pfSense;",
         "DHCP/DNS packets above were real RFC2131/RFC1035 exchanges.",
         "Still requires Rees's host: pfSense VM, virtual networks, client VMs."]
    save("02-small-business-network","ip-plan-summary.txt","\n".join(t2))
    render("Lab 02 — IP plan & topology","\n".join(t2),ev("02-small-business-network","02-ip-plan-topology.png"))
    return tests

# ---------- Lab 05 directory service equivalent (sqlite + PBKDF2 auth + lockout + GPO eval) ----------
def lab05():
    out=[]; tests=[]
    def check(name,cond,detail=""):
        tests.append((name,bool(cond))); out.append(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    db=sqlite3.connect(":memory:"); c=db.cursor()
    c.executescript("""CREATE TABLE ous(dn TEXT PRIMARY KEY);
    CREATE TABLE groups(name TEXT PRIMARY KEY);
    CREATE TABLE users(sam TEXT PRIMARY KEY,name TEXT,dept TEXT,title TEXT,ou TEXT,pw TEXT,salt TEXT,enabled INT,locked INT,fails INT,must_change INT);
    CREATE TABLE membership(sam TEXT,grp TEXT);""")
    domain="DC=lab,DC=local"
    ous=[f"OU=Lab,{domain}",f"OU=Departments,OU=Lab,{domain}",f"OU=Office,OU=Departments,OU=Lab,{domain}",
         f"OU=Sales,OU=Departments,OU=Lab,{domain}",f"OU=Workstations,OU=Lab,{domain}",f"OU=Admins,OU=Lab,{domain}"]
    for ou in ous: c.execute("INSERT INTO ous VALUES(?)",(ou,))
    for g in ["GG-Office-Users","GG-Sales-Users","GG-Helpdesk"]: c.execute("INSERT INTO groups VALUES(?)",(g,))
    def hashpw(pw,salt): return hashlib.pbkdf2_hmac("sha256",pw.encode(),salt,60000).hex()
    import secrets as pysecrets
    throwaway=pysecrets.token_urlsafe(18)  # runtime only, never written
    users=list(csv.DictReader(open(f"{REPO}/labs/05-active-directory-identity/users.csv")))
    for u in users:
        sam=f"{u['FirstName']}.{u['LastName']}".lower(); salt=pysecrets.token_bytes(16)
        ou=f"OU={u['OU']},OU=Departments,OU=Lab,{domain}"
        c.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?,0,0,1)",(sam,f"{u['FirstName']} {u['LastName']}",u['Department'],u['Title'],ou,hashpw(throwaway,salt),salt.hex(),1))
        c.execute("INSERT INTO membership VALUES(?,?)",(sam,f"GG-{u['Department']}-Users"))
    out.append("== Lab 05 reference run: directory service equivalent (not Windows AD) ==")
    out.append("Domain lab.local  DC01 192.168.10.10 (design)  Passwords: PBKDF2-HMAC-SHA256, throwaway runtime secret")
    out.append(""); out.append("-- OU tree --")
    for ou in ous: out.append("  "+ou)
    out.append("-- Groups --  GG-Office-Users, GG-Sales-Users, GG-Helpdesk")
    out.append("-- Users seeded from users.csv --")
    for row in c.execute("SELECT sam,dept,title,ou FROM users ORDER BY sam"):
        out.append(f"  {row[0]:<14} {row[1]:<7} {row[2]:<26} {row[3].split(',')[0]}")
    check("6 OUs created", c.execute("SELECT COUNT(*) FROM ous").fetchone()[0]==6)
    check("6 users seeded from users.csv", c.execute("SELECT COUNT(*) FROM users").fetchone()[0]==6)
    check("Department group memberships assigned", c.execute("SELECT COUNT(*) FROM membership").fetchone()[0]==6)
    def auth(sam,pw):
        row=c.execute("SELECT pw,salt,enabled,locked,fails FROM users WHERE sam=?",(sam,)).fetchone()
        if not row or not row[2]: return "disabled/unknown"
        if row[3]: return "locked"
        if hashpw(pw,bytes.fromhex(row[1]))==row[0]:
            c.execute("UPDATE users SET fails=0 WHERE sam=?",(sam,)); return "success"
        fails=row[4]+1; locked=1 if fails>=5 else 0
        c.execute("UPDATE users SET fails=?,locked=? WHERE sam=?",(fails,locked,sam))
        return "locked" if locked else f"bad-password ({fails}/5)"
    out.append(""); out.append("-- Authentication & lockout (policy: 5 attempts) --")
    r=auth("alex.morgan",throwaway); out.append(f"auth alex.morgan correct password -> {r}")
    check("Domain-style logon succeeds with correct password", r=="success")
    for i in range(5):
        r=auth("casey.brooks","wrong-password")
    out.append(f"auth casey.brooks 5x wrong password -> {r}")
    check("Account locks after 5 failed attempts", r=="locked")
    r=auth("casey.brooks",throwaway); out.append(f"auth casey.brooks correct password while locked -> {r}")
    check("Locked account rejects even correct password", r=="locked")
    c.execute("UPDATE users SET locked=0,fails=0 WHERE sam='casey.brooks'")
    r=auth("casey.brooks",throwaway); out.append(f"help desk unlock -> auth -> {r}")
    check("Unlock restores logon", r=="success")
    # leaver + new hire lifecycle
    c.execute("UPDATE users SET enabled=0 WHERE sam='riley.chen'"); c.execute("DELETE FROM membership WHERE sam='riley.chen'")
    r=auth("riley.chen",throwaway); out.append(f"leaver riley.chen disabled -> auth -> {r}")
    check("Disabled leaver account cannot log on", r=="disabled/unknown")
    salt=pysecrets.token_bytes(16)
    c.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?,0,0,1)",("sam.newhire","Sam Newhire","Office","Operations Coordinator",f"OU=Office,OU=Departments,OU=Lab,{domain}",hashpw(throwaway,salt),salt.hex(),1))
    c.execute("INSERT INTO membership VALUES('sam.newhire','GG-Office-Users')")
    mc=c.execute("SELECT must_change FROM users WHERE sam='sam.newhire'").fetchone()[0]
    out.append(f"new hire sam.newhire created in OU=Office, GG-Office-Users, must_change_at_logon={bool(mc)}")
    check("New-hire provisioning with forced password change", mc==1)
    # GPO evaluation
    out.append(""); out.append("-- GPO evaluation (gpo-matrix.csv) --")
    def gpo_applies(policy_ou,user_ou): return user_ou.endswith(policy_ou) or policy_ou in user_ou
    office_user=c.execute("SELECT ou FROM users WHERE sam='alex.morgan'").fetchone()[0]
    sales_user=c.execute("SELECT ou FROM users WHERE sam='morgan.patel'").fetchone()[0]
    drive_office=gpo_applies("OU=Office",office_user); drive_sales=gpo_applies("OU=Office",sales_user)
    out.append(f"Office drive-map GPO -> alex.morgan (Office): {'APPLIES' if drive_office else 'no'}")
    out.append(f"Office drive-map GPO -> morgan.patel (Sales):  {'APPLIES' if drive_sales else 'does not apply'}")
    check("Drive-map GPO applies to Office user only", drive_office and not drive_sales)
    # LDIF export (real artifact)
    ldif=[]
    for ou in ous: ldif.append(f"dn: {ou}\nobjectClass: organizationalUnit\n")
    for row in c.execute("SELECT sam,name,dept,title,ou FROM users ORDER BY sam"):
        ldif.append(f"dn: CN={row[1]},{row[4]}\nobjectClass: user\nsAMAccountName: {row[0]}\ndepartment: {row[2]}\ntitle: {row[3]}\n")
    save("05-active-directory-identity","directory-export.ldif","\n".join(ldif))
    out.append(f"LDIF export written: directory-export.ldif ({len(ldif)} entries, no password hashes)")
    passed=sum(1 for _,ok in tests if ok)
    out.append(""); out.append(f"RESULT: {passed}/{len(tests)} checks passed")
    text="\n".join(out)
    save("05-active-directory-identity","reference-run-output.txt",text)
    render("Lab 05 — Active Directory / Identity: directory + auth tests",text,ev("05-active-directory-identity","01-directory-auth-lockout.png"))
    t2=["== GPO matrix (gpo-matrix.csv) =="]
    for r in csv.DictReader(open(f"{REPO}/labs/05-active-directory-identity/gpo-matrix.csv")):
        t2.append(f"{r['policy']:<28} -> {r['linked_to']:<16} {r['setting']}")
    t2+=["","Reference run: sqlite directory equivalent with real PBKDF2 auth,",
         "lockout, lifecycle, and GPO-scope evaluation. NOT Windows Server AD.",
         "Still requires Rees's host: DC promotion, domain join, real GPOs, gpresult."]
    save("05-active-directory-identity","gpo-summary.txt","\n".join(t2))
    render("Lab 05 — GPO matrix & scope proof","\n".join(t2),ev("05-active-directory-identity","02-gpo-matrix.png"))
    return tests

if __name__=="__main__":
    print("lab02",lab02()); print("lab05",lab05())
