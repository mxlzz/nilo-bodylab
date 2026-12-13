"""Isolated probe of extracted candidate; no expected outcomes."""
import copy,json,sys
from pathlib import Path
stage=Path(sys.argv[1]);sys.path.insert(0,str(stage/"reference"))
from body import canon
from composition_population import CompositionPopulation
from session_composition import CompositionSession,API_VERSION
from dynamic_population import legacy
def main(q,out):
    out.mkdir(parents=True)
    def put(n,x):(out/n).write_bytes(canon(x))
    c,w,mode=q["config"],q["wear"],q["mode"];owners=sorted(b["owner"] for b in c["instances"])
    calls=0;old=legacy.mj.mj_step
    def counted(*a,**kw):
        nonlocal calls
        calls+=1;return old(*a,**kw)
    legacy.mj.mj_step=counted
    if mode=="direct":b=CompositionPopulation(c,w)
    elif mode=="prefix":b=CompositionSession("composition",c,w)
    elif mode=="restore":b=CompositionSession.restore("composition",c,q["checkpoint"],q["cut"],w)
    else:raise ValueError("mode")
    start=b.cursor;assert calls==0 and start==(q["cut"] if mode=="restore" else 0)
    put("request.json",q);put("initial_checkpoint.json",b.checkpoint())
    def obs():
        n=calls
        x=dict(cursor=b.cursor,local={a:b.observe(a) for a in owners},receipts={a:b.receipt(a) for a in owners})
        assert calls==n
        return x
    if mode=="prefix":
        before=canon(b.checkpoint());bad=copy.deepcopy(c);bad["instances"][0]["reserve_quanta"]+=1
        donor=c["donors"][0]["id"];a=owners[0]
        tests={"profile":lambda:CompositionSession("unknown",c,w),"observe-owner":lambda:b.observe("unknown"),"receipt-owner":lambda:b.receipt("unknown"),"command-bool":lambda:b.advance({a:True}),"command-owner":lambda:b.advance({"unknown":1}),"command-range":lambda:b.advance({a:2}),"environment-bool":lambda:b.advance(environment={donor:True}),"environment-owner":lambda:b.advance(environment={"unknown":.01}),"environment-oversize":lambda:b.advance(environment={donor:.31}),"wear-binding":lambda:CompositionSession.restore("composition",c,b.checkpoint(),0,not w),"config-binding":lambda:CompositionSession.restore("composition",bad,b.checkpoint(),0,w)}
        if q["case"]=="C":
            tests.update({"multiple-positive":lambda:b.advance({a:1,owners[1]:1}),"simultaneous":lambda:b.advance({a:1},environment={donor:.01}),"multiple-pulses":lambda:b.advance(environment={donor:.01,c["donors"][1]["id"]:.01})})
        reasons={}
        for name,fn in tests.items():
            try:fn()
            except ValueError as e:reasons[name]=str(e)
            else:raise AssertionError("accepted negative "+name)
            assert calls==0 and canon(b.checkpoint())==before
        put("negatives.json",reasons)
    before=canon(b.checkpoint());put("initial.json",obs());assert canon(b.checkpoint())==before and calls==0
    end=q["cut"] if mode=="prefix" else q["steps"]
    with (out/"trace.jsonl").open("wb") as f:
        for k in range(start,end):
            cmd=q["commands"].get(str(k));env=q["pulses"].get(str(k),{})
            b.advance(cmd,environment=env)
            f.write(canon(obs())+b"\n")
            if mode=="direct" and b.cursor==q["cut"]:put("cut.json",b.checkpoint())
    put("final.json",b.checkpoint());assert calls==end-start
    put("result.json",dict(steps=calls,loader_steps=0,api=API_VERSION))
if __name__=="__main__":main(json.load(sys.stdin),Path(sys.argv[2]))
