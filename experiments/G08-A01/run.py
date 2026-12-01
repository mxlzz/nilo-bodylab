import copy,json, pathlib
import numpy as np
import mujoco as mj
from compiler import compile_graph
C=json.loads(pathlib.Path(__file__).with_name("config.json").read_text())
def graph(shape):
    p={"a":[-.5,0],"b":[0,0],"c":[-1,0] if shape=="line" else [0,.5]}
    return {"nodes":[{"id":a,"p":v,"m":C["mass"],"r":C["radius"]} for a,v in p.items()],"edges":[{"a":"a","b":"b","kind":"rigid"},{"a":"a" if shape=="line" else "b","b":"c","kind":"rigid"}]}
def physical(m,d):
    return {"qpos":d.qpos.tolist(),"qvel":d.qvel.tolist(),"positions":{a:d.geom_xpos[mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,"geom_"+a)].tolist() for a in ("a","b","c")},"mass":float(sum(m.body_mass[1:]))}
def contacts(m,d):
    out=[]
    for i in range(d.ncon):
        c=d.contact[i]
        names=[mj.mj_id2name(m,mj.mjtObj.mjOBJ_GEOM,int(x)) for x in (c.geom1,c.geom2)]
        out.append({"names":names,"point":c.pos.tolist(),"dist":float(c.dist)})
    return out
def eligible(cs,ph):
    return [a for a in ("b","c") if max(map(abs,ph["qvel"]),default=0)==0 and any(set(c["names"])=={"geom_"+a,"dock"} and c["dist"]<=0 and c["point"][0]-ph["positions"][a][0]>=.2499 and abs(c["point"][1]-ph["positions"][a][1])<=.025 for c in cs)]
def run(case):
    p={**C["default"],**case}
    m,d,*_=compile_graph(graph(p["shape"]),p["face"])
    ph=physical(m,d);cs=contacts(m,d);el=eligible(cs,ph)
    s={a:p[a] for a in ("R","S","X","Z","drive","P")}
    s.update(Dflow=0.,fragE=0.,Q=0.,debris=0.,ports={a:{"active":True,"ef":0.} for a in ("b","c")})
    initial=copy.deepcopy(s);events=[]
    for op in ("request","request","request","rest","request"):
        before=copy.deepcopy(s);rep=[];fract=[];flow={}
        if op=="request":
            dem={a:min(C["rate"],max(0.,(C["threshold"]-v["ef"])/(p["wear"]*C["w"]))) if p["wear"] else C["rate"] for a,v in s["ports"].items() if p["request"] and a in el and v["active"]}
            total=sum(dem.values());u=min(total,s["X"],s["S"],s["drive"]/C["w"])
            flow={a:u*v/total for a,v in dem.items()} if total else {}
            s["R"]+=u;s["S"]-=u;s["X"]-=u;s["Z"]+=u;s["drive"]-=C["w"]*u
            for a,v in flow.items():
                f=C["w"]*v*p["wear"];s["Dflow"]+=C["w"]*v-f
                port=s["ports"][a];port["ef"]+=f
                if port["ef"]>=C["threshold"]-1e-12:
                    s["fragE"]+=port["ef"];port.update(active=False,ef=0.);s["debris"]+=C["port_mass"];fract.append(a)
        else:
            for a,v in s["ports"].items():
                if v["active"]:continue
                accepted=s["P"]>=C["port_mass"]-1e-12 and C["q"]*s["R"]>=C["repair_energy"]-1e-12
                rep.append({"id":a,"accepted":accepted})
                if accepted:
                    s["P"]-=C["port_mass"];s["R"]-=C["repair_energy"]/C["q"];s["S"]+=C["repair_energy"]/C["q"];s["Q"]+=C["repair_energy"];v.update(active=True,ef=0.)
        events.append(dict(op=op,before=before,after=copy.deepcopy(s),flow=flow,fract=fract,rep=rep,physical=physical(m,d)))
    return dict(id=p["id"],params=p,physical=ph,contacts=cs,eligible=el,initial=initial,events=events)
if __name__=="__main__":
    for case in C["cases"]: print(json.dumps(run(case),sort_keys=True,separators=(",",":"),allow_nan=False))
