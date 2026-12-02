import base64,gzip,hashlib,importlib.util,json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;REPO=ROOT.parent
sp=importlib.util.spec_from_file_location("c01_reference",ROOT/"T01-C01/evaluate.py");ref=importlib.util.module_from_spec(sp);sp.loader.exec_module(ref)
near,group,units=ref.near,ref.group,ref.units
def physical(r):
    z=r["physical"];owners=r["topology"]["owners"]
    ids=[n for g in r["recipe"] for n,_ in g["members"]]
    ok=sorted(ids)==sorted(owners)==sorted(z["pos"]) and len(ids)==6 and sum(b["M"] for b in z["bodies"])==6 and owners=={"AP":"A","AC":"A","S":"A","BP":"B","BC":"B","donor":"environment"}
    for g,b in zip(r["recipe"],z["bodies"]):
        pts=[z["pos"][n] for n,_ in g["members"]];C=ref.center(pts);I=.025*len(pts)+sum(math.dist(p,C)**2 for p in pts)
        ok &= near(b["M"],len(pts)) and near(b["C"],C) and near(b["I"],I)
    return bool(ok)
def transfer(t):
    pre,post=t["pre"],t["post"];p,z=pre["physical"],post["physical"]
    ok=physical(pre) and physical(post) and p["t"]==z["t"] and near(p["P"],z["P"]) and near(p["L"],z["L"]) and all(near(p["pos"][n],z["pos"][n]) for n in p["pos"]) and pre["states"]==post["states"] and pre["stock"]==post["stock"] and pre["topology"]==post["topology"] and near(t["loss"],p["K"]-z["K"]) and t["loss"]>=-1e-12
    for k in ("B","donor"):
        ok &= all(near(group(pre,k)[f],group(post,k)[f]) for f in ("M","I","C","V","w","P","L","K"))
    if t["joined"]:
        b=group(post,"A");a=group(pre,"A");s=group(pre,"A:satellite");P=[a["P"][i]+s["P"][i] for i in (0,1)];L=a["L"]+s["L"]
        ok &= near(b["V"],[v/3 for v in P]) and near(b["w"],(L-ref.cross(b["C"],P))/b["I"])
    else:
        old=group(pre,"A")
        for k in ("A","A:satellite"):
            new=group(post,k);dx,dy=[new["C"][i]-old["C"][i] for i in (0,1)]
            ok &= near(new["V"],[old["V"][0]-old["w"]*dy,old["V"][1]+old["w"]*dx]) and near(new["w"],old["w"])
    return bool(ok)
def check(r,c):
    dt=r["dt"];b=r["baseline"];z=b["final"];x=z["remodel"];h=c["remodel"]["h"];paid=c["remodel"]["enabled"] and not c["remodel"]["ablated"] and h!=0 and c["organisms"][0]["E"]>=4
    C={f"C{i}":True for i in range(1,6)}
    C["C1"] &= physical(r["initial"]) and physical(z) and near(z["physical"]["t"],.7) and b["maxP"]<=1e-8 and b["maxL"]<=1e-8 and b["maxforce"]<=1e-8 and b["maxpen"]<=1e-8
    yc,ys,vc,vs=-.25,-1.1,0.,0.;H=W=Wint=0.;maxpath=0.;n=round(.1/dt);ng=round(.4/dt);nl=round(.6/dt)
    for row in b["trace"][:ng]:
        step,phase,y,v,s,sv,Hm,Wm,wi,pw,K,L,angle,w=row
        F=h*(1,-1,-1,1)[(step-1)//n];oldc,olds=yc,ys;vc+=F*dt/2;vs-=F*dt;yc+=vc*dt;ys+=vs*dt;H+=dt*(yc-ys-.85);W+=F*((yc-oldc)-(ys-olds))
        maxpath=max(maxpath,abs(y-yc),abs(v-vc),abs(s-ys),abs(sv-vs),abs(Hm-H),abs(Wm-W));C["C1"] &= phase=="history"
    C["C1"] &= maxpath<=1e-8 and near(H,.003*h) and near(x["H"],H) and near(W,.3*dt*abs(h)) and near(x["history_work"],W) and near([yc,ys,vc,vs],[-.25,-1.1,0,0])
    tx=b["transitions"];C["C2"] &= [t["kind"] for t in tx]==(["history-lock","paid-release","gate","paid-lock"] if paid else ["history-lock","gate"])
    gate=next(t for t in tx if t["kind"]=="gate");reason=None if paid else "fixed" if not c["remodel"]["enabled"] else "signal" if h==0 or c["remodel"]["ablated"] else "reserve"
    C["C2"] &= gate["reason"]==reason and x["decision"]==(reason or "accepted") and gate["post"]["states"]["A"]["E"]==gate["pre"]["states"]["A"]["E"]-4*int(paid) and gate["pre"]["stock"]==gate["post"]["stock"] and gate["pre"]["states"]["B"]==gate["post"]["states"]["B"] and near(gate["post"]["remodel"]["escrow"],.08*int(paid))
    if not paid:C["C2"] &= gate["pre"]["vector"]==gate["post"]["vector"] and gate["pre"]["recipe"]==gate["post"]["recipe"] and gate["pre"]["states"]==gate["post"]["states"]
    for t in tx:
        if t["kind"]!="gate":C["C2"] &= transfer(t)
    D=.85+h*.75*.2*(.2+dt)*int(paid);I=.2+2*D*D/3
    C["C2"] &= near(group(z,"A")["I"],I) and near(x["internal_work"],(.03+.15*dt)*int(paid)) and near(x["heat"],(.1-.15*dt)*int(paid)) and near(x["escrow"],0)
    if paid:
        for row in b["trace"][ng:nl]:
            step,phase,y,v,s,sv,Hm,Wm,wi,pw,K,L,angle,w=row
            t=(step-ng)*dt;C["C2"] &= phase=="paid" and near(y,-.25+h*.25*t*(t+dt)) and near(s,-1.1-h*.5*t*(t+dt)) and near(v,h*t/2) and near(sv,-h*t) and near(wi,.75*t*(t+dt)) and near(K,.75*t*t)
        C["C2"] &= near(tx[-1]["loss"],.03)
    counts={"A":0,"B":0}
    for rd in b["rounds"]:
        good,ct=ref.check_react(rd);C["C3"] &= good and physical(rd["pre"]) and physical(rd["post"]) and rd["pre"]["remodel"]["escrow"]>=-1e-12
        for a,n1 in ct.items():counts[a]+=n1
    C["C3"] &= counts["B"]==35 and z["states"]["B"]["E"]==70 and z["stock"]["x"]==100-sum(counts.values()) and z["stock"]["d"]==z["stock"]["x"] and z["stock"]["z"]==sum(counts.values())
    C["C3"] &= (counts["A"]==1 if paid else True)
    w=.01/I;angle=.005*(.1+dt)/I;K=.00005/I;PW=.1*angle
    C["C3"] &= near(group(z,"A")["w"],w) and near(group(z,"A")["angle"],angle) and near(z["physical"]["K"],K) and near(z["physical"]["L"],.01) and near(x["probe_work"],PW)
    residual=.025*(units(z)-units(r["initial"]))+z["physical"]["K"]+x["escrow"]+x["heat"]+x["fixture_loss"]-x["history_work"]-x["probe_work"];want=-.3*dt*abs(h)-.15*dt*int(paid)-.0005*dt/I
    C["C3"] &= near(residual,want) and b["maxE"]<=.6*dt and all(s["E"]>=0 for s in z["states"].values())
    cp=r["checkpoint"]["payload"];cr=cp["record"]
    C["C4"] &= all(r[k] for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal")) and near(cr["physical"]["t"],.5) and cr["remodel"]["phase"]==("paid" if paid else "locked") and (cr["remodel"]["escrow"]>0 if paid else cr["remodel"]["escrow"]==0) and len(r["negative"])==7 and all(v.startswith("checkpoint rejected:") for v in r["negative"].values())
    C["C5"] &= cp["core"]=="4.0.1" and cp["numpy"]=="2.3.5" and all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v for p,v in cp["sources"].items()) and cp["size"]*8==len(base64.b64decode(cr["vector"]))
    return dict(id=r["id"],dt=dt,criteria={k:bool(v) for k,v in C.items()},H=x["H"],decision=x["decision"],I=group(z,"A")["I"],w=group(z,"A")["w"],counts=counts,E=z["states"]["A"]["E"],work=x["internal_work"],heat=x["heat"],residual=residual,maxE=b["maxE"],maxforce=b["maxforce"],maxpen=b["maxpen"],maxpath=maxpath,checkpoint_escrow=cr["remodel"]["escrow"])
def main():
    raw,replay,tm,tr,reg,regverdict=sys.argv[1:7];rows=[json.loads(x) for x in Path(raw).read_text().splitlines()];cfg={c["id"]:c for c in json.loads((HERE/"config.json").read_text())}
    summary=[check(r,cfg[r["id"]]) for r in rows];C={f"C{i}":all(s["criteria"][f"C{i}"] for s in summary) for i in range(1,6)}
    for dt in (.001,.0005):
        a,b,c=[next(s for s in summary if s["id"]==n and s["dt"]==dt) for n in ("plus","fixed-plus","minus")];C["C3"] &= a["w"]<b["w"]<c["w"] and c["w"]-a["w"]>.001
    for id in cfg:
        a,b=[next(s for s in summary if s["id"]==id and s["dt"]==dt) for dt in (.001,.0005)];C["C3"] &= abs(b["residual"])<abs(a["residual"])
    prior=REPO/"results/T01-C01";priorraw=gzip.decompress(base64.b64decode((prior/"raw.jsonl.gz.b64").read_bytes()));priorhash=hashlib.sha256(priorraw).hexdigest()
    C["C5"] &= priorhash==json.loads((prior/"manifest.json").read_text())["raw_sha256"] and priorraw==Path(reg).read_bytes() and json.loads(Path(regverdict).read_text())["pass_all"]
    C["C6"]=len(rows)==16 and Path(raw).read_bytes()==Path(replay).read_bytes()
    C["C7"]=all(float(Path(p).read_text().split()[0])<=45 and int(Path(p).read_text().split()[1])<=262144 for p in (tm,tr))
    C={k:bool(v) for k,v in C.items()};print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,prior_hash=priorhash,regression_hash=hashlib.sha256(Path(reg).read_bytes()).hexdigest()),sort_keys=True));return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
