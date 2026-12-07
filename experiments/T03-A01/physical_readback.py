"""Independent scalar readback adapted from the accepted B01/C01 preflight.
Only standard library; no native imports or runtime calls.
"""
import math,hashlib,json
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def near(a,b,tol=1e-9):
    if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(near(x,y,tol) for x,y in zip(a,b))
    return abs(a-b)<=tol
def readback(initial,d):
    r=initial["record"]["native"];z=r["physical"];b=d["bindings"]
    pos={n["id"]:n["p_m"] for o in d["organisms"] for n in o["nodes"]}
    owners={n["id"]:o["id"] for o in d["organisms"] for n in o["nodes"]}
    roles={o["id"]:{n["id"]:n["role"] for n in o["nodes"]} for o in d["organisms"]}
    edges={o["id"]:o["rigid_edges"] for o in d["organisms"]};links={o["id"]:o["transport_links"] for o in d["organisms"]}
    velocities={n["id"]:o["velocity"] for o in d["organisms"] for n in o["nodes"]}
    for x,a in ((d["raw"],"environment"),(d["donor"],"environment"),(d["plastic_member"],b["core_owner"])):
        n=x["id"];pos[n]=x["p_m"];owners[n]=a;velocities[n]=x["velocity"]
    c=d["connector"];n=c["id"];a=b["core_owner"];p,q=(pos[k] for k in b["core_anchor_members"])
    pos[n]=[(p[0]+q[0])/2,(p[1]+q[1])/2-c["rest_m"]];owners[n]=a;velocities[n]=[0.,-2*c["u"]/3,0.]
    roles[a][n]="inert";roles[a][d["plastic_member"]["id"]]="inert"
    ck(set(z["pos"])==set(pos) and all(near(z["pos"][k],p) for k,p in pos.items()),"actual initial positions")
    ck(r["topology"]==dict(owners=owners,roles=roles,edges=edges,links=links),"actual initial topology")
    ck(r["step"]==0 and z["t"]==0,"clock")
    groups=[]
    ck([[g["key"],[n for n,p in g["members"]]] for g in r["recipe"]]==d["group_order"],"group/member order")
    for (key,ns),native in zip(d["group_order"],z["bodies"]):
        M=len(ns);C=[sum(pos[k][i] for k in ns)/M for i in range(2)];I=.025*M+sum(math.dist(pos[k],C)**2 for k in ns)
        v=velocities[ns[0]]
        ck(all(velocities[k]==v for k in ns),"declared group velocity")
        ck(near(native["M"],M) and near(native["C"],C) and near(native["I"],I) and near(native["V"],v[:2]) and near(native["w"],v[2]),"native mass/inertia/velocity")
        groups.append(dict(id=key,M=native["M"],C=native["C"],I=native["I"]))
    ck(len(groups)==len(z["bodies"])==len(d["group_order"]) and sum(g["M"] for g in groups)==len(pos),"scene mass")
    for o in d["organisms"]:
        a=o["id"];st=r["states"][a];E=o["reserve_quanta"]-4*int(a==b["core_owner"])
        ck(st["E"]==E and st["Q"]==0,"initial paid reserve")
        for n,role in roles[a].items():
            active=role in ("port","converter")
            ck(st["nodes"][n]==dict(fuel=0,integrity=2*active,precursor=2*active,waste=0),"initial node stores")
    stock=d["donor"]["stock"];ck(r["stock"]==dict(x=stock,z=0,d=stock),"stock")
    ck(initial["record"]["actuator"]["debit"]==4 and near(initial["record"]["actuator"]["escrow"],.1,1e-12),"pulse debit")
    return dict(groups=groups,scene_mass=len(pos),state_sha=sha(initial["record"]),observation_sha=sha(initial["observation"]))
