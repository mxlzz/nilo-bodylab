"""Trusted host interface parity worker; no policy in BodyLab. Separate processes."""
import json,sys,copy
from pathlib import Path
stage=Path(sys.argv[1]);sys.path.insert(0,str(stage/"reference"))
from body import canon,decode,legacy,need
from session import Session,API_VERSION,PROFILES
def main(q,out):
    out.mkdir(parents=True,exist_ok=False)
    def put(n,x):(out/n).write_bytes(canon(x)+b"\n")
    put("request.json",q)
    p,c,mode=q["profile"],q["config"],q["mode"]
    owners=sorted(b["owner"] for b in c["instances"]);calls=0;old=legacy.mj.mj_step
    def counted(*a,**k):
        nonlocal calls;calls+=1;return old(*a,**k)
    legacy.mj.mj_step=counted
    if mode=="direct":b=PROFILES[p](c,False)
    elif mode=="restore":b=Session.restore(p,c,q["checkpoint"],q["cut"],False)
    else:b=Session(p,c,False)
    need(calls==0,"loader steps")
    start=b.cursor;need(start==(q["cut"] if mode=="restore" else 0),"cursor")
    if mode=="restore":put("readback.json",b.checkpoint())
    def observe():
        return dict(cursor=b.cursor,local={a:b.observe(a) for a in owners},receipts={a:(b.action_status[a] if mode=="direct" and p=="community" else None if mode=="direct" else b.receipt(a)) for a in owners})
    if mode=="prefix":
        before=canon(b.checkpoint());reasons={}
        tests={"owner":lambda:b.observe("unknown"),"profile":lambda:Session("unknown",c)}
        if p=="population":tests["positive"]=lambda:b.advance({owners[0]:1})
        for k,fn in tests.items():
            try:fn()
            except ValueError as e:reasons[k]=str(e)
            else:raise AssertionError("invalid accepted "+k)
            need(canon(b.checkpoint())==before and calls==0,"invalid mutation")
        put("negatives.json",reasons)
    put("initial.json",observe())
    end=q["cut"] if mode=="prefix" else q["steps"]
    with (out/"trace.jsonl").open("wb") as f:
        for k in range(start,end):
            # Test driver externally supplies commands; receives only local observations.
            command=q["commands"].get(str(k),{})
            if command:
                obs=b.observe("A");need(set(obs)=={"reserve_J","touch","velocity_body_m_s","body_touch"} and obs["reserve_J"]>=.025 and any(obs["touch"].values()),"test command precondition")
            b.advance(command);f.write(canon(observe())+b"\n")
            if mode=="direct" and b.cursor==q["cut"]:put("cut.json",b.checkpoint())
    put("final.json",b.checkpoint());need(calls==end-start,"actual step count")
    put("result.json",dict(steps=calls,loader_steps=0,api=API_VERSION))
if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[2]))
