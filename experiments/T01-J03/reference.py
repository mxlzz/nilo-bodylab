"""J03 scalar fixture feasibility only; no native imports or simulator state."""
import base64,gzip,hashlib,itertools,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SHA="6f3823f52db63430c02b1f002c98861e95a3e9ab25077e4dc3b5004adf56b209"
CASES=[("grown-plus",True,1,True,False,40),("grown-minus",True,-1,True,False,40),
("grown-fixed-plus",True,1,False,False,40),("grown-fixed-minus",True,-1,False,False,40),
("grown-ablated-plus",True,1,True,True,40),("grown-zero",True,0,True,False,40),
("grown-scarce-plus",True,1,True,False,29),("ungrown-plus",False,1,True,False,40),
("ungrown-minus",False,-1,True,False,40),("ungrown-fixed-plus",False,1,False,False,40),
("ungrown-fixed-minus",False,-1,False,False,40)]
def archive():
    raw=gzip.decompress(base64.b64decode("".join((ROOT/"results/T01-J02/local-reference.json.gz.b64").read_text().split()),validate=True))
    assert hashlib.sha256(raw).hexdigest()==SHA
    j=json.loads(raw);assert j["pass_all"] and len(j["rows"])==18
    return {r["dt"]:(r["raw_y"],r["raw_v"]) for r in j["rows"] if r["id"]=="attached-grow"}
def run(case,dt,raw):
    name,grow,h,enabled,ablated,E0=case
    R0,vr=raw; y,ys,yt=0.,-1.1,2.5;v,w,vt=.4/3,-.8/3,-.1
    m=2;locked=False;connected=True;rest=.85;prec=2;broken=None
    E=E0-4;Q=0;deficits=0;rounds=0;sink=loss=fixture_loss=0.
    pulse_esc=.1;pulse_heat=0.;esc=heat=internal=external=impulse=defect=0.
    Hsum=0.;D0=None;H=None;gate=None;decision=None;lockdist=None;events=[]
    min_gap=1.;max_resid=max_defect_err=max_p_err=tx_err=0.;min_esc=.08;growth_gap=None
    trace=hashlib.sha256();K0=v*v+.5*w*w+.5*vt*vt+.5*vr*vr;P0=2*v+w+vt+vr
    def K():return .5*m*v*v+.5*w*w+.5*vt*vt+(.5*vr*vr if m==2 else 0.)
    def P():return m*v+w+vt+(vr if m==2 else 0.)
    def U():return 2*(y-.25-ys-rest)**2 if connected else 0.
    def inertia():
        p=[y,y-.5,yt]+([y+.5] if m==3 else [])
        C=sum(p)/len(p);return .025*len(p)+sum((q-C)**2 for q in p)
    def latch():
        nonlocal v,vt,locked,lockdist,tx_err
        old=(y,ys,yt,rest,U(),P(),K())
        L=.5*m/(m+1)*(v-vt)**2
        v=vt=(m*v+vt)/(m+1);locked=True;lockdist=yt-y
        tx_err=max(tx_err,abs(old[5]-P()),abs(old[6]-K()-L),*(abs(a-b) for a,b in zip(old[:5],(y,ys,yt,rest,U()))))
        return L
    for i in range(1,round(.6/dt)+1):
        t=i*dt;D=y-.25-ys;oldy,olds,oldt=y,ys,yt
        ov,ow,ot=v,w,vt
        pulse=1. if i<=round(.06/dt) else 0.
        hist=4*h*(1,-1,-1,1)[(i-round(.24/dt)-1)//round(.05/dt)] if round(.24/dt)<i<=round(.44/dt) else 0.
        paid=math.copysign(1.,H) if decision=="accepted" and round(.44/dt)<i<=round(.54/dt) else 0.
        f=4*(D-rest) if connected else 0.
        if locked:
            v+=(pulse-f+hist)*dt/(m+1);vt=v
        else:
            v+=(pulse-f-paid)*dt/m;vt+=(hist+paid)*dt
        w+=(-pulse+f)*dt;y+=v*dt;ys+=w*dt;yt+=vt*dt
        if locked:yt=y+lockdist
        D1=y-.25-ys
        defect+=-.5*(m*(v-ov)**2+(w-ow)**2+(vt-ot)**2)+(2*(D1-D)**2 if connected else 0.)
        W=pulse*(D1-D);pulse_esc-=2*W;pulse_heat+=W
        if i==round(.06/dt):pulse_heat+=pulse_esc;pulse_esc=0.
        external+=hist*(yt-oldt);impulse+=hist*dt
        if paid:
            W=paid*((yt-oldt)-(y-oldy));internal+=W;esc-=W;min_esc=min(min_esc,esc)
        if i%round(.02/dt)==0:
            rounds+=1
            if E:E-=1;Q+=1
            else:deficits+=1
        if connected and U()>=.01:
            sink+=U();connected=False;broken=i;events.append([i,"fracture"])
        if not connected and i-broken>=round(.02/dt) and D1<=.96 and prec>0 and E>=2:
            connected=True;rest=D1;prec-=1;E-=2;Q+=2;events.append([i,"repair"])
        R=R0+vr*t
        if i==round(.145/dt):
            growth_gap=R-y-.5
            if grow:
                before=P();oldK=K();vn=(2*v+vr)/3;loss=(v-vr)**2/3
                m=3;v=vn;E-=2;Q+=2
                tx_err=max(tx_err,abs(before-P()),abs(oldK-K()-loss))
                events.append([i,"growth"])
        if i==round(.24/dt):D0=yt-y
        if round(.24/dt)<i<=round(.44/dt):Hsum+=dt*(yt-y-D0)
        if i==round(.44/dt):
            N=round(.2/dt);H=Hsum-dt*(N+1)/2*(yt-y-D0)
            gate=dict(y=y,ys=ys,yt=yt,v=v,w=w,vt=vt,rest=rest,E=E,connected=connected)
            fixture_loss=latch()
            effective=0. if ablated else H
            decision="fixed" if not enabled else "signal" if abs(effective)<.0004 else "reserve" if E<4 else "accepted"
            if decision=="accepted":
                locked=False;E-=4;heat=.02;esc=.08
        if i==round(.54/dt) and decision=="accepted":
            heat+=esc+latch();esc=0.
        R=y+.5 if m==3 else R
        pos=[(0,y),(0,y-.5),(0,ys),(0,yt),(0,R),(1,0),(1.5,0),(.5,0)]
        min_gap=min(min_gap,*(math.dist(a,b)-.5 for a,b in itertools.combinations(pos,2)))
        residual=.025*(E+Q-E0)+pulse_esc+pulse_heat+esc+heat+K()+U()+sink+loss+fixture_loss-K0-external
        max_resid=max(max_resid,abs(residual));max_defect_err=max(max_defect_err,abs(residual-defect));max_p_err=max(max_p_err,abs(P()-P0-impulse))
        trace.update(json.dumps([i,y,ys,yt,v,w,vt,m,locked,connected,rest,E,Q,prec,esc,heat,external,internal,residual],separators=(",",":")).encode()+b"\n")
    wants="fixed" if not enabled else "signal" if ablated or h==0 else "reserve" if E0==29 else "accepted"
    checks=dict(contact=min_gap>=-1e-10,growth=abs(growth_gap)<=1e-10 and m==(3 if grow else 2),
      finite=min(E,Q,prec,esc,pulse_esc)>=0,energy=max_resid<=3*dt and max_defect_err<=1e-10,
      momentum=max_p_err<=1e-10,transactions=tx_err<=1e-12,gate=decision==wants,
      history=(H*h>=.0004 if h else abs(H)<.0004),
      escrow=min_esc>=.02-1e-12 and (internal>0 if decision=="accepted" else internal==0 and heat==0),
      live=any(k=="fracture" for _,k in events) and any(k=="repair" for _,k in events),
      locked=locked and esc==0 and abs(impulse)<=1e-10)
    return dict(id=name,dt=dt,checks=checks,H=H,gate=gate,decision=decision,final_D=yt-y,final_I=inertia(),
        events=events,min_gap=min_gap,growth_gap=growth_gap,max_residual=max_resid,defect_error=max_defect_err,
        momentum_error=max_p_err,transaction_error=tx_err,min_escrow=min_esc,fixture_loss=fixture_loss,
        internal_work=internal,external_work=external,final_E=E,final_Q=Q,precursor=prec,deficits=deficits,
        B=[2*rounds,3*rounds],stock=[100-rounds,rounds,100-rounds],trace_sha256=trace.hexdigest())
def main():
    cfg=archive();rows=[run(c,dt,cfg[dt]) for dt in (.001,.0005) for c in CASES]
    bank={(r["id"],r["dt"]):r for r in rows};pairs=[]
    for dt in (.001,.0005):
        for prefix in ("grown","ungrown"):
            p,n,fp,fn=[bank[prefix+"-"+x,dt] for x in ("plus","minus","fixed-plus","fixed-minus")]
            matched=all(abs(p["gate"][k]-n["gate"][k])<=1e-10 for k in p["gate"] if k!="connected") and p["gate"]["connected"]==n["gate"]["connected"]
            controls=p["gate"]==fp["gate"] and n["gate"]==fn["gate"]
            direction=p["final_D"]-fp["final_D"]>=.004 and fn["final_D"]-n["final_D"]>=.004 and p["final_I"]>fp["final_I"]>n["final_I"]
            pairs.append(dict(prefix=prefix,dt=dt,matched=matched,controls=controls,direction=direction,plus_delta=p["final_D"]-fp["final_D"],minus_delta=n["final_D"]-fn["final_D"]))
    refinement={c[0]:bank[c[0],.0005]["max_residual"]<=.75*bank[c[0],.001]["max_residual"] for c in CASES}
    ok=all(all(r["checks"].values()) for r in rows) and all(all(p[k] for k in ("matched","controls","direction")) for p in pairs) and all(refinement.values())
    print(json.dumps(dict(pass_all=ok,rows=rows,pairs=pairs,refinement=refinement),sort_keys=True,separators=(",",":")),flush=True)
    if not ok:raise SystemExit(1)
if __name__=="__main__":main()
