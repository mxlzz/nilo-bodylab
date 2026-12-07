"""C01 admission and native initial readback. No mechanical steps."""
import base64,copy,gzip,hashlib,json,math,sys,subprocess
from pathlib import Path
from constructor import convert,build,canonical
from transactions import Scene
from checkpoint import Joint
ROOT=Path(__file__).resolve().parents[2]
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def sha(x):return hashlib.sha256(canonical(x)).hexdigest()
def load():
    raw=gzip.decompress(base64.b64decode((ROOT/"results/T02-C01/manifest.json.gz.b64").read_text().strip(),validate=True))
    ck(hashlib.sha256(raw).hexdigest()=="cd44ab4c47f5e3071e31e73f775aa9da5a214e1d7ce6c501843a4614770933c6","manifest hash")
    return json.loads(raw)
def near(a,b,tol=1e-9):
    if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(near(x,y,tol) for x,y in zip(a,b))
    return abs(a-b)<=tol
def readback(j,d):
    r=j.record()["native"];z=r["physical"];b=d["bindings"]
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
    ck(r["step"]==0 and z["t"]==0 and j.s.d.time==0,"clock")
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
    ck(j.record()["actuator"]["debit"]==4 and near(j.record()["actuator"]["escrow"],.1,1e-12),"pulse debit")
    return dict(groups=groups,scene_mass=len(pos),state_sha=sha(j.record()),observation_sha=sha(dict(public=j.obs0,private=j.ray0)))
def negatives(d):
    tests={}
    def bad(name,mut):
        x=copy.deepcopy(d);mut(x);before=repr(x);count=Scene.compile_count
        ck(before!=repr(d),"no-op negative "+name)
        try:build(x)
        except ValueError as e:tests[name]=str(e)
        else:raise AssertionError("accepted "+name)
        ck(Scene.compile_count==count and repr(x)==before,"rejection mutated/compiled "+name)
    def a(x):return x["organisms"][0]
    def b(x):return x["organisms"][1]
    def node(x):return b(x)["nodes"][-1]
    def ops(x):return x["profile"]["operations"]
    bad("extra",lambda x:x.update(extra=1))
    bad("schema",lambda x:x.update(schema=2))
    bad("capability",lambda x:x["profile"].update(motor=False))
    bad("duplicate-id",lambda x:node(x).update(id=a(x)["nodes"][0]["id"]))
    bad("unsafe-id",lambda x:node(x).update(id="<unsafe>"))
    bad("missing-binding",lambda x:x["bindings"].pop("port"))
    bad("wrong-owner",lambda x:x["profile"]["growth"].update(owner=x["bindings"]["competitor"]))
    bad("dangling-edge",lambda x:b(x)["rigid_edges"][-1].__setitem__(1,"missing"))
    bad("duplicate-edge",lambda x:b(x)["rigid_edges"].append(list(reversed(b(x)["rigid_edges"][0]))))
    bad("disconnected",lambda x:b(x)["rigid_edges"].pop())
    bad("overlap",lambda x:node(x).update(p_m=copy.deepcopy(b(x)["nodes"][-2]["p_m"])))
    bad("non-tangent",lambda x:node(x).update(p_m=[3.,0.]))
    bad("relay-in-A",lambda x:a(x)["nodes"][0].update(role="relay"))
    bad("wrong-link-direction",lambda x:b(x)["transport_links"][0].reverse())
    bad("duplicate-link",lambda x:b(x)["transport_links"].append(copy.deepcopy(b(x)["transport_links"][0])))
    bad("mass",lambda x:node(x).update(mass_kg=2))
    bad("radius",lambda x:node(x).update(radius_m=.3))
    bad("nonfinite",lambda x:node(x)["p_m"].__setitem__(1,float("nan")))
    bad("negative-reserve",lambda x:b(x).update(reserve_quanta=-1))
    bad("altered-time",lambda x:ops(x)["times"].update(growth=.04))
    def remote(x):
        ops(x)["exchange"]["offset_m"]=[-.75,0.]
        ops(x)["wear_owners"]=[]
    bad("remote-no-wear",remote)
    bad("exchange-disabled-growth",lambda x:x["profile"]["growth"].update(enabled=False))
    bad("checkpoint-as-initial",lambda x:(x.clear(),x.update(payload={"schema":5},sha256="0"*64)))
    bad("relay-no-outbound",lambda x:b(x)["transport_links"].pop())
    bad("link-to-inert",lambda x:b(x)["transport_links"][-1].__setitem__(1,node(x)["id"]))
    bad("second-relay",lambda x:node(x).update(role="relay"))
    bad("extra-converter",lambda x:node(x).update(role="converter"))
    bad("relay-bypass",lambda x:b(x)["transport_links"].append([next(n["id"] for n in b(x)["nodes"] if n["role"]=="port"),next(n["id"] for n in b(x)["nodes"] if n["role"]=="converter")]))
    bad("relay-cycle",lambda x:b(x)["transport_links"].append([next(n["id"] for n in b(x)["nodes"] if n["role"]=="converter"),next(n["id"] for n in b(x)["nodes"] if n["role"]=="relay")]))
    ck(len(tests)==29 and all(tests.values()),"negative coverage")
    return tests
def historical_initial():
    # Separate interpreter: accepted B01 and K01 module names must not collide
    # with successor module names in sys.modules. No historical dynamics.
    script="""import json
from preflight import load,readback
from constructor import build
rows=load()
print(json.dumps({str(r['index']):readback(build(r['description']),r['description']) for r in rows if r['name'] in ('line-wear','line-no-wear','line-fixed','line-ungrown')},sort_keys=True,allow_nan=False))
"""
    raw=subprocess.check_output([sys.executable,"-c",script],cwd=ROOT/"experiments/T02-B01")
    result=json.loads(raw);ck(len(result)==8,"historical initial coverage")
    return result
def main():
    rows=load();ck(len(rows)==16,"rows");result=[];historical=historical_initial();paired=0
    for row in rows:
        d=row["description"];before=canonical(d);count=Scene.compile_count
        inp,dt,op=convert(d)
        ck(Scene.compile_count==count and canonical(d)==before,"mapping mutation/compile")
        ck(canonical(inp)==canonical(row["input"]) and sha(inp)==row["input_sha256"] and sha(op)==row["operations_sha256"] and canonical(op)==canonical(row["operations"]) and dt==row["dt"] and sha(d)==row["description_sha256"],"frozen mapping")
        ck(canonical(json.loads(before))==before,"canonical roundtrip")
        ck(canonical(convert(json.loads(before))[0])==canonical(inp),"roundtrip mapping")
        j=build(d);ck(Scene.compile_count==count+1 and canonical(d)==before,"construction count/mutation")
        obs=readback(j,d)
        if row["name"].startswith("direct-"):
            ck(obs==historical[str(row["baseline_index"])],"same-host historical direct initial equivalence")
            paired+=1
        else:
            # Geometry must be identical to direct counterpart; physiology not projected away.
            prev=result[-1];ck(prev["name"]=="direct-"+row["name"][6:] and prev["dt"]==dt and obs["groups"]==prev["groups"] and obs["scene_mass"]==prev["scene_mass"],"matched material geometry")
            ck(obs["state_sha"]!=prev["state_sha"],"role/state contrast")
        ck(j.s.step==0 and j.s.d.time==0,"zero native steps")
        result.append(dict(index=row["index"],name=row["name"],dt=dt,input_sha=sha(inp),description_sha=sha(d),**obs))
    ck(paired==8,"direct pair count")
    tests=negatives(next(r["description"] for r in rows if r["name"]=="relay-wear"))
    ck(Scene.compile_count==16,"successor compile count")
    print("C2_PREFLIGHT="+json.dumps(dict(pass_all=True,valid=result,negative=tests,historical_pairs=paired,successor_compiles=Scene.compile_count,native_steps=0),sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
if __name__=="__main__":main()
