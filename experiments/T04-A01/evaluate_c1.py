"""C1 evaluator, independent manifest splitter and arithmetic reference."""
import base64,copy,gzip,hashlib,itertools,json,math,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CASES=((2,"line-wear",.001,.8),(4,"line-fixed",.001,.56),(9,"line-wear",.0005,.8),(11,"line-fixed",.0005,.56))
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def ck(x,msg):
    if not x:raise AssertionError(msg)
def rows():
    raw=gzip.decompress(base64.b64decode((ROOT/"results/T02-B01/manifest.json.gz.b64").read_text().strip(),validate=True))
    ck(sha(raw)=="2629ce11ed1dca29b1ed8d3b712f94a62c55c93c782f893daa94aea7d5bdb62f","manifest")
    data=json.loads(raw);out=[]
    for i,name,dt,end in CASES:
        r=data[i];ck((r["index"],r["name"],r["dt"],r["end_s"])==(i,name,dt,end),"fixed case")
        for k in ("description","input","operations"):ck(sha(canon(r[k]))==r[k+"_sha256"],"source digest")
        out.append(r)
    ck(sum(round(r["end_s"]/r["dt"]) for r in out)==4080,"steps")
    return out
def local(pos,origin):
    return [type(x)(x-y) for x,y in zip(pos,origin)]
def split(d):
    b=d["bindings"];p=d["profile"];part={n:g for g,ns in d["group_order"] for n in ns}
    ts={};ins=[]
    for o in d["organisms"]:
        a=o["id"];active=a==b["core_owner"];kind="active" if active else "passive"
        port=next(n for n in o["nodes"] if n["role"]=="port");conv=next(n for n in o["nodes"] if n["role"]=="converter");origin=port["p_m"]
        ids={n["id"]:"n"+str(i) for i,n in enumerate(o["nodes"])}
        nodes=[dict(n,id=ids[n["id"]],p_m=local(n["p_m"],origin)) for n in o["nodes"]]
        attachments={};act=None;sens=None;groups={"core":part[port["id"]]};pv=None
        if active:
            sat=d["connector"];pl=d["plastic_member"];ids[sat["id"]]="sat";ids[pl["id"]]="plastic"
            attachments=dict(connector=dict(sat,id="sat"),plastic={k:v for k,v in dict(pl,id="plastic",p_m=local(pl["p_m"],origin)).items() if k!="velocity"})
            act=dict(motor=p["motor"],axis=b["axis"],anchors=[ids[k] for k in b["core_anchor_members"]])
            sens=dict(enabled=p["sensor"],anchor=ids[b["sensor_anchor"]],range_m=b["sensor_range_m"])
            groups.update(connector=b["connector_group"],plastic=b["plastic_group"]);pv=pl["velocity"]
        ts[kind]=dict(kind=kind,nodes=nodes,rigid_edges=[[ids[k] for k in e] for e in o["rigid_edges"]],transport_links=[[ids[k] for k in e] for e in o["transport_links"]],reserve_quanta=o["reserve_quanta"],port=ids[port["id"]],converter=ids[conv["id"]],attachments=attachments,actuator=act,sensor=sens)
        ins.append(dict(template=kind,owner=a,origin_m=origin,rotation_rad=0,velocity=o["velocity"],members={v:k for k,v in ids.items()},groups=groups,plastic_velocity=pv))
    scene=dict(labels=d["labels"],dt=d["dt"],raw=dict(owner="environment",group=part[d["raw"]["id"]],material=d["raw"]),donor=dict(owner="environment",group=part[d["donor"]["id"]],material=d["donor"]),priority=d["priority"],group_order=d["group_order"],schedule=dict(legacy_command=p["command"],**{k:p[k] for k in ("growth","plastic","rounds","requests","operations")}))
    return copy.deepcopy(dict(templates=ts,instances=ins,scene=scene))
def remap(x,m):
    if isinstance(x,str):return m.get(x,x)
    if isinstance(x,list):return [remap(v,m) for v in x]
    if isinstance(x,dict):return {m.get(k,k):remap(v,m) for k,v in x.items()}
    return x
def rename(q):
    a=next(i for i in q["instances"] if i["template"]=="active")
    ids={a["owner"],*a["members"].values(),*a["groups"].values()}
    m={k:"Ren_"+k.replace(":","_") for k in sorted(ids)}
    ck(len(set(m.values()))==len(m),"injective")
    z=copy.deepcopy(q);i=next(i for i in z["instances"] if i["template"]=="active")
    i["owner"]=m[i["owner"]];i["members"]={k:m[v] for k,v in i["members"].items()};i["groups"]={k:m[v] for k,v in i["groups"].items()}
    for k in ("priority","group_order","schedule"):z["scene"][k]=remap(z["scene"][k],m)
    return z,m
def independent(d,result):
    b=d["bindings"];p={};o={}
    for a in d["organisms"]:
        n={x["id"]:x for x in a["nodes"]};ck(sum(x["role"]=="port" for x in n.values())==1,"port")
        for x in n.values():p[x["id"]]=x["p_m"];o[x["id"]]=a["id"]
        for e in a["rigid_edges"]:ck(abs(math.dist(p[e[0]],p[e[1]])-.5)<=1e-12,"tangency")
        for u,v in a["transport_links"]:ck(n[u]["role"]=="port" and n[v]["role"]=="converter","transport")
    x,y=p[b["port"]],p[b["converter"]]
    p[b["connector_member"]]=[(x[0]+y[0])/2,(x[1]+y[1])/2-d["connector"]["rest_m"]]
    p[b["plastic_member"]]=d["plastic_member"]["p_m"];o[b["connector_member"]]=o[b["plastic_member"]]=b["core_owner"]
    for k in ("raw","donor"):p[d[k]["id"]]=d[k]["p_m"];o[d[k]["id"]]="environment"
    ck(len(p)==10 and len(o)==10 and list(o.values()).count("environment")==2,"material counts")
    ck(all(math.dist(x,y)>=.5-1e-12 for x,y in itertools.combinations(p.values(),2)),"clearance")
    ck(canon(p)==canon(result["positions"]) and o==result["ownership"],"independent geometry/ownership")
    ck(d["donor"]["stock"]==100 and result["allocation_delta"]==0,"stock/allocation")
def dispatch(stage,raw):
    r=subprocess.run([sys.executable,str(stage/"experiments/T04-A01/c1_worker.py")],input=raw,capture_output=True,timeout=10,cwd=stage)
    if r.returncode:raise RuntimeError(r.stderr.decode(errors="replace"))
    out=json.loads(r.stdout);ck(out["allocations"]==0,"native allocation");return out
def negatives(q):
    def edit(name,fn):
        z=copy.deepcopy(q);fn(z);return name,canon(z)
    a=0;b=1
    return [
        edit("missing-template",lambda z:z["instances"][a].update(template="missing")),
        edit("unknown-field",lambda z:z["scene"].update(extra=0)),
        edit("missing-field",lambda z:z["scene"].pop("dt")),
        ("duplicate-key",b'{"templates":{},"templates":{}}'),
        ("nonfinite",canon(q).replace(b'"rotation_rad":0',b'"rotation_rad":NaN',1)),
        edit("duplicate-owner",lambda z:z["instances"][b].update(owner=z["instances"][a]["owner"])),
        edit("duplicate-member",lambda z:z["instances"][b]["members"].update(n0=z["instances"][a]["members"]["n0"])),
        edit("duplicate-group",lambda z:z["instances"][b]["groups"].update(core=z["instances"][a]["groups"]["core"])),
        edit("cross-owner-link",lambda z:z["templates"]["active"]["transport_links"][0].__setitem__(1,z["instances"][b]["members"]["n0"])),
        edit("wrong-port-role",lambda z:z["templates"]["active"]["nodes"][0].update(role="inert")),
        edit("missing-anchor",lambda z:z["templates"]["active"]["actuator"]["anchors"].pop()),
        edit("wrong-raw-owner",lambda z:z["scene"]["raw"].update(owner=z["instances"][a]["owner"])),
        edit("wrong-donor-owner",lambda z:z["scene"]["donor"].update(owner=z["instances"][b]["owner"])),
        edit("overlap",lambda z:z["instances"][b].update(origin_m=[0,0])),
        edit("translated-core",lambda z:z["instances"][a].update(origin_m=[-10,0])),
        edit("rotation",lambda z:z["instances"][a].update(rotation_rad=.1)),
        edit("radius",lambda z:z["templates"]["active"]["nodes"][0].update(radius_m=.3)),
        edit("dt",lambda z:z["scene"].update(dt=.002)),
        edit("negative-reserve",lambda z:z["templates"]["active"].update(reserve_quanta=-1)),
        edit("embedded-command",lambda z:z["templates"]["active"].update(command=1))]
def main(stage,out):
    ck(not (stage/"results").exists(),"runtime evidence")
    records=[];first=None
    for r in rows():
        d=r["description"];q=split(d);raw=canon(q);z=dispatch(stage,raw);ck(z["accepted"] and z["alias_isolated"],"positive "+str(z))
        v=z["result"];ck(canon(v["description"])==canon(d) and canon(v["input"])==canon(r["input"]) and v["dt"]==r["dt"] and canon(v["operations"])==canon(r["operations"]),"exact original mapping")
        independent(d,v)
        rq,m=rename(q);rz=dispatch(stage,canon(rq));ck(rz["accepted"] and rz["alias_isolated"],"rename "+str(rz))
        rv=rz["result"];inv={v:k for k,v in m.items()}
        ck(canon(remap(rv,inv))==canon(v),"mapped inverse")
        ck(canon(q)==raw and canon(rq["templates"])==canon(q["templates"]),"template unchanged")
        records.append(dict(index=r["index"],source_hashes={k:r[k+"_sha256"] for k in ("description","input","operations")},request=q,result=z,renamed_request=rq,renamed_result=rz,rename=m))
        if first is None:first=q
    neg={}
    for name,raw in negatives(first):
        z=dispatch(stage,raw);ck(not z["accepted"] and z["unchanged"] and z["reason"],"negative "+name)
        neg[name]=dict(request_b64=base64.b64encode(raw).decode(),result=z)
    ck(len(neg)==20,"negative count")
    verdict=dict(pass_all=True,rows=4,renamed=4,negatives=20,allocations=0,native_steps=0)
    data=dict(records=records,negative=neg,verdict=verdict)
    out.write_bytes(canon(data))
    print("C1_VERDICT="+json.dumps(verdict,sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),Path(sys.argv[2]))
