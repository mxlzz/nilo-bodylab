"""Full deterministic contrast with two independent fresh-process resumes."""
import copy,json,os,subprocess,sys,tempfile
from pathlib import Path
from fixture import cases
from checkpoint import Joint,cuts,canon,digest,envelope,mj
HERE=Path(__file__).resolve().parent
NEG=("digest","owner","duplicate-member","wrong-group","anchor-offset","altered-rest","growth-history","cursor","growth-cost","loss","negative-reserve","negative-escrow","truncated-vector","nonzero-force","fixture-hash")

def compact(r):
    # Full state/transaction digests retained; repeated integration vectors and
    # recipes omitted only from dense per-step samples, retained in checkpoint/transactions.
    return {k:v for k,v in r.items() if k not in ("vector","recipe")}

def evolve(j,stop,detail):
    records=[];trace=[];rounds=[];fracture=[];growth=[]
    while j.s.step<stop:
        event=j.advance_transaction()
        records.append(digest(canon(event)))
        if detail:
            a=event["actuation"];r=event["record"]["native"]
            trace.append(dict(pre=compact(event["pre"]),post=compact(r),actuation=a))
            if event["physiology"] is not None:
                rounds.append(dict(step=j.s.step,pre=event["pre"],after_react=event["after_react"],events=event["physiology"],observation=event["observation"]))
            fracture.extend(event["fracture"]);growth.extend(event["growth"])
    return dict(records=records,trace=trace,rounds=rounds,fracture=fracture,growth=growth,final=j.record())

def negatives(c,dt,obj,cut):
    out={}
    for name in NEG:
        bad=copy.deepcopy(obj);p=bad["payload"];r=p["native"]["record"];a=p["actuator"]
        if name=="digest":r["step"]+=1
        elif name=="owner":r["topology"]["owners"]["R"]="B"
        elif name=="duplicate-member":r["recipe"][0]["members"].append(copy.deepcopy(r["recipe"][0]["members"][0]))
        elif name=="wrong-group":r["recipe"][-1]["key"]="wrong"
        elif name=="anchor-offset":p["anchor_offset"][1]+=.1
        elif name=="altered-rest":r["fracture"]["rest"]+=.1
        elif name=="growth-history":
            if r["history"]:r["history"][0]["step"]+=1
            else:r["history"].append(dict(step=cut,owner="A",anchor="AP",raw="R"))
        elif name=="cursor":r["step"]+=1
        elif name=="growth-cost":r["states"]["A"]["Q"]+=2;r["states"]["A"]["E"]-=2
        elif name=="loss":r["loss"]+=.01
        elif name=="negative-reserve":r["states"]["A"]["E"]=-1
        elif name=="negative-escrow":a["escrow"]=-1.
        elif name=="truncated-vector":r["vector"]="YQ=="
        elif name=="fixture-hash":p["fixture_hash"]="0"*64
        elif name=="nonzero-force":
            j=Joint.restore(c,dt,obj,cut);j.s.d.qfrc_applied[1]=1.;mj.mj_forward(j.s.m,j.s.d)
            p["native"]=j.s.payload()
        if name!="digest":bad=envelope(p)
        try:Joint.restore(c,dt,bad,cut);out[name]="accepted"
        except ValueError as e:out[name]=str(e)
    return out

def case(c,dt,index):
    stop=round(.24/dt);j=Joint(c,dt);initial=j.record()
    obs0=dict(public=j.obs0,private=j.ray0)
    baseline=evolve(j,stop,True)
    checkpoints=[]
    for cut in cuts(c,dt):
        j=Joint(c,dt);prefix=evolve(j,cut,False);original=envelope(j.payload())
        # Use the identical JSON representation in parent and fresh child.
        obj=json.loads(canon(original))
        assert canon(obj)==canon(original) and obj["sha256"]==original["sha256"]
        before=original["payload"]["native"]["record"]["recipe"]
        after=obj["payload"]["native"]["record"]["recipe"]
        def scalar_types(recipe):
            return [[g["key"],[type(x).__module__+"."+type(x).__name__ for x in g["velocity"]],[[type(x).__module__+"."+type(x).__name__ for x in p] for _,p in g["members"]]] for g in recipe]
        print("JSON_BOUNDARY="+json.dumps(dict(case=c["id"],dt=dt,cut=cut,changed=scalar_types(before)!=scalar_types(after),before=scalar_types(before),after=scalar_types(after))),file=sys.stderr,flush=True)
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"checkpoint.json";path.write_bytes(canon(obj))
            proc=subprocess.run([sys.executable,str(HERE/"driver.py"),"--child",str(path),str(index),str(cut),str(os.getpid())],capture_output=True,text=True,timeout=12,check=False)
            if proc.returncode:raise RuntimeError("fresh child failed: "+proc.stderr)
            child=json.loads(proc.stdout)
            neg=negatives(c,dt,obj,cut)
        seq=prefix["records"]+child["suffix"]["records"]
        checkpoints.append(dict(cut=cut,checkpoint=obj,fresh=child["fresh"],native_exact=child["exact"],
            prefix_equal=prefix["records"]==baseline["records"][:cut],
            suffix_equal=child["suffix"]["records"]==baseline["records"][cut:],
            all_equal=seq==baseline["records"],final_equal=child["suffix"]["final"]==baseline["final"],negative=neg))
    return dict(id=c["id"],dt=dt,initial=initial,observation0=obs0,baseline=baseline,checkpoints=checkpoints)

def main():
    cfg=cases()
    if len(sys.argv)>1:
        _,mode,path,i,cut,parent=sys.argv
        if mode!="--child":raise ValueError("command")
        c,dt=cfg[int(i)];obj=json.loads(Path(path).read_bytes())
        j=Joint.restore(c,dt,obj,int(cut));exact=j.payload()==obj["payload"]
        print(canon(dict(fresh=os.getpid()!=int(parent),exact=exact,suffix=evolve(j,round(.24/dt),False))).decode());return
    for index,(c,dt) in enumerate(cfg):print(canon(case(c,dt,index)).decode(),flush=True)
if __name__=="__main__":main()
