import hashlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def load(name,p):
    sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
joint=load("joint_diagnostic",ROOT/"T01-B01/run.py")
SCALE=ROOT/"V06-B01/run.py"
VARIANTS=[("zero",0.,0.),("detection",0.,1e-8),("tiny",1e-12,0.)]
def scale(margin,gap):
    source=SCALE.read_text()
    old='if variant=="margin":m.geom_margin[:]=1e-8'
    assert source.count(old)==1
    source=source.replace(old,f'if variant=="margin":m.geom_margin[:]={margin!r};m.geom_gap[:]={gap!r}')
    module=types.ModuleType("scale_variant");module.__file__=str(SCALE)
    exec(compile(source,str(SCALE),"exec"),module.__dict__)
    return module
def main():
    sources=["T01-A01/run.py","T01-A01/config.json","T01-A01/evaluate.py","T01-B01/run.py","V06-B01/run.py","V06-A01/run.py","V03-A01/verdict.json","D01-A01/run.py","G07-A01/compiler.py","V01-A01a/run.py","V01-A01a/controller.py"]
    print(json.dumps(dict(meta=dict(sources={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},variants=VARIANTS)),sort_keys=True))
    configs=json.loads((ROOT/"T01-A01/config.json").read_text())
    for name,margin,gap in VARIANTS:
        j=joint.load(margin,gap)
        for c in configs:
            for dt in (.001,.0005):
                print(json.dumps(dict(candidate=name,bank="joint",result=j.case(c,dt)),sort_keys=True,allow_nan=False))
        sc=scale(margin,gap)
        for n in (2,16,64,128):
            c=dict(id=f"scale-{n}",kind="impact",variant="margin",N=n,instrumented=False)
            for dt in (.001,.0005):
                print(json.dumps(dict(candidate=name,bank="scale",result=sc.case(c,dt)),sort_keys=True,allow_nan=False))
if __name__=="__main__":main()
