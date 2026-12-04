import copy
def make(points,edges,links):
    return dict(nodes=[dict(id=a,p=list(p),m=1.,r=.25,role=r) for a,p,r in points],edges=[dict(a=a,b=b,kind="rigid") for a,b in edges],links=[list(l) for l in links])
VALID={
"pair":make([("a",(0,0),"port"),("b",(.5,0),"converter")],[("a","b")],[("a","b")]),
"line":make([("a",(0,0),"port"),("b",(.5,0),"relay"),("c",(1,0),"converter")],[("a","b"),("b","c")],[("a","b"),("b","c")]),
"reserved-T":make([("a",(0,0),"relay"),("b",(-.5,0),"port"),("c",(.5,0),"converter"),("d",(0,.5),"inert")],[("a","b"),("a","c"),("a","d")],[("b","a"),("a","c")]),
"single":make([("a",(0,0),"inert")],[],[])}
def permute(d):
    x=copy.deepcopy(d);x["nodes"].reverse();x["edges"].reverse()
    for e in x["edges"]:e["a"],e["b"]=e["b"],e["a"]
    x["links"].reverse();return x
def invalid():
    edits={
    "mass":lambda d:d["nodes"][0].update(m=2),
    "radius":lambda d:d["nodes"][0].update(r=.3),
    "spring":lambda d:d["edges"][0].update(kind="spring"),
    "role":lambda d:d["nodes"][0].update(role="unknown"),
    "dangling":lambda d:d["edges"][0].update(b="missing"),
    "disconnected":lambda d:(d["edges"].clear(),d["links"].clear()),
    "overlap":lambda d:d["nodes"][1].update(p=[.4,0]),
    "non-tangent":lambda d:d["nodes"][1].update(p=[.6,0]),
    "duplicate-id":lambda d:d["nodes"].append(copy.deepcopy(d["nodes"][0])),
    "duplicate-edge":lambda d:d["edges"].append(dict(a="b",b="a",kind="rigid")),
    "duplicate-link":lambda d:d["links"].append(["a","b"]),
    "inert-link":lambda d:d["nodes"][0].update(role="inert"),
    "missing-link":lambda d:d["links"].append(["a","missing"]),
    "extra":lambda d:d["nodes"][0].update(extra=True),
    "reserved":lambda d:d["nodes"][0].update(id="donor"),
    "nonfinite":lambda d:d["nodes"][0].update(p=[float("nan"),0]),
    "wrong-type":lambda d:d.update(links="a-b")}
    for k,edit in edits.items():
        d=copy.deepcopy(VALID["pair"]);edit(d);yield k,d
