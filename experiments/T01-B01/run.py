import hashlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent;SRC=HERE.parent/"T01-A01/run.py"
VARIANTS=[("positive",1e-8,0.),("zero",0.,0.),("detection",0.,1e-8),("both",1e-8,1e-8)]
def load(margin,gap):
    source=SRC.read_text()
    old="m.geom_margin[:]=1e-8"
    assert source.count(old)==1
    source=source.replace(old,f"m.geom_margin[:]={margin!r};m.geom_gap[:]={gap!r}")
    old='    stock=dict(x=c["donor"]["x"],z=0,d=c["donor"]["x"]);'
    assert source.count(old)==1
    # Pure observation, after mj_forward and before any native step.
    source=source.replace(old,'    diagnostic=dict(initial_force=d.qfrc_constraint.tolist(),initial_contacts=[dict(names=[mj.mj_id2name(m,mj.mjtObj.mjOBJ_GEOM,int(a)) for a in (contact.geom1,contact.geom2)],dist=float(contact.dist),efc_address=int(contact.efc_address),includemargin=float(contact.includemargin)) for contact in d.contact[:d.ncon]])\n'+old)
    old='return dict(id=c["id"],dt=dt,'
    assert source.count(old)==1
    source=source.replace(old,'return dict(diagnostic=diagnostic,id=c["id"],dt=dt,')
    module=types.ModuleType("diagnostic_variant");module.__file__=str(SRC)
    exec(compile(source,str(SRC),"exec"),module.__dict__)
    return module
if __name__=="__main__":
    configs=json.loads((SRC.parent/"config.json").read_text())
    ids={"scarce","impact","stationary","masked","remote-donor"}
    print(json.dumps(dict(meta=dict(source_sha256=hashlib.sha256(SRC.read_bytes()).hexdigest(),config_sha256=hashlib.sha256((SRC.parent/"config.json").read_bytes()).hexdigest(),variants=VARIANTS)),sort_keys=True))
    for name,margin,gap in VARIANTS:
        runtime=load(margin,gap)
        for c in configs:
            if c["id"] not in ids:continue
            for dt in (.001,.0005):
                result=runtime.case(c,dt)
                print(json.dumps(dict(variant=name,margin=margin,gap=gap,result=result),sort_keys=True,allow_nan=False))
