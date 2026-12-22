const rows=[];
for(const A of [4,6,3])for(const e of [0,.5,1]){
const B=2,j=.01,g=.0001,T=.02,wait=.02;
const va=-j/A,vb=j/B,t=g/(vb-va),cm=(A*va+B*vb)/(A+B),rel=e*(vb-va);
const a=cm+B/(A+B)*rel,b=cm-A/(A+B)*rel;
const gaps=[(j-va)*t, (j+vb)*t],u=[j-a,j+b],G=gaps.map((x,i)=>x+wait*u[i]);
const alpha=[1+1/A,1+1/B],p=G.map((x,i)=>(-x/T-u[i])/alpha[i]),q=G.map((x,i)=>x/T/alpha[i]);
const work=p.map((x,i)=>[x*u[i]+.5*alpha[i]*x*x,q[i]*(-G[i]/T)+.5*alpha[i]*q[i]*q[i]]);
const rear0=rel*wait,rear1=rear0+T*(a-p[0]/A-b-p[1]/B);
rows.push({A,B,e,t,gaps,u,G,p,q,work,rear0,rear1,reach:[...gaps,...G].every(x=>x>=0&&x<=.002),impulses:[...p,...q].every(x=>Math.abs(x)<=.2)&&work.flat().every(x=>x<=.025),rearClear:Math.min(rear0,rear1)>=-1e-12});
}

console.log(JSON.stringify(rows,null,2));
