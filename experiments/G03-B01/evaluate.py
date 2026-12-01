import json,sys,math
from pathlib import Path
def near(a,b,t=1e-9):
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def main():
    lines=Path(sys.argv[1]).read_text().splitlines()
    data=[json.loads(x) for x in lines]; meta=data[0]['meta']
    refs={'pair':([(0,0)],(2,0),(1,0),14/5,1.5,15/14),'line':([(0,0),(-2,0)],(2,0),(0,0),46/5,1,15/23),'elbow':([(0,0),(0,2)],(2,0),(2/3,2/3),98/15,1,30/49),'rest':([(0,0)],(2,0),(1,0),14/5,0,0)}
    assert [d['id'] for d in data[1:]]==list(refs)+['remote','no-energy','unavailable']
    C={f'C{i}':True for i in range(1,8)}; metrics=[]
    C['C1']=meta['core']=='4.0.1' and meta['numpy']=='2.3.5'
    for d in data[1:]:
        id=d['id']; pre=d['pre']; post=d['post']; R=d['R0']; q=d['Q']
        if id not in refs:
            C['C3'] &= not d['accepted'] and pre==post and d['R1']==R and q==0
            continue
        A,B,c,I,vy,w=refs[id]; M=len(A)+1; p=A+[B]; b=post['bodies'][0]; preA,preB=pre['bodies']
        K0=0 if id=='rest' else 4.5; P=[0,0 if id=='rest' else 3]; L=0 if id=='rest' else 6
        K=.5*M*vy**2+.5*I*w*w
        ca=[sum(x[j] for x in A)/len(A) for j in (0,1)]
        ia=.4*len(A)+sum(sum((x[j]-ca[j])**2 for j in (0,1)) for x in A)
        C['C1'] &= d['accepted'] and len(post['bodies'])==1 and near(pre['geoms'],p) and near(post['geoms'],p) and near([preA['m'],preA['I'],preB['m'],preB['I']],[M-1,ia,1,.4]) and near(preA['c'],ca) and near(preB['c'],B) and near([b['m'],b['I'],b['w']],[M,I,w]) and near(b['c'],c) and near(b['v'],[0,vy]) and near(preA['v'],[0,0]) and near(preB['v'],P) and near([preA['w'],preB['w']],[0,0])
        E=post['K']+d['R1']+q-pre['K']-R
        C['C2'] &= near(pre['P'],P) and near(post['P'],P) and near([pre['L'],post['L'],pre['K'],post['K'],q,d['R1'],E],[L,L,K0,K,K0-K+.25,R-.25,0]) and q>=.25-1e-9
        n=d['naive']; nE=n['K']+d['R1']+q-pre['K']-R
        C['C4'] &= (near(n['P'],P) and near(n['L'],L) and near(nE,0)) if id=='rest' else not near(n['P'],P)
        e=d['evolved']; eb=e['bodies'][0]; a=.1*w; ce=[c[0],c[1]+.1*vy]
        ge=[(ce[0]+math.cos(a)*(x-c[0])-math.sin(a)*(y-c[1]),ce[1]+math.sin(a)*(x-c[0])+math.cos(a)*(y-c[1])) for x,y in p]
        C['C5'] &= near(eb['c'],ce,1e-7) and near(eb['angle'],a,1e-7) and near(e['geoms'],ge,1e-7) and near(e['P'],P,1e-7) and near([e['L'],e['K'],e['time']],[L,K,.1],1e-7) and e['contacts']==0
        metrics.append(dict(id=id,energy_residual=E,naive_P=n['P'],naive_L=n['L'],naive_E=nE))
    C['C6']=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C['C7']=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print('VERDICT='+json.dumps(dict(criteria=C,pass_all=all(C.values()),metrics=metrics,timing=times),sort_keys=True))
    sys.exit(not all(C.values()))
if __name__=='__main__':main()
