"""Joint trajectories, instrumented separately from the prescribed controller."""
import base64,copy,importlib.util,json,os,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
from adapter import Joint,Scene,canon,digest,envelope,observe,mj
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
spec=importlib.util.spec_from_file_location("e01_trace",ROOT/"T01-E01/run.py")
e01=importlib.util.module_from_spec(spec);spec.loader.exec_module(e01)

def evolve(j,stop,detail):
    records=[];trace=[];rounds=[];transactions=[];s=j.s
    while s.step<stop:
        act=j.advance();events=None;obs=None;pre=None
        if s.step%round(.02/s.dt)==0:
            before=s.record() if detail else None
            public,private=observe(s,j.c["sensor"])
            obs=dict(public=public,private=private)
            events=s.react()
            if detail:
                pre=s.record()
                rounds.append(dict(step=s.step,pre=before,events=events,after_react=pre,observation=obs))
        if detail and pre is None:pre=s.record()
        tx=s.transition();record=j.record()
        if detail:
            trace.append(dict(pre=e01.sample(pre),post=e01.sample(record["native"]),actuation=act))
            transactions.extend(tx)
        records.append(digest(canon(dict(record=record,events=events,transactions=tx,actuation=act,observation=obs))))
    return dict(records=records,trace=trace,rounds=rounds,transactions=transactions,final=j.record())

def negative_cases(c,dt,obj,cut):
    names=("digest","wrong-ownership","wrong-partition","negative-precursor","wrong-rest-connected","cursor","truncated-vector","negative-escrow","wrong-debit","wrong-phase","altered-heat","changed-fixture","nonzero-force","inconsistent-reserve")
    neg={}
    for name in names:
        bad=copy.deepcopy(obj);p=bad["payload"];r=p["native"]["record"];a=p["actuator"]
        if name=="digest":r["step"]+=1
        elif name=="wrong-ownership":r["topology"]["owners"]["S"]="B"
        elif name=="wrong-partition":r["recipe"][-1]["key"]="wrong"
        elif name=="negative-precursor":r["fracture"]["precursor"]=-1
        elif name=="wrong-rest-connected":r["fracture"]["rest"]+=.1;r["fracture"]["connected"]=not r["fracture"]["connected"]
        elif name=="cursor":r["step"]+=1
        elif name=="truncated-vector":r["vector"]="YQ=="
        elif name=="negative-escrow":a["escrow"]=-1.
        elif name=="wrong-debit":a["debit"]+=1
        elif name=="wrong-phase":a["phase"]="active"
        elif name=="altered-heat":a["heat"]+=.01
        elif name=="changed-fixture":p["fixture_hash"]="0"*64
        elif name=="inconsistent-reserve":r["states"]["A"]["E"]+=1
        elif name=="nonzero-force":
            # Create a real native integration vector with nonzero applied force,
            # not a guessed byte offset; preserve all other checkpoint metadata.
            test=Joint.restore(c,dt,obj,cut)
            test.s.d.qfrc_applied[1]=1.
            mj.mj_forward(test.s.m,test.s.d)
            p["native"]=test.s.payload()
        if name!="digest":bad=envelope(p)
        try:Joint.restore(c,dt,bad,cut);neg[name]="accepted"
        except ValueError as e:neg[name]=str(e)
    return neg

def case(c,index,dt):
    stop=round(.4/dt);cut=round(.2/dt)
    j=Joint(c,dt);initial=j.record()
    obs0=dict(public=j.obs0,private=j.ray0)
    baseline=evolve(j,stop,True)
    j=Joint(c,dt);prefix=evolve(j,cut,False);obj=envelope(j.payload())
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/"checkpoint.json";path.write_bytes(canon(obj))
        proc=subprocess.run([sys.executable,str(HERE/"run.py"),"--child",str(path),str(index),repr(dt),str(os.getpid())],capture_output=True,text=True,timeout=12,check=False)
        if proc.returncode:raise RuntimeError("fresh child failed: "+proc.stderr)
        child=json.loads(proc.stdout)
        neg=negative_cases(c,dt,obj,cut)
    seq=prefix["records"]+child["suffix"]["records"]
    return dict(id=c["id"],dt=dt,initial=initial,observation0=obs0,baseline=baseline,checkpoint=obj,fresh=child["fresh"],native_exact=child["exact"],prefix_equal=prefix["records"]==baseline["records"][:cut],suffix_equal=child["suffix"]["records"]==baseline["records"][cut:],all_equal=seq==baseline["records"],final_equal=child["suffix"]["final"]==baseline["final"],negative=neg)

def main():
    cfg=json.loads((HERE/"config.json").read_text())
    if len(sys.argv)>1:
        _,_,path,i,dt,parent=sys.argv;c=cfg[int(i)];dt=float(dt);obj=json.loads(Path(path).read_bytes())
        j=Joint.restore(c,dt,obj,round(.2/dt));exact=j.payload()==obj["payload"]
        print(canon(dict(fresh=os.getpid()!=int(parent),exact=exact,suffix=evolve(j,round(.4/dt),False))).decode());return
    for i,c in enumerate(cfg):
        for dt in (.001,.0005):print(canon(case(c,i,dt)).decode(),flush=True)
if __name__=="__main__":main()
