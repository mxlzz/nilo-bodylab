"""Fresh process capture/restore driver for A02. No manifest or evaluator imports."""
import copy,sys,json
from pathlib import Path
from persistence import canon,decode,require,SeparatedJoint,Scene,capture,restore,envelope,snapshot
from c3_worker import initial,write,filehash
advances=0
original=Scene.advance
def counted(self):
    global advances
    advances+=1
    return original(self)
Scene.advance=counted
def run(j,out,end,start,checkpoints=None):
    with (out/"trace.jsonl").open("wb") as raw,(out/"public.jsonl").open("wb") as pub:
        for i in range(start+1,end+1):
            row=j.advance_transaction();require(j.s.step==i,"step")
            raw.write(canon(row)+b"\n");pub.write(canon(j.observe_public())+b"\n")
            if checkpoints is not None:checkpoints(row)
    before=snapshot(j);reason=None
    # Guard equivalent to A01 bounded callback, accepts restored nonzero cursor.
    def step():
        require(j.s.step<end,"admitted horizon")
        return j.advance_transaction()
    try:step()
    except ValueError as e:reason=str(e)
    require(reason=="admitted horizon" and canon(before)==canon(snapshot(j)),"horizon mutation")
    write(out/"final.json",j.record());write(out/"horizon.json",dict(before=before,after=snapshot(j),reason=reason))
def main(q,out):
    mode=q["mode"];contract=q["contract"];request=q["command"];horizon=q["horizon"];out.mkdir(parents=True,exist_ok=False)
    if mode=="capture":
        j=SeparatedJoint(contract);neutral=snapshot(j);before=j.observe_public();receipt=None if request is None else j.submit_command(request);after=j.observe_public();end=round(horizon/j.dt)
        write(out/"initial.json",initial(j));w=[];cuts=q["cuts"]
        def checkpoint(row):
            if j.s.step<=max(cuts):w.append(copy.deepcopy(row))
            if j.s.step in cuts:write(out/f"cut-{j.s.step}.json",capture(j,contract,request,horizon,w))
        run(j,out,end,0,checkpoint)
        write(out/"boundary.json",dict(admission=dict(request=request,receipt=receipt,before=before,after=after,neutral={k:neutral[k] for k in ("record","balance","initial_energy","initial_momentum")}),horizon_rejection=None,initial_energy=j.initial_energy,initial_momentum=j.initial_momentum,final_balance=j.balance(),horizon_s=horizon,dt=j.dt))
        result=dict(steps=advances,loader_steps=0)
    elif mode=="restore":
        obj=q["checkpoint"];cut=q["cut"];pre=canon(obj);a=advances;count=Scene.compile_count
        j=restore(contract,request,horizon,cut,obj);require(advances==a and canon(obj)==pre,"restore mutation/steps")
        write(out/"restored.json",capture(j,contract,request,horizon,obj["payload"]["witness"]))
        allocated=Scene.compile_count-count;run(j,out,round(horizon/j.dt),cut)
        result=dict(steps=advances-a,loader_steps=0,allocations=allocated)
    elif mode=="negative":
        obj=q["checkpoint"];cut=q["cut"];pre=canon(q);a=advances;count=Scene.compile_count;reason=None
        try:restore(contract,request,horizon,cut,obj)
        except ValueError as e:reason=str(e)
        require(reason is not None and advances==a and canon(q)==pre,"negative acceptance/mutation")
        result=dict(reason=reason,steps=0,loader_steps=advances-a,allocations=Scene.compile_count-count,unchanged=True)
    else:raise ValueError("mode")
    write(out/"worker.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main(decode(sys.stdin.buffer.read()),Path(sys.argv[1]))
