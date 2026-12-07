"""C01 independent reference: frozen scalar geometry plus binary path occupancy.
No simulator, constructor or runtime reaction imports."""
import base64,copy,gzip,hashlib,importlib.util,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("b01_scalar",ROOT/"T02-B01/reference.py")
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
J=B.J;D=J.d09;ck=B.ck;canon=B.canon;sha=B.sha
def read(name,digest):
    raw=gzip.decompress(base64.b64decode((ROOT.parent/"results/T02-B01"/(name+".json.gz.b64")).read_text().strip(),validate=True))
    ck(hashlib.sha256(raw).hexdigest()==digest,"frozen "+name)
    return json.loads(raw)
def initial_b(relay):
    return dict(E=0,Q=0,nodes={n:B.node(n in ("BP","N1" if relay else "BC")) for n in ("BP","BC","N1","N2")})
def valid(states,d,b0):
    ck(d["x"]+d["z"]==100 and d["x"]==d["d"] and min(d.values())>=0,"donor inventory")
    for o in states.values():
        ck(all(type(v)==int and v>=0 for v in (o["E"],o["Q"])),"reserve")
        for n in o["nodes"].values():
            ck(all(type(v)==int and v>=0 for v in n.values()) and n["fuel"] in (0,1) and n["integrity"]<=2,"node inventory")
    ck(J.inventory({"B":states["B"]},d)==J.inventory({"B":b0},dict(x=100,d=100,z=0)),"B material inventory")
def b_round(o,d,relay,touch):
    """Independent closed path occupancy update; snapshot before transfers."""
    n=o["nodes"];path=("BP","BC","N1") if relay else ("BP","BC")
    c=path[-1];before=J.units({"B":o},d)
    intake=bool(touch and not n["BP"]["fuel"] and n["BP"]["integrity"] and d["x"] and d["d"])
    if intake:
        n["BP"]["fuel"]=1;d["x"]-=1;d["d"]-=1;d["z"]+=1;o["Q"]+=1
    occupancy=[n[k]["fuel"] for k in path]
    accepted=[[a,b] for i,(a,b) in enumerate(zip(path,path[1:])) if occupancy[i]==1 and occupancy[i+1]==0]
    # On a simple path snapshot excludes adjacent accepted edges.
    for a,b in accepted:n[a]["fuel"]-=1;n[b]["fuel"]+=1
    convert=bool(n[c]["fuel"] and n[c]["integrity"])
    if convert:n[c]["fuel"]=0;o["E"]+=3;o["Q"]+=1
    basal=o["E"]>0
    if basal:o["E"]-=1;o["Q"]+=1
    ck(J.units({"B":o},d)==before,"B reaction energy")
    return dict(owner="B",touch=touch,intake=[["BP",intake]],accepted=accepted,converts=[[c,convert]],basal=basal,repairs=[])
def a_round(o,d,touch,wear):
    t=J.state(o,d,"A");orig=t;accepted={}
    for op in D.OPS:
        nxt=D.transitions(t,touch,True,wear).get(op);accepted[op]=nxt is not None
        if nxt is not None:t=nxt
        ck(D.valid(t,orig) and D.units(t)==D.units(orig),"A delta balance")
    J.install(o,d,"A",t)
    return dict(owner="A",touch=touch,accepted=accepted)
def prefix_chem(pre,dt,relay,old):
    o=initial_b(relay);b0=copy.deepcopy(o);d=dict(x=100,d=100,z=0);rows=[]
    for q in pre[:round(.56/dt)]:
        if q["i"]%round(.02/dt):continue
        p,g=B.extra_geometry(q,True)
        speeds={n:v for _,ns,v in g for n in ns}
        ta=abs(math.dist(p["AP"],p["donor"])-.5)<=1e-8 and abs(speeds["AP"]-speeds["donor"])<=1e-8
        tb=abs(math.dist(p["BP"],p["donor"])-.5)<=1e-8 and abs(speeds["BP"]-speeds["donor"])<=1e-8
        ck(not ta and tb and d["x"]>0 and d["d"]>0,"prefix contact/nonlimiting stock")
        a=dict(nodes={"AP":B.node(True),"AC":B.node(True)},E=q["E"],Q=q["Q"])
        states=dict(A=a,B=o);e=J.units(states,d);ae=a_round(a,d,ta,False)
        ck(ae["accepted"]==dict(intake=False,transfer=False,convert=False,basal=q["E"]>0,**{"repair-p":False,"repair-c":False}),"A prefix recurrence")
        be=b_round(o,d,relay,tb);ck(J.units(states,d)==e,"joint prefix reaction balance");valid(states,d,b0)
        i=len(rows)+1;rows.append(dict(round=i,step=q["i"],states=copy.deepcopy(states),stock=copy.deepcopy(d),events=[ae,be]))
        if not relay:
            prev=old["competitor_rounds"][i-1]
            ck(list(J.state(o,d,"B"))==prev["state"],"direct archived prefix state")
            acc=prev["accepted"];ck(be["intake"][0][1]==acc["intake"] and bool(be["accepted"])==acc["transfer"] and be["converts"][0][1]==acc["convert"] and be["basal"]==acc["basal"],"direct archived prefix events")
    ck(len(rows)==28,"prefix rounds")
    events=[r["events"][1] for r in rows]
    counts=[sum(e["intake"][0][1] for e in events),sum(e["converts"][0][1] for e in events),sum(e["basal"] for e in events)]
    ck(counts==([15,14,27] if relay else [28,28,28]),"frozen prefix counts")
    ck((o["E"],o["Q"],d["x"],o["nodes"]["BP"]["fuel"])==((15,56,85,1) if relay else (56,84,72,0)),"frozen prefix final")
    ck(all(o["nodes"][n]["fuel"]==0 for n in ("BC","N1","N2")),"prefix carryover")
    ck(events[0]["converts"][0][1]==(not relay) and events[0]["basal"]==(not relay) and events[1]["converts"][0][1],"first conversion")
    if relay:ck(rows[0]["states"]["B"]["nodes"]["BC"]["fuel"]==1,"first relay occupancy")
    return rows,o,d
def continuation(q,dt,relay,kind,o,d,old):
    init=B.ref.predicted_state(q,False)
    states=copy.deepcopy(init["states"]);states["B"]=copy.deepcopy(o);d=copy.deepcopy(d);b0=initial_b(relay)
    e=J.units(states,d);inv=J.inventory(states,d);rows=[];first=None;wear=kind=="local-wear"
    # Recompute frozen independent B01 geometry; same material, roles cannot alter geometry.
    geom=B.continued(q,dt,True,0,kind, B.ref.continuation(q,dt,False,kind))
    ck(geom["trace_sha256"]==old["continuation"]["trace_sha256"] and geom["rays"]==old["continuation"]["rays"] and geom["exchange"]==old["continuation"]["exchange"],"frozen continuation geometry")
    for i in range(1,13):
        ck(d["x"]>0 and d["d"]>0,"nonlimiting A stock")
        ae=a_round(states["A"],d,True,wear);be=b_round(states["B"],d,relay,False)
        ck(J.units(states,d)==e and J.inventory(states,d)==inv,"joint continuation energy/inventory");valid(states,d,b0)
        prior=old["continuation"]["pred"]["rows"][i-1]
        ck(states["A"]==prior["states"]["A"] and ae==prior["events"][0],"A independent recurrence")
        if not relay:
            ck(states==prior["states"] and d==prior["stock"],"direct archived continuation")
            acc=prior["events"][1]["accepted"];ck(be["intake"][0][1]==acc["intake"] and bool(be["accepted"])==acc["transfer"] and be["converts"][0][1]==acc["convert"] and be["basal"]==acc["basal"],"direct continuation events")
        terminal=D.trap(J.state(states["A"],d,"A"),True)
        if terminal and first is None:first=i
        rows.append(dict(round=i,states=copy.deepcopy(states),stock=copy.deepcopy(d),events=[ae,be],terminal=terminal))
    b=states["B"];ck(b["E"]==(6 if relay else 44) and all(n["fuel"]==0 for n in b["nodes"].values()),"frozen final B")
    ck(all(not r["events"][1]["intake"][0][1] for r in rows),"no B intake after exchange")
    ck([r["round"] for r in rows if r["events"][1]["converts"][0][1]]==([2] if relay else []),"carryover conversion")
    ck(first==(8 if wear else None),"A terminal prediction")
    reach=D.reach(J.state(states["A"],d,"A"),True,wear)
    ck(reach["bad"]==reach["violations"]==0 and reach["basal"]==reach["renewal"]==(not wear),"A optimistic closure")
    if not relay:ck(reach==old["continuation"]["reach"],"archived direct closure")
    return dict(pred=dict(rows=rows,states=states,stock=d,terminal_round=first),reach=reach,geometry={k:v for k,v in geom.items() if k not in ("pred","reach")})
def main(out):
    oldrows=read("manifest","2629ce11ed1dca29b1ed8d3b712f94a62c55c93c782f893daa94aea7d5bdb62f")
    oldoracle=read("oracle","708311e004ac4ee882a1795c92a99d35819dbb37c949e5a8b5225b77922ec7f2")
    frozen,raw=B.bank();rows=[];oracle=[];final=[]
    for dt in (.001,.0005):
        for suffix in ("wear","no-wear","fixed","ungrown"):
            orig=next(r for r in oldrows if r["dt"]==dt and r["name"]=="line-"+suffix)
            old=oldoracle[orig["index"]];dev=orig["development"];kind=orig["continuation"]
            pr,q=B.prefix(dev,dt,raw,frozen,True);ck(pr==old["prefix"],"frozen scalar prefix geometry")
            case=next(c for c in B.CASES if c[0]==dev)
            _,_,pre,_=B.detailed(case,dt,raw[dt])
            for relay in (False,True):
                r=copy.deepcopy(orig);r.update(index=len(rows),name=("relay-" if relay else "direct-")+suffix,baseline_index=orig["index"])
                inp=r["input"];b=next(o for o in inp["fixture"]["body"]["organisms"] if o["id"]=="B")
                if relay:
                    for n in b["nodes"]:
                        if n["id"]=="BC":n["role"]="relay"
                        if n["id"]=="N1":n["role"]="converter"
                    b["links"]=[["BP","BC"],["BC","N1"]]
                pos={n["id"]:n["p"] for n in b["nodes"]}
                ck(all(math.dist(pos[a],pos[c])==.5 for a,c in b["links"]),"tangent route")
                r["description"]=B.description(inp,dt,r["operations"])
                r.update(input_sha256=sha(inp),description_sha256=sha(r["description"]),operations_sha256=sha(r["operations"]))
                if not relay:ck(all(r[k]==orig[k] for k in ("input","description","operations","input_sha256","description_sha256","operations_sha256")),"direct literal mapping")
                chem,o,d=prefix_chem(pre,dt,relay,old)
                cont=continuation(q,dt,relay,kind,o,d,old) if kind else None
                rows.append(r);oracle.append(dict(index=r["index"],prefix=pr,rounds=chem,cut_core=old["cut_core"],continuation=cont))
                final.append(dict(index=r["index"],name=r["name"],dt=dt,prefix_E=o["E"],final_E=cont["pred"]["states"]["B"]["E"] if cont else o["E"],terminal=cont["pred"]["terminal_round"] if cont else None))
                print("REFERENCE_CASE="+str((r["index"],dt,r["name"])),flush=True)
    ck(len(rows)==16 and sum(r["continuation"] is not None for r in rows)==8 and sum(len(r["cut_s"]) for r in rows)==32 and sum(round(r["end_s"]/r["dt"]) for r in rows)==16320,"frozen matrix")
    out.mkdir(parents=True,exist_ok=False)
    for name,x in (("manifest",rows),("oracle",oracle)):
        z=canon(x);(out/(name+".json")).write_bytes(z);print(name.upper()+"_SHA="+hashlib.sha256(z).hexdigest(),flush=True)
    print("REFERENCE_VERDICT="+json.dumps(dict(C1=True,rows=16,final=final),sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
