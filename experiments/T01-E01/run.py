"""T01-E01 deterministic paired fresh-process experiment, no reference solver."""
import copy,json,math,os,subprocess,sys,tempfile
from pathlib import Path
from fracture import Scene,canon,digest
HERE=Path(__file__).resolve().parent
def envelope(p):return dict(payload=p,sha256=digest(canon(p)))
def write(path,obj):
    tmp=path.with_suffix(".tmp");tmp.write_bytes(canon(obj));os.replace(tmp,path)
def sample(r):
    f=r["fracture"];z=r["physical"];q=r["connector"]
    return dict(step=r["step"],t=z["t"],pos=z["pos"],bodies=z["bodies"],P=z["P"],L=z["L"],K=z["K"],contacts=z["contacts"],connector=q,owner=r["topology"]["owners"]["S"],inert=("S" in r["topology"]["roles"]["A"]),sat_inventory=r["states"]["A"]["nodes"].get("S"),connected=f["connected"],rest=f["rest"],sink=f["sink"],material=[f[k] for k in ("bulk_units","precursor","link","waste")],broken=f["broken"],rejections=f["rejections"],deficits=f["deficits"],A=[r["states"]["A"][k] for k in ("E","Q")],B=[r["states"]["B"][k] for k in ("E","Q")],stock=r["stock"],fuel=sum(n["fuel"] for s in r["states"].values() for n in s["nodes"].values()))
def evolve(s,stop,detail=True):
    records=[];trace=[];rounds=[];transactions=[]
    while s.step<stop:
        s.advance()
        events=None;pretransition=None
        if s.step%round(.02/s.dt)==0:
            pre=s.record() if detail else None;events=s.react()
            if detail:
                pretransition=s.record();rounds.append(dict(step=s.step,pre=pre,events=events,after_react=pretransition))
        if detail and pretransition is None:pretransition=s.record()
        tx=s.transition();r=s.record()
        if detail:
            trace.append(dict(pre=sample(pretransition),post=sample(r)));transactions.extend(tx)
        records.append(digest(canon(dict(record=r,events=events,transactions=tx))))
    return dict(records=records,trace=trace,rounds=rounds,transactions=transactions,final=s.record())
def case(c,index,dt):
    stop=round(.4/dt);cut=round(.2/dt);s=Scene(c,dt);initial=s.record();baseline=evolve(s,stop)
    s=Scene(c,dt);prefix=evolve(s,cut,False);obj=envelope(s.payload());neg={}
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/"checkpoint.json";write(path,obj);size=path.stat().st_size
        proc=subprocess.run([sys.executable,str(HERE/"run.py"),"--child",str(path),str(index),repr(dt),str(os.getpid())],capture_output=True,text=True,check=False,timeout=8)
        if proc.returncode:raise RuntimeError("fresh child failed: "+proc.stderr)
        child=json.loads(proc.stdout)
        for name in ("digest","wrong-ownership","wrong-partition","negative-precursor","wrong-rest-connected","cursor","truncated-vector"):
            bad=copy.deepcopy(obj);p=bad["payload"];r=p["record"]
            if name=="digest":r["step"]+=1
            elif name=="wrong-ownership":r["topology"]["owners"]["S"]="B"
            elif name=="wrong-partition":r["recipe"][-1]["key"]="wrong"
            elif name=="negative-precursor":r["fracture"]["precursor"]=-1
            elif name=="wrong-rest-connected":r["fracture"]["rest"]+=.1;r["fracture"]["connected"]=not r["fracture"]["connected"]
            elif name=="cursor":r["step"]+=1
            elif name=="truncated-vector":r["vector"]="YQ=="
            if name!="digest":bad=envelope(p)
            write(path,bad)
            try:Scene.restore(c,dt,json.loads(path.read_bytes()),cut);neg[name]="accepted"
            except ValueError as e:neg[name]=str(e)
    seq=prefix["records"]+child["suffix"]["records"]
    return dict(id=c["id"],dt=dt,initial=initial,baseline=baseline,checkpoint=obj,checkpoint_bytes=size,fresh=child["fresh"],native_exact=child["exact"],prefix_equal=prefix["records"]==baseline["records"][:cut],suffix_equal=child["suffix"]["records"]==baseline["records"][cut:],all_equal=seq==baseline["records"],final_equal=child["suffix"]["final"]==baseline["final"],negative=neg)
def main():
    cfg=json.loads((HERE/"config.json").read_text())
    if len(sys.argv)>1:
        _,_,path,i,dt,parent=sys.argv;c=cfg[int(i)];dt=float(dt);obj=json.loads(Path(path).read_bytes())
        s=Scene.restore(c,dt,obj,round(.2/dt));exact=s.record()==obj["payload"]["record"]
        print(canon(dict(fresh=os.getpid()!=int(parent),exact=exact,suffix=evolve(s,round(.4/dt),False))).decode());return
    for i,c in enumerate(cfg):
        for dt in (.001,.0005):print(canon(case(c,i,dt)).decode(),flush=True)
if __name__=="__main__":main()
