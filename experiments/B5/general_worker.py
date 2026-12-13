"""Isolated caller for virtual-body composition; no expected outcomes or evaluator."""
import copy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from composition_population import CompositionPopulation
from general_population import GeneralPopulation
from lifecycle_population import LifecyclePopulation
from repeatable_population import RepeatablePopulation
from body import canon
from persistent import seal
from dynamic_population import legacy
def main(q,out):
    out.mkdir(parents=True)
    def put(n,x):(out/n).write_bytes(canon(x))
    put("request.json",q);cfg=q["config"];wear=q["wear"];mode=q.get("mode","capture")
    calls=0;step=legacy.mj.mj_step
    def counted(*a,**kw):
        nonlocal calls
        calls+=1;return step(*a,**kw)
    legacy.mj.mj_step=counted
    cls=GeneralPopulation
    if mode=="negative":
        cp=q["checkpoint"];k=cp["payload"]["record"]["step"];early=q["early_checkpoint"];s=cls.restore(cfg,early,early["payload"]["record"]["step"],wear);reasons={}
        def probe(name,fn):
            before=canon(s.checkpoint())
            try:fn()
            except ValueError as e:
                assert canon(s.checkpoint())==before and calls==0
                reasons[name]=str(e);put("negatives.json",dict(steps=calls,reasons=reasons));return
            raise AssertionError("accepted negative "+name)
        for name,c,e in [("owner",{"X":1},{}),("value",{"Lumen":True},{}),("multiple",{"Lumen":1,"Vale":1},{}),("environment",{},{"East":.01})]:
            probe(name,lambda c=c,e=e:s.advance(c,e))
        s=cls.restore(cfg,cp,k,wear)
        bad=copy.deepcopy(cfg);bad["instances"][1]["origin_m"]=bad["instances"][0]["origin_m"]
        probe("overlap",lambda:cls(bad,wear))
        def invalid(name,mut):
            bad=copy.deepcopy(cfg);mut(bad);probe(name,lambda:cls(bad,wear))
        invalid("graph",lambda c:c["instances"][0]["template"].update(edges=[]))
        invalid("transport",lambda c:c["instances"][0]["template"].update(links=[]))
        invalid("extra-port",lambda c:c["instances"][0]["template"]["nodes"][1].update(role="port"))
        invalid("COM",lambda c:c["instances"][0]["template"]["nodes"][1].update(p=[-.5,.1]))
        invalid("namespace",lambda c:c["instances"][1].update(owner="Lumen"))
        invalid("anchor",lambda c:c["development"][0].update(anchor="LumenP"))
        probe("cursor",lambda:cls.restore(cfg,cp,k+1,wear))
        bad=copy.deepcopy(cfg);bad["instances"][0]["reserve_quanta"]=7
        probe("config",lambda:cls.restore(bad,cp,k,wear))
        probe("digest",lambda:cls.restore(cfg,dict(cp,sha256="0"),k,wear))
        def corrupt(name,mut):
            p=copy.deepcopy(cp["payload"]);mut(p);probe(name,lambda:cls.restore(cfg,seal(p),k,wear))
        corrupt("source",lambda p:p["sources"].update({"general_population.py":"0"}))
        corrupt("material",lambda p:p["record"]["states"]["Lumen"].update(E=99))
        corrupt("paid",lambda p:p["paid"].update(Lumen=99))
        corrupt("exchange",lambda p:p.update(exchange=99.))
        corrupt("stock",lambda p:p["record"]["stocks"]["East"].update(x=99))
        corrupt("force-history",lambda p:p["collisions"][0]["forces"].update(Lumen=99.))
        import base64,struct
        corrupt("nonfinite-vector",lambda p:p["record"].update(vector=base64.b64encode(struct.pack("<d",float("nan"))+base64.b64decode(p["record"]["vector"])[8:]).decode()))
        return
    predecessor=q.get("predecessor")
    cut=q.get("cut",0)
    with (out/"trace.jsonl").open("wb") as f:
        def emit(row):f.write(canon(row)+b"\n");f.flush()
        s=cls.restore(cfg,q["checkpoint"],cut,wear,instrument=emit) if mode=="restore" else cls(cfg,wear,instrument=emit)
        assert calls==0
        put("initial.json",s.checkpoint())
        for j in range(cut,q["steps"]):
            cmd=q["commands"].get(str(j));env=q["pulses"].get(str(j),{})
            emit(dict(stage="input",cursor=j,commands=cmd,environment=env))
            if predecessor=="lifecycle":s.advance(cmd)
            elif predecessor=="repeatable":s.advance(cmd,env.get("D"))
            else:s.advance(cmd,env)
            if j+1 in q["cuts"]:put("cut-"+str(j+1)+".json",s.checkpoint())
        before=s.checkpoint();s.observe_all();s.observe_all();assert s.checkpoint()==before
        put("final.json",before);assert calls==q["steps"]-cut;put("counts.json",dict(steps=calls,restored=mode=="restore"))
if __name__=="__main__":main(json.load(sys.stdin),Path(sys.argv[1]))
