"""Restricted body/instance/scene contract; no native allocation, no manifest.
Legacy compatibility projection is a test adapter, not a command dispatcher.
"""
import copy,hashlib,json,math,itertools,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def require(ok,why):
    if not ok:raise ValueError(why)
def fields(x,names):
    require(type(x)==dict and set(x)==set(names.split()),"fields: "+names)
def finite(x):return type(x) in (int,float) and math.isfinite(x)
def vec(x,n):return type(x)==list and len(x)==n and all(finite(v) for v in x)
def integer(x):return type(x)==int and x>=0
def ident(x):
    return type(x)==str and x and x!="environment"
def canon(x):
    try:return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    except (ValueError,TypeError,OverflowError) as e:raise ValueError("canonical JSON: "+str(e)) from e
def digest(raw):return hashlib.sha256(raw).hexdigest()
def unique(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,"duplicate key "+k);out[k]=v
    return out
def bad_constant(x):raise ValueError("nonfinite "+x)
def decode(raw):
    try:return json.loads(raw,object_pairs_hook=unique,parse_constant=bad_constant)
    except (ValueError,TypeError,UnicodeError) as e:raise ValueError("JSON: "+str(e)) from e
def material(x):
    require(finite(x["mass_kg"]) and x["mass_kg"]==1 and finite(x["radius_m"]) and x["radius_m"]==.25,"unsupported material")
def template(t):
    fields(t,"kind nodes rigid_edges transport_links reserve_quanta port converter attachments actuator sensor")
    require(t["kind"] in ("active","passive"),"body kind")
    require(integer(t["reserve_quanta"]),"reserve")
    require(type(t["nodes"])==list and len(t["nodes"])>=2,"nodes")
    nodes={}
    for n in t["nodes"]:
        fields(n,"id p_m mass_kg radius_m role");material(n)
        require(ident(n["id"]) and n["id"] not in nodes and vec(n["p_m"],2),"local node")
        require(n["role"] in ("port","converter","inert"),"role");nodes[n["id"]]=n
    p,c=t["port"],t["converter"]
    require(p in nodes and c in nodes and p!=c and nodes[p]["role"]=="port" and nodes[c]["role"]=="converter","port/converter role")
    require(nodes[p]["p_m"]==[0,0] and sum(n["role"]=="port" for n in nodes.values())==sum(n["role"]=="converter" for n in nodes.values())==1,"local origin/roles")
    edges=set()
    for k in ("rigid_edges","transport_links"):
        require(type(t[k])==list,"links")
        for e in t[k]:
            require(type(e)==list and len(e)==2 and e[0]!=e[1] and all(type(i)==str and i in nodes for i in e),"cross-owner or unknown link")
            if k=="rigid_edges":
                u=frozenset(e);require(u not in edges and abs(math.dist(nodes[e[0]]["p_m"],nodes[e[1]]["p_m"])-.5)<=1e-12,"rigid edge");edges.add(u)
    require(t["transport_links"]==[[p,c]] and frozenset((p,c)) in edges,"transport binding")
    a=t["attachments"];require(type(a)==dict,"attachments")
    if t["kind"]=="active":
        fields(a,"connector plastic")
        sat,pl=a["connector"],a["plastic"]
        fields(sat,"id mass_kg radius_m rest_m u mode precursor threshold");material(sat)
        fields(pl,"id p_m mass_kg radius_m");material(pl)
        require(ident(sat["id"]) and ident(pl["id"]) and sat["id"]!=pl["id"] and not {sat["id"],pl["id"]}&set(nodes),"attachment ID")
        require(vec(pl["p_m"],2),"plastic position")
        require(len(nodes)==2 and nodes[c]["p_m"]==[0,-.5] and t["reserve_quanta"]==40,"active core")
        fields(t["actuator"],"motor axis anchors")
        require(t["actuator"]["motor"] is True and t["actuator"]["axis"]==[0,1] and t["actuator"]["anchors"]==[p,c],"actuator anchors")
        fields(t["sensor"],"enabled anchor range_m")
        require(type(t["sensor"]["enabled"])==bool and t["sensor"]["anchor"]==p and t["sensor"]["range_m"]==1,"sensor anchor")
        require(sat["rest_m"]==.85 and sat["u"]==.4 and sat["mode"]=="local" and sat["precursor"]==2 and sat["threshold"]==.01,"connector")
    else:
        require(a=={} and t["actuator"] is None and t["sensor"] is None,"passive capability")
    return canon(t)
class Templates:
    """Canonical immutable bytes; all caller-facing values are fresh copies."""
    def __init__(self,items):
        require(type(items)==dict and bool(items),"templates")
        self._items={}
        for key,t in items.items():
            require(ident(key),"template key");self._items[key]=template(t)
    def get(self,key):
        require(type(key)==str and key in self._items,"missing template")
        return decode(self._items[key])
    def fingerprint(self):return digest(canon({k:digest(v) for k,v in self._items.items()}))
def point(local,origin):
    # For this restricted profile the canonical numeric representation of the
    # source world coordinate is retained by the local component's type.
    require(vec(local,2) and vec(origin,2),"position")
    out=[]
    for x,o in zip(local,origin):
        y=x+o
        if type(x)==int and y==int(y):y=int(y)
        out.append(y)
    return out
def compose(templates,instances,scene):
    try:return _compose(templates,copy.deepcopy(instances),copy.deepcopy(scene))
    except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("contract rejected: "+str(e)) from e
def _compose(templates,instances,scene):
    fields(scene,"labels dt raw donor priority group_order schedule")
    require(finite(scene["dt"]) and scene["dt"] in (.001,.0005),"dt")
    fields(scene["labels"],"fixture body")
    require(type(instances)==list and len(instances)==2,"two instances")
    owners=set();members=set();groups=set();org=[];pos={};ownership={};built={}
    for i in instances:
        fields(i,"template owner origin_m rotation_rad velocity members groups plastic_velocity")
        t=templates.get(i["template"]);a=i["owner"]
        require(ident(a) and a not in owners,"duplicate owner");owners.add(a)
        require(vec(i["origin_m"],2) and finite(i["rotation_rad"]) and i["rotation_rad"]==0 and vec(i["velocity"],3),"placement/rotation")
        active=t["kind"]=="active";nodes=t["nodes"];local={n["id"] for n in nodes}
        if active:local|={t["attachments"][k]["id"] for k in ("connector","plastic")}
        m=i["members"];g=i["groups"]
        require(type(m)==dict and set(m)==local and all(ident(v) for v in m.values()) and len(set(m.values()))==len(m) and not set(m.values())&members,"member identity")
        members.update(m.values())
        fields(g,"core connector plastic" if active else "core")
        require(all(ident(v) for v in g.values()) and len(set(g.values()))==len(g) and not set(g.values())&groups,"group identity");groups.update(g.values())
        mapped=[]
        for n in nodes:
            z=copy.deepcopy(n);z["id"]=m[n["id"]];z["p_m"]=point(n["p_m"],i["origin_m"])
            mapped.append(z);pos[z["id"]]=z["p_m"];ownership[z["id"]]=a
        org.append(dict(id=a,nodes=mapped,rigid_edges=[[m[k] for k in e] for e in t["rigid_edges"]],transport_links=[[m[k] for k in e] for e in t["transport_links"]],velocity=i["velocity"],reserve_quanta=t["reserve_quanta"]))
        require(t["kind"] not in built,"duplicate kind");built[t["kind"]]=(t,i,m,g)
        if active:
            require(vec(i["plastic_velocity"],3),"plastic velocity")
            sat=copy.deepcopy(t["attachments"]["connector"]);sat["id"]=m[sat["id"]]
            pl=copy.deepcopy(t["attachments"]["plastic"]);pl["id"]=m[pl["id"]];pl["p_m"]=point(pl["p_m"],i["origin_m"]);pl["velocity"]=i["plastic_velocity"]
            p,c=pos[m[t["port"]]],pos[m[t["converter"]]]
            pos[sat["id"]]=[(p[0]+c[0])/2,(p[1]+c[1])/2-sat["rest_m"]]
            pos[pl["id"]]=pl["p_m"];ownership[sat["id"]]=ownership[pl["id"]]=a
        else:require(i["plastic_velocity"] is None,"passive attachment velocity")
    require(set(built)=={"active","passive"},"instance kinds")
    t,i,m,g=built["active"];_,j,_,bg=built["passive"]
    for k in ("raw","donor"):
        z=scene[k]
        fields(z,"owner group material");require(z["owner"]=="environment","external "+k+" owner")
        q=z["material"];fields(q,"id p_m velocity mass_kg radius_m"+(" stock" if k=="donor" else ""));material(q)
        require(ident(q["id"]) and q["id"] not in members and ident(z["group"]) and z["group"] not in groups,"external identity")
        require(vec(q["p_m"],2) and vec(q["velocity"],3),"external placement")
        members.add(q["id"]);groups.add(z["group"]);pos[q["id"]]=q["p_m"];ownership[q["id"]]="environment"
    raw,donor=scene["raw"]["material"],scene["donor"]["material"]
    require(integer(donor["stock"]),"donor stock")
    require(all(math.dist(x,y)>=.5-1e-12 for x,y in itertools.combinations(pos.values(),2)),"initial overlap")
    require(i["origin_m"]==[0,0] and j["origin_m"]==[1,0],"unsupported translated core/competitor")
    order=scene["group_order"]
    require(type(order)==list and all(type(q)==list and len(q)==2 and type(q[1])==list for q in order),"group order")
    require(len(order)==len(groups) and {q[0] for q in order}==groups,"group identity/partition")
    flat=[n for _,ns in order for n in ns];require(len(flat)==len(members) and set(flat)==members,"member partition")
    b=dict(core_owner=i["owner"],core_group=g["core"],competitor=j["owner"],port=m[t["port"]],converter=m[t["converter"]],connector_member=sat["id"],connector_group=g["connector"],core_anchor_members=[m[k] for k in t["actuator"]["anchors"]],growth_raw=raw["id"],raw_group=scene["raw"]["group"],plastic_member=pl["id"],plastic_group=g["plastic"],donor=donor["id"],axis=t["actuator"]["axis"],sensor_anchor=m[t["sensor"]["anchor"]],sensor_range_m=t["sensor"]["range_m"])
    p=scene["schedule"];fields(p,"legacy_command growth plastic rounds requests operations")
    # Legacy fixture command only at compatibility mapping, never executed here.
    profile=dict(command=p["legacy_command"],motor=t["actuator"]["motor"],sensor=t["sensor"]["enabled"],growth=p["growth"],plastic=p["plastic"],rounds=p["rounds"],requests=p["requests"],operations=p["operations"])
    d=dict(schema=1,labels=scene["labels"],organisms=org,raw=raw,connector=sat,plastic_member=pl,donor=donor,priority=scene["priority"],group_order=order,bindings=b,dt=scene["dt"],profile=profile)
    return dict(description=d,ownership=ownership,positions=pos,template_fingerprint=templates.fingerprint())
def preflight(templates,instances,scene):
    result=compose(templates,instances,scene)
    sys.path.insert(0,str(ROOT/"T02-B01"))
    import constructor
    from bindings import initial_spec
    from transactions import Scene
    require(Path(constructor.__file__).resolve().parent==ROOT/"T02-B01","constructor origin")
    before=Scene.compile_count
    inp,dt,ops=constructor.convert(result["description"])
    z=initial_spec(inp,dt)
    require(Scene.compile_count==before,"native allocation")
    require(z["owners"]==result["ownership"],"ownership projection")
    result.update(input=inp,dt=dt,operations=ops,allocation_delta=Scene.compile_count-before)
    return result
