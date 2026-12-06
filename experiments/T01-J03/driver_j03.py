"""J03 deterministic full trajectories, three fresh-process cuts and explicit malformed controls."""
import copy,json,os,subprocess,sys,tempfile
from pathlib import Path
from fixtures_j03 import cases
from checkpoint_j03 import Joint,cuts,canon,digest,envelope,mj
HERE=Path(__file__).resolve().parent
NEG=("digest","owner","duplicate-member","wrong-group","anchor-offset","altered-rest","growth-history",
     "remodel-history","remodel-phase","H","gate-reserve","negative-escrow","heat-work","loss",
     "cursor","truncated-vector","wrong-force","fixture-hash")
def compact(r):
    return {k:v for k,v in r.items() if k not in ("vector","recipe")}
def evolve(j,stop,detail):
    records=[];trace=[];rounds=[];fracture=[];growth=[];remodel=[]
    while j.s.step<stop:
        event=j.advance_transaction()
        records.append(digest(canon(event)))
        if detail:
            r=event["record"]
            trace.append(dict(pre=compact(event["pre"]),post=compact(r["native"]),actuation=event["actuation"],
                actuator=r["actuator"],remodel=r["remodel"]))
            if event["physiology"] is not None:
                rounds.append(dict(step=j.s.step,pre=event["pre"],after_react=event["after_react"],events=event["physiology"],observation=event["observation"]))
            fracture.extend(event["fracture"]);growth.extend(event["growth"]);remodel.extend(event["remodel"])
    return dict(records=records,trace=trace,rounds=rounds,fracture=fracture,growth=growth,remodel=remodel,final=j.record())
def negatives(c,dt,obj,cut):
    out={}
    for name in NEG:
        bad=copy.deepcopy(obj);p=bad["payload"];r=p["native"]["record"];m=p["remodel"]
        if name=="digest":r["step"]+=1
        elif name=="owner":r["topology"]["owners"]["T"]="B"
        elif name=="duplicate-member":r["recipe"][0]["members"].append(copy.deepcopy(r["recipe"][0]["members"][0]))
        elif name=="wrong-group":r["recipe"][-1]["key"]="wrong"
        elif name=="anchor-offset":p["anchor_offset"][1]+=.1
        elif name=="altered-rest":r["fracture"]["rest"]+=.1
        elif name=="growth-history":
            if r["history"]:r["history"][0]["step"]+=1
            else:r["history"].append(dict(step=cut,owner="A",anchor="AP",raw="R"))
        elif name=="remodel-history":m["events"].append(dict(kind="paid-lock",step=cut,loss=0.))
        elif name=="remodel-phase":m["phase"]="impossible"
        elif name=="H":m["H"]=.123 if m["H"] is None else m["H"]+.123
        elif name=="gate-reserve":
            if m["gate"] is None:m["gate"]={"E":1}
            else:m["gate"]["E"]+=1
        elif name=="negative-escrow":m["escrow"]=-1.
        elif name=="heat-work":m["heat"]+=.1
        elif name=="loss":r["loss"]+=.01
        elif name=="cursor":r["step"]+=1
        elif name=="truncated-vector":r["vector"]="YQ=="
        elif name=="fixture-hash":p["fixture_hash"]="0"*64
        elif name=="wrong-force":
            j=Joint.restore(c,dt,obj,cut);j.s.d.qfrc_applied[1]+=1.;mj.mj_forward(j.s.m,j.s.d)
            p["native"]=j.s.payload()
        if name!="digest":bad=envelope(p)
        try:Joint.restore(c,dt,bad,cut);out[name]="accepted"
        except ValueError as e:out[name]=str(e)
    return out
def case(c,dt,index):
    stop=round(.60/dt);j=Joint(c,dt);initial=j.record()
    obs0=dict(public=j.obs0,private=j.ray0)
    baseline=evolve(j,stop,True);checkpoints=[]
    for cut in cuts(dt):
        j=Joint(c,dt);prefix=evolve(j,cut,False);original=envelope(j.payload())
        obj=json.loads(canon(original))
        if canon(obj)!=canon(original) or obj["sha256"]!=original["sha256"]:raise ValueError("canonical boundary")
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"checkpoint.json";path.write_bytes(canon(obj))
            proc=subprocess.run([sys.executable,str(HERE/"driver_j03.py"),"--child",str(path),str(index),str(cut),str(os.getpid())],capture_output=True,text=True,timeout=20,check=False)
            if proc.returncode:raise RuntimeError("fresh child failed: "+proc.stderr)
            child=json.loads(proc.stdout);neg=negatives(c,dt,obj,cut)
        seq=prefix["records"]+child["suffix"]["records"]
        checkpoints.append(dict(cut=cut,checkpoint=obj,fresh=child["fresh"],native_exact=child["exact"],
            prefix_equal=prefix["records"]==baseline["records"][:cut],suffix_equal=child["suffix"]["records"]==baseline["records"][cut:],
            all_equal=seq==baseline["records"],final_equal=canon(child["suffix"]["final"])==canon(baseline["final"]),negative=neg))
    return dict(id=c["id"],dt=dt,initial=initial,observation0=obs0,baseline=baseline,checkpoints=checkpoints)
def main():
    cfg=cases()
    if len(sys.argv)>1:
        _,mode,path,i,cut,parent=sys.argv
        if mode!="--child":raise ValueError("command")
        c,dt=cfg[int(i)];obj=json.loads(Path(path).read_bytes())
        j=Joint.restore(c,dt,obj,int(cut));exact=canon(j.payload())==canon(obj["payload"])
        print(canon(dict(fresh=os.getpid()!=int(parent),exact=exact,suffix=evolve(j,round(.60/dt),False))).decode());return
    for index,(c,dt) in enumerate(cfg):print(canon(case(c,dt,index)).decode(),flush=True)
if __name__=="__main__":main()
