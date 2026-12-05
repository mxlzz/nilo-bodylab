"""Scalar feasibility only; no native imports, no physical acceptance."""
import json, math, sys
CASES = [
 ('attached-grow',.145,2,40,0,0,'accept'),
 ('attached-fixed',.145,2,40,0,0,'disabled'),
 ('attached-inelastic',.145,2,40,0,-.005,'accept'),
 ('detached-grow',.2,0,40,0,0,'accept'),
 ('detached-fixed',.2,0,40,0,0,'disabled'),
 ('remote',.145,2,40,.01,0,'remote'),
 ('scarce',.145,2,12,0,0,'reserve'),
 ('wrong-group',.145,2,40,0,0,'wrong-group'),
 ('active',.145,2,40,0,0,'active'),
]
def simulate(dt,T,prec,E,raw=None,accept=False):
    y,s,v,w,m,rest=0.,-1.1,.4/3,-.8/3,2,.85
    attached=True; broken=None; sink=loss=heat=work=0.; escrow=.1; E0=E; E-=4; Q=0
    R,vr=raw if raw is not None else (0.,0.)
    K0=v*v+.5*w*w+(.5*vr*vr if raw else 0.)
    rows=[dict(t=0.,y=y,v=v,s=s,w=w,connected=attached,rest=rest)]
    events=[]; gaps=[]; error=0.; tx=None
    for i in range(1,round(.24/dt)+1):
        t=i*dt; D=y-.25-s; F=1. if i<=round(.06/dt) else 0.
        spring=4*(D-rest) if attached else 0.
        v+=(F-spring)*dt/m; w-= (F-spring)*dt
        y+=v*dt; s+=w*dt; D1=y-.25-s
        W=F*(D1-D); work+=W; escrow-=2*W; heat+=W
        assert W>=0 and escrow>=-1e-12
        if i==round(.06/dt):heat+=escrow;escrow=0.
        if i%round(.02/dt)==0 and E>0:E-=1;Q+=1
        if attached and 2*(D1-rest)**2>=.01:
            sink+=2*(D1-rest)**2;attached=False;broken=i;events.append([i,'fracture'])
        if not attached and i-broken>=round(.02/dt) and D1<=.96 and prec>0 and E>=2:
            prec-=1;E-=2;Q+=2;attached=True;rest=D1;events.append([i,'repair'])
        gap=R+vr*t-y-.5 if raw else None
        if raw and m==2:gaps.append([i,gap])
        if accept and i==round(T/dt):
            assert abs(gap)<=1e-10 and E>=2
            P=2*v+vr; K=v*v+.5*vr*vr; vn=P/3
            loss=K-1.5*vn*vn
            assert abs(loss-(v-vr)**2/3)<=1e-12
            tx=dict(step=i,connected=attached,pre_v=v,raw_v=vr,post_v=vn,loss=loss,reserve_before=E,site=y-.25,old_com=y-.25,new_com=y,offset=-.25,rest=rest,D=D1)
            v=vn;m=3;E-=2;Q+=2;events.append([i,'growth'])
        K=.5*m*v*v+.5*w*w+(.5*vr*vr if raw and m==2 else 0.)
        U=2*(D1-rest)**2 if attached else 0.
        resid=.025*(E+Q-E0)+escrow+heat+K+U+sink+loss-K0
        error=max(error,abs(resid));assert min(E,Q,prec)>=0
        rows.append(dict(t=t,y=y,v=v,s=s,w=w,connected=attached,rest=rest,reserve=E,residual=resid,mass=m))
    return dict(rows=rows,events=events,gaps=gaps,tx=tx,error=error,work=work)
def main():
    results=[]
    for dt in (.001,.0005):
        for name,T,p,E,off,delta,reason in CASES:
            baseline=simulate(dt,T,p,E); at=baseline['rows'][round(T/dt)]
            vr=at['v']+delta; R=.5+at['y']-vr*T+off
            assert R-.5>=-1e-10
            accept=reason=='accept'; run=simulate(dt,T,p,E,(R,vr),accept)
            gaps=run['gaps']; gate=round(T/dt); pre=[g for i,g in gaps if i<=gate]
            assert min(pre)>=-1e-10
            assert abs(pre[-1]-off)<=1e-10
            if reason=='disabled':assert min(g for i,g in gaps)>=-1e-10
            assert at['connected']==(T==.145)
            if reason=='reserve':assert at['reserve']==1
            if reason=='active':assert .04<.06
            assert run['error']<=dt
            tx=run['tx'];assert bool(tx)==accept
            if tx:
                assert abs(tx['loss']-delta**2/3)<=1e-12
                assert abs(tx['new_com']+tx['offset']-tx['site'])<=1e-12
            results.append(dict(id=name,dt=dt,raw_y=R,raw_v=vr,gate_gap=pre[-1],min_pre_gap=min(pre),min_free_gap=min(g for _,g in gaps),gate_connected=at['connected'],gate_reserve=at['reserve'],expected=reason,events=run['events'],tx=tx,max_energy_residual=run['error']))
    for name,*_ in CASES:
        coarse,fine=[r for r in results if r['id']==name]
        assert fine['max_energy_residual']<=.75*coarse['max_energy_residual']
    print(json.dumps(dict(pass_all=True,rows=results),sort_keys=True,separators=(',',':')))
if __name__=='__main__':main()
