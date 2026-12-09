"""Isolated B1.1 runtime worker. Request is an external experimental caller."""
import sys,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from body import legacy,decode,canon,need
from active import ActiveBody,perturb_donor
def main(q,out):
    out.mkdir(parents=True,exist_ok=False)
    def put(name,x):(out/name).write_bytes(canon(x)+b"\n")
    calls=0;old=legacy.Scene.advance
    def counted(self):
        nonlocal calls;calls+=1;return old(self)
    legacy.Scene.advance=counted
    put("request.json",q)
    if q["mode"]=="negative":
        b=ActiveBody(q["config"]);before=canon(b.checkpoint());reasons=[]
        for command in q["commands"]:
            try:b.advance(command)
            except ValueError as e:reasons.append(str(e))
            else:raise AssertionError("invalid accepted")
            need(b.cursor==0 and calls==0 and before==canon(b.checkpoint()) and b.action_status is None,"invalid mutation")
        put("result.json",dict(steps=calls,unchanged=True,reasons=reasons))
        return
    with (out/"trace.jsonl").open("wb") as stream:
        def instrument(row):stream.write(canon(row)+b"\n")
        b=ActiveBody(q["config"],instrument);put("initial.json",dict(record=b._scene.record(),public=b.observe(),ledger=b._ledger()))
        def purity():
            before=canon([b._scene.record(),b._ledger(),b.action_status]);o=b.observe()
            need(canon(o)==canon(b.observe()) and before==canon([b._scene.record(),b._ledger(),b.action_status]),"observation mutation")
        if q["mode"]=="replay":purity()
        for k in range(q["steps"]):
            op=q["commands"].get(str(k),q["default"])
            if op=="perturb":perturb_donor(b)
            elif op=="push":b.advance(1)
            elif op=="zero":b.advance(0)
            elif op=="absent":b.advance()
            else:raise ValueError("unknown harness operation")
            if q["mode"]=="replay":purity()
        checkpoint_rejected=None;before=canon([b._scene.record(),b._ledger(),b.action_status])
        try:cp=b.checkpoint()
        except ValueError as e:checkpoint_rejected=str(e)
        else:put("checkpoint.json",cp)
        need(before==canon([b._scene.record(),b._ledger(),b.action_status]),"checkpoint mutation")
        put("final.json",dict(record=b._scene.record(),public=b.observe(),ledger=b._ledger()))
        put("result.json",dict(steps=calls,cursor=b.cursor,checkpoint_rejected=checkpoint_rejected,observation_purity=q["mode"]=="replay"))
    need(calls==q["steps"],"native count")
if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[1]))
