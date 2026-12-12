"""Isolated population caller; no evaluator or expected values."""
import base64,copy,json,os,platform,struct,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from population import Population,legacy,seal
from body import canon,decode,need
def main(q,out):
    out.mkdir(parents=True,exist_ok=False)
    def put(n,v):(out/n).write_bytes(canon(v)+b"\n")
    put("request.json",q)
    c=q["config"];wear=q["wear"];mode=q["mode"]
    if mode=="negative":
        variants={};reasons={};alloc=0;steps=0
        oldbuild=legacy.Scene._build;oldstep=legacy.mj.mj_step
        def build(*a,**k):
            nonlocal alloc;alloc+=1;return oldbuild(*a,**k)
        def advance(*a,**k):
            nonlocal steps;steps+=1;return oldstep(*a,**k)
        legacy.Scene._build=build;legacy.mj.mj_step=advance
        def reject(name,fn):
            try:fn()
            except ValueError as e:reasons[name]=str(e)
            else:raise AssertionError("negative accepted "+name)
            need(steps==0,"negative native advance")
        def bad(name,mut):
            x=copy.deepcopy(c);mut(x);variants[name]=dict(config=x)
            before=alloc;reject(name,lambda:Population(x,wear));need(before==alloc,"invalid allocated")
        bad("duplicate-owner",lambda x:x["instances"][1].update(owner=x["instances"][0]["owner"]))
        bad("duplicate-donor",lambda x:x["donors"][1].update(id=x["donors"][0]["id"]))
        bad("namespace",lambda x:x["donors"][0].update(id=x["instances"][0]["owner"]+"P"))
        bad("overlap",lambda x:x["instances"][1].update(origin_m=x["instances"][0]["origin_m"],sign=x["instances"][0]["sign"]))
        bad("priority",lambda x:x["priority"].__setitem__(1,x["priority"][0]))
        bad("velocity",lambda x:x["instances"][0].update(velocity=[.2,0,0]))
        def ambiguous(x):
            x["donors"][1]["position_m"]=[-.5,.5]
        bad("ambiguous",ambiguous)
        cp=q["checkpoint"];k=q["cut"]
        def restorebad(name,mut=None,config=c,cursor=k,reseal=True):
            x=copy.deepcopy(cp)
            if mut:mut(x)
            if reseal:x=seal(x["payload"])
            variants[name]=dict(config=config,cursor=cursor,checkpoint=x)
            reject(name,lambda:Population.restore(config,x,cursor,wear))
        other=copy.deepcopy(c);other["instances"][0]["reserve_quanta"]+=1
        restorebad("cursor",cursor=k+1)
        restorebad("config",config=other)
        restorebad("digest",lambda x:x.update(sha256="0"*64),reseal=False)
        def vectorbad(x):
            b=base64.b64decode(x["payload"]["vector"]);x["payload"]["vector"]=base64.b64encode(struct.pack("<d",float("nan"))+b[8:]).decode()
        restorebad("vector",vectorbad)
        restorebad("stock",lambda x:x["payload"]["stocks"][c["donors"][0]["id"]].update(x=-1))
        restorebad("inventory",lambda x:x["payload"]["states"][c["instances"][0]["owner"]]["nodes"][c["instances"][0]["owner"]+"P"].update(waste=99))
        put("variants.json",variants);put("result.json",dict(steps=steps,reasons=reasons,invalid_initial_allocations=0));return
    with (out/"rounds.jsonl").open("wb") as f:
        def instrument(row):f.write(canon(row)+b"\n")
        sampled=mode!="plain";cb=instrument if sampled else None
        calls=0;oldstep=legacy.mj.mj_step
        def counted(*a,**k):
            nonlocal calls;calls+=1;return oldstep(*a,**k)
        legacy.mj.mj_step=counted
        t=time.perf_counter()
        if mode=="restore":
            b=Population.restore(c,q["checkpoint"],q["cut"],wear,cb);need(b.cursor==q["cut"],"restore cursor")
        else:b=Population(c,wear,cb)
        build=time.perf_counter()-t;start=b.cursor;loader_steps=calls;need(loader_steps==0,"loader advance")
        if mode=="restore":put("readback.json",b.checkpoint())
        put("initial.json",b.checkpoint())
        # Wall time includes native step/forward and physiology. Sampled serialization is separate workload.
        t=time.perf_counter()
        for i in range(start,q["steps"]):
            b.advance()
            if mode=="sample" and b.cursor in q.get("cuts",[]):put("cut-"+str(b.cursor)+".json",b.checkpoint())
        elapsed=time.perf_counter()-t
        put("final.json",b.checkpoint())
        need(calls==b.cursor-start,"native count")
        put("result.json",dict(steps=calls,loader_steps=loader_steps,build_s=build,loop_s=elapsed,hardware=dict(cpu=platform.processor(),machine=platform.machine(),python=platform.python_version(),affinity=sorted(os.sched_getaffinity(0)) if hasattr(os,"sched_getaffinity") else None),nbody=b.m.nbody,ngeom=b.m.ngeom))
if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[1]))
