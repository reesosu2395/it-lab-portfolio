import os, sys, socket, threading, time, subprocess, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from render import render
from PIL import Image, ImageDraw, ImageFont
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def ev(n): return f"{REPO}/labs/03-network-monitoring/evidence/{n}"
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"; FONTB="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

class Svc(threading.Thread):
    def __init__(self,ip,port):
        super().__init__(daemon=True); self.ip=ip; self.port=port; self.up=True
        self.sock=socket.socket(); self.sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.sock.bind((ip,port)); self.sock.listen(5); self.sock.settimeout(.3)
    def run(self):
        while self.up:
            try: c,_=self.sock.accept(); c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nok"); c.close()
            except socket.timeout: continue
            except OSError: break
    def stop(self): self.up=False; 
    # close in separate step to avoid accept race issues
    def close(self):
        try: self.sock.close()
        except OSError: pass

def tcp_check(ip,port,timeout=1):
    t0=time.time()
    try:
        c=socket.create_connection((ip,port),timeout=timeout); c.close(); return True,(time.time()-t0)*1000
    except OSError: return False,None

def host_metrics():
    mem={}
    for line in open("/proc/meminfo"):
        k,v=line.split(":"); mem[k]=int(v.strip().split()[0])
    st=os.statvfs("/")
    return {"mem_used_pct":round(100*(1-mem["MemAvailable"]/mem["MemTotal"]),1),
            "disk_used_pct":round(100*(1-st.f_bavail/st.f_blocks),1),
            "load1":round(os.getloadavg()[0],2)}

def lab03():
    out=[]; tests=[]
    def check(name,cond,detail=""):
        tests.append((name,bool(cond))); out.append(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    services={"DC01 DNS/TCP (127.10.0.10:8053)":Svc("127.10.0.10",8053),
              "HELPDESK01 HTTP (127.10.0.20:8080)":Svc("127.10.0.20",8080),
              "MON01 frontend (127.10.0.30:8081)":Svc("127.10.0.30",8081),
              "Branch client (127.10.0.40:8082)":Svc("127.10.0.40",8082)}
    for s in services.values(): s.start()
    out.append("== Lab 03 reference run: poller watching real local TCP services ==")
    out.append("Simulates MON01 192.168.10.30 / Zabbix; NOT Zabbix. ICMP unavailable in sandbox -> TCP checks.")
    # repo health_check.py against local inventory
    inv=[{"name":k,"host":s.ip,"port":s.port} for k,s in services.items()]
    json.dump(inv,open("/tmp/labrun/monitored-local.json","w"))
    hc=subprocess.run(["python3",f"{REPO}/labs/03-network-monitoring/scripts/health_check.py","/tmp/labrun/monitored-local.json"],capture_output=True,text=True)
    out.append("-- repo health_check.py --"); out.append(hc.stdout.strip())
    check("health_check.py reports all services UP", hc.returncode==0 and hc.stdout.count("UP")==4)
    # polling loop with deliberate outage at t=6..11
    history=[]; alerts=[]; down_since=None
    branch=services["Branch client (127.10.0.40:8082)"]
    for t in range(16):
        if t==6:
            branch.stop(); branch.close(); out.append(f"t={t:02d}s deliberate outage: branch service stopped")
        if t==12:
            branch=Svc("127.10.0.40",8082); branch.start(); services["Branch client (127.10.0.40:8082)"]=branch
            out.append(f"t={t:02d}s recovery: branch service restarted")
        row={"t":t}
        for name,s in services.items():
            ok,lat=tcp_check(s.ip,s.port); row[name]=(ok,round(lat,1) if lat else None)
        m=host_metrics(); row["metrics"]=m; history.append(row)
        branch_ok=row["Branch client (127.10.0.40:8082)"][0]
        if not branch_ok and down_since is None: down_since=t
        if down_since is not None and t-down_since>=2 and not any("HOST DOWN" in a for a in alerts):
            alerts.append(f"t={t:02d}s ALERT HOST DOWN branch client (2 consecutive failed polls)")
            out.append(alerts[-1])
        if branch_ok and down_since is not None and t>=12:
            alerts.append(f"t={t:02d}s RECOVERY branch client reachable again"); out.append(alerts[-1]); down_since=None
        states=" ".join(f"{k.split()[0]}:{'UP' if v[0] else 'DOWN'}" for k,v in row.items() if isinstance(v,tuple))
        out.append(f"t={t:02d}s {states} mem={m['mem_used_pct']}% disk={m['disk_used_pct']}% load={m['load1']}")
        time.sleep(1)
    check("Host-down alert fired during deliberate outage", any("HOST DOWN" in a for a in alerts))
    check("Recovery detected after restart", any("RECOVERY" in a for a in alerts))
    uptime={name:round(100*sum(1 for r in history if r[name][0])/len(history),1) for name in services}
    out.append("-- availability over polling window --")
    for k,v in uptime.items(): out.append(f"{k}: {v}%")
    check("Branch availability reflects outage (<100%)", uptime["Branch client (127.10.0.40:8082)"]<100)
    check("Core services 100% available", uptime["DC01 DNS/TCP (127.10.0.10:8053)"]==100)
    for s in services.values(): s.stop(); s.close()
    passed=sum(1 for _,ok in tests if ok)
    out.append(""); out.append(f"RESULT: {passed}/{len(tests)} checks passed")
    text="\n".join(out); open(ev("reference-run-output.txt"),"w").write(text)
    render("Lab 03 — Monitoring: polling, alert, recovery",text,ev("01-monitoring-alert-recovery.png"))
    # dashboard chart PNG from real history
    W,H=1280,720; img=Image.new("RGB",(W,H),(13,17,23)); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,78],fill=(22,27,34))
    d.text((28,16),"Lab 03 — Monitoring dashboard (reference run)",font=ImageFont.truetype(FONTB,24),fill=(230,237,243))
    d.text((28,48),"Real poller data from this run — not Zabbix. Branch outage t=6-11s, alert + recovery shown.",font=ImageFont.truetype(FONT,14),fill=(139,148,158))
    names=list(services.keys()); colors=[(88,166,255),(63,185,80),(210,168,255),(255,166,87)]
    x0,y0,x1=90,130,1190; rowh=86
    for i,name in enumerate(names):
        y=y0+i*rowh
        d.text((x0,y),name,font=ImageFont.truetype(FONT,16),fill=(201,209,217))
        d.text((x1-110,y),f"{uptime[name]}% up",font=ImageFont.truetype(FONTB,16),fill=colors[i])
        bw=(x1-x0)//len(history)
        for j,r in enumerate(history):
            ok=r[name][0]
            d.rectangle([x0+j*bw,y+28,x0+(j+1)*bw-3,y+58],fill=(35,134,54) if ok else (218,54,51))
    my=y0+4*rowh+16
    m=history[-1]["metrics"]
    d.text((x0,my),f"Host at end of run: memory used {m['mem_used_pct']}%   disk used {m['disk_used_pct']}%   load1 {m['load1']}",font=ImageFont.truetype(FONT,17),fill=(201,209,217))
    for i,a in enumerate(alerts):
        d.text((x0,my+36+i*26),a,font=ImageFont.truetype(FONT,16),fill=(248,81,73) if "ALERT" in a else (63,185,80))
    img.save(ev("02-monitoring-dashboard.png"))
    open(ev("availability-summary.txt"),"w").write("\n".join(f"{k}: {v}%" for k,v in uptime.items())+"\n"+"\n".join(alerts)+"\n")
    return tests
if __name__=="__main__": print(lab03())
