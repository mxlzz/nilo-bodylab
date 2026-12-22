import json, math, time, sys, resource, platform
def trial(A,B,tau,dt):
    M=[A,B,1,1]; sign=[-1,1] # outward owner direction; A left, B right
    # x denotes displacement from distinct tangent initial positions; rear initial gap .0001.
    x=[0.]*4; v=[.1]*4; mu=A*B/(A+B); K=mu/tau**2; C=2*mu/tau
    gaps=lambda:[.0001+x[1]-x[0], x[0]-x[2],x[3]-x[1]]
    u=lambda i:sign[i]*(v[i+2]-v[i])
    P0=sum(m*w for m,w in zip(M,v)); maxP=maxW=peakPen=0.; peakF=0.; events=[]; start={}; brake={}; errors=set(); contact_steps=0; released=None; end=None; minD=0.; minRearAfter=None; last=None
    N=round(.02/dt); horizon=round(.64/dt); totalContactWork=0.; totalActionWork=0.; post_steps=0
    for k in range(horizon):
        g=gaps(); rel=v[1]-v[0]; f=max(0.,-K*g[0]-C*rel) if g[0]<=0 else 0.
        if f:contact_steps+=1
        if released is None and contact_steps and g[0]>=0 and rel>=0 and not f:
            released=k
        cmd=None
        if k==round(.04/dt):cmd=(0,.01,"launch")
        elif k==round(.041/dt):cmd=(1,.01,"launch")
        elif released is not None:
            for i in range(2):
                if i not in start and k==released+i:
                    cmd=(i,(-g[i+1]/.02-u(i))/(1+1/M[i]),"return");start[i]=k
                elif i in start and i not in brake and k==start[i]+N:
                    cmd=(i,-u(i)/(1+1/M[i]),"brake");brake[i]=k
        J=[-f*dt,f*dt,0.,0.]
        if cmd:
            i,j,kind=cmd
            if f:errors.add("command-contact overlap")
            if not -1e-12<=g[i+1]<=.002:errors.add("command out of capture")
            work=j*u(i)+j*j/2*(1+1/M[i])
            if abs(j)>.2 or work>.025:errors.add("command cap")
            J[i]-=sign[i]*j;J[i+2]+=sign[i]*j;totalActionWork+=work
            events.append(dict(k=k,t=k*dt,owner=i,kind=kind,j=j,work=work,gap=g[i+1],relative=u(i)))
        prev=v[:]; before=sum(m*w*w/2 for m,w in zip(M,v))
        for i in range(4):v[i]+=J[i]/M[i];x[i]+=dt*v[i]
        after=sum(m*w*w/2 for m,w in zip(M,v))
        work=sum(j*(a+b)/2 for j,a,b in zip(J,prev,v))
        totalContactWork+=f*dt*((prev[1]+v[1])-(prev[0]+v[0]))/2
        maxW=max(maxW,abs(after-before-work));maxP=max(maxP,abs(sum(m*w for m,w in zip(M,v))-P0))
        g=gaps();peakPen=max(peakPen,-g[0]);peakF=max(peakF,f);minD=min(minD,*g[1:])
        if min(g[1:]) < -1e-12:errors.add("donor penetration")
        if released is not None:
            minRearAfter=g[0] if minRearAfter is None else min(minRearAfter,g[0])
            if g[0]<-1e-12 or f:errors.add("rear recontact")
        if len(brake)==2:
            if end is None:end=k
            post_steps+=1
            if max(abs(g[1]),abs(g[2]),abs(u(0)),abs(u(1)))>1e-8:errors.add("terminal tangent/velocity")
        if not all(math.isfinite(w) for w in x+v):errors.add("nonfinite")
        last=dict(gaps=g,velocities=v[:])
    if not contact_steps:errors.add("no force contact")
    if released is None:errors.add("no release")
    if len(events)!=6 or len(brake)!=2:errors.add("incomplete schedule")
    if post_steps*dt<.12:errors.add("short terminal horizon")
    if peakPen>.001:errors.add("rear penetration cap")
    if maxP>1e-10 or maxW>1e-10:errors.add("balance")
    return dict(A=A,B=B,tau=tau,dt=dt,steps=horizon,contact_steps=contact_steps,release_s=None if released is None else released*dt,peak_pen_m=peakPen,peak_force_N=peakF,min_donor_gap_m=minD,min_rear_after_release_m=minRearAfter,post_brake_s=post_steps*dt,max_momentum_residual_Ns=maxP,max_work_residual_J=maxW,action_work_J=totalActionWork,contact_work_J=totalContactWork,events=events,terminal=last,errors=sorted(errors),pass_all=not errors)
if __name__=="__main__":
    t=time.monotonic()
    results=[trial(A,2,tau,dt) for A in (3,4,6) for tau in (.01,.02,.04) for dt in (.001,.0005)]
    print(json.dumps(dict(protocol="e77c015f7fbbd856f0043c614db2239fedbbc61e",python=sys.version,platform=platform.platform(),elapsed_s=time.monotonic()-t,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cases=results),indent=2,allow_nan=False))

