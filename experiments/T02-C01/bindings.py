"""Strict initial data contract. No simulator imports or compiler side effects."""
import copy,itertools,math,re
def require(ok,why):
    if not ok:raise ValueError(why)
def fields(x,names):
    require(type(x)==dict and set(x)==set(names.split()),"fields: "+names)
def finite(x):return type(x) in (int,float) and math.isfinite(x)
def nonneg(x):return type(x)==int and x>=0
def vec(x,n):return type(x)==list and len(x)==n and all(finite(v) for v in x)
def ident(x,group=False):
    return isinstance(x,str) and x!="environment" and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(?::[A-Za-z][A-Za-z0-9_]*)?" if group else r"[A-Za-z][A-Za-z0-9_]*",x) is not None
def initial_spec(inp,dt):
    require(dt in (.001,.0005),"unsupported dt")
    x=copy.deepcopy(inp)
    fields(x,"fixture priority bindings initial_group_order")
    c=x["fixture"];b=x["bindings"];o=x["priority"];order=x["initial_group_order"]
    fields(c,"id body command motor sensor growth plastic")
    fields(b,"core_owner core_group competitor port converter connector_member connector_group core_anchor_members growth_raw raw_group plastic_member plastic_group donor axis sensor_anchor sensor_range_m")
    require(c["command"]==1 and type(c["command"])==int and c["motor"] is True and type(c["sensor"])==bool,"pulse/sensor option")
    for k in ("core_owner","competitor","port","converter","connector_member","growth_raw","plastic_member","donor","sensor_anchor"):
        require(ident(b[k]),"unsafe "+k)
    for k in ("core_group","connector_group","raw_group","plastic_group"):
        require(ident(b[k],True),"unsafe group")
    require(b["axis"]==[0,1] and b["sensor_range_m"]==1 and b["core_anchor_members"]==[b["port"],b["converter"]] and b["sensor_anchor"]==b["port"],"unsupported anchor/axis/range")
    body=c["body"];fields(body,"id organisms raw donor requests rounds fracture plastic")
    require(body["rounds"]==30 and body["requests"]==[],"unsupported initial schedule")
    require(type(body["organisms"])==list and len(body["organisms"])==2,"supported owner count")
    owners={};roles={};edges={};links={};positions={};vels={};states={};member_order={}
    for q in body["organisms"]:
        fields(q,"id nodes edges links velocity E");a=q["id"]
        require(ident(a) and a not in roles and nonneg(q["E"]) and vec(q["velocity"],3),"owner")
        require(q["velocity"][0]==q["velocity"][2]==0,"axial velocity")
        require(type(q["nodes"])==list and len(q["nodes"])>=2,"nodes")
        roles[a]={};ns=[]
        for n in q["nodes"]:
            fields(n,"id p role");k=n["id"]
            require(ident(k) and k not in owners and vec(n["p"],2) and n["role"] in (("port","converter","relay","inert") if a==b["competitor"] else ("port","converter","inert")),"node")
            roles[a][k]=n["role"];owners[k]=a;positions[k]=n["p"];ns.append(k)
        require(list(roles[a].values()).count("port")==list(roles[a].values()).count("converter")==1,"functional pair")
        require(type(q["edges"])==list and type(q["links"])==list,"edge/link")
        es=[]
        for e in q["edges"]:
            require(type(e)==list and len(e)==2 and e[0]!=e[1] and all(k in roles[a] for k in e),"edge")
            require(abs(math.dist(positions[e[0]],positions[e[1]])-.5)<=1e-12,"edge tangency")
            es.append(frozenset(e))
        require(len(es)==len(set(es)),"duplicate edge")
        seen={ns[0]}
        while True:
            new=seen|{n for e in es if seen&e for n in e}
            if new==seen:break
            seen=new
        require(seen==set(ns),"disconnected")
        ports=[n for n,r in roles[a].items() if r=="port"]
        converters=[n for n,r in roles[a].items() if r=="converter"]
        relays=[n for n,r in roles[a].items() if r=="relay"]
        require(len(relays)<=int(a==b["competitor"]),"relay count/domain")
        path=ports+relays+converters
        require(q["links"]==[[p,c] for p,c in zip(path,path[1:])],"ordered nutrient path")
        require(all(frozenset(e) in es for e in q["links"]),"link adjacency")
        if a==b["competitor"]:
            require(len(ns)==4 and [positions[n] for n in ns]==[[1.5,0],[1,0],[2,0],[2.5,0]],"stationary line geometry/order")
            spatial=[ns[1],ns[0],ns[2],ns[3]] # frozen legacy compiler order is BC,BP,N1,N2
            require(q["velocity"]==[0,0,0] and q["E"]==0,"stationary line reserve/velocity")
            require(es==[frozenset((p,c)) for p,c in zip(spatial,spatial[1:])],"stationary line rigid edges")
            require(path==spatial[:len(path)],"stationary line role order")
        edges[a]=copy.deepcopy(q["edges"]);links[a]=copy.deepcopy(q["links"])
        vels[a]=q["velocity"];states[a]=q["E"];member_order[a]=ns
    a=b["core_owner"];other=b["competitor"];p=b["port"];conv=b["converter"]
    require(a!=other and set(roles)=={a,other} and o==[a,other],"explicit owner priority")
    require(roles[a].get(p)=="port" and roles[a].get(conv)=="converter" and set(roles[a])=={p,conv},"core bindings")
    require(positions[p][0]==positions[conv][0] and abs(positions[p][1]-positions[conv][1]-.5)<=1e-12,"axial core")
    f=body["fracture"];fields(f,"u mode precursor threshold")
    require(finite(f["u"]) and f["u"]>=0 and f["mode"]=="local" and nonneg(f["precursor"]) and f["threshold"]==.01,"connector domain")
    require(type(body["raw"])==list and len(body["raw"])==1,"raw count")
    r=body["raw"][0];fields(r,"id p velocity");require(r["id"]==b["growth_raw"] and vec(r["p"],2) and vec(r["velocity"],3),"raw binding")
    pl=body["plastic"];fields(pl,"member position velocity");require(pl["member"]==b["plastic_member"] and vec(pl["position"],2) and vec(pl["velocity"],3),"plastic binding")
    donor=body["donor"];fields(donor,"p velocity x");require(vec(donor["p"],2) and vec(donor["velocity"],3) and nonneg(donor["x"]),"donor")
    growth=c["growth"];fields(growth,"time owner anchor raw enabled")
    require(growth["time"]==.145 and growth["owner"]==a and growth["anchor"]==p and growth["raw"]==r["id"] and type(growth["enabled"])==bool,"growth phase/binding")
    plastic=c["plastic"];fields(plastic,"h enabled ablated");require(type(plastic["h"])==int and plastic["h"] in (-1,0,1) and type(plastic["enabled"])==type(plastic["ablated"])==bool,"history control")
    sat=b["connector_member"];raw=b["growth_raw"];t=b["plastic_member"];d=b["donor"]
    require(len({sat,raw,t,d})==4 and not set((sat,raw,t,d))&set(owners),"duplicate material")
    # Frozen E01 rest .85 m; satellite is placed along negative declared axis from the material midpoint.
    mid=[(x+y)/2 for x,y in zip(positions[p],positions[conv])]
    positions.update({sat:[mid[0],mid[1]-.85],raw:r["p"],t:pl["position"],d:donor["p"]})
    owners.update({sat:a,t:a,raw:"environment",d:"environment"});roles[a][sat]=roles[a][t]="inert"
    require(all(math.dist(x,y)>=.5-1e-12 for x,y in itertools.combinations(positions.values(),2)),"initial overlap")
    require(type(order)==list and all(type(row)==list and len(row)==2 and ident(row[0],True) and type(row[1])==list and row[1] for row in order),"group order")
    part={n:k for k,ns in order for n in ns};flat=[n for _,ns in order for n in ns]
    require(len(flat)==len(set(flat)) and set(flat)==set(owners) and len({k for k,_ in order})==len(order),"group partition")
    group=dict(order)
    require(group.get(b["core_group"])==member_order[a] and part.get(p)==part.get(conv)==b["core_group"],"core group")
    og=part[member_order[other][0]]
    require(group.get(og)==member_order[other],"competitor group")
    for key,node in (("connector_group",sat),("raw_group",raw),("plastic_group",t)):
        require(group.get(b[key])==[node],"single material group")
    dg=part[d];require(group[dg]==[d],"carrier group")
    require(len({b["core_group"],og,b["connector_group"],b["raw_group"],b["plastic_group"],dg})==6,"group uniqueness")
    # Preserve explicit group/member order and physiological order, never sort renamed IDs.
    gv={b["core_group"]:vels[a],og:vels[other],b["connector_group"]:[0.,-2*f["u"]/3,0.],b["raw_group"]:r["velocity"],b["plastic_group"]:pl["velocity"],dg:donor["velocity"]}
    require(all(v[0]==v[2]==0 for v in gv.values()),"axial initial velocity")
    recipe=[dict(key=k,members=[[n,positions[n]] for n in ns],velocity=gv[k]) for k,ns in order]
    return dict(input=x,bindings=b,priority=o,recipe=recipe,owners=owners,roles=roles,edges=edges,links=links,reserve=states,stock=dict(x=donor["x"],z=0,d=donor["x"]),mass=len(owners),member_order=member_order)
