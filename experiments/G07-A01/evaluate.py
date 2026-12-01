import json,math,sys
from pathlib import Path
def near(a,b,t=1e-9):
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def main():
    data=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]; C={f'C{i}':True for i in range(1,8)}
    C['C1']=data[0]['meta']['core']=='4.0.1' and data[0]['meta']['numpy']=='2.3.5'
    elbowI=1.25+1*((8/7)**2+(3/14)**2)+2*((2-8/7)**2+(3/14)**2)+.5*((8/7)**2+(1.5-3/14)**2)
    refs={'pair-rigid':([(['a','b'],2,[1,0],2.8)],{'a':[0,0],'b':[2,0]},0,0),'pair-spring':([(['a'],1,[0,0],.4),(['b'],1,[2,0],.4)],{'a':[0,0],'b':[2,0]},1,1),'mixed-line':([(['a','b'],2,[-1,0],2.8),(['c'],1,[2,0],.4)],{'a':[-2,0],'b':[0,0],'c':[2,0]},1,.75),'reserved-elbow':([(['k','p','z'],3.5,[8/7,3/14],elbowI)],{'k':[2,0],'p':[0,1.5],'z':[0,0]},0,0),'reserved-reverse':([(['k','p','z'],3.5,[8/7,3/14],elbowI)],{'k':[2,0],'p':[0,1.5],'z':[0,0]},0,0)}
    invalid={'duplicate-id':'duplicate-id','dangling':'endpoint','disconnected':'disconnected','overlap':'overlap','negative-mass':'node-value','duplicate-edge':'duplicate-edge','unknown-kind':'kind','spring-in-rigid':'spring-in-rigid'}
    assert [z['id'] for z in data[1:]]==list(refs)+list(invalid)
    out={};metrics=[]
    for z in data[1:]:
        id=z['id']
        if id in invalid:
            C['C2'] &= z['unchanged'] and z['compiles']==0 and z['reason']==invalid[id] and not z['valid'];continue
        groups,pos,nt,K0=refs[id];ini=z['initial'];post=z['post'];end=z['end']; C['C2'] &= z['unchanged'] and z['valid']
        C['C1'] &= z['nq']==z['nv']==3*len(groups) and z['ntendon']==nt and len(ini['groups'])==len(groups) and set(ini['pos'])==set(pos) and all(near(ini['pos'][a],p) for a,p in pos.items())
        for a,(ids,M,COM,I) in zip(ini['groups'],groups):
            C['C1'] &= a['ids']==ids and near(a['M'],M) and near(a['C'],COM) and near(a['I'],I)
        C['C3'] &= near(ini['K'],0) and near(ini['P'],[0,0]) and near(ini['L'],0) and near(post['K'],K0) and near(post['P'],[0,0]) and near(post['L'],0) and near(post['U'],0)
        a,b=z['pulse'];e=math.dist(end['pos'][a],end['pos'][b])-math.dist(pos[a],pos[b]);out[id]=e
        C['C4'] &= near(end['time'],.1) and z['maximum']['P']<=1e-9 and z['maximum']['L']<=1e-9
        if nt==0:
            C['C4'] &= all(near(end['pos'][a],p) for a,p in pos.items()) and near(end['K'],0) and near(end['U'],0) and z['maximum']['E']<=1e-9
        else:
            mA,mB=groups[0][1],groups[1][1];u0=1/mA+1/mB;omega=math.sqrt(8*u0);er=u0*math.sin(omega*.1)/omega;ur=u0*math.cos(omega*.1)
            aa,bb=end['groups'];C['C4'] &= near(e,er,.001) and near(bb['v'][0]-aa['v'][0],ur,.006) and near(aa['C'],[groups[0][2][0]-mB/(mA+mB)*er,0],.001) and near(bb['C'],[groups[1][2][0]+mA/(mA+mB)*er,0],.001) and z['maximum']['E']<=.003 and z['contacts_after']==0
        metrics.append(dict(id=id,extension=e,energy_error=z['maximum']['E'],K0=post['K'],groups=len(groups),nv=z['nv'],ntendon=nt))
    a=dict(next(z for z in data if z.get('id')=='reserved-elbow'));b=dict(next(z for z in data if z.get('id')=='reserved-reverse'));a.pop('id');b.pop('id')
    C['C5']=near(out['pair-rigid'],0) and out['pair-spring']>.1 and out['mixed-line']>.1 and abs(out['mixed-line']-out['pair-spring'])>.01 and a==b
    C['C6']=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C['C7']=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print('VERDICT='+json.dumps(dict(criteria=C,pass_all=all(C.values()),metrics=metrics,timing=times),sort_keys=True))
    sys.exit(not all(C.values()))
if __name__=='__main__':main()
