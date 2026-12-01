"""Trusted fixture; public data only. No deliberate policy."""
def choose(observation,enabled):
    if set(observation)!={"touch","reserve_J"}:raise ValueError("unexpected observation")
    return bool(enabled)
