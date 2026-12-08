"""Separate C2 evaluator; frozen historical manifest and exact state comparisons."""
import copy,json,subprocess,sys
from pathlib import Path
from evaluate_c1 import canon,ck,rows,split

NEUTRAL=dict(reason=None,command=0,debit=0,phase="settled",escrow=0.,heat=0.,work=0.)
PAID=dict(reason=None,command=1.0,debit=4,phase="active",escrow=.1,heat=0.,work=0.)
def first_difference(a,b,path="$"):
    if type(a)!=type(b):return (path,type(a).__name__,type(b).__name__,repr(a)[:200],repr(b)[:200])
    if isinstance(a,dict):
        if set(a)!=set(b):return (path,"keys",sorted(set(a)^set(b)))
        for k in sorted(a):
            d=first_difference(a[k],b[k],path+"."+k)
            if d:return d
    elif isinstance(a,list):
        if len(a)!=len(b):return (path,"length",len(a),len(b))
        for i,(x,y) in enumerate(zip(a,b)):
            d=first_difference(x,y,path+"["+str(i)+"]")
            if d:return d
    elif canon(a)!=canon(b):return (path,repr(a)[:200],repr(b)[:200])
    return None
def eq(a,b,why):
    if canon(a)!=canon(b):raise AssertionError(why+": "+repr(first_difference(a,b)))
def dispatch(stage,q):
    r=subprocess.run([sys.executable,str(stage/"experiments/T04-A01/c2_worker.py")],
        input=canon(q),capture_output=True,timeout=30,cwd=stage)
    if r.returncode:raise RuntimeError(r.stderr.decode(errors="replace"))
    return json.loads(r.stdout)
def rejection(z,why):
    ck(z["accepted"] is None and bool(z["reason"]),why+" rejected")
    eq(z["before"],z["after"],why+" unchanged")
def observation(z,expected,why):
    eq(z["before"],z["after"],why+" read-only")
    eq(z["public"],expected,why+" public")
    eq(z["reread"],expected,why+" copy")
    ck(set(z["public"])=={"range_m","velocity_body_m_s","reserve_J"},why+" boundary")
def verify(r,b,z):
    owner=r["input"]["bindings"]["core_owner"];passive=r["input"]["bindings"]["competitor"]
    n=z["neutral"];p=b["paid"];s=n["record"]
    for k,rk in (("input","input"),("dt","dt"),("operations","operations")):
        eq(n[k],r[rk],"source "+k)
    eq(s["native"],b["pre"],"native pre-debit")
    eq(s["actuator"],NEUTRAL,"neutral actuator")
    eq(n["obs0"],b["obs"],"pre-debit observation")
    eq(n["ray0"],b["ray"],"private ray baseline")
    ck(s["native"]["step"]==0 and s["native"]["physical"]["t"]==0,"initial time")
    ck(s["native"]["states"][owner]["E"]==40,"neutral reserve")
    ck(n["obs0"]["reserve_J"]==1.0,"neutral public reserve")
    eq(n["initial_energy"],p["initial_energy"],"initial energy")
    eq(n["initial_momentum"],p["initial_momentum"],"initial momentum")
    ck(abs(n["balance"]["residual"])<=1e-10 and abs(p["balance"]["residual"])<=1e-10,"initial energy closure")
    observation(z["observation"],b["obs"],"neutral observation")
    zero=z["zero"];ck(zero["accepted"] is False and zero["reason"] is None,"zero no-op")
    eq(zero["before"],n,"zero initial");eq(zero["before"],zero["after"],"zero unchanged")
    paid=z["paid"];ck(paid["accepted"] is True and paid["reason"] is None,"positive command")
    eq(paid["before"],n,"paid pre-state");eq(paid["after"],p,"exact legacy paid")
    expected=copy.deepcopy(s);expected["native"]["states"][owner]["E"]-=4;expected["actuator"]=PAID
    eq(paid["after"]["record"],expected,"only reserve and actuator changed")
    ck(paid["after"]["record"]["native"]["states"][owner]["E"]==36,"paid reserve")
    expected_obs=copy.deepcopy(b["obs"]);expected_obs["reserve_J"]=.025*36
    observation(z["paid_obs"],expected_obs,"paid observation")
    expected_requests=dict(bool=dict(owner=owner,command=True),fractional=dict(owner=owner,command=.5),
        negative=dict(owner=owner,command=-1),above=dict(owner=owner,command=2),
        unknown=dict(owner="UnknownOwner",command=1),passive=dict(owner=passive,command=1),
        extra=dict(owner=owner,command=1,extra=0),missing=dict(owner=owner),duplicate=dict(owner=owner,command=1))
    eq(sorted(z["rejects"]),sorted(expected_requests),"negative coverage")
    for k,v in z["rejects"].items():
        eq(v["request"],expected_requests[k],k+" request");rejection(v,k)
        eq(v["before"],p if k=="duplicate" else n,k+" reference")
    if r["index"]==2:
        late=z["late"];ck(z["native_steps"]==1 and late is not None,"late setup")
        rej=late["rejection"];rejection(rej,"late")
        eq(rej["request"],dict(owner=owner,command=1),"late request")
        eq(rej["before"]["record"],late["row"]["record"],"late state")
        ck(rej["before"]["record"]["native"]["step"]==1,"late step")
        eq(rej["before"]["record"]["actuator"],NEUTRAL,"late neutral")
    else:ck(z["late"] is None and z["native_steps"]==0,"no extra steps")
    ck(b["native_steps"]==0,"baseline steps")
def main(stage,out):
    ck(not (stage/"results").exists(),"isolated runtime")
    records=[]
    for r in rows():
        b=dispatch(stage,dict(mode="baseline",input=r["input"],dt=r["dt"],operations=r["operations"]))
        q=split(r["description"]);z=dispatch(stage,dict(mode="successor",contract=q,late=r["index"]==2))
        verify(r,b,z);records.append(dict(index=r["index"],baseline=b,successor=z,contract=q))
    p=dict(request=dict(owner="A",command=1),owner="A",step=0,connected=True,
           connector_owned=True,reserve=4,actuator=NEUTRAL)
    cases=[dict(p,reserve=3),dict(p,connected=False)]
    pure=dispatch(stage,dict(mode="pure",cases=cases))
    ck(pure["native_steps"]==0 and len(pure["pure"])==2,"pure coverage")
    for q,z in zip(cases,pure["pure"]):
        eq(q,z["request"],"pure request")
        ck(z["unchanged"] and z["accepted"] is None and bool(z["reason"]),"pure rejected")
    verdict=dict(pass_all=True,rows=4,native_rejections=37,pure_rejections=2,
                 native_steps=1,zero_noops=4,positive_commands=4)
    out.write_bytes(canon(dict(records=records,pure=pure,verdict=verdict)))
    print("C2_VERDICT="+json.dumps(verdict,sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),Path(sys.argv[2]))
