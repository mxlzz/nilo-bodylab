import copy,importlib.util,json,math,os,subprocess,sys,tempfile
from pathlib import Path
from remodeling import Scene,canon,digest
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def envelope(p):return dict(payload=p,sha256=digest(canon(p)))
def write(path,obj):
    tmp=path.with_suffix(".tmp");tmp.write_bytes(canon(obj));os.replace(tmp,path)
def evolve(s,stop):
    rec=[];rounds=[];trace=[];transitions=[];initial=s.record();energy=.025*s.units()+initial["physical"]["K"]+s.r["escrow"]+s.r["heat"]+s.r["fixture_loss"]-s.r["history_work"]-s.r["probe_work"]
    a=s.spec["owner"];maxP=maxL=maxE=maxforce=maxpen=0.
    while s.step<stop:
        phase=s.r["phase"];z=s.advance();b=z["bodies"][s.idx[a]];sat=z["bodies"][s.idx[s.skey]] if s.skey in s.idx else None
        trace.append([s.step,phase,b["C"][1],b["V"][1],None if sat is None else sat["C"][1],None if sat is None else sat["V"][1],s.r["H"],s.r["history_work"],s.r["internal_work"],s.r["probe_work"],z["K"],z["L"],b["angle"],b["w"]])
        maxforce=max(maxforce,max(abs(float(x)) for x in s.d.qfrc_constraint));maxpen=max(maxpen,max((max(0.,-ct["dist"]) for ct in z["contacts"]),default=0.))
        events=None;tx=[]
        if s.step%round(.02/s.dt)==0:
            pre=s.record();events=s.react();after=s.record();tx=s.transition()
            rounds.append(dict(step=s.step,pre=pre,events=events,after_react=after,post=s.record()))
            transitions.extend(tx)
        r=s.record();z=r["physical"];x=s.r
        maxP=max(maxP,math.hypot(*z["P"]));maxL=max(maxL,abs(z["L"]-.1*max(0,z["t"]-.6)));maxE=max(maxE,abs(.025*s.units()+z["K"]+x["escrow"]+x["heat"]+x["fixture_loss"]-x["history_work"]-x["probe_work"]-energy))
        rec.append(digest(canon(dict(record=r,events=events,tx=tx))))
    return dict(records=rec,rounds=rounds,trace=trace,transitions=transitions,final=s.record(),maxP=maxP,maxL=maxL,maxE=maxE,maxforce=maxforce,maxpen=maxpen)
def case(c,index,dt):
    stop=round(.7/dt);cut=round(.5/dt);s=Scene(c,dt);initial=s.record();baseline=evolve(s,stop)
    s=Scene(c,dt);prefix=evolve(s,cut);obj=envelope(s.payload());neg={}
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/"checkpoint.json";write(path,obj);size=path.stat().st_size
        proc=subprocess.run([sys.executable,str(HERE/"run.py"),"--child",str(path),str(index),repr(dt),str(os.getpid())],capture_output=True,text=True,check=True,timeout=8);child=json.loads(proc.stdout)
        for name in ("digest","partition","negative-escrow","missing-H","phase","vector-length","wrong-owner"):
            bad=copy.deepcopy(obj);p=bad["payload"];r=p["record"]
            if name=="digest":r["step"]+=1
            elif name=="partition":r["recipe"][0]["key"]="wrong"
            elif name=="negative-escrow":r["remodel"]["escrow"]=-1
            elif name=="missing-H":del r["remodel"]["H"]
            elif name=="phase":r["remodel"]["phase"]="history"
            elif name=="vector-length":r["vector"]="YQ=="
            elif name=="wrong-owner":r["topology"]["owners"]["S"]="B"
            if name!="digest":bad=envelope(p)
            write(path,bad)
            try:Scene.restore(c,dt,json.loads(path.read_bytes()),cut);neg[name]="accepted"
            except ValueError as e:neg[name]=str(e)
    sequence=prefix["records"]+child["suffix"]["records"]
    return dict(id=c["id"],dt=dt,initial=initial,baseline=baseline,checkpoint=obj,checkpoint_bytes=size,fresh=child["fresh"],native_exact=child["exact"],prefix_equal=prefix["records"]==baseline["records"][:cut],suffix_equal=child["suffix"]["records"]==baseline["records"][cut:],all_equal=sequence==baseline["records"],final_equal=child["suffix"]["final"]==baseline["final"],negative=neg)
def regression():
    spec=importlib.util.spec_from_file_location("c01_driver",ROOT/"T01-C01/run.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.Scene=Scene
    for i,c in enumerate(json.loads((ROOT/"T01-C01/config.json").read_text())):
        for dt in (.001,.0005):print(canon(m.case(c,i,dt)).decode())
def main():
    configs=json.loads((HERE/"config.json").read_text())
    if len(sys.argv)>1:
        if sys.argv[1]=="--regression":regression();return
        _,_,path,i,dt,parent=sys.argv;c=configs[int(i)];dt=float(dt);obj=json.loads(Path(path).read_bytes())
        s=Scene.restore(c,dt,obj,round(.5/dt));exact=s.record()==obj["payload"]["record"]
        print(canon(dict(fresh=os.getpid()!=int(parent),exact=exact,suffix=evolve(s,round(.7/dt)))).decode());return
    for i,c in enumerate(configs):
        for dt in (.001,.0005):print(canon(case(c,i,dt)).decode())
if __name__=="__main__":main()
