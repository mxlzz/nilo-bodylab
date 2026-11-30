"""G03-A01, frozen analytic attachment bank. No general dynamics engine."""
import copy
import json
import math

BOND = 0.25
TOL = 1e-12

def add(a, b):
    return [a[0] + b[0], a[1] + b[1]]

def sub(a, b):
    return [a[0] - b[0], a[1] - b[1]]

def scale(a, k):
    return [k * a[0], k * a[1]]

def norm2(a):
    return a[0] ** 2 + a[1] ** 2

def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]

def disk(name, m, x, v, w):
    return dict(id=name, m=m, r=1.0, x=x, v=v, w=w)

def intrinsic(d):
    return 0.5 * d["m"] * d["r"] ** 2

def totals(disks):
    mass = sum(d["m"] for d in disks)
    center = scale([sum(d["m"] * d["x"][i] for d in disks) for i in range(2)], 1 / mass)
    inertia = sum(intrinsic(d) + d["m"] * norm2(sub(d["x"], center)) for d in disks)
    momentum = [sum(d["m"] * d["v"][i] for d in disks) for i in range(2)]
    angular = sum(intrinsic(d) * d["w"] + cross(d["x"], scale(d["v"], d["m"])) for d in disks)
    kinetic = sum(0.5 * d["m"] * norm2(d["v"]) + 0.5 * intrinsic(d) * d["w"] ** 2 for d in disks)
    return dict(m=mass, c=center, I=inertia, P=momentum, L=angular, K=kinetic)

def case(name, va, vb, wa=0.0, wb=0.0, xb=2.0, reserve=1.0, available=True):
    return dict(case=name, receiver=[disk("A", 2.0, [0.0, 0.0], va, wa)],
                environment=[disk("B", 1.0, [xb, 0.0], vb, wb)],
                reserve=reserve, heat=0.0, available=available)

def cases():
    return [
        case("rest", [0., 0.], [0., 0.]),
        case("translate", [1., 2.], [1., 2.]),
        case("normal", [1., 0.], [-1., 0.]),
        case("tangent", [0., 0.], [0., 3.]),
        case("corotate", [0., -2/3], [0., 4/3], 1., 1.),
        case("remote", [0., 0.], [0., 0.], xb=3.),
        case("no-energy", [0., 0.], [0., 0.], reserve=0.),
        case("unavailable", [0., 0.], [0., 0.], available=False),
    ]

def rigid_motion(disks, center, V, w):
    result = copy.deepcopy(disks)
    for d in result:
        dx, dy = sub(d["x"], center)
        d["v"] = add(V, [-w * dy, w * dx])
        d["w"] = w
    return result

def attach(s, naive=False):
    z = copy.deepcopy(s)
    a, b = z["receiver"][0], z["environment"][0]
    separation = math.sqrt(norm2(sub(a["x"], b["x"])))
    reasons = []
    if abs(separation - (a["r"] + b["r"])) > TOL:
        reasons.append("contact")
    if z["reserve"] < BOND:
        reasons.append("energy")
    if not z["available"]:
        reasons.append("material")
    before = totals(z["receiver"] + z["environment"])
    if reasons:
        return dict(accepted=False, reason=reasons, state=z, before=before, after=before,
                    residual=dict(m=0., P=[0., 0.], L=0., E=0.), loss=0.)
    V = scale(before["P"], 1 / before["m"])
    w = (before["L"] - cross(before["c"], before["P"])) / before["I"]
    physical = rigid_motion(z["receiver"] + z["environment"], before["c"], V, w)
    loss = before["K"] - totals(physical)["K"]
    # Same pre-event physical loss and bond heat for both conditions.
    if naive:
        V, w = a["v"], a["w"]
    z["receiver"] = rigid_motion(z["receiver"] + z["environment"], before["c"], V, w)
    z["environment"] = []
    z["reserve"] -= BOND
    z["heat"] += loss + BOND
    after = totals(z["receiver"] + z["environment"])
    return dict(accepted=True, reason=[], state=z, before=before, after=after, V=V, w=w, loss=loss,
                residual=dict(m=after["m"] - before["m"], P=sub(after["P"], before["P"]),
                              L=after["L"] - before["L"],
                              E=after["K"] + z["reserve"] + z["heat"] - before["K"] - s["reserve"] - s["heat"]))

def main():
    for s in cases():
        print(json.dumps(dict(case=s["case"], input=s, projected=attach(s), naive=attach(s, True)),
                         sort_keys=True, separators=(",", ":"), allow_nan=False))

if __name__ == "__main__":
    main()
