"""Atomic native topology candidates on the K01 scene. No fixture-ID branches."""
import copy,math,itertools
import numpy as np
from scene import Scene as Base,near,partition,sites,mj,v,canon,inertia,cross,require
INERT=dict(fuel=0,integrity=0,precursor=0,waste=0)
class Scene(Base):
    def axial(self,z):
        require(all(abs(q["angle"])<=1e-10 and abs(q["w"])<=1e-10 and abs(q["V"][0])<=1e-10 for q in z["bodies"]),"unsupported nonaxial transaction")
    def force_free(self):
        return not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied) and self.m.na==0
    def current_recipe(self,z):
        self.axial(z)
        return [dict(key=g["key"],members=[[n,z["pos"][n]] for n,_ in g["members"]],velocity=[*z["bodies"][self.idx[g["key"]]]["V"],z["bodies"][self.idx[g["key"]]]["w"]]) for g in self.recipe]
    def prepare(self,pre,recipe,f,expected,affected,loss_expected,U_expected):
        """Validate native candidate before committing any live data or inventory."""
        require(self.record()==pre,"stale candidate input")
        z=pre["physical"];self.axial(z)
        require(partition(recipe)==expected,"candidate partition")
        require(all(math.dist(p,q)>=.5-1e-10 for p,q in itertools.combinations(z["pos"].values(),2)),"candidate overlap")
        m,d=self.build(recipe,z["t"],f);p=v.ref.snap(m,d);idx={g["key"]:i for i,g in enumerate(recipe)}
        loss=z["K"]-p["K"];a,b=sites(m,d)
        U=2*(float(d.ten_length[0])-f["rest"])**2 if m.ntendon else 0.
        require(loss>=-1e-12 and near(loss,loss_expected),"projection energy")
        require(near(p["P"],z["P"]) and near(p["L"],z["L"]) and p["t"]==z["t"],"momentum/clock")
        require(set(p["pos"])==set(z["pos"]) and all(near(p["pos"][n],z["pos"][n]) for n in p["pos"]),"material continuity")
        require(near([a,b],pre["connector"]["sites"]) and near(U,U_expected) and int(m.ntendon)==int(f["connected"]),"connector continuity")
        require(near(sum(q["M"] for q in p["bodies"]),self.mass),"mass")
        for g in recipe:
            k=g["key"];ns=[n for n,_ in g["members"]];C,I=inertia(np.asarray([p["pos"][n] for n in ns]));q=p["bodies"][idx[k]]
            require(near(q["M"],len(ns)) and near(q["C"],C) and near(q["I"],I),"rigid mass/COM/inertia")
            if k not in affected:
                old=z["bodies"][self.idx[k]]
                require(all(near(q[field],old[field]) for field in ("M","C","I","V","w","P","L","K","angle")),"unaffected group")
        require(np.max(np.abs(d.qfrc_constraint))<=1e-8,"candidate constraints")
        return dict(pre=pre,recipe=recipe,m=m,d=d,idx=idx,loss=loss,f=f)
    def install(self,tx,owners,roles,states,edges,history,loss):
        require(self.record()==tx["pre"],"stale transaction")
        require(set(partition(tx["recipe"]))==set(owners),"ownership/partition")
        require(set(states)==set(roles)==set(self.priority),"owner ledger")
        require(all(set(states[a]["nodes"])==set(roles[a])=={n for n,o in owners.items() if o==a} for a in self.priority),"role ledger")
        require(all(type(q[k])==int and q[k]>=0 for q in states.values() for k in ("E","Q")),"negative reserve")
        f=tx["f"];require(f["precursor"]+f["link"]+f["waste"]+f["bulk_units"]==50 and f["link"]==int(f["connected"]),"connector material")
        units=lambda st:4*(sum(n["fuel"] for q in st.values() for n in q["nodes"].values())+self.stock["x"])+self.stock["d"]+sum(q["E"]+q["Q"] for q in st.values())
        require(units(states)==self.units(),"chemical conservation")
        # Only validated candidate and copied ledgers become live.
        self.recipe=tx["recipe"];self.recipe_t=tx["pre"]["physical"]["t"];self.m,self.d,self.idx=tx["m"],tx["d"],tx["idx"]
        self.f=f;self.owners=owners;self.roles=roles;self.states=states;self.edges=edges;self.history=history;self.loss=loss
    def connector_transition(self):
        out=[];pre=self.record();f=copy.deepcopy(self.f);a=self.b["core_owner"];n=self.b["connector_member"]
        spec=self.input["fixture"]["body"]["fracture"];co=pre["connector"];kind=None
        if f["connected"] and co["U"]>=spec["threshold"]:
            kind="fracture";f["sink"]+=co["U"];f["connected"]=False;f["broken"]=self.step
            f["waste"]+=f["link"];f["link"]=0;f["rejections"]={}
            f["history"].append(dict(kind=kind,step=self.step,rest=f["rest"],energy=co["U"]))
        elif not f["connected"] and f["broken"] is not None and self.step-f["broken"]>=round(.02/self.dt):
            reason="reach" if co["D"]>.96 else "precursor" if f["precursor"]<1 else "reserve" if self.states[a]["E"]<2 else None
            if reason is not None:
                count=f["rejections"].get(reason,0);f["rejections"][reason]=count+1
                # Diagnostic counters only; no physical or chemical mutation.
                self.f=f
                if count==0:out.append(dict(kind="repair",step=self.step,reason=reason,pre=pre,post=self.record()))
                return out
            kind="repair";f["connected"]=True;f["rest"]=co["D"];f["precursor"]-=1;f["link"]=1
            f["history"].append(dict(kind=kind,step=self.step,rest=f["rest"],energy=.05))
        if kind is None:return out
        owners,roles,states=copy.deepcopy((self.owners,self.roles,self.states))
        if kind=="repair":
            owners[n]=a;roles[a][n]="inert";states[a]["nodes"][n]=copy.deepcopy(INERT)
            states[a]["E"]-=2;states[a]["Q"]+=2
        else:
            owners[n]="environment";roles[a].pop(n);states[a]["nodes"].pop(n)
        recipe=self.current_recipe(pre["physical"])
        # Frozen E01/J03 rebuild at connector transition; force arrays reset by builder,
        # driver must reapply declared next-step force after transactions.
        tx=self.prepare(pre,recipe,f,self.part(),set(),0.,0.)
        self.install(tx,owners,roles,states,copy.deepcopy(self.edges),copy.deepcopy(self.history),self.loss)
        out.append(dict(kind=kind,step=self.step,pre=pre,post=self.record(),**({"reason":None} if kind=="repair" else {})))
        return out
    def grow_group(self,req,act):
        pre=self.record();z=pre["physical"];b=self.b;part=self.part();a=b["core_owner"];g=b["core_group"];raw=b["growth_raw"];rg=b["raw_group"];n=b["port"];gap=None;unrelated=None
        def reject(reason):
            require(self.record()==pre,"growth rejection mutation")
            return dict(request=copy.deepcopy(req),accepted=False,reason=reason,gap=gap,unrelated_force=unrelated,pre=pre,post=self.record())
        if set(req)!={"time","owner","anchor","raw","enabled"} or type(req["enabled"])!=bool:return reject("request")
        if (req["owner"],req["anchor"],req["raw"])!=(a,n,raw):return reject("wrong-group")
        if req["time"]!=self.input["fixture"]["growth"]["time"] or self.step!=round(req["time"]/self.dt):return reject("phase")
        if not req["enabled"]:return reject("disabled")
        if act["phase"]!="settled" or act["escrow"]!=0 or not self.force_free():return reject("active")
        if self.owners.get(n)!=a or part.get(n)!=g:return reject("wrong-group")
        if self.owners.get(raw)!="environment" or part.get(raw)!=rg:return reject("owned")
        if part.get(b["plastic_member"])!=b["plastic_group"]:return reject("phase")
        ia,ir=self.idx[g],self.idx[rg];gap=v.gap(self.m,self.d,n,raw)
        f=self.d.qfrc_constraint.reshape(-1,3)
        unrelated=max((float(np.max(np.abs(f[i]))) for i in range(len(f)) if i not in (ia,ir)),default=0.)
        if abs(gap["native"])>1e-8 or abs(gap["geometric"])>1e-8:return reject("remote")
        if self.states[a]["E"]<2:return reject("reserve")
        if unrelated>1e-8:return reject("unrelated")
        self.axial(z);members=[k for k,_ in next(q for q in self.recipe if q["key"]==g)["members"]]+[raw]
        edges=copy.deepcopy(self.edges);edges[a].append([n,raw])
        try:v.g07.validate(dict(nodes=[dict(id=k,p=z["pos"][k],m=1.,r=.25) for k in members],edges=[dict(a=p,b=q,kind="rigid") for p,q in edges[a]]))
        except ValueError:return reject("graph-invalid")
        C,I=inertia(np.asarray([z["pos"][k] for k in members]));p,q=z["bodies"][ia],z["bodies"][ir];M=p["M"]+q["M"]
        P=np.asarray(p["P"])+np.asarray(q["P"]);L=p["L"]+q["L"];V=P/M;w=(L-cross(C,P))/I
        loss=.5*p["M"]*q["M"]/M*float(np.sum((np.asarray(p["V"])-np.asarray(q["V"]))**2))
        recipe=[]
        for row in self.current_recipe(z):
            k=row["key"]
            if k==rg:continue
            if k==g:row=dict(key=g,members=[[j,z["pos"][j]] for j in members],velocity=[*V.tolist(),w])
            recipe.append(row)
        expected=dict(part);expected[raw]=g
        tx=self.prepare(pre,recipe,copy.deepcopy(self.f),expected,{g,rg},loss,pre["connector"]["U"])
        owners,roles,states=copy.deepcopy((self.owners,self.roles,self.states))
        owners[raw]=a;roles[a][raw]="inert";states[a]["nodes"][raw]=copy.deepcopy(INERT);states[a]["E"]-=2;states[a]["Q"]+=2
        history=self.history+[dict(step=self.step,owner=a,anchor=n,raw=raw)]
        self.install(tx,owners,roles,states,edges,history,self.loss+tx["loss"])
        return dict(request=copy.deepcopy(req),accepted=True,reason=None,gap=gap,unrelated_force=unrelated,loss=tx["loss"],pre=pre,post=self.record())
    def prepare_latch(self,joined):
        pre=self.record();z=pre["physical"];b=self.b;a=b["core_owner"];g=b["core_group"];t=b["plastic_member"];tg=b["plastic_group"];part=self.part()
        require(type(joined)==bool and self.owners.get(t)==a and part.get(b["connector_member"])==b["connector_group"],"latch ownership")
        require(self.force_free() and np.max(np.abs(self.d.qfrc_constraint))<=1e-8,"latch active")
        require(part.get(t)==(tg if joined else g),"latch partition")
        require(self.step in (round(.44/self.dt),round(.54/self.dt)) and (joined or self.step==round(.44/self.dt)),"latch phase")
        self.axial(z)
        core=[n for n,_ in next(q for q in self.recipe if q["key"]==g)["members"] if n!=t]
        wanted={b["port"],b["converter"]}|({b["growth_raw"]} if part.get(b["growth_raw"])==g else set())
        require(set(core)==wanted,"core partition")
        p=z["bodies"][self.idx[g]]
        if joined:
            q=z["bodies"][self.idx[tg]];ids=core+[t];M=p["M"]+q["M"]
            C,I=inertia(np.asarray([z["pos"][n] for n in ids]));P=np.asarray(p["P"])+np.asarray(q["P"]);V=P/M;w=(p["L"]+q["L"]-cross(C,P))/I
            loss=.5*p["M"]*q["M"]/M*float(np.sum((np.asarray(p["V"])-np.asarray(q["V"]))**2))
        else:
            ids=core;V=np.asarray(p["V"]);w=p["w"];loss=0.
        recipe=[]
        for row in self.current_recipe(z):
            k=row["key"]
            if k==tg:continue
            if k==g:row=dict(key=g,members=[[n,z["pos"][n]] for n in ids],velocity=[*V.tolist(),w])
            recipe.append(row)
        if not joined:recipe.append(dict(key=tg,members=[[t,z["pos"][t]]],velocity=[*V.tolist(),w]))
        expected=dict(part);expected[t]=g if joined else tg
        tx=self.prepare(pre,recipe,copy.deepcopy(self.f),expected,{g,tg},loss,pre["connector"]["U"])
        tx["joined"]=joined
        return tx
    def commit_latch(self,tx,debit=0):
        # History-lock/relock dissipated energy accounted by phase driver,
        # not by growth-loss ledger. Paid release atomically debits 4 units.
        a=self.b["core_owner"];states=copy.deepcopy(self.states)
        require(type(debit)==int and debit==(0 if tx["joined"] else 4),"latch debit")
        require(states[a]["E"]>=debit,"latch reserve")
        if debit:
            require(near(tx["loss"],0.),"release loss")
            # Transfer E into driver's explicit escrow/heat, not Q; no double counting.
            # Install candidate first with conserved chemical units, then debit with no fallible check.
        self.install(tx,copy.deepcopy(self.owners),copy.deepcopy(self.roles),states,copy.deepcopy(self.edges),copy.deepcopy(self.history),self.loss)
        self.states[a]["E"]-=debit
        return dict(joined=tx["joined"],loss=tx["loss"],pre=tx["pre"],post=self.record(),debit=debit)
