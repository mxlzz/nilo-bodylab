"""Frozen J03 fixture construction; reference module used only for cases and initial raw input."""
import copy,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sp=importlib.util.spec_from_file_location("j03_reference",HERE/"reference.py")
reference=importlib.util.module_from_spec(sp);sp.loader.exec_module(reference)
def cases():
    raw=reference.archive()
    base=next(c for c in json.loads((ROOT/"T01-J01/config.json").read_text()) if c["id"]=="nominal-pulse")
    out=[]
    for dt in (.001,.0005):
        for name,grow,h,enabled,ablated,E0 in reference.CASES:
            c=copy.deepcopy(base);c["id"]=name;c["sensor"]=False
            body=c["body"];body["rounds"]=30
            next(o for o in body["organisms"] if o["id"]=="A")["E"]=E0
            y,vy=raw[dt];body["raw"]=[dict(id="R",p=[0.,y],velocity=[0.,vy,0.])]
            body["plastic"]=dict(member="T",position=[0.,2.5],velocity=[0.,-.1,0.])
            c["growth"]=dict(time=.145,owner="A",anchor="AP",raw="R",enabled=grow)
            c["plastic"]=dict(h=h,enabled=enabled,ablated=ablated)
            out.append((c,dt))
    return out
