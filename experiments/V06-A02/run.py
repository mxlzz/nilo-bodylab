import json,math,os,platform,copy,sys,time,hashlib,importlib.util,importlib.metadata as md
from pathlib import Path
import numpy as np
import mujoco as mj
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"V01-A01a"))
sp=importlib.util.spec_from_file_location("v01",ROOT/"V01-A01a"/"run.py");v=importlib.util.module_from_spec(sp);sp.loader.exec_module(v)
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def build(c):
    groups=[];vel=[];owners={};roles={};states={};stocks={};clusters=[];geom_cluster={}
    resource=c["kind"]=="resource"
    for k in range(c["N"]//2):
        y=4.*k;prefix=f"K{k:03d}";entry=[]
        for a in ("A","B"):
            owner=prefix+a
            if resource:
                p={owner+"_C":[-1 if a=="A" else 1,y],owner+"_P":[-.5 if a=="A" else .5,y]}
            else:
                p={f"{owner}_{i}":[-.5+.5*i if a=="A" else .7+.5*i,y] for i in range(2 if a=="A" else 3)}
            ids=sorted(p);roles[owner]={i:("port" if i.endswith("_P") else "converter") if resource else "inert" for i in ids}
            v.g07.validate(dict(nodes=[dict(id=i,p=p[i],m=1.,r=.25) for i in ids],edges=[dict(a=i,b=j,kind="rigid") for i,j in zip(ids,ids[1:])]))
            entry.append((owner,len(groups)));groups.append([(i,p[i]) for i in ids]);vel.append([.1 if resource else .5 if a=="A" else -.5,0,0]);owners.update({i:owner for i in ids});geom_cluster.update({i:k for i in ids})
            st=v.make_state(dict(x=0,E=0 if resource else 5 if a=="A" else 9,precursor=2 if resource else 0),ids,roles[owner])
            states[owner]={key:st[key] for key in ("nodes","E","Q")} if resource else st
        if resource:
            dn=prefix+"D";entry.append((dn,len(groups)));groups.append([(dn,[0.,y])]);vel.append([.1,0,0]);owners[dn]="environment";geom_cluster[dn]=k;stocks[dn]=dict(x=100,z=0,d=100)
        clusters.append(entry)
    m,d=v.ref.build(groups,vel);m.geom_margin[:]=0.;m.opt.timestep=.001
    if not resource:m.geom_margin[:]=1e-8;m.geom_condim[:]=1;m.geom_friction[:]=0;m.geom_solref[:]=[.02,1];m.geom_solimp[:]=[.9,.95,.001,.5,2]
    mj.mj_forward(m,d);return m,d,owners,roles,states,stocks,clusters,geom_cluster
def one(c):
    t0=time.perf_counter();m,d,owners,roles,states,stocks,clusters,gc=build(c);init=v.ref.snap(m,d);build_s=time.perf_counter()-t0
    gcidx=[gc[mj.mj_id2name(m,mj.mjtObj.mjOBJ_GEOM,i)] for i in range(m.ngeom)];resource=c["kind"]=="resource";steps=1000 if resource else 600;period=20 if resource else 100
    maxcontact=0;contactsum=0;maxpen=0.;cross=0;physical_s=physio_s=instrument_s=0.;rounds=0;bad=0;gaperr=0.;accepted=0;obs_count=0
    t0=time.perf_counter()
    for i in range(1,steps+1):
        t=time.perf_counter();mj.mj_step(m,d);mj.mj_forward(m,d);physical_s+=time.perf_counter()-t
        t=time.perf_counter();n=int(d.ncon);maxcontact=max(maxcontact,n);contactsum+=n
        for ct in d.contact[:n]:
            maxpen=max(maxpen,max(0.,-float(ct.dist)));cross+=int(gcidx[ct.geom1]!=gcidx[ct.geom2])
        if c["instrumented"]:v.ref.snap(m,d)
        instrument_s+=time.perf_counter()-t
        if i%period:continue
        t=time.perf_counter();rounds+=1
        for entry in clusters:
            if resource:
                dn,di=entry[2];stock=stocks[dn]
                for a,idx in entry[:2]:
                    p=a+"_P";q=a+"_C";g=v.gap(m,d,p,dn);lg=v.gap(m,d,p,q);speed=math.dist(d.qvel[3*idx:3*idx+2],d.qvel[3*di:3*di+2])
                    gaperr=max(gaperr,abs(g["native"]),abs(g["geometric"]),abs(lg["native"]),abs(lg["geometric"]),speed)
                    touch=abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speed<=1e-8
                    obs=dict(touch={p:touch},reserve_J=.025*states[a]["E"]);local=copy.deepcopy(states[a])|stock
                    ev=v.react(local,roles[a],[(p,q)],obs,{"links":[dict(edge=[p,q],**lg)]},False,True)
                    accepted+=sum(ok for _,ok in ev["intake"]);obs_count+=1
                    bad+=int(ev["intake"]!=[[p,True]] or ev["accepted"]!=[[p,q]] or ev["converts"]!=[[q,True]] or ev["basal"] is not True or bool(ev["repairs"]))
                    stock={k:local[k] for k in ("x","z","d")};states[a]={k:local[k] for k in ("nodes","E","Q")}
                    bad+=int(states[a]["E"]!=2*rounds or states[a]["Q"]!=3*rounds or any(n["fuel"]!=0 or n["integrity"]!=2 or n["precursor"]!=2 or n["waste"]!=0 for n in states[a]["nodes"].values()))
                stocks[dn]=stock
                bad+=int(stock!=dict(x=100-2*rounds,z=2*rounds,d=100-2*rounds))
                a,b=[states[x[0]] for x in entry[:2]]
                bad+=int(4*(stock["x"]+sum(n["fuel"] for z in (a,b) for n in z["nodes"].values()))+stock["d"]+sum(z["E"]+z["Q"] for z in (a,b))!=500)
            else:
                for a,idx in entry:
                    obs=dict(touch=False,reserve_J=.025*states[a]["E"])
                    ev=v.react(states[a],roles[a],[],obs,{"links":[]},False,True);obs_count+=1
                    E0=5 if a.endswith("A") else 9
                    bad+=int(states[a]["E"]!=max(0,E0-rounds) or states[a]["Q"]!=min(rounds,E0) or ev["basal"]!=(rounds<=E0))
        physio_s+=time.perf_counter()-t
    loop_s=time.perf_counter()-t0;end=v.ref.snap(m,d)
    err_pos=err_rigid=err_axis=0.;endrows=[]
    for entry in clusters:
        row=[]
        for a,idx in entry:
            b=end["bodies"][idx];i=init["bodies"][idx];names=[name for name,owner in owners.items() if owner==a] if a!="environment" and a in states else [a]
            if a not in states:names=[a]
            if resource:
                for name in names:err_pos=max(err_pos,math.dist(end["pos"][name],[init["pos"][name][0]+.1,init["pos"][name][1]]))
            for name in names:err_rigid=max(err_rigid,math.dist(np.array(end["pos"][name])-b["C"],np.array(init["pos"][name])-i["C"]))
            err_axis=max(err_axis,abs(b["w"]),abs(b["angle"]),abs(b["V"][1]),abs(b["C"][1]-i["C"][1]))
            row.append(dict(id=a,M=b["M"],I=b["I"],V=b["V"],C=b["C"],E=states[a]["E"] if a in states else None,Q=states[a]["Q"] if a in states else None,stock=stocks.get(a)))
        endrows.append(row)
    sig=sha(canon(dict(physical=end,states=states,stocks=stocks,owners=owners)))
    summary=dict(sig=sig,steps=steps,rounds=rounds,bodies=m.nbody-1,geoms=m.ngeom,owner_count=len(owners),organisms=len(states),donors=len(stocks),maxcontact=maxcontact,contactsum=contactsum,maxpen=maxpen,cross=cross,bad=bad,gaperr=gaperr,accepted=accepted,obs_count=obs_count,t=end["t"],P0=init["P"],P=end["P"],L0=init["L"],L=end["L"],K0=init["K"],K=end["K"],end_force=float(np.max(np.abs(d.qfrc_constraint))),err_pos=err_pos,err_rigid=err_rigid,err_axis=err_axis,endrows=endrows)
    return summary,dict(build_s=build_s,loop_s=loop_s,physical_s=physical_s,physio_s=physio_s,instrument_s=instrument_s)
def main():
    allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[0]})
    cpu=next((x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),platform.processor())
    ram=next(x.split(":",1)[1].strip() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemTotal:"))
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version(),machine=platform.machine(),cpu=cpu,affinity=sorted(os.sched_getaffinity(0)),ram=ram,sources={p:sha((ROOT/p).read_bytes()) for p in ("D01-A01/run.py","G07-A01/compiler.py","V01-A01a/run.py","V01-A01a/controller.py")})),sort_keys=True))
    for c in json.loads((HERE/"config.json").read_text()):
        reps=[one(c) for _ in range(3)]
        print(json.dumps(dict(id=c["id"],config=c,summary=reps[0][0],all_equal=all(a==reps[0][0] for a,_ in reps),signatures=[a["sig"] for a,_ in reps],timings=[b for _,b in reps]),sort_keys=True,allow_nan=False))
if __name__=="__main__":main()
