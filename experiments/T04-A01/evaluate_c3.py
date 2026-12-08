"""T04 C3 frozen matrix, offline exact comparison and lossless alias archive."""
import hashlib,json,math,os,shutil,subprocess,sys
from pathlib import Path
from evaluate_c1 import ROOT,canon,ck,rows,split
from evaluate_no_command import verify_no_command,NEUTRAL
HERE=Path(__file__).resolve().parent
FILES=("initial.json","trace.jsonl","final.json","public.jsonl","boundary.json","run.json")
STREAMS=FILES[:4]
MODES=("baseline","paid","replay","prefix")
def load(p):return json.loads(p.read_bytes())
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def desc(p):return dict(bytes=p.stat().st_size,sha256=sha(p))
def eq(a,b,why):ck(canon(a)==canon(b),why)
def equal(a,b):
    if a.stat().st_size!=b.stat().st_size:return False
    with a.open("rb") as f,b.open("rb") as g:
        while True:
            x=f.read(1<<20);y=g.read(1<<20)
            if x!=y:return False
            if not x:return True
def cases(dt):
    rr=[r for r in rows() if r["dt"]==dt];ck(len(rr)==2,"dt cases")
    return rr
def plan(dt,mode):
    rr=cases(dt);p=rr[0]
    if mode=="baseline" or mode=="paid":return [(mode,r) for r in rr]
    if mode=="replay":return [(mode,r) for r in reversed(rr)]
    ck(mode=="prefix","mode")
    return [(m,p) for m in ("absent","zero","zero_replay","absent_replay")]
def all_runs(dt):
    return [x for m in MODES for x in plan(dt,m)]
def path(out,m,r):return out/m/f"row-{r['index']:02d}"
def payload(m,r):
    if m=="baseline":return dict(mode="baseline",input=r["input"],dt=r["dt"],operations=r["operations"])
    full=m in ("paid","replay")
    c=1 if full else 0 if m in ("zero","zero_replay") else None
    return dict(mode="successor",contract=split(r["description"]),horizon_s=r["end_s"] if full else .06,
                command=None if c is None else dict(owner=r["input"]["bindings"]["core_owner"],command=c))
def execute(dt,mode,stage,out):
    ck(not (stage/"results").exists(),"runtime evidence")
    for m,r in plan(dt,mode):
        q=payload(m,r);dest=path(out,m,r);dest.parent.mkdir(parents=True,exist_ok=True)
        print("C3_CASE_START="+m+" "+str(r["index"]),flush=True)
        proc=subprocess.run([sys.executable,str(stage/"experiments/T04-A01/c3_worker.py"),str(dest)],
                            input=canon(q),capture_output=True,timeout=300,cwd=stage)
        if proc.returncode:raise RuntimeError(proc.stderr.decode(errors="replace"))
        eq(json.loads(proc.stdout),load(dest/"run.json"),"worker receipt")
        print("C3_CASE_DONE="+m+" "+str(r["index"]),flush=True)
def verify_run(m,r,d):
    info=load(d/"run.json");meta=load(d/"boundary.json");initial=load(d/"initial.json");final=load(d/"final.json")
    q=payload(m,r);dt=r["dt"];h=r["end_s"] if m in ("baseline","paid","replay") else .06;n=round(h/dt)
    ck(set(x.name for x in d.iterdir())==set(FILES),"member coverage")
    eq(info,dict(steps=n,members={k:desc(d/k) for k in FILES[:-1]}),"worker hashes")
    ck(meta["dt"]==dt and meta["horizon_s"]==h,"horizon")
    owner=r["input"]["bindings"]["core_owner"]
    if m=="baseline":ck(meta["admission"] is None and meta["horizon_rejection"] is None,"baseline boundary")
    else:
        a=meta["admission"];rej=meta["horizon_rejection"]
        eq(a["request"],q["command"],"explicit admission")
        receipt=None if q["command"] is None else q["command"]["command"]==1
        eq(a["receipt"],receipt,"receipt")
        eq(a["neutral"]["record"]["actuator"],NEUTRAL,"neutral preconstruction")
        ck(a["before"]["reserve_J"]==1.0,"initial reserve")
        ck(a["after"]["reserve_J"]==.025*(36 if receipt else 40),"admitted reserve")
        want=json.loads(canon(a["neutral"]["record"]))
        if receipt:
            want["native"]["states"][owner]["E"]-=4
            want["actuator"]=dict(reason=None,command=1.0,debit=4,phase="active",escrow=.1,heat=0.,work=0.)
        eq(initial["record"],want,"initial admission state")
        ck(rej["reason"]=="admitted horizon","horizon rejection")
        eq(rej["before"],rej["after"],"horizon unchanged")
        eq(rej["before"]["record"],final,"horizon final")
        eq(rej["before"]["balance"],meta["final_balance"],"horizon balance")
    i=0;last=None
    with (d/"trace.jsonl").open("rb") as f,(d/"public.jsonl").open("rb") as g:
        for i,line in enumerate(f,1):
            row=json.loads(line);public=json.loads(g.readline());last=row["record"]
            ck(last["native"]["step"]==i,"step cursor")
            ck(abs(last["native"]["physical"]["t"]-i*dt)<=1e-10,"clock")
            ck(set(public)=={"range_m","velocity_body_m_s","reserve_J"},"public boundary")
            ck(public["reserve_J"]==.025*last["native"]["states"][owner]["E"],"public own reserve")
            ck(len(public["velocity_body_m_s"])==2 and all(math.isfinite(x) for x in public["velocity_body_m_s"]),"public velocity")
            ck(public["range_m"] is None or 0<=public["range_m"]<=1.,"public range")
        ck(not g.read(1),"extra public rows")
    ck(i==n,"trace coverage");eq(last,final,"final state")
    return info
def historical(dt,out):
    batch="coarse" if dt==.001 else "fine";rr=cases(dt)
    old=load(ROOT/"results/T02-B01/full"/batch/"verdict.json")
    ck(old["physics"]["C3"] and old["persistence"]["C4"],"historical accepted")
    proc=subprocess.run([sys.executable,str(ROOT/"experiments/T02-B01/evaluate_dynamic.py"),
                         str(out/"baseline"),str(dt),*[str(r["index"]) for r in rr]],
                         capture_output=True,timeout=60,cwd=ROOT)
    if proc.returncode:raise RuntimeError(proc.stderr.decode(errors="replace"))
    lines=[x for x in proc.stdout.decode().splitlines() if x.startswith("PHYSICAL_VERDICT=")]
    ck(len(lines)==1,"physical verdict")
    now=json.loads(lines[0].split("=",1)[1]);ck(now["C3"] and len(now["rows"])==2,"baseline physical")
    before=[x for x in old["physics"]["rows"] if x["index"] in {r["index"] for r in rr}]
    for a,b in zip(now["rows"],before):
        # Each trajectory rechecked against frozen scalar/oracle. Historical host
        # trace digest is provenance, not a new cross-host bitwise requirement.
        eq({k:v for k,v in a.items() if k not in ("nonobservation_sha","max_prefix_residual")},
           {k:v for k,v in b.items() if k not in ("nonobservation_sha","max_prefix_residual")},"historical physical verdict")
        ck(abs(a["max_prefix_residual"]-b["max_prefix_residual"])<=1e-10,"historical residual")
    return dict(current=now,historical=before,historical_run=old["run"],historical_job=old["job"])
def verify(dt,out):
    rr=cases(dt);infos={};steps=0
    for m,r in all_runs(dt):
        d=path(out,m,r);info=verify_run(m,r,d)
        infos[f"{m}/row-{r['index']:02d}"]=info;steps+=info["steps"]
    for r in rr:
        b,p,z=(path(out,m,r) for m in ("baseline","paid","replay"))
        for k in STREAMS:ck(equal(b/k,p/k) and equal(b/k,z/k),"paid exact "+str(r["index"])+"/"+k)
        for k in FILES:ck(equal(p/k,z/k),"paid replay "+k)
    r=rr[0];a,b,c,d=(path(out,m,r) for m in ("absent","zero","absent_replay","zero_replay"))
    for k in STREAMS:ck(all(equal(a/k,x/k) for x in (b,c,d)),"absent/zero exact "+k)
    for k in FILES:ck(equal(a/k,c/k) and equal(b/k,d/k),"prefix replay "+k)
    no=verify_no_command(r,a)
    old=historical(dt,out)
    ck(steps==(4320 if dt==.001 else 8640),"total steps")
    return dict(dt=dt,steps=steps,pass_all=True,paid_exact=True,no_command_exact=True,
                replay_exact=True,horizon_rejections=8,physical=old,no_command=no,workers=infos)
def archive(dt,out,target):
    verdict=verify(dt,out)
    target.mkdir(parents=True,exist_ok=False);(target/"data").mkdir();aliases={}
    for m,r in all_runs(dt):
        for k in FILES:
            p=path(out,m,r)/k;v=desc(p);dst=target/"data"/v["sha256"]
            if dst.exists():ck(equal(p,dst),"alias equality")
            else:shutil.copyfile(p,dst)
            aliases[p.relative_to(out).as_posix()]=dict(source="data/"+v["sha256"],**v)
    (target/"aliases.json").write_bytes(canon(aliases))
    (target/"verdict.json").write_bytes(canon(verdict))
    print("C3_VERDICT="+json.dumps({k:v for k,v in verdict.items() if k not in ("workers","physical")},sort_keys=True),flush=True)
def readback(dt,target,out):
    aliases=load(target/"aliases.json");expected={str(path(out,m,r).relative_to(out)/k) for m,r in all_runs(dt) for k in FILES}
    ck(set(aliases)==expected,"alias keys")
    used=set()
    for k,v in aliases.items():
        ck(v["source"]=="data/"+v["sha256"],"alias path")
        p=target/v["source"];ck(desc(p)=={a:v[a] for a in ("bytes","sha256")},"alias hash")
        dst=out/k;dst.parent.mkdir(parents=True,exist_ok=True);os.link(p,dst);used.add(v["source"])
    ck(used=={x.relative_to(target).as_posix() for x in (target/"data").iterdir()},"archive data coverage")
    eq(verify(dt,out),load(target/"verdict.json"),"stored verdict")
    print("C3_STORED_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2])
    if mode=="archive":archive(dt,Path(sys.argv[3]),Path(sys.argv[4]))
    elif mode=="readback":readback(dt,Path(sys.argv[3]),Path(sys.argv[4]))
    else:execute(dt,mode,Path(sys.argv[3]),Path(sys.argv[4]))
