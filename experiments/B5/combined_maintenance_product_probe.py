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
from acquisition_population import AcquisitionPopulation
from viability_population import ViabilityPopulation
from combined_maintenance_population import CombinedMaintenancePopulation
from session_combined_maintenance import CombinedMaintenanceSession,API_VERSION,PROFILES,runtime
from dynamic_population import legacy

DIRECT=dict(composition=CompositionPopulation,interaction=InteractionPopulation,general=GeneralPopulation,acquisition=AcquisitionPopulation,viability=ViabilityPopulation,**{"combined-maintenance":CombinedMaintenancePopulation})
assert API_VERSION=="bodylab.session/7" and set(PROFILES)==set(DIRECT) and all(runtime(k) is v for k,v in DIRECT.items())
assert all(Path(sys.modules[v.__module__].__file__).resolve().is_relative_to(stage) for v in DIRECT.values())
def main(q,out):
    out.mkdir(parents=True)
    def put(n,x):(out/n).write_bytes(canon(x))
    c,w,mode,p=q["config"],q["wear"],q["mode"],q["product_profile"]
    base=c["base"] if p in ("viability","combined-maintenance") else c
    owners=sorted(b["owner"] for b in base["instances"])
    calls=0;old=legacy.mj.mj_step
    def counted(*a,**kw):
        nonlocal calls
        calls+=1;return old(*a,**kw)
    legacy.mj.mj_step=counted
    if mode=="direct":b=DIRECT[p](c,w)
    elif mode=="prefix":b=CombinedMaintenanceSession(p,c,w)
    elif mode=="restore":b=CombinedMaintenanceSession.restore(p,c,q["checkpoint"],q["cut"],w)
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
        if p in ("viability","combined-maintenance"):bad["substrate_stock"]+=1
        else:
            e=bad["instances"][0]["reserve_quanta"];bad["instances"][0]["reserve_quanta"]=e-1 if e>0 else 1
        donor=base["donors"][0]["id"];a=owners[0]
        def restore(obj,cur=0):return CombinedMaintenanceSession.restore(p,c,obj,cur,w)
        def corrupt(mut):
            z=copy.deepcopy(cp["payload"]);mut(z);return restore(seal(z))
        def vector(z):
            raw=base64.b64decode(z["record"]["vector"])
            z["record"]["vector"]=base64.b64encode(struct.pack("<d",float("nan"))+raw[8:]).decode()
        tests={
            "profile":("unknown profile",lambda:CombinedMaintenanceSession("unknown",c,w)),
            "observe-owner":("observation owner",lambda:b.observe("unknown")),
            "receipt-owner":("receipt owner",lambda:b.receipt("unknown")),
            "command-bool":("command",lambda:b.advance({a:True})),
            "command-owner":("command",lambda:b.advance({"unknown":1})),
            "command-range":("command",lambda:b.advance({a:2})),
            "wear-binding":("renewal wear",lambda:CombinedMaintenanceSession.restore(p,c,cp,0,not w)) if p in ("viability","combined-maintenance") else ("binding",lambda:corrupt(lambda z:z.update(wear=not w))),
            "config-binding":("binding",lambda:CombinedMaintenanceSession.restore(p,bad,cp,0,w)),
            "source-binding":("binding",lambda:corrupt(lambda z:z["sources"].update({next(iter(z["sources"])):"0"}))),
            "cursor-binding":("cursor",lambda:restore(cp,1)),
            "nonfinite-vector":("finite vector",lambda:corrupt(vector))}
        if len(owners)==2:
            tests["multiple-nonzero"]=("command",lambda:b.advance({owners[0]:.1,owners[1]:-.1}))
        if q["case"]=="M":
            alt=CombinedMaintenanceSession("viability",c,w)
            altcp=alt.checkpoint()
            tests["cross-to-viability"]=("binding",lambda:CombinedMaintenanceSession.restore("viability",c,cp,0,w))
            tests["cross-from-viability"]=("binding",lambda:CombinedMaintenanceSession.restore(p,c,altcp,0,w))
        tests["forbidden-pulse"]=("environment forbidden",lambda:b.advance(environment={donor:.01}))
        tests["command-nan"]=("command",lambda:b.advance({a:float("nan")}))
        tests["command-negative-oversize"]=("command",lambda:b.advance({a:-.201}))
        if p in ("viability","combined-maintenance"):
            tests["yield-bool"]=("fuel yield",lambda:CombinedMaintenanceSession(p,dict(c,fuel_yield=True),w))
            tests["negative-substrate"]=("substrate stock",lambda:CombinedMaintenanceSession(p,dict(c,substrate_stock=-1),w))
        reasons={}
        for name,(expected,fn) in tests.items():
            try:fn()
            except ValueError as e:
                reasons[name]=str(e);put("negatives.json",reasons)
                assert str(e)==expected,(name,expected,str(e))
            else:raise AssertionError("accepted negative "+name)
            assert calls==0 and b.cursor==0 and canon(b.checkpoint())==before
            if q["case"]=="M":assert alt.cursor==0 and alt.checkpoint()==altcp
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
