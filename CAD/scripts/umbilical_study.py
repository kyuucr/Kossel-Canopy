"""Umbilical study: how the bundle from the lid to the toolhead (4 PTFE tubes + the XT30 cable) bends over the
whole print volume, and what it comes close to.

Read-only study, no CAD files needed. The bundle is modelled as one elastic rod of fixed length in the vertical
plane through the lid axis and the nozzle (a planar elastica, solved by Newton iteration on a chain of short
segments). It leaves the toolhead pointing straight up from the MMU hub's inlets. Three ways to hold it at the lid:

  fixed          clamped pointing down in the lid hub (z 684), fixed length: all the slack stays in the chamber
  slide_straight slides through a straight vertical guide in the lid hub: the slack goes up through the lid, and
                 the length inside is whatever bends least
  slide_bell     slides through a bell mouth (free to tilt) in the lid hub

For each it reports the length inside the chamber, the tightest bend, how far the bundle bows sideways and its
distance to the arms, the fabric and the lid ribs, over a grid of nozzle positions (printing disk r 115, all heights).

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/umbilical_study.py"
Writes CAD/review/umbilical_study.json and docs/images/umbilical-study.png (if matplotlib is there).
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)

U = {
    "bed_z": 78.7,
    "arm": 267.0, "delta_radius": 142.24, "endstop": 292.0,      # Klipper (SPEC section 3)
    "eff_offset": 25.0, "joint_h": 23.5, "pair": 53.5, "rod_r": 2.5,
    "hub_top": 133.1,              # MMU hub inlets above the nozzle tip, on the nozzle axis (upper.FCStd)
    "bundle_r": 6.5,               # 4 x PTFE 4 mm + the XT30 cable, tied together
    "print_r": 115.0,
    "lid_under": 680.0, "rib_z": 668.0, "hub_z": 684.0, "hub_hole_r": 25.0,
    "cage_top_z": 774.0,
    "fabric_mid_r": 164.6, "pillar_r": 223.0,
    "slack": 1.04,                 # bundle length = longest straight distance x this
    "bend_min": 40.0,              # below this radius a PTFE tube with filament in it drags badly
    "n": 80,
}
TOWERS = (90.0, 210.0, 330.0)
MIDS = (30.0, 150.0, 270.0)


# ---------------------------------------------------------------- elastica

def _solve(n, ds, X, Z, sign, pivot):
    """Angles (from straight down, + towards the nozzle side) of n segments of length ds whose chain drops Z and
    moves X sideways, with least bending. Bottom end clamped vertical; top clamped, or free to tilt (pivot)."""
    L = n * ds
    s = (np.arange(n) + 0.5) / n

    def shape(a):
        return a * np.sin(2 * math.pi * s)

    lo, hi = 0.0, 2.4                      # amplitude that gives the right drop when X = 0
    for _ in range(60):
        mid = (lo + hi) / 2
        if np.cos(shape(mid)).sum() * ds > Z:
            lo = mid
        else:
            hi = mid
    th = shape(sign * lo) if lo > 1e-3 else shape(sign * 0.05)
    K = 2 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)
    if pivot:
        K[0, 0] = 1.0
    lam = np.zeros(2)

    def resid(th, lam, x):
        g = K @ th + lam[0] * np.cos(th) - lam[1] * np.sin(th)
        return np.concatenate([g, [np.sin(th).sum() - x / ds, np.cos(th).sum() - Z / ds]])

    steps = max(1, int(abs(X) / 8.0))
    for k in range(1, steps + 1):
        x = X * k / steps
        for it in range(80):
            r = resid(th, lam, x)
            if np.abs(r).max() < 1e-9:
                break
            J = np.zeros((n + 2, n + 2))
            J[:n, :n] = K + np.diag(-lam[0] * np.sin(th) - lam[1] * np.cos(th))
            J[:n, n] = np.cos(th)
            J[:n, n + 1] = -np.sin(th)
            J[n, :n] = np.cos(th)
            J[n + 1, :n] = -np.sin(th)
            try:
                d = np.linalg.solve(J, -r)
            except np.linalg.LinAlgError:
                return None
            t, base = 1.0, np.abs(r).max()
            while t > 1e-4:
                th2, lam2 = th + t * d[:n], lam + t * d[n:]
                if np.abs(resid(th2, lam2, x)).max() < base:
                    break
                t /= 2
            th, lam = th2, lam2
        else:
            return None
    if np.abs(th).max() > math.pi * 0.98 or L < math.hypot(X, Z):
        return None
    return th


def bundle(top_z, pivot, length, r_noz, z_noz, sign):
    """Nodes (rho, z) of the bundle from the top anchor on the lid axis down to the hub inlets, or None."""
    n = U["n"]
    ds = length / n
    Z = top_z - (z_noz + U["hub_top"])
    th = _solve(n, ds, r_noz, Z, sign, pivot)
    if th is None:
        return None
    rho = np.concatenate([[0.0], np.cumsum(np.sin(th)) * ds])
    z = top_z - np.concatenate([[0.0], np.cumsum(np.cos(th)) * ds])
    kink = np.abs(np.diff(np.concatenate([[0.0] if not pivot else [th[0]], th, [0.0]]))).max()
    return rho, z, (ds / kink if kink > 1e-9 else 1e9)


# ---------------------------------------------------------------- printer geometry

def _unit(deg):
    a = math.radians(deg)
    return np.array([math.cos(a), math.sin(a)])


def rods(x, y, z_noz):
    """The six rods as (start xyz, end xyz); None if the position is out of reach."""
    out = []
    zj = z_noz + U["joint_h"]
    for t in TOWERS:
        u = _unit(t)
        tv = np.array([-u[1], u[0]])
        d = np.hypot(*(np.array([x, y]) - U["delta_radius"] * u))
        if d >= U["arm"]:
            return None
        zc = zj + math.sqrt(U["arm"] ** 2 - d ** 2)
        for sgn in (-1, 1):
            a = np.array([x, y]) + U["eff_offset"] * u + sgn * U["pair"] / 2 * tv
            b = (U["eff_offset"] + U["delta_radius"]) * u + sgn * U["pair"] / 2 * tv
            out.append((np.array([a[0], a[1], zj]), np.array([b[0], b[1], zc])))
    return out


def z_max(x, y):
    """Highest nozzle z at (x, y): a carriage reaches its endstop."""
    zc_home = U["bed_z"] + U["endstop"] + U["joint_h"] + math.sqrt(U["arm"] ** 2 - U["delta_radius"] ** 2)
    h = max(math.sqrt(U["arm"] ** 2 - np.hypot(*(np.array([x, y]) - U["delta_radius"] * _unit(t))) ** 2) for t in TOWERS)
    return zc_home - U["joint_h"] - h


def fabric_r(deg):
    """Inner radius of the fabric in direction deg (arc through the mid-side point and the two pillars)."""
    m, p = U["fabric_mid_r"], U["pillar_r"]
    px, py = p * math.cos(math.radians(60)), p * math.sin(math.radians(60))
    c = (px * px + py * py - m * m) / (2 * (m - px))
    R = m + c
    a = math.radians(min(abs((deg - md + 180) % 360 - 180) for md in MIDS))
    return -c * math.cos(a) + math.sqrt(R * R - (c * math.sin(a)) ** 2)


def clearances(rho, z, phi, x, y, z_noz):
    u = _unit(phi)
    pts = np.column_stack([rho * u[0], rho * u[1], z])
    br = U["bundle_r"]
    arm = 1e9
    t = np.linspace(0, 1, 40)[:, None]
    for a, b in rods(x, y, z_noz):
        line = a + (b - a) * t
        # the bundle's last 30 mm sit inside the toolhead, between the joints: not counted
        far = pts[z > z_noz + U["hub_top"] + 30]
        if len(far):
            arm = min(arm, np.sqrt(((far[:, None, :] - line[None, :, :]) ** 2).sum(-1)).min() - U["rod_r"] - br)
    fab = min(fabric_r(phi if r >= 0 else phi + 180) - abs(r) for r in rho) - br
    return arm, fab


# ---------------------------------------------------------------- the study

OPTIONS = {          # name: (top z, free to tilt, slides)
    "fixed": (U["hub_z"], False, False),
    "slide_straight": (U["hub_z"], False, True),
    "slide_bell": (U["hub_z"], True, True),
}
SLIDE_FACTORS = (1.003, 1.006, 1.01, 1.015, 1.02, 1.03, 1.04, 1.06, 1.08, 1.1, 1.13, 1.16, 1.2, 1.25, 1.3)


def positions():
    out = []
    for phi in (90.0, 120.0, 150.0):                   # towards a tower, in between, towards a mid-side
        for r in (0.0, 40.0, 80.0, U["print_r"]):
            x, y = r * _unit(phi)
            zt = z_max(x, y)
            for f in (0.0, 0.25, 0.5, 0.75, 1.0):
                out.append((phi, r, U["bed_z"] + f * (zt - U["bed_z"])))
            if r == 0.0:
                break_after = True
        # r = 0 is the same for every phi, keep it once
    seen, uniq = set(), []
    for p in out:
        k = (p[0] if p[1] else 0.0, p[1], round(p[2], 1))
        if k not in seen:
            seen.add(k)
            uniq.append(p)
    return uniq


def run():
    res = {}
    pos = positions()
    for name, (top_z, pivot, slides) in OPTIONS.items():
        far = max(math.hypot(r, top_z - (z + U["hub_top"])) for _, r, z in pos)
        near = min(math.hypot(r, top_z - (z + U["hub_top"])) for _, r, z in pos)
        length = far * U["slack"]
        rows = []
        for phi, r, z in pos:
            x, y = r * _unit(phi)
            best = None
            chord = math.hypot(r, top_z - (z + U["hub_top"]))
            tries = [(length, sg) for sg in (1, -1)] if not slides else [(chord * f, 1) for f in SLIDE_FACTORS]
            for ln, sign in tries:
                b = bundle(top_z, pivot, ln, r, z, sign)
                if b is None:
                    continue
                rho, zz, bend = b
                arm, fab = clearances(rho, zz, phi, x, y, z)
                under = zz < U["lid_under"]
                lid = (U["rib_z"] - zz[under & (np.abs(rho) > U["hub_hole_r"])].max() - U["bundle_r"]) if (under & (np.abs(rho) > U["hub_hole_r"])).any() else 99.0
                at_lid = float(np.abs(rho[np.argmin(np.abs(zz - U["hub_z"]))])) if top_z > U["hub_z"] + 1 else 0.0
                row = {"len": round(ln, 1), "phi": phi, "r": r, "z_above_bed": round(z - U["bed_z"], 1), "sign": sign, "bend_r": round(bend, 1),
                       "bow_out": round(float(rho.max()), 1), "bow_in": round(float(-rho.min()), 1),
                       "arm": round(float(arm), 1), "fabric": round(float(fab), 1), "ribs": round(float(lid), 1),
                       "at_lid_hole": round(at_lid, 1), "rho": [round(float(v), 1) for v in rho[::4]], "z": [round(float(v), 1) for v in zz[::4]]}
                score = min(arm, fab, lid, bend - U["bend_min"]) if not slides else (bend if lid > 0 and float(zz.max()) <= top_z + 0.01 else -1.0)
                if best is None or score > best[0]:
                    best = (score, row)
            rows.append(best[1] if best else {"phi": phi, "r": r, "z_above_bed": round(z - U["bed_z"], 1), "failed": True})
        ok = [w for w in rows if not w.get("failed")]
        res[name] = {"top_z": top_z, "length": round(length, 0), "len_min": min(w["len"] for w in ok), "len_max": max(w["len"] for w in ok), "straight_far": round(far, 0), "straight_near": round(near, 0),
                     "failed": len(rows) - len(ok),
                     "min_bend_r": min(w["bend_r"] for w in ok), "min_arm": min(w["arm"] for w in ok),
                     "min_fabric": min(w["fabric"] for w in ok), "min_ribs": min(w["ribs"] for w in ok),
                     "max_bow": max(max(w["bow_out"], w["bow_in"]) for w in ok), "max_at_lid_hole": max(w["at_lid_hole"] for w in ok),
                     "rows": rows}
        s = res[name]
        print("CHECK %-14s top z %.0f  length inside %.0f..%.0f (straight %.0f..%.0f)  tightest bend R %.0f  bow %.0f  arms %+.1f  fabric %+.1f  lid ribs %+.1f  at lid hole r %.0f  failed %d" % (
            name, top_z, s["len_min"], s["len_max"], s["straight_near"], s["straight_far"], s["min_bend_r"], s["max_bow"], s["min_arm"], s["min_fabric"], s["min_ribs"], s["max_at_lid_hole"], s["failed"]))
        for key in ("bend_r", "arm", "fabric"):
            w = min(ok, key=lambda q: q[key])
            print("CHECK   worst %-7s %6.1f at phi %.0f r %.0f, %.0f above the bed (bundle bows %s)" % (
                key, w[key], w["phi"], w["r"], w["z_above_bed"], "towards the nozzle side" if w["sign"] > 0 else "away from it"))
    return res


def plot(res, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as e:
        print("CHECK no plot:", e)
        return
    fig, axes = plt.subplots(1, len(res), figsize=(5.2 * len(res), 7.5), sharey=True)
    for ax, (name, s) in zip(axes, res.items()):
        ax.axhline(U["lid_under"], color="k", lw=2)
        ax.axhline(U["bed_z"], color="k", lw=2)
        ax.plot([-U["fabric_mid_r"]] * 2, [U["bed_z"], U["lid_under"]], color="0.4", lw=1)
        ax.plot([U["pillar_r"]] * 2, [U["bed_z"], U["lid_under"]], color="0.4", lw=1, ls=":")
        ax.plot([U["fabric_mid_r"]] * 2, [U["bed_z"], U["lid_under"]], color="0.4", lw=1)
        if s["top_z"] > U["lid_under"] + 10:
            ax.plot([-141, -141, 141, 141], [U["hub_z"], s["top_z"], s["top_z"], U["hub_z"]], color="0.6", lw=1)
        for w in s["rows"]:
            if w.get("failed") or w["phi"] not in (150.0,) and w["r"] != 0.0:
                continue
            col = {0.0: "tab:blue", 40.0: "tab:green", 80.0: "tab:orange", 115.0: "tab:red"}[w["r"]]
            ax.plot(w["rho"], w["z"], color=col, lw=1.2)
            ax.plot([w["r"]], [w["z"][-1]], "s", color=col, ms=4)
        ax.set_title("%s\nlength inside %.0f..%.0f, tightest bend R %.0f\narms %+.0f, fabric %+.0f mm" % (name, s["len_min"], s["len_max"], s["min_bend_r"], s["min_arm"], s["min_fabric"]), fontsize=10)
        ax.set_aspect("equal")
        ax.set_xlim(-235, 235)
        ax.set_xlabel("mm from the lid axis, in the plane towards a mid-side")
    axes[0].set_ylabel("z (mm)")
    fig.suptitle("Umbilical shapes: nozzle at r 0 / 40 / 80 / 115 towards a mid-side, five heights each (square = top of the MMU hub)", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    print("CHECK plot", path)


if not os.environ.get("UMBILICAL_NO_MAIN"):
    _res = run()
    os.makedirs(os.path.join(CAD, "review"), exist_ok=True)
    with open(os.path.join(CAD, "review", "umbilical_study.json"), "w") as _f:
        json.dump({"params": U, "options": _res}, _f)
    plot(_res, os.path.join(os.path.dirname(CAD), "docs", "images", "umbilical-study.png"))
