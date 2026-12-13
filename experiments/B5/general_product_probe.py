"""Isolated product probe: no archived expected outcomes or scientific oracle."""
import base64,copy,json,struct,sys
from pathlib import Path
stage=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(stage/"reference"))
from body import canon
from persistent import seal
from composition_population import CompositionPopulation
from interaction_population import InteractionPopulation
from general_population import GeneralPopulation
from session_general import GeneralSession,API_VERSION
from dynamic_population import legacy

DIRECT=dict(composition=CompositionPopulation,interaction=InteractionPopulation,general=GeneralPopulation)
def main(q,out):
    out.mkdir(parents=True)
    def put(n,x):(out/n).write_bytes(canon(x))
    c,w,mode,p=q["config"],q["wear"],q["mode"],q["product_profile"]
    owners=sorted(b["owner"] for b in c["instances"])
    calls=0;old=legacy.mj.mj_step
    def counted(*a,**kw):
        nonlocal calls
        calls+=1;return old(*a,**kw)
    legacy.mj.mj_step=counted
    if mode=="direct":b=DIRECT[p](c,w)
    elif mode=="prefix":b=GeneralSession(p,c,w)
    elif mode=="restore":b=GeneralSession.restore(p,c,q["checkpoint"],q["cut"],w)
    else:raise ValueError("mode")
    start=b.cursor;assert calls==0 and start==(q["cut"] if mode=="restore" else 0)
    put("request.json",q);put("initial_checkpoint.json",b.checkpoint())
    def obs():
        n=calls
        x=dict(cursor=b.cursor,local={a:b.observe(a) for a in owners},receipts={a:b.receipt(a) for a in owners})
        assert calls==n
        return x
    if mode=="prefix":
        cp=b.checkpoint();before=canon(cp);bad=copy.deepcopy(c)
        e=bad["instances"][0]["reserve_quanta"];bad["instances"][0]["reserve_quanta"]=e-1 if e>0 else 1
        donor=c["donors"][0]["id"];a=owners[0]
        def restore(obj,cur=0):return GeneralSession.restore(p,c,obj,cur,w)
        def corrupt(mut):
            z=copy.deepcopy(cp["payload"]);mut(z);return restore(seal(z))
        def vector(z):
            raw=base64.b64decode(z["record"]["vector"])
            z["record"]["vector"]=base64.b64encode(struct.pack("<d",float("nan"))+raw[8:]).decode()
        tests={
            "profile":("unknown profile",lambda:GeneralSession("unknown",c,w)),
            "observe-owner":("observation owner",lambda:b.observe("unknown")),
            "receipt-owner":("receipt owner",lambda:b.receipt("unknown")),
            "command-bool":("command",lambda:b.advance({a:True})),
            "command-owner":("command",lambda:b.advance({"unknown":1})),
            "command-range":("command",lambda:b.advance({a:2})),
            "environment-bool":("environment",lambda:b.advance(environment={donor:True})),
            "environment-owner":("environment",lambda:b.advance(environment={"unknown":.01})),
            "environment-oversize":("environment",lambda:b.advance(environment={donor:.31})),
            "wear-binding":("binding",lambda:corrupt(lambda z:z.update(wear=not w))),
            "config-binding":("binding",lambda:GeneralSession.restore(p,bad,cp,0,w)),
            "source-binding":("binding",lambda:corrupt(lambda z:z["sources"].update({next(iter(z["sources"])):"0"}))),
            "cursor-binding":("cursor",lambda:restore(cp,1)),
            "nonfinite-vector":("finite vector",lambda:corrupt(vector))}
        for other,alt in q["alternate_profiles"].items():
            if other!=p:
                tests["cross-"+other]=("binding",lambda other=other,alt=alt:GeneralSession.restore(other,alt["config"],cp,0,alt["wear"]))
        if p!="composition":
            tests["forbidden-pulse"]=("impact environment forbidden",lambda:b.advance(environment={donor:.01}))
        else:
            tests["simultaneous"]=("simultaneous",lambda:b.advance({a:1},environment={donor:.01}))
        if len(owners)==2:
            tests["multiple-positive"]=("multiple positive",lambda:b.advance({a:1,owners[1]:1}))
        if len(c["donors"])==2:
            tests["multiple-pulses"]=("environment",lambda:b.advance(environment={donor:.01,c["donors"][1]["id"]:.01}))
        reasons={}
        for name,(expected,fn) in tests.items():
            try:fn()
            except ValueError as e:
                reasons[name]=str(e);put("negatives.json",reasons)
                assert str(e)==expected,(name,expected,str(e))
            else:raise AssertionError("accepted negative "+name)
            assert calls==0 and b.cursor==0 and canon(b.checkpoint())==before
    before=canon(b.checkpoint());put("initial.json",obs());assert canon(b.checkpoint())==before and calls==0
    end=q["cut"] if mode=="prefix" else q["steps"]
    with (out/"trace.jsonl").open("wb") as f:
        for k in range(start,end):
            cmd=q["commands"].get(str(k));env=q["pulses"].get(str(k),{})
            b.advance(cmd,environment=env)
            f.write(canon(obs())+b"\n")
            if mode=="direct" and b.cursor==q["cut"]:
                n=calls;put("cut.json",b.checkpoint());assert calls==n
    put("final.json",b.checkpoint());assert calls==end-start
    put("result.json",dict(steps=calls,loader_steps=0,api=API_VERSION))
if __name__=="__main__":main(json.load(sys.stdin),Path(sys.argv[2]))
