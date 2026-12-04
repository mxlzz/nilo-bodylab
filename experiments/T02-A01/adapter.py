"""Strict initial-description intersection; no new physics or physiological law."""
import copy,math,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"T01-C01"))
from runtime import Scene,v
g07=v.g07
ROLES={"port","relay","converter","inert"}
def require(ok,why):
    if not ok:raise ValueError(why)
def keys(x,k):return type(x)==dict and set(x)==set(k)
def num(x):return type(x) in (float,int) and math.isfinite(x)
def normalize(desc):
    require(keys(desc,("nodes","edges","links")),"graph keys")
    require(all(type(desc[k])==list for k in desc),"graph lists")
    nodes=[]
    for n in desc["nodes"]:
        require(keys(n,("id","p","m","r","role")),"node keys")
        require(type(n["id"])==str and n["id"]!="donor" and re.fullmatch("[A-Za-z][A-Za-z0-9_]*",n["id"]) is not None,"node id")
        require(type(n["p"])==list and len(n["p"])==2 and all(num(x) for x in n["p"]),"position")
        require(num(n["m"]) and n["m"]==1 and num(n["r"]) and n["r"]==.25,"unsupported mass or radius")
        require(type(n["role"])==str and n["role"] in ROLES,"role")
        nodes.append(dict(id=n["id"],p=list(map(float,n["p"])),m=1.,r=.25,role=n["role"]))
    nodes.sort(key=lambda n:n["id"])
    roles={n["id"]:n["role"] for n in nodes}
    require(len(roles)==len(nodes),"duplicate id")
    edges=[]
    for e in desc["edges"]:
        require(keys(e,("a","b","kind")),"edge keys")
        require(e["kind"]=="rigid" and type(e["a"])==type(e["b"])==str,"unsupported edge")
        require(e["a"] in roles and e["b"] in roles and e["a"]!=e["b"],"endpoint")
        a,b=sorted((e["a"],e["b"]));edges.append((a,b))
    require(len(set(edges))==len(edges),"duplicate edge")
    edges.sort()
    links=[]
    for l in desc["links"]:
        require(type(l)==list and len(l)==2 and all(type(x)==str for x in l),"link type")
        a,b=l;require(tuple(sorted(l)) in edges and a in roles and b in roles,"link endpoint")
        require(roles[a]!="inert" and roles[b]!="inert","inert link");links.append((a,b))
    require(len(set(links))==len(links),"duplicate link")
    links.sort()
    graph=dict(nodes=[{k:n[k] for k in ("id","p","m","r")} for n in nodes],edges=[dict(a=a,b=b,kind="rigid") for a,b in edges])
    g07.validate(graph)
    canonical=dict(nodes=nodes,edges=graph["edges"],links=[list(l) for l in links])
    scene=dict(organisms=[dict(id="O",nodes=[{k:n[k] for k in ("id","p","role")} for n in nodes],edges=[list(e) for e in edges],links=canonical["links"],velocity=[0.,0.,0.],E=0)],raw=[],donor=dict(p=[4.,4.],velocity=[0.,0.,0.],x=0),requests=[])
    return canonical,graph,scene
def construct(desc):
    canonical,graph,recipe=normalize(desc)
    m,d,*_=g07.compile_graph(graph)
    s=Scene(recipe,.001)
    return canonical,m,d,s
