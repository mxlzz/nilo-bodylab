"""Isolated trusted host adapter probe. No evaluator or expected results."""
import copy,sys
from pathlib import Path
stage=Path(sys.argv[1]);sys.path.insert(0,str(stage/"reference"))
from body import canon,decode,need
from lifecycle_optimized import OptimizedLifecyclePopulation
from lifecycle_population import legacy
from session_lifecycle import LifecycleSession,API_VERSION

def main(q,out):
    out.mkdir(parents=True,exist_ok=False)
    def put(n,x):(out/n).write_bytes(canon(x)+b"\n")
    put("request.json",q)
    c,w,mode=q["config"],q["wear"],q["mode"]
    owners=sorted(b["owner"] for b in c["instances"])
    calls=0;old=legacy.mj.mj_step
    def counted(*a,**k):
        nonlocal calls
        calls+=1
        return old(*a,**k)
    legacy.mj.mj_step=counted
    if mode=="direct":b=OptimizedLifecyclePopulation(c,w)
    elif mode=="prefix":b=LifecycleSession("lifecycle",c,w)
    elif mode=="restore":b=LifecycleSession.restore("lifecycle",c,q["checkpoint"],q["cut"],w)
    else:raise ValueError("mode")
    start=b.cursor
    need(calls==0 and start==(q["cut"] if mode=="restore" else 0),"loader boundary")
    put("initial_checkpoint.json",b.checkpoint())
    if mode=="prefix":
        before=canon(b.checkpoint());reasons={}
        bad=copy.deepcopy(c);bad["instances"][0]["reserve_quanta"]+=1
        tests={
            "profile":lambda:LifecycleSession("unknown",c,w),
            "observe-owner":lambda:b.observe("unknown"),
            "receipt-owner":lambda:b.receipt("unknown"),
            "command-owner":lambda:b.advance({"unknown":1}),
            "command-value":lambda:b.advance({owners[0]:2}),
            "multiple-positive":lambda:b.advance({owners[0]:1,owners[1]:1}),
            "wear-binding":lambda:LifecycleSession.restore("lifecycle",c,b.checkpoint(),0,not w),
            "config-binding":lambda:LifecycleSession.restore("lifecycle",bad,b.checkpoint(),0,w)}
        for k,fn in tests.items():
            try:fn()
            except ValueError as e:reasons[k]=str(e)
            else:raise AssertionError("accepted negative "+k)
            need(calls==0 and canon(b.checkpoint())==before,"negative mutation")
        put("negatives.json",reasons)
    def observation():
        return dict(cursor=b.cursor,local={a:b.observe(a) for a in owners},receipts={a:b.receipt(a) for a in owners})
    put("initial.json",observation())
    end=q["cut"] if mode=="prefix" else q["steps"]
    with (out/"trace.jsonl").open("wb") as f:
        for k in range(start,end):
            command=q["commands"].get(str(k),{})
            b.advance(command)
            f.write(canon(observation())+b"\n")
            if mode=="direct" and b.cursor==q["cut"]:put("cut.json",b.checkpoint())
    put("final.json",b.checkpoint())
    need(calls==end-start,"native count")
    put("result.json",dict(steps=calls,loader_steps=0,api=API_VERSION))
if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[2]))
