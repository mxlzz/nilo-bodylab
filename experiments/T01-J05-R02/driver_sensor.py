"""Paired passive sensing on frozen J03, one strict fresh cut."""
import copy,json,os,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-J03"))
from fixtures_j03 import cases
from checkpoint_j03 import Joint,canon,digest,envelope,mj
from composed import choose
from driver_j03 import compact
NEG=("digest","fixture-hash","wrong-force","wrong-group")
def config():
    return [(dict(copy.deepcopy(c),sensor=enabled),dt) for c,dt in cases() if c["id"] in ("grown-plus","ungrown-plus") for enabled in (False,True)]
def evolve(j,stop,detail):
    records=[];state=[];trace=[];rounds=[];fracture=[];growth=[];remodel=[]
    while j.s.step<stop:
        ev=j.advance_transaction();records.append(digest(canon(ev)))
        state.append(digest(canon({k:v for k,v in ev.items() if k!="observation"})))
        if ev["observation"] is not None:
            rounds.append(dict(step=j.s.step,pre=ev["pre"],after_react=ev["after_react"],events=ev["physiology"],observation=ev["observation"]))
        if detail:
            r=ev["record"]
            trace.append(dict(pre=compact(ev["pre"]),post=compact(r["native"]),actuation=ev["actuation"],actuator=r["actuator"],remodel=r["remodel"]))
            fracture.extend(ev["fracture"]);growth.extend(ev["growth"]);remodel.extend(ev["remodel"])
    return dict(records=records,state=state,trace=trace,rounds=rounds,fracture=fracture,growth=growth,remodel=remodel,final=j.record())
def negatives(c,dt,obj,cut):
    out={}
    for name in NEG:
        bad=copy.deepcopy(obj);p=bad["payload"];r=p["native"]["record"]
        if name=="digest":r["step"]+=1
        elif name=="fixture-hash":p["fixture_hash"]="0"*64
        elif name=="wrong-group":r["recipe"][-1]["key"]="wrong"
        elif name=="wrong-force":
            j=Joint.restore(c,dt,obj,cut);j.s.d.qfrc_applied[1]+=1.;mj.mj_forward(j.s.m,j.s.d);p["native"]=j.s.payload()
        if name!="digest":bad=envelope(p)
        try:Joint.restore(c,dt,bad,cut);out[name]="accepted"
        except ValueError as e:out[name]=str(e)
    return out
def case(c,dt,i):
    stop=round(.60/dt);cut=round(.49/dt)
    j=Joint(c,dt);initial=j.record();obs0=dict(public=j.obs0,private=j.ray0)
    command=choose(copy.deepcopy(j.obs0),c["command"])
    assert command==j.a["command"]==c["command"]
    baseline=evolve(j,stop,True)
    j=Joint(c,dt);prefix=evolve(j,cut,False);obj=json.loads(canon(envelope(j.payload())))
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/"cut.json";p.write_bytes(canon(obj))
        proc=subprocess.run([sys.executable,str(HERE/"driver_sensor.py"),"--child",str(p),str(i),str(cut),str(os.getpid())],capture_output=True,text=True,timeout=20)
        if proc.returncode:raise RuntimeError(proc.stderr)
        child=json.loads(proc.stdout)
    suffix=child["suffix"]
    return dict(id=c["id"],dt=dt,enabled=c["sensor"],command=command,initial=initial,observation0=obs0,baseline=baseline,checkpoint=dict(cut=cut,checkpoint=obj,fresh=child["fresh"],native_exact=child["native_exact"],prefix_equal=prefix["records"]==baseline["records"][:cut],suffix_equal=suffix["records"]==baseline["records"][cut:],state_equal=prefix["state"]+suffix["state"]==baseline["state"],rounds_equal=canon(prefix["rounds"]+suffix["rounds"])==canon(baseline["rounds"]),final_equal=canon(suffix["final"])==canon(baseline["final"]),negative=negatives(c,dt,obj,cut)))
def main():
    cfg=config()
    if len(sys.argv)>1:
        _,mode,path,i,cut,pid=sys.argv
        if mode!="--child":raise ValueError("command")
        c,dt=cfg[int(i)];obj=json.loads(Path(path).read_bytes());j=Joint.restore(c,dt,obj,int(cut));exact=canon(j.payload())==canon(obj["payload"])
        print(canon(dict(fresh=os.getpid()!=int(pid),native_exact=exact,suffix=evolve(j,round(.60/dt),False))).decode());return
    for i,(c,dt) in enumerate(cfg):print(canon(case(c,dt,i)).decode(),flush=True)
if __name__=="__main__":main()
