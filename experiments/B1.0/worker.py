"""Isolated native worker. Test caller knows only public observe/advance callbacks."""
import sys,copy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from body import Body,legacy,decode,canon,sha,need
def main(q,out):
    out.mkdir(parents=True,exist_ok=False);mode=q["mode"];config=q["config"]
    calls=0;builds=0;old=legacy.Scene.advance;oldinit=legacy.Scene.__init__
    def counted(self):
        nonlocal calls;calls+=1;return old(self)
    def counted_init(self,*args,**kwargs):
        nonlocal builds;builds+=1;return oldinit(self,*args,**kwargs)
    legacy.Scene.advance=counted;legacy.Scene.__init__=counted_init
    def put(name,x):(out/name).write_bytes(canon(x)+b"\n")
    put("request.json",q)
    if mode=="negative":
        before=canon(q);reason=None
        try:
            if q["operation"]=="restore":Body.restore(config,q["checkpoint"],q["cursor"])
            else:Body(config)
        except ValueError as e:reason=str(e)
        need(reason is not None and before==canon(q) and calls==0,"negative rejected without step/mutation")
        put("result.json",dict(reason=reason,steps=calls,allocations=builds,unchanged=True))
        return
    with (out/"trace.jsonl").open("wb") as stream:
        def instrument(row):stream.write(canon(row)+b"\n")
        if mode=="resume":
            b=Body.restore(config,q["checkpoint"],q["cursor"],instrument)
            need(calls==0,"no mechanical prefix replay")
            put("restored.json",b.checkpoint())
        else:b=Body(config,instrument)
        initial=b.checkpoint();put("initial.json",initial)
        observe=b.observe;advance=b.advance
        def observe_extra():
            pre=canon(b.checkpoint());x=observe();need(canon(observe())==canon(x) and canon(b.checkpoint())==pre,"read-only observation")
        if mode=="replay":observe_extra()
        for _ in range(q["steps"]):
            advance()
            if mode=="replay":observe_extra()
            if mode=="capture" and b.cursor==q.get("cut"):put("cut.json",b.checkpoint())
        put("final.json",b.checkpoint())
        put("result.json",dict(steps=calls,cursor=b.cursor,allocations=builds,loader_steps=0,public=observe(),observation_purity=mode=="replay"))
    need(calls==q["steps"],"actual native step count")
if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[1]))
