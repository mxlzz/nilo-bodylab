"""B01 experimental initial-description adapter, not a final public API.
No reference, case manifest or trajectory access. K01 is unchanged."""
import copy,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"T01-K01-native"))
from bindings import fields,require,finite,vec,ident,nonneg,initial_spec
from driver import validate_operations

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def unit_material(x):
    require(finite(x["mass_kg"]) and x["mass_kg"]==1 and finite(x["radius_m"]) and x["radius_m"]==.25,"unsupported material")
def position_velocity(x):
    require(vec(x["p_m"],2) and vec(x["velocity"],3),"position/velocity")
    require(x["velocity"][0]==x["velocity"][2]==0,"unsupported axial velocity")
def convert(description):
    """Return immutable-contract input, dt, operations. Never allocate native model."""
    try:return _convert(description)
    except (KeyError,TypeError,ValueError,IndexError,AttributeError,OverflowError) as e:
        raise ValueError("description rejected: "+str(e)) from e
def _convert(description):
    d=copy.deepcopy(description)
    fields(d,"schema labels organisms raw connector plastic_member donor priority group_order bindings dt profile")
    require(type(d["schema"])==int and d["schema"]==1,"schema")
    require(finite(d["dt"]) and d["dt"] in (.001,.0005),"dt")
    labels=d["labels"];fields(labels,"fixture body")
    require(all(type(x)==str and x for x in labels.values()),"opaque labels")
    b=d["bindings"];fields(b,"core_owner core_group competitor port converter connector_member connector_group core_anchor_members growth_raw raw_group plastic_member plastic_group donor axis sensor_anchor sensor_range_m")
    require(vec(b["axis"],2) and finite(b["sensor_range_m"]),"axis/range")
    p=d["profile"];fields(p,"command motor sensor growth plastic rounds requests operations")
    require(type(p["command"])==int and p["command"]==1 and p["motor"] is True and type(p["sensor"])==bool,"pulse/sensor capability")
    require(type(p["rounds"])==int and p["rounds"]==30 and type(p["requests"])==list and not p["requests"],"initial schedule")
    growth=p["growth"];fields(growth,"time owner anchor raw enabled")
    require(finite(growth["time"]) and type(growth["enabled"])==bool,"growth capability")
    plastic=p["plastic"];fields(plastic,"h enabled ablated")
    require(type(plastic["h"])==int and plastic["h"]==1 and type(plastic["enabled"])==bool and plastic["ablated"] is False,"history capability")
    require(type(d["organisms"])==list and len(d["organisms"])==2,"two-owner domain")
    organisms=[];all_ids=set()
    for o in d["organisms"]:
        fields(o,"id nodes rigid_edges transport_links velocity reserve_quanta")
        require(ident(o["id"]) and vec(o["velocity"],3) and nonneg(o["reserve_quanta"]),"owner/velocity/reserve")
        require(type(o["nodes"])==list and len(o["nodes"])>=2,"nodes")
        nodes=[]
        for n in o["nodes"]:
            fields(n,"id p_m mass_kg radius_m role");unit_material(n)
            require(ident(n["id"]) and n["id"] not in all_ids and vec(n["p_m"],2),"node ID/position")
            require(n["role"] in ("port","converter","inert"),"unsupported role")
            all_ids.add(n["id"]);nodes.append(dict(id=n["id"],p=n["p_m"],role=n["role"]))
        # Explicitly declared rigid graph and transport direction, not inferred.
        for key in ("rigid_edges","transport_links"):
            require(type(o[key])==list and all(type(e)==list and len(e)==2 and all(ident(n) for n in e) for e in o[key]),"edge/link syntax")
        organisms.append(dict(id=o["id"],nodes=nodes,edges=o["rigid_edges"],links=o["transport_links"],velocity=o["velocity"],E=o["reserve_quanta"]))
    raw=d["raw"];fields(raw,"id p_m velocity mass_kg radius_m");unit_material(raw);position_velocity(raw)
    pl=d["plastic_member"];fields(pl,"id p_m velocity mass_kg radius_m");unit_material(pl);position_velocity(pl)
    carrier=d["donor"];fields(carrier,"id p_m velocity stock mass_kg radius_m");unit_material(carrier);position_velocity(carrier)
    c=d["connector"];fields(c,"id mass_kg radius_m rest_m u mode precursor threshold");unit_material(c)
    require(all(ident(x["id"]) for x in (raw,pl,carrier,c)) and len({x["id"] for x in (raw,pl,carrier,c)})==4 and not all_ids.intersection(x["id"] for x in (raw,pl,carrier,c)),"external/material identities")
    require(raw["id"]==b["growth_raw"] and pl["id"]==b["plastic_member"] and carrier["id"]==b["donor"] and c["id"]==b["connector_member"],"typed material binding")
    require(finite(c["rest_m"]) and c["rest_m"]==.85 and finite(c["u"]) and c["u"]==.4 and c["mode"]=="local" and type(c["precursor"])==int and c["precursor"]==2 and finite(c["threshold"]) and c["threshold"]==.01,"connector profile")
    require(nonneg(carrier["stock"]) and carrier["stock"]==100,"donor profile")
    # The B01 profile holds the active core and external history geometry fixed;
    # the competitor may vary its inert rigid extension outside the swept corridor.
    owners={o["id"]:o for o in organisms}
    require(len(owners)==2 and set(owners)=={b["core_owner"],b["competitor"]},"owner bindings")
    a=owners[b["core_owner"]];other=owners[b["competitor"]]
    an={n["id"]:n for n in a["nodes"]};require(set(an)=={b["port"],b["converter"]},"core role binding")
    require(an[b["port"]]["p"]==[0,0] and an[b["converter"]]["p"]==[0,-.5] and a["velocity"]==[0,.4/3,0] and a["E"]==40,"active core profile")
    bp=[n for n in other["nodes"] if n["role"]=="port"];bc=[n for n in other["nodes"] if n["role"]=="converter"]
    require(len(bp)==len(bc)==1 and bp[0]["p"]==[1,0] and bc[0]["p"]==[1.5,0] and other["velocity"]==[0,0,0],"stationary functional pair")
    require(all(n["p"][0]>=1.5 for n in other["nodes"] if n["role"]=="inert"),"inert extension clearance")
    require(raw["p_m"][0]==0 and pl["p_m"]==[0,2.5] and pl["velocity"]==[0,-.1,0] and carrier["p_m"]==[.5,0] and carrier["velocity"]==[0,0,0],"boundary/history geometry")
    body=dict(id=labels["body"],organisms=organisms,raw=[dict(id=raw["id"],p=raw["p_m"],velocity=raw["velocity"])],donor=dict(p=carrier["p_m"],velocity=carrier["velocity"],x=carrier["stock"]),requests=p["requests"],rounds=p["rounds"],fracture={k:c[k] for k in ("u","mode","precursor","threshold")},plastic=dict(member=pl["id"],position=pl["p_m"],velocity=pl["velocity"]))
    inp=dict(fixture=dict(id=labels["fixture"],body=body,command=p["command"],motor=p["motor"],sensor=p["sensor"],growth=growth,plastic=plastic),priority=d["priority"],bindings=b,initial_group_order=d["group_order"])
    op=p["operations"];fields(op,"times end_s exchange wear_owners")
    require(type(op["times"])==dict and all(finite(x) for x in op["times"].values()) and finite(op["end_s"]),"operation times")
    if op["exchange"] is not None:
        fields(op["exchange"],"at carrier anchor offset_m")
        require(finite(op["exchange"]["at"]) and vec(op["exchange"]["offset_m"],2),"exchange numbers")
    initial_spec(inp,d["dt"])
    op=validate_operations(inp,d["dt"],op)
    canonical(d) # prohibit NaN anywhere, including opaque extra payloads
    return inp,d["dt"],op
def build(description):
    """Native construction only after complete description/operation validation."""
    inp,dt,op=convert(description)
    from checkpoint import Joint
    return Joint(inp,dt,op)
