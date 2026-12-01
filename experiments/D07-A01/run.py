import json,math,platform,importlib.metadata as md,importlib.util
from pathlib import Path
import numpy as np
import mujoco as mj
spec=importlib.util.spec_from_file_location("d06",Path(__file__).resolve().parents[1]/"D06-A01"/"run.py")
ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
build,snap=ref.build,ref.snap
def case(id,mode,dt):
    v0={"slow":.16,"fast":.4,"scarce":.4,"low-load":.05}.get(id,.2);R0=.065 if id=="scarce" else .14;R=R0
    P=0. if id=="dry" else .04;mat=dict(bulk=.98-P,precursor=P,link=.02,waste=0.,B=1.);im=mat.copy();owner={"A":"body","B":"body"};Q=D=deficit=basal_paid=0.;k=4.;rest=.5
    m,d=build([-.25,.25],[-v0,v0],0,k,rest,dt);initial=snap(m,d,k,rest);prev=initial
    elapsed=None;events=[];rejected={};first=[];seen=set();generation=0;last_x=.5;last_u=2*v0;maxerr=maxE=maxP=maxC=maxmass=0.;contacts=0;minstock=min(mat.values());minR=R;repaired_steps=0
    def ledger():return dict(R=R,Q=Q,D=D,deficit=deficit,basal_paid=basal_paid,material=mat.copy(),owner=owner.copy())
    for i in range(1,round(.35/dt)+1):
        last_u-=2*k*(last_x-rest)*dt;last_x+=last_u*dt
        mj.mj_step(m,d);mj.mj_forward(m,d);z=snap(m,d,k,rest)
        maxerr=max(maxerr,abs(z["distance"]-last_x),abs(z["v"][1]-z["v"][0]-last_u),abs(z["force"][0]-k*(last_x-rest)),abs(z["force"][1]+k*(last_x-rest)),abs(z["t"]-i*dt),abs(z["x"][0]+last_x/2),abs(z["x"][1]-last_x/2))
        contacts+=z["contacts"];maxP=max(maxP,abs(z["P"]));maxC=max(maxC,abs(z["C"]));maxmass=max(maxmass,abs(sum(z["mass"])-2))
        debit=min(R,.1*dt);R-=debit;Q+=debit;basal_paid+=debit;deficit+=.1*dt-debit
        if elapsed is not None:elapsed+=1
        maxE=max(maxE,abs(R+Q+D+z["K"]+z["U"]-R0-initial["K"]))
        if k and z["U"]>=.01:
            pre=z;b=ledger();D+=z["U"];mat["waste"]+=mat["link"];mat["link"]=0.;owner["B"]="env";k=0.;elapsed=0;generation+=1
            m,d=build(z["x"],z["v"],z["t"],k,rest,dt);z=snap(m,d,k,rest)
            events.append(dict(type="fracture",step=i,pre=pre,post=z,before=b,after=ledger()))
        due=(mode=="local" and elapsed is not None and elapsed>=round(.02/dt)) or (mode=="scheduled" and i in (round(.206/dt),round(.306/dt)))
        if due:
            why="intact" if k else "reach" if z["distance"]>.59 else "precursor" if mat["precursor"]<.02-1e-12 else "reserve" if R<.05 else None
            if why is None:
                pre=z;b=ledger();age=elapsed;mat["precursor"]-=.02;mat["link"]+=.02;R-=.05;Q+=.05;owner["B"]="body";k=4.;rest=z["distance"];elapsed=None
                m,d=build(z["x"],z["v"],z["t"],k,rest,dt);z=snap(m,d,k,rest)
                events.append(dict(type="repair",step=i,age=age,pre=pre,post=z,before=b,after=ledger()))
            else:
                rejected[why]=rejected.get(why,0)+1;key=(generation,why)
                if key not in seen or mode=="scheduled":
                    first.append(dict(step=i,reason=why,generation=generation,age=elapsed,pre=z,post=z,before=ledger(),after=ledger()));seen.add(key)
        maxE=max(maxE,abs(R+Q+D+z["K"]+z["U"]-R0-initial["K"]));minstock=min(minstock,*mat.values());minR=min(minR,R);prev=z
    return dict(id=id,mode=mode,dt=dt,initial=initial,initial_material=im,R0=R0,events=events,rejected=rejected,first_rejections=first,final=prev,**ledger(),maxerr=maxerr,maxE=maxE,maxP=maxP,maxC=maxC,maxmass=maxmass,contacts=contacts,minstock=minstock,minR=minR)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for id in ("nominal","slow","fast","scarce","dry","low-load"):
        for mode in (("local","scheduled","ablated") if id in ("nominal","fast") else ("local","scheduled")):
            for dt in (.001,.0005):print(json.dumps(case(id,mode,dt),sort_keys=True,allow_nan=False))
