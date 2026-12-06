"""Streaming per-row native harness and fresh-process restore. Frozen manifest only."""
import base64,copy,hashlib,json,sys,subprocess
from pathlib import Path
import numpy as np
from checkpoint import Joint,envelope,exact
from driver import MASK
from scene import canon,mj,vector,enc
from experiment_inputs import load_manifest,operations
from preflight_run import input_controls
HERE=Path(__file__).resolve()
def write(p,x):p.write_bytes(canon(x)+b"\n")
def digest_file(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def row_at(index):
    rows=load_manifest();assert type(index)==int and 0<=index<len(rows);return rows[index]
def raw(out,index):
    r=row_at(index);dt=r["dt"];end=round(r["end_s"]/dt);cuts=[round(x/dt) for x in r["cut_s"]]
    out.mkdir(parents=True,exist_ok=False)
    j=Joint(r["input"],dt,operations(r));b=j.s.b
    write(out/"initial.json",dict(record=j.record(),observation=dict(public=j.obs0,private=j.ray0)))
    tests={}
    def reject(name,fn):
        before=canon(j.record())
        try:fn()
        except ValueError as e:tests[name]=str(e)
        else:raise AssertionError("accepted "+name)
        assert canon(j.record())==before,name
    reject("wear-active",lambda:j.physiology([b["core_owner"]]))
    reject("early-exchange",lambda:j.exchange_carrier(j.ops["exchange"]))
    j.s.d.qfrc_applied[0]=.1
    reject("invalid-force",j.advance_transaction)
    j.s.d.qfrc_applied[0]=0.
    with (out/"trace.jsonl").open("wb") as f:
        for k in range(1,end+1):
            try:q=j.advance_transaction()
            except Exception:
                print(f"NATIVE_FAIL row={index} step={k}",flush=True);raise
            f.write(canon(q)+b"\n")
            if k in cuts:write(out/f"cut-{k}.json",j.checkpoint())
            if k==j.at("exchange") and j.ops["exchange"] is not None:reject("second-exchange",lambda:j.exchange_carrier(j.ops["exchange"]))
    write(out/"run.json",dict(index=index,steps=end,cuts=cuts,trace_sha256=digest_file(out/"trace.jsonl"),negative=tests))
def corruptions(j,obj,step):
    b=j.s.b;a=b["core_owner"];port=b["port"];tests={}
    def reject(name,fn,rehash=True):
        q=copy.deepcopy(obj);fn(q["payload"]);assert not exact(q["payload"],obj["payload"]), "no-op mutation "+name
        if rehash:q=envelope(q["payload"])
        try:Joint.restore(j.input,j.dt,j.ops,q,step)
        except ValueError as e:tests[name]=str(e)
        else:raise AssertionError("accepted "+name)
    n=lambda p:p["record"]["native"];m=lambda p:p["record"]["remodel"];f=lambda p:n(p)["fracture"]
    reject("digest",lambda p:p.update(schema=99),False)
    reject("owner",lambda p:n(p)["topology"]["owners"].update({port:b["competitor"]}))
    reject("duplicate-member",lambda p:n(p)["recipe"][0]["members"].append(copy.deepcopy(n(p)["recipe"][0]["members"][0])))
    reject("wrong-group",lambda p:n(p)["recipe"][0].update(key="wrong"))
    reject("anchor-offset",lambda p:p["anchor_offset"].__setitem__(1,p["anchor_offset"][1]+.01))
    reject("altered-rest",lambda p:f(p).update(rest=f(p)["rest"]+.01))
    def bad_growth(p):
        hist=n(p)["history"]
        if hist:hist.clear()
        else:hist.append(dict(step=j.at("growth"),owner=a,anchor=port,raw=b["growth_raw"]))
    reject("growth-history",bad_growth)
    reject("remodel-history",lambda p:m(p)["events"].clear())
    reject("gate-reserve",lambda p:m(p)["gate"].update(E=m(p)["gate"]["E"]+1))
    reject("history-signal",lambda p:m(p).update(H=m(p)["H"]+.01))
    reject("escrow",lambda p:m(p).update(escrow=-.01))
    reject("stock",lambda p:n(p)["stock"].update(x=n(p)["stock"]["x"]+1))
    reject("drive",lambda p:n(p)["stock"].update(d=n(p)["stock"]["d"]+1))
    for key in ("waste","integrity","precursor"):
        reject(key,lambda p,key=key:n(p)["states"][a]["nodes"][port].update({key:n(p)["states"][a]["nodes"][port][key]+1}))
    reject("cursor",lambda p:n(p).update(step=step+1))
    reject("truncated-vector",lambda p:n(p).update(vector=base64.b64encode(base64.b64decode(n(p)["vector"])[:-8]).decode()))
    def wrong_force(p):
        raw=base64.b64decode(n(p)["vector"]);arr=np.frombuffer(raw,dtype="<f8").astype(np.float64);d=mj.MjData(j.s.m);mj.mj_setState(j.s.m,d,arr,MASK);d.qfrc_applied[0]+=.125;n(p)["vector"]=enc(vector(j.s.m,d))
    reject("wrong-force",wrong_force)
    reject("input-hash",lambda p:p.update(input_hash="0"*64))
    reject("operation-hash",lambda p:p.update(operations_hash="0"*64))
    if step>j.at("exchange"):
        reject("exchange-dP",lambda p:p["record"]["exchange"]["dP"].__setitem__(0,.1))
        reject("exchange-dK",lambda p:p["record"]["exchange"].update(dK=-1.))
    return tests

def restore(out,index,step):
    r=row_at(index);end=round(r["end_s"]/r["dt"]);assert step in [round(t/r["dt"]) for t in r["cut_s"]]
    obj=json.loads((out/f"cut-{step}.json").read_text());j=Joint.restore(r["input"],r["dt"],operations(r),obj,step)
    assert exact(j.checkpoint(),obj)
    tests=corruptions(j,obj,step);count=0;prefix=hashlib.sha256();suffix=hashlib.sha256();allhash=hashlib.sha256();last=None
    with (out/"trace.jsonl").open("rb") as f:
        for i,line in enumerate(f,1):
            if i<=step:
                prefix.update(line);allhash.update(line)
                if i==step:assert exact(json.loads(line)["record"],obj["payload"]["record"])
                continue
            got=canon(j.advance_transaction())+b"\n"
            if got!=line:
                print(f"RESTORE_MISMATCH row={index} cut={step} step={i}",flush=True);raise AssertionError("suffix differs")
            suffix.update(got);allhash.update(got);last=json.loads(got)["record"];count+=1
    assert count==end-step and exact(last,j.record()) and allhash.hexdigest()==digest_file(out/"trace.jsonl")
    write(out/f"restore-{step}.json",dict(cut=step,exact=True,fresh=True,suffix=count,negative=tests,prefix_sha=prefix.hexdigest(),suffix_sha=suffix.hexdigest(),all_sha=allhash.hexdigest(),final_sha=hashlib.sha256(canon(last)).hexdigest()))
def batch(out,variant,index_only=None):
    out.mkdir(parents=True,exist_ok=False);input_controls()
    rows=load_manifest();idx=[i for i,r in enumerate(rows) if r["variant"]==variant and (index_only is None or i==index_only)]
    assert idx
    for i in idx:
        p=out/f"row-{i:02d}";raw(p,i)
        for cut in rows[i]["cut_s"]:
            subprocess.run([sys.executable,str(HERE),"restore",str(p),str(i),str(round(cut/rows[i]["dt"]))],check=True)
        print("ROW_DONE="+str(i),flush=True)
if __name__=="__main__":
    cmd=sys.argv[1];out=Path(sys.argv[2])
    if cmd=="batch":batch(out,sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else None)
    elif cmd=="restore":restore(out,int(sys.argv[3]),int(sys.argv[4]))
    else:raise ValueError("mode")
