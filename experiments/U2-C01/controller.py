"""Trusted prescribed multi-window controller, no state-based survival policy."""
def choose(observation,tick,program,period):
    if set(observation)!={"rays","touch","touch_impulse_Ns","fuel_kg","velocity_body"}:
        raise ValueError("unexpected observation schema")
    if program["controller"]=="idle":return {"u":[0.,0.],"exchange":False}
    seg=next(s for s in reversed(program["segments"]) if s["tick"]<=tick)
    u=list(seg["u"])
    request=tick in program["exchange_at"]
    if program["controller"]=="contact":
        request=request and observation["touch"] and sum(v*v for v in observation["velocity_body"])<=.01**2
    return {"u":u,"exchange":request}
