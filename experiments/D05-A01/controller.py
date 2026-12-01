"""Trusted prescribed fixture, not a goal policy or a hostile-code sandbox."""
def choose(observation,request):
    if set(observation)!={"range_m","velocity_body_m_s","reserve_J"}:raise ValueError("unexpected observation")
    if type(request) not in (int,float):raise ValueError("non-numeric request")
    return {"command":request}
