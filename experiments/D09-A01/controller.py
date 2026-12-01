"""Trusted prescribed requests; only public observation and fixture parameters."""
def choose(observation,round_number,idle):
    if set(observation)!={"touch","reserve_J"}:raise ValueError("unexpected observation")
    if idle:return []
    return ["intake","transfer","convert","basal"] if round_number<=5 else ["basal"]
