"""Technical harness; one historical trajectory, all input contracts, fresh restore."""
import base64,copy,hashlib,json,sys
from pathlib import Path
import numpy as np
from checkpoint import Joint,envelope,exact
from driver import validate_operations,MASK
from transactions import Scene
from scene import canon,digest,mj,vector,enc
from experiment_inputs import load_manifest,operations
def row():
    return next(r for r in load_manifest() if r["variant"]=="legacy" and r["dt"]==.001 and r["development"]=="grown-plus" and r["continuation"]=="local-wear" and r["sensor"])
def write(p,x):p.write_bytes(canon(x)+b"\n")
def input_controls():
    rows=load_manifest();assert len(rows)==32
    for r in rows:operations(r)
    r=row();x=r["input"];o=operations(r);a=x["bindings"]["core_owner"];b=x["bindings"]
    tests={}
    def bad(name,fn):
        i,p=copy.deepcopy((x,o));fn(i,p);n=Scene.compile_count
        try:Joint(i,r["dt"],p)
        except (ValueError,KeyError,TypeError) as e:tests[name]=str(e)
        else:raise AssertionError("accepted "+name)
        assert Scene.compile_count==n,name
    bad("unknown-option",lambda i,p:p.update(extra=1))
    bad("missing-binding",lambda i,p:i["bindings"].pop("port"))
    bad("duplicate-material",lambda i,p:i["fixture"]["body"]["organisms"][1]["nodes"][0].update(id=b["port"]))
    bad("duplicate-membership",lambda i,p:i["initial_group_order"][1][1].append(b["port"]))
    bad("dangling-link",lambda i,p:i["fixture"]["body"]["organisms"][0]["links"][0].__setitem__(1,"absent"))
    bad("wrong-owner",lambda i,p:i["fixture"]["growth"].update(owner=b["competitor"]))
    bad("wrong-group",lambda i,p:i["bindings"].update(core_group=b["raw_group"]))
    bad("unsafe-id",lambda i,p:i["bindings"].update(port='<bad>'))
    bad("mass",lambda i,p:i["fixture"]["body"]["organisms"][0]["nodes"][0].update(m=2))
    bad("radius",lambda i,p:i["fixture"]["body"]["organisms"][0]["nodes"][0].update(r=.3))
    bad("role",lambda i,p:i["fixture"]["body"]["organisms"][0]["nodes"][0].update(role="unknown"))
    bad("phase",lambda i,p:p["times"].update(growth=.04))
    bad("wear-owner",lambda i,p:p.update(wear_owners=[b["competitor"]]))
    bad("nonfinite",lambda i,p:i["fixture"]["body"]["organisms"][0]["nodes"][0]["p"].__setitem__(0,float("nan")))
    print("INPUT_CONTROLS="+json.dumps(dict(rows=len(rows),negative=tests),sort_keys=True),flush=True)
def raw(out):
    input_controls();out.mkdir(parents=True,exist_ok=False);r=row();j=Joint(r["input"],r["dt"],operations(r));b=j.s.b
    write(out/"initial.json",dict(record=j.record(),observation=dict(public=j.obs0,private=j.ray0)))
    # Dynamic rejection must leave actual record/vector unchanged.
    def reject(name,fn):
        before=canon(j.record())
        try:fn()
        except ValueError as e:print("DYNAMIC_REJECT="+json.dumps(dict(name=name,reason=str(e))),flush=True)
        else:raise AssertionError("accepted "+name)
        assert canon(j.record())==before,name
    reject("wear-active",lambda:j.physiology([b["core_owner"]]))
    reject("early-exchange",lambda:j.exchange_carrier(j.ops["exchange"]))
    j.s.d.qfrc_applied[0]=.1
    reject("invalid-force",j.advance_transaction)
    j.s.d.qfrc_applied[0]=0.
    with (out/"trace.jsonl").open("wb") as f:
        for k in range(1,801):
            try:q=j.advance_transaction()
            except Exception:
                print("NATIVE_FAIL_STEP="+str(k),flush=True);raise
            line=canon(q);f.write(line+b"\n")
            if k in (490,680,760):write(out/f"cut-{k}.json",j.checkpoint())
            if k==560:reject("second-exchange",lambda:j.exchange_carrier(j.ops["exchange"]))
    path=out/"trace.jsonl";print("RAW="+json.dumps(dict(rows=800,bytes=path.stat().st_size,sha256=hashlib.file_digest(path.open("rb"),"sha256").hexdigest())),flush=True)
def corruptions(j,obj,step):
    b=j.s.b;a=b["core_owner"];port=b["port"];tests={}
    def reject(name,fn,rehash=True):
        q=copy.deepcopy(obj);fn(q["payload"])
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
    reject("growth-history",lambda p:n(p)["history"].clear())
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
    if step>560:
        reject("exchange-dP",lambda p:p["record"]["exchange"]["dP"].__setitem__(0,.1))
        reject("exchange-dK",lambda p:p["record"]["exchange"].update(dK=-1.))
    return tests
def restore(out,step):
    r=row();obj=json.loads((out/f"cut-{step}.json").read_text());j=Joint.restore(r["input"],r["dt"],operations(r),obj,step)
    assert exact(j.checkpoint(),obj)
    tests=corruptions(j,obj,step)
    count=0
    with (out/"trace.jsonl").open("rb") as f:
        for i,line in enumerate(f,1):
            if i<=step:continue
            got=canon(j.advance_transaction())+b"\n"
            if got!=line:
                print("RESTORE_MISMATCH="+str(i),flush=True);raise AssertionError("suffix differs")
            count+=1
    assert count==800-step
    print("RESTORE="+json.dumps(dict(cut=step,exact=True,suffix=count,negative=tests),sort_keys=True),flush=True)
if __name__=="__main__":
    out=Path(sys.argv[2])
    if sys.argv[1]=="raw":raw(out)
    elif sys.argv[1]=="restore":restore(out,int(sys.argv[3]))
    else:raise ValueError("mode")
