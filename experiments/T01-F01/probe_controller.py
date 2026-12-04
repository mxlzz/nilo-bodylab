def choose(observation,requested):
    if set(observation)!={"range_m","velocity_body_m_s","reserve_J"}:raise ValueError("public observation")
    return float(requested)
