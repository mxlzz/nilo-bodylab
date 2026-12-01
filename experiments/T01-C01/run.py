import copy,json,math,os,sys,tempfile,subprocess
from pathlib import Path
from runtime import Scene,canon,digest
HERE=Path(__file__).resolve().parent
def envelope(p):return dict(payload=p,sha256=digest(canon(p)))
def write(path,obj):
    tmp=path.with_suffix(".tmp");tmp.write_bytes(canon(obj));os.replace(tmp,path)
def evolve(s,stop):
    rec=[];rounds=[];initial=s.record();P=initial["physical"]["P"];L=initial["physical"]["L"];energy=.025*s.units()+initial["physical"]["K"]+s.loss
    maxP=maxL=maxE=maxforce=0.
    while s.step<stop:
        z=s.advance();events=None;growth=[]
        if s.step%round(.02/s.dt)==0:
            pre=s.record();events=s.react();after=s.record()
            for req in s.c["requests"]:
                if s.step==round(req["round"]*.02/s.dt):growth.append(s.grow(req))
            rounds.append(dict(step=s.step,pre=pre,events=events,after_react=after,growth=growth,post=s.record()))
        r=s.record();z=r["physical"]
        maxP=max(maxP,math.dist(z["P"],P));maxL=max(maxL,abs(z["L"]-L));maxE=max(maxE,abs(.025*s.units()+z["K"]+s.loss-energy))
        maxforce=max(maxforce,max(abs(float(x)) for x in s.d.qfrc_constraint))
        rec.append(digest(canon(dict(record=r,events=events,growth=growth))))
    return dict(records=rec,rounds=rounds,final=s.record(),maxP=maxP,maxL=maxL,maxE=maxE,maxforce=maxforce)
def case(c,index,dt):
    stop=round(c["rounds"]*.02/dt);cut=round(.04/dt);s=Scene(c,dt);initial=s.record();baseline=evolve(s,stop)
    s=Scene(c,dt);prefix=evolve(s,cut);obj=envelope(s.payload());neg={}
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/"checkpoint.json";write(path,obj);size=path.stat().st_size
        proc=subprocess.run([sys.executable,str(HERE/"run.py"),"--child",str(path),str(index),repr(dt),str(os.getpid())],capture_output=True,text=True,check=True,timeout=8)
        child=json.loads(proc.stdout)
        for name in ("digest","missing-recipe","wrong-cursor","wrong-owner","vector-length","negative-reserve"):
            bad=copy.deepcopy(obj);p=bad["payload"];r=p["record"]
            if name=="digest":r["step"]+=1
            elif name=="missing-recipe":del r["recipe"]
            elif name=="wrong-cursor":r["step"]+=1
            elif name=="wrong-owner":r["topology"]["owners"]["R1"]="B"
            elif name=="vector-length":r["vector"]="YQ=="
            elif name=="negative-reserve":r["states"]["A"]["E"]=-1
            if name!="digest":bad=envelope(p)
            write(path,bad)
            try:Scene.restore(c,dt,json.loads(path.read_bytes()),cut);neg[name]="accepted"
            except ValueError as e:neg[name]=str(e)
    sequence=prefix["records"]+child["suffix"]["records"]
    return dict(id=c["id"],dt=dt,initial=initial,baseline=baseline,checkpoint=obj,checkpoint_bytes=size,fresh=child["fresh"],native_exact=child["exact"],prefix_equal=prefix["records"]==baseline["records"][:cut],suffix_equal=child["suffix"]["records"]==baseline["records"][cut:],all_equal=sequence==baseline["records"],final_equal=child["suffix"]["final"]==baseline["final"],restored_digest=digest(canon(sequence)),baseline_digest=digest(canon(baseline["records"])),negative=neg)
def main():
    configs=json.loads((HERE/"config.json").read_text())
    if len(sys.argv)>1:
        _,_,path,i,dt,parent=sys.argv;c=configs[int(i)];dt=float(dt);obj=json.loads(Path(path).read_bytes())
        s=Scene.restore(c,dt,obj,round(.04/dt));exact=s.record()==obj["payload"]["record"]
        print(canon(dict(fresh=os.getpid()!=int(parent),exact=exact,suffix=evolve(s,round(c["rounds"]*.02/dt)))).decode());return
    for i,c in enumerate(configs):
        for dt in (.001,.0005):print(canon(case(c,i,dt)).decode())
if __name__=="__main__":main()
