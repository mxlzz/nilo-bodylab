"""Exogenous test commands, no access to internal or future experimental outcomes."""
def choose(t, history_vector, probe_vector, history_end, build_at, probe_end):
    if t < history_end: return history_vector
    if build_at <= t < probe_end: return probe_vector
    return (0.,0.)
