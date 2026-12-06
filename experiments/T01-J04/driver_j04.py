"""J04 native continuation, complete per-step records and strict fresh cuts."""
import copy,json,os,subprocess,sys,tempfile
from pathlib import Path
from continuation import Continuation,canon,digest,envelope,mj
from reference_j04 import load_cuts,CASES
HERE=Path(__file__).resolve().parent
NEG=("digest","stock","drive","waste","precursor","integrity","exchange-P","exchange-K","owner","group","history","cursor","vector","force","fixture")
def negatives(c,dt,kind,original,obj,step):
    out={}
    for key in NEG:
        bad=copy.deepcopy(obj);p=bad["payload"];r=p["native"]["record"]
        if key=="digest":r["step"]+=1
        elif key=="stock":r["stock"]["x"]+=1
        elif key=="drive":r["stock"]["d"]+=1
        elif key=="waste":r["stock"]["z"]+=1
        elif key=="precursor":r["states"]["A"]["nodes"]["AP"]["precursor"]+=1
        elif key=="integrity":r["states"]["A"]["nodes"]["AC"]["integrity"]+=1
        elif key=="exchange-P":p["exchange"]["dP"][1]+=.1
        elif key=="exchange-K":p["exchange"]["dK"]+=.1
        elif key=="owner":r["topology"]["owners"]["AP"]="B"
        elif key=="group":r["recipe"][0]["key"]="wrong"
        elif key=="history":r["history"][0]["step"]+=1
        elif key=="cursor":r["step"]+=1
        elif key=="vector":r["vector"]="YQ=="
        elif key=="fixture":p["fixture_hash"]="0"*64
        elif key=="force":
            probe=Continuation.restore(dt,kind,original,obj,step);s=probe.s
            s.d.qfrc_applied[0]=1.;mj.mj_forward(s.m,s.d);p["native"]=json.loads(canon(s.payload()))
            p["rounds"][-1]["post"]["native"]=copy.deepcopy(p["native"]["record"])
        if key!="digest":bad=envelope(p)
        try:Continuation.restore(dt,kind,original,bad,step);out[key]="accepted"
        except ValueError as e:out[key]=str(e)
    return out
def evolve(c,stop,detail):
    records=[];trace=[]
    while c.s.step<stop:
        ev=c.advance();records.append(digest(canon(ev)))
        if detail:trace.append(ev)
    return dict(records=records,trace=trace,final=c.record())
def case(dt,kind,original,path):
    c=Continuation(dt,kind,original);before=c.before;initial=c.initial;exchange=c.exchange
    baseline=evolve(c,round(.80/dt),True);checkpoints=[]
    for t in (.68,.76):
        cut=round(t/dt);c=Continuation(dt,kind,original);prefix=evolve(c,cut,False)
        obj=json.loads(canon(envelope(c.payload())))
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"checkpoint.json";p.write_bytes(canon(obj))
            proc=subprocess.run([sys.executable,str(HERE/"driver_j04.py"),"--child",str(path),str(p),str(dt),kind,str(cut),str(os.getpid())],capture_output=True,text=True,timeout=20)
            if proc.returncode:raise RuntimeError(proc.stderr)
            child=json.loads(proc.stdout)
        offset=cut-round(.56/dt);suffix=child["suffix"]
        checkpoints.append(dict(cut=cut,checkpoint=obj,fresh=child["fresh"],native_exact=child["native_exact"],prefix_equal=prefix["records"]==baseline["records"][:offset],suffix_equal=suffix["records"]==baseline["records"][offset:],final_equal=canon(suffix["final"])==canon(baseline["final"]),negative=negatives(c,dt,kind,original,obj,cut)))
    return dict(dt=dt,kind=kind,original_sha=original["sha256"],before=before,initial=initial,exchange=exchange,baseline=baseline,checkpoints=checkpoints)
def main():
    if len(sys.argv)>1 and sys.argv[1]=="--child":
        _,_,path,cp,dt,kind,cut,pid=sys.argv;dt=float(dt);cut=int(cut);original=load_cuts(path)[dt]
        obj=json.loads(Path(cp).read_bytes());c=Continuation.restore(dt,kind,original,obj,cut);exact=canon(c.payload())==canon(obj["payload"])
        print(canon(dict(fresh=os.getpid()!=int(pid),native_exact=exact,suffix=evolve(c,round(.80/dt),False))).decode());return
    path=Path(sys.argv[1]).resolve();cuts=load_cuts(path)
    for dt in (.001,.0005):
        for kind in CASES:print(canon(case(dt,kind,cuts[dt],path)).decode(),flush=True)
if __name__=="__main__":main()
