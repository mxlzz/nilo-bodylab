"""Isolated B1.2 caller; no oracle or expected output."""
import base64,copy,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from body import legacy,decode,canon,need
from persistent import PersistentBody,perturb_donor,seal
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
        cp=q["checkpoint"];k=q["cut"];variants=[]
        def variant(name,fn=None,config=c,cursor=k,w=wear,reseal=True):
            v=copy.deepcopy(cp)
            if fn:fn(v)
            if reseal:v=seal(v["payload"])
            variants.append((name,config,cursor,w,v))
        variant("cursor",cursor=k+1)
        other=copy.deepcopy(c);other["body"]["reserve_quanta"]+=1;variant("config",config=other)
        variant("wear",w=not wear)
        variant("source",lambda v:v["payload"]["sources"].update({"active.py":"0"*64}))
        variant("schema",lambda v:v["payload"].update(schema="old"))
        variant("digest",lambda v:v.update(sha256="0"*64),reseal=False)
        def native(v,fn):
            n=v["payload"]["native"]["payload"];fn(n["record"]);v["payload"]["native"]=seal(n)
        def vec(r):
            raw=base64.b64decode(r["vector"]);r["vector"]=base64.b64encode(struct.pack("<d",float("nan"))+raw[8:]).decode()
        variant("vector",lambda v:native(v,vec))
        variant("stock",lambda v:native(v,lambda r:r["stock"].update(x=-1)))
        for key in ("actuator_heat_J","external_work_J","external_impulse_Ns"):
            variant(key,lambda v,key=key:v["payload"]["ledger"].update({key:v["payload"]["ledger"][key]+.031}))
        variant("receipt",lambda v:v["payload"].update(receipt="invalid"))
        reasons={}
        for name,config,cursor,w,v in variants:
            try:PersistentBody.restore(config,v,cursor,w)
            except ValueError as e:reasons[name]=str(e)
            else:raise AssertionError("invalid checkpoint accepted "+name)
            need(calls==0,"loader advanced")
        put("variants.json",dict((name,dict(config=config,cursor=cursor,wear=w,checkpoint=v)) for name,config,cursor,w,v in variants))
        put("result.json",dict(steps=calls,reasons=reasons));return
    with (out/"trace.jsonl").open("wb") as stream:
        def instrument(row):stream.write(canon(row)+b"\n")
        start=q.get("cut",0)
        if q["mode"]=="restore":
            b=PersistentBody.restore(c,q["checkpoint"],start,wear,instrument)
            need(calls==0 and canon(b.checkpoint())==canon(q["checkpoint"]),"fresh readback")
            put("readback.json",b.checkpoint())
        else:b=PersistentBody(c,wear,instrument)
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
