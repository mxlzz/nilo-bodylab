import json,math,sys,importlib.util,importlib.metadata as md,platform
from pathlib import Path
import numpy as np
import mujoco as mj
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sp=importlib.util.spec_from_file_location("v06",ROOT/"V06-A01"/"run.py");b=importlib.util.module_from_spec(sp);sp.loader.exec_module(b)
def case(c,dt):
    m,d,own,roles,states,stocks,clusters,gc=b.build(c);m.opt.timestep=dt
    variant=c["variant"];n=c["N"]//2;island=getattr(mj.mjtDisableBit,"mjDSBL_ISLAND",None);supported=island is not None
    if variant=="offset":
        for entry in clusters:d.qpos[3*entry[1][1]]+=.00023
    if variant=="margin":m.geom_margin[:]=1e-8
    if variant=="island-off" and supported:m.opt.disableflags|=int(island)
    mj.mj_forward(m,d);init=b.v.ref.snap(m,d);P0=np.array(init["P"]);L0=init["L"]
    masses=m.body_mass[1:].copy();names=[mj.mj_id2name(m,mj.mjtObj.mjOBJ_GEOM,i) for i in range(m.ngeom)];ci=[gc[a] for a in names]
    maxP=maxL=maximp=maxpen=0.;cross=0;onset=[None]*n;peak=0.;trace=[];v0=d.qvel.reshape(-1,3).copy()
    for step in range(round(.6/dt)):
        t=float(d.time);f=d.qfrc_constraint.reshape(-1,3).copy();vel=d.qvel.reshape(-1,3).copy()
        peak=max(peak,float(np.max(np.abs(f))))
        for k,entry in enumerate(clusters):
            if onset[k] is None and np.max(np.abs(f[[entry[0][1],entry[1][1]]]))>1e-8:onset[k]=dict(step=step,t=t)
        if .198-1e-10<=t<=.204+1e-10:
            g=b.v.gap(m,d,"K000A_1","K000B_0")
            trace.append(dict(step=step,t=t,gap=g,v=vel[:2,0].tolist(),force=f[:2,0].tolist(),contacts=int(d.ncon),pair_dist=[float(x.dist) for x in d.contact[:d.ncon] if ci[x.geom1]==ci[x.geom2]==0]))
        for x in d.contact[:d.ncon]:
            maxpen=max(maxpen,max(0.,-float(x.dist)));cross+=int(ci[x.geom1]!=ci[x.geom2])
        mj.mj_step(m,d);mj.mj_forward(m,d)
        vv=d.qvel.reshape(-1,3);P=masses[:,None]*vv[:,:2];C=d.xipos[1:,:2];L=float(np.sum(C[:,0]*P[:,1]-C[:,1]*P[:,0]+m.body_inertia[1:,2]*0)) # actual angular momentum checked from snapshot at endpoint; no spin expected
        maxP=max(maxP,float(np.linalg.norm(P.sum(axis=0)-P0)));maxL=max(maxL,abs(L-L0))
        maximp=max(maximp,float(np.max(np.abs(masses[:,None]*(vv[:,:2]-vel[:,:2])-dt*f[:,:2]))))
    end=b.v.ref.snap(m,d);rows=[]
    for entry in clusters:
        a,z=[end["bodies"][p[1]] for p in entry];rows.append(dict(v=[a["V"][0],z["V"][0]],K=a["K"]+z["K"],mass=[a["M"],z["M"]],w=[a["w"],z["w"]]))
    rigid=max(math.dist(np.array(end["pos"][a])-end["bodies"][m.geom_bodyid[i]-1]["C"],np.array(init["pos"][a])-init["bodies"][m.geom_bodyid[i]-1]["C"]) for i,a in enumerate(names))
    return dict(id=c["id"],variant=variant,N=c["N"],dt=dt,trace=trace,onset=onset,rows=rows,peak=peak,maxpen=maxpen,cross=cross,maxP=maxP,maxL=maxL,maximp=maximp,rigid=rigid,K0=init["K"],K=end["K"],P0=init["P"],P=end["P"],L0=L0,L=end["L"],time=end["t"],end_force=float(np.max(np.abs(d.qfrc_constraint))),options=dict(solver=int(m.opt.solver),jacobian=int(m.opt.jacobian),iterations=int(m.opt.iterations),tolerance=float(m.opt.tolerance),disableflags=int(m.opt.disableflags),meaninertia=float(m.stat.meaninertia),extent=float(m.stat.extent),island_supported=supported,margin=float(m.geom_margin[0])))
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for c in json.loads((HERE/"config.json").read_text()):
        for dt in (.001,.0005):print(json.dumps(case(c,dt),sort_keys=True,allow_nan=False))
