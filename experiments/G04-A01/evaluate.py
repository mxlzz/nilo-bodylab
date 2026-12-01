import json,math,sys
from pathlib import Path
def close(a,b,t=1e-9):return abs(a-b)<=t
def main():
    data=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    C={f'C{i}':True for i in range(1,8)}
    C['C1']=data[0]['meta']['core']=='4.0.1' and data[0]['meta']['numpy']=='2.3.5'
    refs={'elastic2':(2,.479425538604203,.2298488470659301),'elastic8':(8,.42073549240394825,.7080734182735712),'rigid':(0,0,0),'nolink':(0,.5,0),'rest':(8,0,0)}
    records={(z['id'],z['dt']):z for z in data[1:]}
    assert len(data)==11 and set(records)=={(kind,dt) for kind in refs for dt in (.001,.0005)}
    for (kind,dt),z in records.items():
        k,endpoint,U=refs[kind]; moving=kind.startswith('elastic'); coarse=dt==.001
        xe=.001 if coarse else .0005; uv=.006 if coarse else .003; ee=.003 if coarse else .0015
        m=z['maxima']; cp=z['checkpoints']; last=cp[-1]
        C['C1'] &= z['k']==k and z['steps']==round(.25/dt) and all(m[x]<=1e-9 for x in ('mass','com','P')) and all(close(a,b) for a,b in zip(cp[0]['x'],[0,2]))
        if moving:
            C['C2'] &= m['e']<=xe and m['u']<=uv and m['force']<=k*xe+1e-9 and m['length']<=1e-9 and close(last['e'],endpoint,xe) and close(last['U'],U,k*xe)
            for p,t in zip(cp,(0,.125,.25)):
                omega=math.sqrt(2*k); e=2*math.sin(omega*t)/omega; u=2*math.cos(omega*t)
                C['C2'] &= close(p['t'],t) and close(p['x'][0],-e/2,xe) and close(p['x'][1],2+e/2,xe) and close(p['v'][0],-u/2,uv) and close(p['v'][1],u/2,uv) and close(p['f'][0],k*e,k*xe+1e-9) and close(p['f'][1],-k*e,k*xe+1e-9)
            C['C3'] &= m['energy']<=ee and close(z['R'],.75) and close(z['Q'],.25) and close(z['K0'],1)
            C['C4'] &= last['e']>.3 and last['U']>.1
        else:
            C['C3'] &= m['energy']<=1e-9
            expect={'rigid':(0,0,0,1.25,.75,1),'nolink':(.5,1,0,0,1,1),'rest':(0,0,0,.25,.75,0)}[kind]
            C['C5'] &= all(close(a,b) for a,b in zip((last['e'],last['K'],last['U'],z['Q'],z['R'],z['K0']),expect)) and m['force']<=1e-9 and m['e']<=1e-9 and m['u']<=1e-9
        if moving or kind=='nolink':C['C5'] &= z['contacts_after']==0
        if kind=='rigid':C['C4'] &= close(last['e'],0) and close(last['U'],0)
    for kind in ('elastic2','elastic8'):
        C['C3'] &= records[kind,.0005]['maxima']['energy']<=.67*records[kind,.001]['maxima']['energy']
    for dt in (.001,.0005):
        a=records['elastic2',dt]['checkpoints'][-1]; b=records['elastic8',dt]['checkpoints'][-1]
        C['C4'] &= b['e']<a['e'] and b['U']>a['U']
    C['C6']=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    timing=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C['C7']=len(timing)==2 and all(t<=10 and rss<=131072 for t,rss in timing)
    print('VERDICT='+json.dumps(dict(criteria=C,pass_all=all(C.values()),timing=timing,metrics=[dict(id=z['id'],dt=z['dt'],end=z['checkpoints'][-1],maxima=z['maxima']) for z in data[1:]]),sort_keys=True))
    sys.exit(not all(C.values()))
if __name__=='__main__':main()
