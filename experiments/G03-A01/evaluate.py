"""Check frozen G03-A01 reference; does not call transition implementation."""
import json
import sys
from pathlib import Path

TOL = 1e-12
REF = {
    "rest": ([0., 0.], 0., 0., 0.),
    "translate": ([1., 2.], 0., 0., 7.5),
    "normal": ([1/3, 0.], 0., 4/3, 1/6),
    "tangent": ([0., 1.], 24/25, 27/25, 171/50),
    "corotate": ([0., 0.], 1., 0., 25/12),
}
DENY = {"remote": ["contact"], "no-energy": ["energy"], "unavailable": ["material"]}

def close(a, b):
    return abs(a - b) <= TOL

def vector(a, b):
    return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))

def conserved(r):
    return close(r["m"], 0.) and vector(r["P"], [0., 0.]) and close(r["L"], 0.) and close(r["E"], 0.)

def geometry(s):
    return [(d["id"], d["m"], d["r"], d["x"]) for d in s["receiver"] + s["environment"]]

def check(path, replay):
    raw = Path(path).read_bytes()
    lines = [json.loads(x) for x in raw.splitlines()]
    rows = {r["case"]: r for r in lines}
    cases_ok = len(lines) == len(rows) == 8 and set(rows) == set(REF) | set(DENY)
    if not cases_ok:
        raise ValueError("case matrix mismatch")
    c1, c2, c3, c4 = {}, {}, {}, {}
    for name, (v, w, loss, kinetic) in REF.items():
        r = rows[name]
        p, n, s = r["projected"], r["naive"], r["input"]
        a = p["after"]
        c1[name] = (p["accepted"] and n["accepted"] and geometry(p["state"]) == geometry(s)
                    and len(p["state"]["receiver"]) == 2 and p["state"]["environment"] == []
                    and close(a["m"], 3.) and vector(a["c"], [2/3, 0.]) and close(a["I"], 25/6)
                    and vector(p["V"], v) and close(p["w"], w) and close(p["loss"], loss)
                    and close(a["K"], kinetic) and close(p["before"]["K"], kinetic + loss)
                    and close(p["state"]["reserve"], .75) and close(p["state"]["heat"], loss + .25))
        c2[name] = conserved(p["residual"]) and p["state"]["heat"] >= .25 - TOL
        if name in ("rest", "translate"):
            c4[name] = conserved(n["residual"])
        elif name in ("normal", "tangent"):
            c4[name] = not vector(n["residual"]["P"], [0., 0.]) or not close(n["residual"]["L"], 0.)
    for name, reason in DENY.items():
        r = rows[name]
        c3[name] = all(not r[k]["accepted"] and r[k]["reason"] == reason and r[k]["state"] == r["input"]
                       and r[k]["after"] == r[k]["before"] and conserved(r[k]["residual"])
                       for k in ("projected", "naive"))
    criteria = dict(C1=all(c1.values()), C2=all(c2.values()), C3=all(c3.values()),
                    C4=all(c4.values()), C5=raw == Path(replay).read_bytes())
    return dict(criteria=criteria, details=dict(C1=c1,C2=c2,C3=c3,C4=c4), accepted=all(criteria.values()))

if __name__ == "__main__":
    verdict = check(*sys.argv[1:])
    print("VERDICT=" + json.dumps(verdict,sort_keys=True,separators=(",",":")))
    sys.exit(0 if verdict["accepted"] else 1)
