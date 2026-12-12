"""Isolated B5-D caller; no expected results, no evaluator import."""
import base64,copy,json,os,platform,struct,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from dynamic_population import DynamicPopulation,legacy,seal
from body import canon,decode,need
def main(q,out):
    out.mkdir(parents=True,exist_ok=False)
    def put(n,x):(out/n).write_bytes(canon(x)+b"\n")
    put("request.json",q);c=q["config"];mode=q["mode"];calls=alloc=0
    oldstep=legacy.mj.mj_step;oldbuild=legacy.Scene._build
    def step(*a,**k):
        nonlocal calls;calls+=1;return oldstep(*a,**k)
    def build(*a,**k):
        nonlocal alloc;alloc+=1;return oldbuild(*a,**k)
    legacy.mj.mj_step=step;legacy.Scene._build=build
    if mode=="negative":
        reasons={};variants={}
        def reject(name,fn):
            try:fn()
            except ValueError as e:reasons[name]=str(e)
            else:raise AssertionError("accepted negative "+name)
            need(calls==0,"negative steps")
        def bad(name,mut):
            x=copy.deepcopy(c);mut(x);variants[name]=x;before=alloc
            reject(name,lambda:DynamicPopulation(x));need(alloc==before,"invalid initial allocation")
        bad("duplicate-owner",lambda x:x["instances"][1].update(owner=x["instances"][0]["owner"]))
        bad("duplicate-donor",lambda x:x["donors"][1].update(id=x["donors"][0]["id"]))
        bad("duplicate-raw",lambda x:x["development"][1].update(id=x["development"][0]["id"]))
        bad("namespace",lambda x:x["development"][0].update(id=x["instances"][0]["owner"]+"P"))
        bad("overlap",lambda x:x["instances"][1].update(origin_m=x["instances"][0]["origin_m"],sign=x["instances"][0]["sign"]))
        bad("priority",lambda x:x["priority"].__setitem__(1,x["priority"][0]))
        bad("anchor",lambda x:x["development"][0].update(anchor="missing"))
        b=DynamicPopulation(c);before=canon(b.checkpoint())
        for name,cmd in (("multiple-positive",{"A":1,"B":1}),("unknown-owner",{"unknown":1})):
            variants[name]=cmd;reject(name,lambda:b.advance(cmd));need(canon(b.checkpoint())==before,"invalid command mutation")
        cp=q["checkpoint"];cut=q["cut"]
        def rb(name,mut=None,config=c,cursor=cut,reseal=True):
            x=copy.deepcopy(cp)
            if mut:mut(x)
            if reseal:x=seal(x["payload"])
            variants[name]=dict(config=config,cursor=cursor,checkpoint=x)
            reject(name,lambda:DynamicPopulation.restore(config,x,cursor))
        rb("cursor",cursor=cut+1)
        other=copy.deepcopy(c);other["instances"][0]["reserve_quanta"]+=1
        rb("config",config=other);rb("digest",lambda x:x.update(sha256="0"*64),reseal=False)
        rb("negative-stock",lambda x:x["payload"]["stocks"]["D0"].update(x=-1))
        rb("duplicate-history",lambda x:x["payload"]["history"].append(copy.deepcopy(x["payload"]["history"][0])))
        def nan(x):
            z=base64.b64decode(x["payload"]["vector"]);x["payload"]["vector"]=base64.b64encode(struct.pack("<d",float("nan"))+z[8:]).decode()
        rb("vector",nan);put("variants.json",variants);put("result.json",dict(steps=calls,reasons=reasons,invalid_initial_allocations=0));return
    starttime=time.perf_counter()
    with (out/"trace.jsonl").open("wb") as f:
        def capture(row):f.write(canon(row)+b"\n")
        if mode=="restore":
            b=DynamicPopulation.restore(c,q["checkpoint"],q["cut"],instrument=capture);put("readback.json",b.checkpoint())
        else:b=DynamicPopulation(c,instrument=capture)
        need(calls==0,"loader advanced")
        put("initial.json",b.checkpoint());start=b.cursor
        for i in range(start,q["steps"]):
            b.advance(q["commands"].get(str(i),{}))
            if mode=="capture" and b.cursor in q["cuts"]:put("cut-"+str(b.cursor)+".json",b.checkpoint())
        put("final.json",b.checkpoint())
        need(calls==q["steps"]-start,"native count")
    put("result.json",dict(steps=calls,loader_steps=0,elapsed_s=time.perf_counter()-starttime,python=platform.python_version(),affinity=sorted(os.sched_getaffinity(0)) if hasattr(os,"sched_getaffinity") else None))
if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[1]))
