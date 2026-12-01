import json,math,sys
from pathlib import Path
def near(a,b,t=1e-9):
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def state(z,t,d,v,locked):
    if not (near(z["t"],t) and near(sum(b["M"] for b in z["bodies"]),2) and near(z["pos"]["A"],[-d/2,0]) and near(z["pos"]["B"],[d/2,0]) and near(z["P"],[0,0]) and near(z["L"],0) and not z["contacts"]):return False
    if locked:return len(z["bodies"])==1 and near(z["bodies"][0]["I"],.05+.5*d*d) and near(z["bodies"][0]["V"],[0,0]) and near(z["bodies"][0]["w"],0) and near(z["K"],0)
    return len(z["bodies"])==2 and all(near(b["M"],1) and near(b["I"],.025) and near(b["w"],0) for b in z["bodies"]) and near(z["bodies"][0]["V"],[-v,0]) and near(z["bodies"][1]["V"],[v,0]) and near(z["K"],v*v)
def phase_ok(e):
    return not e["contacts"] and e["mingap"]>=.05 and all(e[k]<=1e-9 for k in ("maxP","maxL","maxCOM","maxmass"))
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    C={f"C{i}":True for i in range(1,8)}
    C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    ids=("plastic-plus","plastic-minus","plastic-zero","fixed-plus","fixed-minus","ablated-plus","ablated-minus","low-reserve-plus");assert [(r["id"],r["dt"]) for r in rows[1:]]==[(id,dt) for id in ids for dt in (.001,.0005)]
    results={};hist={}
    for r in rows[1:]:
        id=r["id"];dt=r["dt"];h=0 if id.endswith("zero") else -1 if id.endswith("minus") else 1;R0=.03 if id=="low-reserve-plus" else .1
        C["C1"] &= near(r["R0"],R0) and r["owner"]=={"A":"body","B":"body"} and state(r["initial"],0,.6,0,False) and len(r["phases"])==4
        x=.3;v=0.;W=H=0.;t=0;prev=r["initial"]
        for e,pulse in zip(r["phases"],(1,-1,-1,1)):
            a=h*pulse;n=round(.1/dt);X=x;V=v;localH=0.
            for k in range(1,n+1):localH+=dt*(2*(X+k*dt*V+a*dt*dt*k*(k+1)/2)-.6)
            x=X+.1*V+a*.1*(.1+dt)/2;v=V+a*.1
            work=2*a*(x-X);W+=work;H+=localH
            C["C1"] &= e["start"]==prev and state(e["end"],t+.1,2*x,v,False) and near(e["forces"],[-a,a]) and near(e["H"],localH) and near(e["work"],work) and near(e["positive"]+e["negative"],work) and e["positive"]>=0 and e["negative"]<=0 and phase_ok(e) and e["maxres"]<=.1*dt+1e-9
            prev=e["end"];t+=.1
        C["C1"] &= state(prev,.4,.6,0,False) and near(H,h*.004) and near(r["H"],H) and near(W,abs(h)*.4*dt) and near(r["history_work"],W) and near(r["history_residual"],-W) and r["history_maxres_bound"]<=(.0005 if dt==.001 else .00025) and abs(r["fixture_heat"])<=1e-9
        hist[id,dt]=r["phases"]
        e=r["remodel"];effective=0 if id.startswith("ablated") else H;accept=id in ("plastic-plus","plastic-minus");why="fixed" if id.startswith("fixed") else "signal" if abs(effective)<.001 else "reserve" if R0<.081 else None
        C["C2"] &= near(r["effective"],effective) and e["accepted"]==accept and e["reason"]==why and state(e["pre"],.4,.6,0,True)
        d=.6+h*.2*(.2+dt) if accept else .6;R=R0-.08-.2*dt if accept else R0;Q=.08 if accept else 0
        C["C3"] &= state(e["end"],.6,d,0,True) and near(r["R"],R) and near(r["Q"],Q) and r["R"]>=0 and near(r["remodel_residual"],-.2*dt if accept else 0)
        if accept:
            u=e["unlocked"];C["C2"] &= state(u["start"],.4,.6,0,False)
            C["C3"] &= state(u["end"],.6,d,h*.2,False) and phase_ok(u) and near(u["forces"],[-h,h]) and near(u["work"],.04+.2*dt) and near(u["end"]["K"]-e["end"]["K"],.04) and u["maxres"]<=.2*dt+1e-9
        else:C["C2"] &= near(e["pre"]["pos"]["A"],e["end"]["pos"]["A"]) and near(e["pre"]["pos"]["B"],e["end"]["pos"]["B"])
        I=.05+.5*d*d;L=.01;w=L/I;K=.5*L*L/I;angle=.5*.1*.1*(.1+dt)/I;PW=.1*angle;z=r["final"];b=z["bodies"][0]
        C["C4"] &= r["probe0"]==e["end"] and near(z["t"],.7) and len(z["bodies"])==1 and near(b["M"],2) and near(b["I"],I) and near(b["C"],[0,0]) and near(b["angle"],angle) and near(b["w"],w) and near(z["P"],[0,0]) and near(z["L"],L) and near(z["K"],K) and near(r["probe_work"],PW) and near(r["probe_residual"],K-PW) and abs(r["probe_residual"])<=1e-5 and not r["probe_contacts"] and not z["contacts"]
        C["C4"] &= near(z["pos"]["A"],[-d/2*math.cos(angle),-d/2*math.sin(angle)]) and near(z["pos"]["B"],[d/2*math.cos(angle),d/2*math.sin(angle)])
        residual=-W+(-.2*dt if accept else 0)+K-PW
        C["C5"] &= near(r["total_residual"],residual) and near(r["total_residual"],r["history_residual"]+r["remodel_residual"]+r["probe_residual"]) and abs(r["total_residual"])<=(.00075 if dt==.001 else .000375)
        results[id,dt]=dict(id=id,dt=dt,H=r["H"],accepted=e["accepted"],distance=d,I=b["I"],omega=b["w"],R=r["R"],Q=r["Q"],residual=r["total_residual"])
    for dt in (.001,.0005):
        for suffix in ("plus","minus"):
            C["C2"] &= hist["plastic-"+suffix,dt]==hist["fixed-"+suffix,dt]==hist["ablated-"+suffix,dt]
        C["C2"] &= hist["plastic-plus",dt]==hist["low-reserve-plus",dt]
        a=results["plastic-plus",dt]["omega"];b=results["fixed-plus",dt]["omega"];c=results["plastic-minus",dt]["omega"]
        C["C4"] &= a<b<c and c-a>.005
    for id in ids:C["C5"] &= abs(results[id,.0005]["residual"])<abs(results[id,.001]["residual"])
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    cost=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C7"]=len(cost)==2 and all(t<=10 and m<=131072 for t,m in cost)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(results.values()),timing=cost),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
