"""Isolated B4 caller; no oracle or expected output."""
import base64,copy,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from body import legacy,decode,canon,need
from community import Community,seal
def main(q,out):
    out.mkdir(parents=True,exist_ok=False)
    def put(name,x):(out/name).write_bytes(canon(x)+b"\n")
    calls=0;old=legacy.Scene.advance
    def counted(self):
        nonlocal calls;calls+=1;return old(self)
    legacy.Scene.advance=counted
    put("request.json",q)
    c=q["config"];wear=q["wear"]
    if q["mode"]=="negative":
        cp=q["checkpoint"];k=q["cut"];variants={};reasons={};alloc=0;old_build=legacy.Scene._build
        def counted_build(self,*args,**kw):
            nonlocal alloc;alloc+=1;return old_build(self,*args,**kw)
        legacy.Scene._build=counted_build
        def reject(name,fn):
            try:fn()
            except ValueError as e:reasons[name]=str(e)
            else:raise AssertionError("invalid accepted "+name)
            need(calls==0,"negative advance")
        def initbad(name,fn):
            v=copy.deepcopy(c);fn(v);variants[name]=dict(config=v,wear=wear)
            before=alloc;reject(name,lambda:Community(v,wear));need(alloc==before,"allocated invalid input")
        initbad("duplicate-owner",lambda v:v["instances"][1].update(owner="A"))
        initbad("namespace",lambda v:v["development"]["raw"].update(id="AP"))
        initbad("overlap",lambda v:v["development"]["raw"].update(position_m=[-1.,0]))
        initbad("priority",lambda v:v.update(priority=["A","A"]))
        initbad("orientation",lambda v:v["instances"][0].update(sign=True))
        initbad("raw-owner",lambda v:v["development"]["raw"].update(owner="Z"))
        initbad("raw-anchor",lambda v:v["development"]["raw"].update(anchor="BP"))
        initbad("velocity",lambda v:v["instances"][0].update(velocity=[.2,0,0]))
        b=Community(c,wear);shared=q["shared_config"];b2=Community(shared,False)
        for name,obj,cmd in (("unknown-owner",b,{"Z":1}),("multiple",b,{"A":1,"B":1}),("raw-push",b,{"A":1}),("shared-push",b2,{"A":1})):
            before=canon(obj.checkpoint());variants[name]=dict(config=obj._config,commands=cmd);reject(name,lambda:obj.advance(cmd));need(canon(obj.checkpoint())==before,"command mutation")
        def restorebad(name,fn=None,config=c,cursor=k,reseal=True):
            v=copy.deepcopy(cp)
            if fn:fn(v)
            if reseal:v=seal(v["payload"])
            variants[name]=dict(config=config,cursor=cursor,wear=wear,checkpoint=v)
            reject(name,lambda:Community.restore(config,v,cursor,wear))
        other=copy.deepcopy(c);other["instances"][0]["reserve_quanta"]+=1;restorebad("config",config=other)
        restorebad("cursor",cursor=k+1)
        restorebad("schema",lambda v:v["payload"].update(schema="old"))
        restorebad("source",lambda v:v["payload"]["sources"].update({"active.py":"0"*64}))
        restorebad("digest",lambda v:v.update(sha256="0"*64),reseal=False)
        restorebad("sealed-priority",lambda v:v["payload"]["config"]["priority"].reverse())
        def native(v,fn):
            n=v["payload"]["native"]["payload"];fn(n["record"]);v["payload"]["native"]=seal(n)
        def vecbad(r):
            raw=base64.b64decode(r["vector"]);r["vector"]=base64.b64encode(struct.pack("<d",float("nan"))+raw[8:]).decode()
        restorebad("topology",lambda v:native(v,lambda r:r["topology"]["owners"].update(G="B")))
        restorebad("history",lambda v:native(v,lambda r:r["history"][0].update(owner="B")))
        restorebad("recipe",lambda v:native(v,lambda r:r["recipe"][0]["members"][0][1].__setitem__(0,-9)))
        restorebad("stock",lambda v:native(v,lambda r:r["stock"].update(x=-1)))
        restorebad("ledger",lambda v:v["payload"]["ledger"]["A"].update(actuator_heat_J=.123))
        restorebad("vector",lambda v:native(v,vecbad))
        restorebad("receipt",lambda v:v["payload"]["receipt"].update(A="invalid"))
        put("variants.json",variants);put("result.json",dict(steps=calls,reasons=reasons,invalid_initial_allocations=0));return
    with (out/"trace.jsonl").open("wb") as stream:
        def instrument(row):stream.write(canon(row)+b"\n")
        start=q.get("cut",0)
        if q["mode"]=="restore":
            b=Community.restore(c,q["checkpoint"],start,wear,instrument)
            need(calls==0 and canon(b.checkpoint())==canon(q["checkpoint"]),"fresh readback")
            put("readback.json",b.checkpoint())
        else:b=Community(c,wear,instrument)
        put("initial.json",dict(record=b._scene.record(),public=b._public(),ledger=b._ledger(),receipt=b.action_status))
        for k in range(start,q["steps"]):
            b.advance(q["commands"].get(str(k),{}))
            if q["mode"]=="capture" and b.cursor in q["cuts"]:
                before=canon([b._scene.record(),b._ledger(),b.action_status])
                put("cut-"+str(b.cursor)+".json",b.checkpoint())
                need(before==canon([b._scene.record(),b._ledger(),b.action_status]),"checkpoint mutation")
        put("final.json",b.checkpoint())
        put("result.json",dict(steps=calls,cursor=b.cursor,loader_steps=0))
    need(calls==q["steps"]-start,"native count")
if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[1]))
