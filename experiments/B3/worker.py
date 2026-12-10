"""Isolated B3 caller; no oracle or expected output."""
import base64,copy,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from body import legacy,decode,canon,need
from developing import DevelopingBody,perturb_donor,seal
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
            before=alloc;reject(name,lambda:DevelopingBody(v,wear));need(alloc==before,"allocated invalid input")
        initbad("raw-id",lambda v:v["development"]["raw"].update(id="AP"))
        initbad("overlap",lambda v:v["development"]["raw"].update(position_m=[-.5,0]))
        initbad("anchor",lambda v:v["development"]["raw"].update(anchor="AP"))
        initbad("off-axis",lambda v:v["development"]["raw"].update(position_m=[-1,.5]))
        initbad("flag",lambda v:v["development"].update(enabled=1))
        b=DevelopingBody(c,wear);before=canon(b.checkpoint());variants["command"]=dict(command=1)
        reject("command",lambda:b.advance(1));need(canon(b.checkpoint())==before,"command mutation")
        def restorebad(name,fn=None,config=c,cursor=k,reseal=True):
            v=copy.deepcopy(cp)
            if fn:fn(v)
            if reseal:v=seal(v["payload"])
            variants[name]=dict(config=config,cursor=cursor,wear=wear,checkpoint=v)
            reject(name,lambda:DevelopingBody.restore(config,v,cursor,wear))
        other=copy.deepcopy(c);other["body"]["reserve_quanta"]+=1;restorebad("config",config=other)
        restorebad("cursor",cursor=k+1)
        restorebad("schema",lambda v:v["payload"].update(schema="old"))
        restorebad("source",lambda v:v["payload"]["sources"].update({"active.py":"0"*64}))
        restorebad("digest",lambda v:v.update(sha256="0"*64),reseal=False)
        def native(v,fn):
            n=v["payload"]["native"]["payload"];fn(n["record"]);v["payload"]["native"]=seal(n)
        def vec(r):
            raw=base64.b64decode(r["vector"]);r["vector"]=base64.b64encode(struct.pack("<d",float("nan"))+raw[8:]).decode()
        restorebad("history-owner",lambda v:native(v,lambda r:r["history"][0].update(owner="B")))
        restorebad("history-anchor",lambda v:native(v,lambda r:r["history"][0].update(anchor="AP")))
        restorebad("history-cursor",lambda v:native(v,lambda r:r["history"][0].update(step=1)))
        restorebad("recipe",lambda v:native(v,lambda r:r["recipe"][0]["members"][0][1].__setitem__(0,-9)))
        restorebad("stock",lambda v:native(v,lambda r:r["stock"].update(x=-1)))
        restorebad("vector",lambda v:native(v,vec))
        restorebad("ledger",lambda v:v["payload"]["ledger"].update(actuator_heat_J=.123))
        restorebad("receipt",lambda v:v["payload"].update(receipt="invalid"))
        restorebad("duplicate-growth",lambda v:native(v,lambda r:r["history"].append(copy.deepcopy(r["history"][0]))))
        put("variants.json",variants);put("result.json",dict(steps=calls,reasons=reasons,invalid_initial_allocations=0));return
    with (out/"trace.jsonl").open("wb") as stream:
        def instrument(row):stream.write(canon(row)+b"\n")
        start=q.get("cut",0)
        if q["mode"]=="restore":
            b=DevelopingBody.restore(c,q["checkpoint"],start,wear,instrument)
            need(calls==0 and canon(b.checkpoint())==canon(q["checkpoint"]),"fresh readback")
            put("readback.json",b.checkpoint())
        else:b=DevelopingBody(c,wear,instrument)
        put("initial.json",dict(record=b._scene.record(),public=b.observe(),ledger=b._ledger(),receipt=b.action_status))
        for k in range(start,q["steps"]):
            op=q["commands"].get(str(k),"absent")
            if op=="perturb":perturb_donor(b)
            elif op=="push":b.advance(1)
            else:
                need(op=="absent","operation");b.advance()
            if q["mode"]=="capture" and b.cursor in q["cuts"]:
                before=canon([b._scene.record(),b._ledger(),b.action_status])
                put("cut-"+str(b.cursor)+".json",b.checkpoint())
                need(before==canon([b._scene.record(),b._ledger(),b.action_status]),"checkpoint mutation")
        put("final.json",b.checkpoint())
        put("result.json",dict(steps=calls,cursor=b.cursor,loader_steps=0))
    need(calls==q["steps"]-start,"native count")
if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[1]))
