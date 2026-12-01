import base64,copy,hashlib,json,math,os,platform,subprocess,sys,tempfile,importlib.util,importlib.metadata as md
from pathlib import Path
import numpy as np
import mujoco as mj
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"V01-A01a"))
def load(name,path):
    sp=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
v=load("v01","V01-A01a/run.py");col=load("v03","V03-A01/run.py");don=load("v04","V04-A01/run.py")
MASK=mj.mjtState.mjSTATE_INTEGRATION
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def digest(x):return hashlib.sha256(x).hexdigest()
def vector(m,d):
    a=np.empty(mj.mj_stateSize(m,MASK),dtype=np.float64);mj.mj_getState(m,d,a,MASK);return a
def encode(a):return base64.b64encode(np.asarray(a,dtype="<f8").tobytes()).decode()
def source_hashes():
    paths=["V05-A01/run.py","V05-A01/config.json","V03-A01/run.py","V04-A01/run.py","V01-A01a/run.py","V01-A01a/controller.py","D01-A01/run.py","G07-A01/compiler.py"]
    return {p:digest((ROOT/p).read_bytes()) for p in paths}
def scene(c,dt):
    if c["kind"]=="collision":
        m,d,own,states,roles=col.scene(c,dt)
        return m,d,own,states,roles,None
    groups=[];own={};states={};roles={}
    for o in sorted(don.description(c),key=lambda q:q["id"]):
        a=o["id"];ids=sorted(o["nodes"]);roles[a]={i:"port" if i.endswith("_P") else "converter" for i in ids}
        v.g07.validate(dict(nodes=[dict(id=i,p=o["nodes"][i],m=1.,r=.25) for i in ids],edges=[dict(a=ids[0],b=ids[1],kind="rigid")]))
        groups.append([(i,o["nodes"][i]) for i in ids]);own.update({i:a for i in ids});z=v.make_state(dict(x=0,E=0,precursor=2),ids,roles[a]);states[a]={k:z[k] for k in ("nodes","E","Q")}
    groups.append([("donor",[0,0])]);own["donor"]="environment"
    m,d=v.ref.build(groups,[[.1,0,0]]*3);m.geom_margin[:]=0;m.opt.timestep=dt;mj.mj_forward(m,d)
    return m,d,own,states,roles,dict(x=c["x"],z=0,d=c["x"])
def metadata(c,dt,m,own):
    return dict(schema=1,config=c,dt=dt,core=md.version("mujoco-core"),numpy=np.__version__,machine=platform.machine(),python=platform.python_version(),sources=source_hashes(),owners=own,mask=int(MASK),size=mj.mj_stateSize(m,MASK),model_shape=[m.nq,m.nv,m.nbody,m.ngeom])
def limit(c,dt):return round((.6 if c["kind"]=="collision" else .12)/dt)
def split(c,dt):return round((.21 if c["kind"]=="collision" else .02)/dt)
def valid_ledger(c,states,stock,initial,stock0):
    if set(states)!=set(initial):return False
    def nonnegative(x):return type(x)==int and x>=0
    fuel=E=Q=0
    for a,s in states.items():
        if set(s)!=set(initial[a]) or set(s["nodes"])!=set(initial[a]["nodes"]) or not all(nonnegative(s[k]) for k in s if k!="nodes"):return False
        E+=s["E"];Q+=s["Q"]
        for i,n in s["nodes"].items():
            b=initial[a]["nodes"][i]
            if set(n)!=set(b) or not all(nonnegative(x) for x in n.values()) or n["fuel"]>1 or n["integrity"]>2 or sum(n[k] for k in ("integrity","precursor","waste"))!=sum(b[k] for k in ("integrity","precursor","waste")):return False
            fuel+=n["fuel"]
        if stock0 is None and (s["x"]!=0 or s["z"]!=0 or s["d"]!=0 or s["E"]+s["Q"]!=initial[a]["E"] or any(any(n.values()) for n in s["nodes"].values())):return False
    if stock0 is None:return stock is None
    if not isinstance(stock,dict) or set(stock)!=set(stock0) or not all(nonnegative(x) for x in stock.values()):return False
    return stock["x"]+stock["z"]==stock0["x"] and stock["d"]==stock["x"] and 4*(fuel+stock["x"])+stock["d"]+E+Q==5*stock0["x"]
def make_payload(c,dt,m,d,own,states,stock,step):
    return dict(meta=metadata(c,dt,m,own),step=step,t=float(d.time),vector=encode(vector(m,d)),states=copy.deepcopy(states),stock=copy.deepcopy(stock))
def envelope(payload):return dict(payload=payload,sha256=digest(canon(payload)))
def write(path,obj):
    tmp=path.with_suffix(".tmp");tmp.write_bytes(canon(obj));os.replace(tmp,path)
def restore(path,c,dt):
    m,d,own,initial,roles,stock0=scene(c,dt)
    try:
        obj=json.loads(path.read_bytes());p=obj["payload"]
        if set(obj)!={"payload","sha256"} or digest(canon(p))!=obj["sha256"]:raise ValueError("digest")
        if set(p)!={"meta","step","t","vector","states","stock"} or p["meta"]!=metadata(c,dt,m,own):raise ValueError("schema-or-metadata")
        if type(p["step"])!=int or p["step"]!=split(c,dt) or not math.isclose(p["t"],p["step"]*dt,abs_tol=1e-10,rel_tol=0):raise ValueError("cursor")
        if not valid_ledger(c,p["states"],p["stock"],initial,stock0):raise ValueError("ledger")
        raw=base64.b64decode(p["vector"],validate=True)
        if len(raw)!=8*p["meta"]["size"]:raise ValueError("vector-length")
        arr=np.frombuffer(raw,dtype="<f8").astype(np.float64)
        if not np.isfinite(arr).all():raise ValueError("vector-finiteness")
        mj.mj_setState(m,d,arr,MASK)
        if d.time!=p["t"]:raise ValueError("native-time")
        mj.mj_forward(m,d);mj.mj_setState(m,d,arr,MASK)
        if encode(vector(m,d))!=p["vector"]:raise ValueError("native-readback")
        return m,d,own,p["states"],roles,p["stock"],p["step"]
    except (KeyError,TypeError,ValueError,OverflowError) as e:
        raise ValueError("checkpoint rejected: "+str(e)) from e
def evolve(c,dt,m,d,own,states,roles,stock,start,stop):
    records=[];initial=copy.deepcopy(states);stock0=copy.deepcopy(stock)
    # Original budget references, not reset at checkpoint.
    _,_,_,budget,_,original_stock=scene(c,dt)
    for step in range(start+1,stop+1):
        mj.mj_step(m,d);mj.mj_forward(m,d);z=v.ref.snap(m,d);event=None
        if c["kind"]=="collision" and step%round(.1/dt)==0:
            event={}
            for a in ("A","B"):
                obs={"touch":bool(z["contacts"]),"reserve_J":.025*states[a]["E"]}
                event[a]=dict(obs=obs,event=v.react(states[a],roles[a],[],obs,{"links":[]},False,True))
        elif c["kind"]=="donor" and step%round(.02/dt)==0:
            event={}
            for idx,a in enumerate(("A","B")):
                p=a+"_P";q=a+"_C";g=v.gap(m,d,p,"donor");lg=v.gap(m,d,p,q);speed=math.dist(z["bodies"][idx]["V"],z["bodies"][2]["V"])
                touch=abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speed<=1e-8
                obs=dict(touch={p:touch},reserve_J=.025*states[a]["E"])
                local=copy.deepcopy(states[a])|stock
                ev=v.react(local,roles[a],[(p,q)],obs,{"links":[dict(edge=[p,q],**lg)]},c.get("wear",False),True)
                stock={k:local[k] for k in ("x","z","d")};states[a]={k:local[k] for k in ("nodes","E","Q")}
                event[a]=dict(obs=obs,event=ev)
        if not valid_ledger(c,states,stock,budget,original_stock):raise ValueError("runtime ledger invariant")
        if not math.isclose(d.time,step*dt,abs_tol=1e-10,rel_tol=0):raise ValueError("runtime cursor")
        records.append(digest(canon(dict(step=step,vector=encode(vector(m,d)),states=states,stock=stock,event=event,physical=z))))
    final=dict(step=stop,vector=encode(vector(m,d)),states=states,stock=stock,owners=own,physical=v.ref.snap(m,d))
    return records,final
def child(path,index,dt,parent):
    c=json.loads((HERE/"config.json").read_text())[index]
    m,d,own,states,roles,stock,start=restore(path,c,dt)
    exact=encode(vector(m,d))==json.loads(path.read_bytes())["payload"]["vector"]
    records,final=evolve(c,dt,m,d,own,states,roles,stock,start,limit(c,dt))
    print(canon(dict(fresh=os.getpid()!=parent,exact=exact,start=start,records=records,final=final)).decode())
def case(c,index,dt):
    stop=limit(c,dt);cut=split(c,dt)
    m,d,own,states,roles,stock=scene(c,dt);full,base=evolve(c,dt,m,d,own,states,roles,stock,0,stop)
    m,d,own,states,roles,stock=scene(c,dt);prefix,pre=evolve(c,dt,m,d,own,states,roles,stock,0,cut)
    p=make_payload(c,dt,m,d,own,pre["states"],pre["stock"],cut);obj=envelope(p)
    peak=float(np.max(np.abs(d.qfrc_constraint)))
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/"checkpoint.json";write(path,obj);size=path.stat().st_size
        proc=subprocess.run([sys.executable,str(HERE/"run.py"),"--child",str(path),str(index),repr(dt),str(os.getpid())],capture_output=True,text=True,check=True,timeout=8)
        restored=json.loads(proc.stdout)
        neg={}
        for name in ("digest","schema","missing-ledger","wrong-dt","vector-length","negative-reserve"):
            bad=copy.deepcopy(obj);q=bad["payload"]
            if name=="digest":q["step"]+=1
            elif name=="schema":q["meta"]["schema"]=2
            elif name=="missing-ledger":del q["states"]
            elif name=="wrong-dt":q["meta"]["dt"]*=2
            elif name=="vector-length":q["vector"]=base64.b64encode(b"bad").decode()
            elif name=="negative-reserve":q["states"]["A"]["E"]=-1
            if name!="digest":bad=envelope(q)
            write(path,bad)
            try:restore(path,c,dt);neg[name]="accepted"
            except ValueError as e:neg[name]=str(e)
    suffix=restored["records"];seq=prefix+suffix
    return dict(id=c["id"],dt=dt,checkpoint=obj,checkpoint_bytes=size,checkpoint_force=peak,prefix_equal=prefix==full[:cut],suffix_equal=suffix==full[cut:],all_equal=seq==full,baseline_digest=digest(canon(full)),restored_digest=digest(canon(seq)),baseline_suffix_digest=digest(canon(full[cut:])),restored_suffix_digest=digest(canon(suffix)),records=len(full),suffix_records=len(suffix),fresh=restored["fresh"],native_exact=restored["exact"],restored_start=restored["start"],final_equal=canon(base)==canon(restored["final"]),baseline_final=base,restored_final=restored["final"],negative=neg)
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="--child":child(Path(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]))
    else:
        print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version(),machine=platform.machine())),sort_keys=True))
        for i,c in enumerate(json.loads((HERE/"config.json").read_text())):
            for dt in (.001,.0005):print(canon(case(c,i,dt)).decode())
