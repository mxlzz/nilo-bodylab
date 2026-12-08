"""Lossless C3 native worker. Caller receives public observations only.

The evaluator supplies the contract, explicit command (or absence), and horizon.
No historical data, scenario labels or evaluator imported by this worker.
"""
import hashlib,json,sys
from pathlib import Path
from body_contract import canon,decode,require
from separated_joint import SeparatedJoint
from live_step import bounded_callbacks,public_only
from checkpoint import Joint as HistoricalJoint

def filehash(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def write(p,obj):p.write_bytes(canon(obj)+b"\n")
def initial(j):
    return dict(record=j.record(),observation=dict(public=j.obs0,private=j.ray0))
def snapshot(j):
    return dict(record=j.record(),balance=j.balance(),initial_energy=j.initial_energy,
                initial_momentum=j.initial_momentum)

def caller(observe,submit,step,request,count,public_stream):
    """Fixed external test caller, no access to simulator or private traces."""
    before=observe()
    receipt=None if request is None else submit(request)
    after=observe()
    for _ in range(count):
        o=step()
        public_stream.write(canon(o)+b"\n")
    return dict(before=before,after=after,receipt=receipt)

def main(q,out):
    require(type(q)==dict and q.get("mode") in ("baseline","successor"),"mode")
    baseline=q["mode"]=="baseline"
    if baseline:
        require(set(q)=={"mode","input","dt","operations"},"baseline fields")
        j=HistoricalJoint(q["input"],q["dt"],q["operations"])
        horizon=j.ops["end_s"]
    else:
        require(set(q)=={"mode","contract","horizon_s","command"},"successor fields")
        j=SeparatedJoint(q["contract"]);horizon=q["horizon_s"]
    end=round(horizon/j.dt)
    require(end>0 and j.s.step==0,"initial cursor")
    out.mkdir(parents=True,exist_ok=False)
    # Keep comparison members independent of treatment/admission metadata.
    with (out/"trace.jsonl").open("wb") as raw,(out/"public.jsonl").open("wb") as pub:
        def instrument(row):raw.write(canon(row)+b"\n")
        if baseline:
            write(out/"initial.json",initial(j))
            for i in range(1,end+1):
                row=j.advance_transaction()
                require(j.s.step==i and row["record"]["native"]["step"]==i,"baseline step")
                instrument(row)
                observation,_=j.s.observe(j.input["fixture"]["sensor"])
                pub.write(canon(public_only(observation))+b"\n")
            admission=None;horizon_rejection=None
        else:
            observe,submit,step=bounded_callbacks(j,horizon,instrument)
            neutral=snapshot(j)
            # Intercept first call solely to capture post-admission initial state
            # before any motion. The caller never sees this private record.
            started=False
            def first_step():
                nonlocal started
                if not started:
                    write(out/"initial.json",initial(j));started=True
                return step()
            admission=caller(observe,submit,first_step,q["command"],end,pub)
            require(started,"no trajectory")
            admission["request"]=q["command"]
            admission["neutral"]=neutral
            before=snapshot(j);reason=None
            try:step()
            except ValueError as e:reason=str(e)
            after=snapshot(j)
            require(reason is not None and canon(before)==canon(after),"horizon mutation")
            horizon_rejection=dict(before=before,after=after,reason=reason)
    require(j.s.step==end,"final cursor")
    write(out/"final.json",j.record())
    write(out/"boundary.json",dict(admission=admission,horizon_rejection=horizon_rejection,
                                  initial_energy=j.initial_energy,initial_momentum=j.initial_momentum,
                                  final_balance=j.balance(),horizon_s=horizon,dt=j.dt))
    names=("initial.json","trace.jsonl","final.json","public.jsonl","boundary.json")
    info=dict(steps=end,members={k:dict(sha256=filehash(out/k),bytes=(out/k).stat().st_size) for k in names})
    write(out/"run.json",info)
    require(not {"evaluate_c1","evaluate_c2","evaluate_c3"}.intersection(sys.modules),"evaluator imported")
    print(json.dumps(info,sort_keys=True),flush=True)

if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[1]))
