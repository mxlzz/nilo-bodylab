"""B01 explicit description native trajectories and fresh-process restores.
Only the harness reads the frozen manifest. No scalar oracle imports."""
import hashlib,json,subprocess,sys
from pathlib import Path
from constructor import convert,build,canonical
from preflight import load
from checkpoint import Joint,exact
from scene import canon
from run_full import corruptions,write,digest_file
HERE=Path(__file__).resolve()
def row_at(index):
    rows=load()
    assert type(index)==int and 0<=index<len(rows) and rows[index]["index"]==index
    return rows[index]
def admitted(r):
    inp,dt,ops=convert(r["description"])
    assert canonical(inp)==canonical(r["input"]) and dt==r["dt"] and canonical(ops)==canonical(r["operations"])
    return inp,dt,ops
def construct(r):
    inp,dt,ops=admitted(r)
    if r["name"]=="direct":
        return Joint(r["input"],r["dt"],r["operations"])
    return build(r["description"])
def raw(out,index):
    r=row_at(index);dt=r["dt"];end=round(r["end_s"]/dt);cuts=[round(t/dt) for t in r["cut_s"]]
    out.mkdir(parents=True,exist_ok=False)
    j=construct(r);b=j.s.b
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
def restore(out,index,step):
    r=row_at(index);inp,dt,ops=admitted(r)
    if r["name"]=="direct":inp,dt,ops=r["input"],r["dt"],r["operations"]
    end=round(r["end_s"]/dt);assert step in [round(t/dt) for t in r["cut_s"]]
    obj=json.loads((out/f"cut-{step}.json").read_text())
    j=Joint.restore(inp,dt,ops,obj,step);assert exact(j.checkpoint(),obj)
    tests=corruptions(j,obj,step);count=0
    prefix=hashlib.sha256();suffix=hashlib.sha256();allhash=hashlib.sha256();last=None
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
def batch(out,dt,index_only=None):
    rows=load();selected=[r for r in rows if r["dt"]==dt and (index_only is None or r["index"]==index_only)]
    assert len(selected)==(7 if index_only is None else 1)
    out.mkdir(parents=True,exist_ok=False)
    for r in selected:
        i=r["index"];p=out/f"row-{i:02d}";raw(p,i)
        for t in r["cut_s"]:
            subprocess.run([sys.executable,str(HERE),"restore",str(p),str(i),str(round(t/r["dt"]))],check=True)
        print("ROW_DONE="+str(i),flush=True)
if __name__=="__main__":
    cmd=sys.argv[1];out=Path(sys.argv[2])
    if cmd=="batch":batch(out,float(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else None)
    elif cmd=="restore":restore(out,int(sys.argv[3]),int(sys.argv[4]))
    else:raise ValueError("mode")
