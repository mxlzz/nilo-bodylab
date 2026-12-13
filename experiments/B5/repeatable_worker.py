"""Isolated native worker; accepts explicit config/command stream only."""
import copy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from repeatable_population import RepeatablePopulation
from lifecycle_population import LifecyclePopulation
from body import canon
from persistent import seal
q=json.load(sys.stdin);out=Path(sys.argv[1]);out.mkdir(parents=True)
(out/"request.json").write_bytes(canon(q))
cfg=q["config"];mode=q.get("mode","capture")
def put(name,data):(out/name).write_bytes(canon(data))
if mode=="negative":
    cp=q["checkpoint"];k=cp["payload"]["record"]["step"];s=RepeatablePopulation.restore(cfg,cp,k)
    def probe(name,fn):
        before=s.checkpoint()
        try:fn()
        except ValueError as e:
            assert s.checkpoint()==before
            results.append(dict(name=name,rejected=True,reason=str(e)));put("negatives.json",results);return
        raise AssertionError("accepted negative "+name)
    results=[]
    for name,c,e in [("bool",{"A":True},None),("owner",{"B":1},None),("range",{"A":2},None),("simultaneous",{"A":1},.1),("nonfinite",None,float("inf")),("oversize",None,.31),("pulse-count",None,.01)]:
        probe(name,lambda c=c,e=e:s.advance(c,e))
    def bad_config():
        c=copy.deepcopy(cfg);c["development"]=[{}];RepeatablePopulation(c)
    probe("config",bad_config)
    def corrupt(name,mutate):
        p=copy.deepcopy(cp["payload"]);mutate(p)
        probe(name,lambda:RepeatablePopulation.restore(cfg,seal(p),k))
    corrupt("count",lambda p:p["paid"].update(A=99))
    corrupt("order",lambda p:p["actions"].reverse())
    corrupt("heat",lambda p:p["heat"].update(A=.3))
    corrupt("environment-sum",lambda p:p["ledger"]["A"].update(external_impulse_Ns=9))
    corrupt("environment-work",lambda p:p["environment"][0].update(work_J=.1))
    corrupt("environment-order",lambda p:p["environment"].reverse())
    corrupt("environment-oversize",lambda p:p["environment"][0].update(impulse_Ns=.31))
    corrupt("source",lambda p:p["sources"].update({"repeatable_population.py":"0"}))
    corrupt("config-binding",lambda p:p["config"]["instances"][0].update(reserve_quanta=99))
    corrupt("physical",lambda p:p["record"]["physical"].update(K=99))
    corrupt("vector",lambda p:p["record"].update(vector="AAAA"))
    corrupt("receipt",lambda p:p["receipt"].update(A="impossible"))
    put("final.json",s.checkpoint())
else:
    with (out/"trace.jsonl").open("wb") as f:
        def emit(r):f.write(canon(r)+b"\n");f.flush()
        cls=LifecyclePopulation if q.get("predecessor") else RepeatablePopulation
        cut=q.get("cut",0)
        s=cls.restore(cfg,q["checkpoint"],cut,instrument=emit) if mode=="restore" else cls(cfg,instrument=emit)
        put("initial.json",s.checkpoint())
        for j in range(cut,q["steps"]):
            cmd=q["commands"].get(str(j));env=q["pulses"].get(str(j))
            emit(dict(stage="input",cursor=j,commands=cmd,environment_impulse=env))
            if q.get("predecessor"):s.advance(cmd)
            else:s.advance(cmd,env)
            if j+1 in q["cuts"]:put("cut-"+str(j+1)+".json",s.checkpoint())
        put("final.json",s.checkpoint())
        before=s.checkpoint();s.observe_all();s.observe_all();assert s.checkpoint()==before
