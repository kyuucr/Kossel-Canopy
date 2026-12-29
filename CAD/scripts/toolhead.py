"""Toolhead envelope + clearance by motor direction (SPEC.md work plan step 5).

DRAFT for owner review (2026-12-05). Read-only study: nothing is printed from this.

Stack (owner, 2026-12-05): Dragon full-body effector -> Dragon "direct Sherpa Mini adaptor" (9.4 mm) ->
ProtoXtruder 2.0 (front_ecas04_fix + 4-line Pico MMU hub on top) -> 36 mm pancake motor on its back ->
"SHT36/EBB36 LGX-lite plate" on the motor's back, strain-relief tongue up -> FLY-SHT36 V3 on the plate,
XT30 (2+2) on its top edge.

Frame: nozzle tip at the origin, x/y = global x/y (Eddy on the -Y edge, the front), z up.
Geometry from the owner's files (`~/Documents/STLs/protoxtruder 2.0/`, effector setup.FCStd); boxes and
cylinders round each part (an envelope). ESTIMATED where no model exists: motor body 21 mm, SHT36 V3
board + parts 44 x 40 x 14, XT30 + cable bend 12 x 16 x 15.

The study moves the nozzle over the whole jog disk (r <= 142) and reports, for each motor direction:
  - the gap from the toolhead to the arms (rods as lines, minus ARM_D / 2 = 6: rod + ball joints)
  - the gap to the fabric line where the nozzle is printing (r <= 115) and jogging (r <= 142)

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/toolhead.py"
"""
import json
import math
import os
import sys

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ["REACH_NO_MAIN"] = "1"
import reach_study as rs  # noqa: E402
from enclosure_geom import P, V, outline_face  # noqa: E402

OUT_JSON = os.path.join(CAD, "review", "toolhead_study.json")

TH = {
    "eff_top": 52.5,          # effector top above the nozzle tip (effector setup.FCStd: top z 16.5, tip z -36.0)
    "adaptor_t": 9.4,         # Dragon "direct Sherpa Mini adaptor" (reference/effector/...adaptor.stl): on the effector's
                              # top; its Ø5 filament hole on the nozzle axis, its two Ø4 Sherpa holes 43.4 apart on a line
                              # through that hole. Do NOT drop it (owner, 2026-12-05).
    # ProtoXtruder STEP frame (protoxtruder20.step, front/back/idler assembled): filament axis at x 0, y -12.6,
    # motor on the back face (y 0) towards +y, front's underside z -2.2
    "fil_y": -12.6, "base_z": 0.0,       # mounting plane = the flat undersides at STEP z 0 (the Ø4.2 spigot to
                                          # z -2.2 goes into the adaptor's Ø5 hole)
    "body": (-25.8, 25.8, -20.7, 0.0, -4.5, 40.2),
    "hub": (-14.1, 9.6, -29.0, -6.6, 25.4, 71.2),        # 4-line hub (its STEP shifted -60 in x to this frame)
    # Motor (owner's placement, CAD/review/motor_check.FCStd `motor_LDO_connector_correct`): its Ø16 boss sits in the
    # LARGEST hole of the back part, (0.2, 19.0) (a second seat at (-0.9, 20.1) is for another pinion); its two ear
    # holes (43.84 apart) land on the back part's holes (16.2, 33.9) and (-15.9, 4.1). (-9.9, 28.4) is a bearing seat.
    "motor_c": (0.2, 19.0), "motor_r": 18.0, "motor_l": 21.0,   # motor_r/l: old cylinder (real=False only)
    "motor_roll": -133.0,     # ears along (16, 14.9) from the axis; connector up-left ~45 deg (matches the owner's)
    "cal_dx": 0.0,            # keep 0: the extruder's filament path is ON the nozzle axis (a 6.4 "fit" was wrong)
    "plate_t": 8.4, "plate_w": 51.2, "plate_up": 38.0, "plate_down": 19.7,   # plate: tongue end 38 above the motor axis
    "tongue_w": 16.0, "tongue_h": 20.0,
    "board": (51.3, 45.8, 12.6), "board_zc": 27.6,       # SHT36 V3 (reference/sht36_v3/Fly-SHTT36V3.step): PCB 51.3 x 45,
                                                          # parts -4.0..+8.6; mount holes 43.84 apart (round-motor pattern)
    "xt30": (12.0, 16.0, 15.0),                           # ESTIMATED connector + cable bend above the board
}
DIRS = {"left (now)": 180.0, "right": 0.0, "front": 270.0, "back": 90.0}


def _box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


PX = os.path.expanduser("~/Documents/STLs/protoxtruder 2.0")
_REAL = {}


def _real(t=TH):
    """The owner's ProtoXtruder (front_ecas04_fix + back + idler arm) and 4-line hub, STEP frame."""
    if not _REAL:
        st = Part.Shape()
        st.read(os.path.join(PX, "protoxtruder20.step"))
        fr = Part.Shape()
        fr.read(os.path.join(PX, "4-lines-pico-mmu-hub-for-protoxtruder-v20-model_files", "protoxtruder-front_ecas04_fix.step"))
        fr.translate(V(-60, 0, 0))
        hub = Part.Shape()
        hub.read(os.path.join(PX, "4-lines-pico-mmu-hub-for-protoxtruder-v20-model_files", "protoxtruder_v2-hub4_proto_v3.step"))
        hub.translate(V(-60, 0, 0))
        _REAL["extruder"] = Part.makeCompound([fr.Solids[0], st.Solids[4], st.Solids[5]])
        _REAL["mmu_hub"] = hub.Solids[0] if hub.Solids else hub
    return _REAL


MOTOR_STEP = os.path.expanduser("~/Documents/STLs/anycubic kossel/reference/vendor_models/LDO 36STH20-1004AHG.stp")


def _motor_real(t=TH):
    """The owner's LDO pancake motor (vendor STEP, cable removed), ear-plate face on the extruder's back face (y 0),
    axis at motor_c, turned by motor_roll. Ear plate: 51 x 36 x 3, 2 x M3 at 43.84; end of shaft 19.2 from the plate."""
    key = ("motor", t["motor_roll"])
    if key not in _REAL:
        m = Part.Shape()
        m.read(MOTOR_STEP)
        s = Part.makeCompound(m.Solids)      # all 28 solids (solid 2 is the end cover; its plain BoundBox is bogus)
        s.translate(V(18.16, 2.49, 0.0))                                           # axis (x -18.16, z 0), plate face y -2.49
        s.rotate(V(0, 0, 0), V(0, 1, 0), 90.0 + t["motor_roll"])
        _REAL[key] = s
    g = _REAL[key].copy()
    g.translate(V(t["motor_c"][0], 0, t["motor_c"][1]))
    return g


def parts_step_frame(t=TH, real=True):
    """{name: solid} in the ProtoXtruder STEP frame (real=False: boxes round the extruder and hub)."""
    p = {}
    if real:
        p.update(_real(t))
    else:
        p["extruder"] = _box(*t["body"])
        p["mmu_hub"] = _box(*t["hub"])
    mx, mz = t["motor_c"]
    p["motor"] = _motor_real(t) if real else Part.makeCylinder(t["motor_r"], t["motor_l"], V(mx, 0, mz), V(0, 1, 0))
    y0 = t["motor_l"]
    y1 = y0 + t["plate_t"]
    p["sht36_plate"] = _box(mx - t["plate_w"] / 2, mx + t["plate_w"] / 2, y0, y1,
                            mz - t["plate_down"], mz + t["plate_up"] - t["tongue_h"]).fuse(
        _box(mx - t["tongue_w"] / 2, mx + t["tongue_w"] / 2, y0, y1, mz + t["plate_up"] - t["tongue_h"], mz + t["plate_up"]))
    bw, bh, bt = t["board"]
    zc = t["board_zc"]
    p["sht36_board"] = _box(mx - bw / 2, mx + bw / 2, y1, y1 + bt, zc - bh / 2, zc + bh / 2)
    cw, cd, ch = t["xt30"]
    p["xt30"] = _box(mx - cw / 2, mx + cw / 2, y1, y1 + cd, zc + bh / 2, zc + bh / 2 + ch)
    return p


TOP = {"z0": 137.0, "t0": 5.5, "w": 45.8, "h": 51.3, "thick": 12.6, "xt30": (16.0, 12.6, 15.0)}
# chosen SHT36 place (2026-12-05 study): upright above the MMU hub, beside the 2x2 PTFE group (t 5.5..18.1 off the
# axis), in the plane through the axis parallel to the motor direction, on the side 90 deg anticlockwise of the motor
# (+y with the motor at 0 deg), long side vertical; XT30 on its top edge


def toolhead(yaw_deg, t=TH, real=True, board="top"):
    """{name: solid} in the nozzle frame; yaw_deg = direction the motor points (0 = +x, 90 = +y).
    board = "top" (chosen) or "motor_back" (the LGX-lite plate on the motor, rejected)."""
    out = {}
    for n, s in parts_step_frame(t, real).items():
        if board == "top" and n in ("sht36_plate", "sht36_board", "xt30"):
            continue
        g = s.copy()
        g.translate(V(t["cal_dx"], -t["fil_y"], -t["base_z"]))      # filament axis -> z axis, base -> z 0
        g.rotate(V(0, 0, 0), V(0, 0, 1), yaw_deg - 90.0)             # STEP motor direction +y -> yaw
        g.translate(V(0, 0, t["eff_top"] + t["adaptor_t"]))
        out[n] = g
    if board == "top":
        T = TOP
        b = Part.makeBox(T["w"], T["thick"], T["h"], V(-T["w"] / 2, T["t0"], T["z0"]))
        cw, cd, ch = T["xt30"]
        x = Part.makeBox(cw, cd, ch, V(-cw / 2, T["t0"], T["z0"] + T["h"]))
        for s in (b, x):
            s.rotate(V(0, 0, 0), V(0, 0, 1), yaw_deg)
        out["sht36_board"] = b
        out["xt30"] = x
    return out


def main():
    C0 = rs.C0
    # rods in the NOZZLE frame for a nozzle at global (x, y): they depend only on x, y
    def rods_at(x, y):
        rods, _ = rs.arms_and_carriages(x, y, 0.0)
        out = []
        for ln in rods:
            l2 = ln.copy()
            l2.translate(V(-x, -y, -rs.Z_BED))
            out.append(l2)
        return out

    grid = []
    for r in (0, 20, 40, 60, 80, 100, 115, 125, 142):
        n = 1 if r == 0 else 72
        for k in range(n):
            a = 2 * math.pi * k / n
            x, y = C0.x + r * math.cos(a), C0.y + r * math.sin(a)
            if rs.carriages(x, y, 0.0) is None:
                continue
            grid.append((x, y, r))
    fface = outline_face(P["pipe_d"] / 2)            # fabric inner line (pillar arcs), z 0 plane
    fwire = fface.OuterWire

    results = {}
    for name, yaw in DIRS.items():
        parts = toolhead(yaw)
        results[name] = {"yaw": yaw}
        line = []
        for pn, s in parts.items():
            pts = [V(v.X, v.Y, 0) for v in s.Vertexes]
            arm = {"print": (1e9, None), "jog": (1e9, None)}
            fab = {"print": (1e9, None), "jog": (1e9, None)}
            for (x, y, r) in grid:
                for ln in rods_at(x, y):
                    d = s.distToShape(ln)[0] - rs.ARM_D / 2
                    for tag, R in (("print", rs.R_PRINT), ("jog", rs.R_JOG)):
                        if r <= R + 0.01 and d < arm[tag][0]:
                            arm[tag] = (d, (round(x - C0.x), round(y - C0.y)))
                dmin = 1e9
                for p in pts:
                    q = V(p.x + x, p.y + y, 0)
                    dd = fwire.distToShape(Part.Vertex(q))[0]
                    if not fface.isInside(q, 0.01, True):
                        dd = -dd
                    dmin = min(dmin, dd)
                for tag, R in (("print", rs.R_PRINT), ("jog", rs.R_JOG)):
                    if r <= R + 0.01 and dmin < fab[tag][0]:
                        fab[tag] = (dmin, (round(x - C0.x), round(y - C0.y)))
            rmax = max(math.hypot(p.x, p.y) for p in pts)
            results[name][pn] = {"r_max": rmax, "z": (s.BoundBox.ZMin, s.BoundBox.ZMax), "arm": arm, "fabric": fab}
            print("TOOLHEAD %-11s %-12s r %4.1f z %5.1f-%5.1f | arms print %6.1f (at %-10s) jog %6.1f (at %-10s) | fabric print %6.1f jog %6.1f" % (
                name, pn, rmax, s.BoundBox.ZMin, s.BoundBox.ZMax, arm["print"][0], arm["print"][1], arm["jog"][0], arm["jog"][1],
                fab["print"][0], fab["jog"][0]))
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump(results, open(OUT_JSON, "w"), indent=1)
    print("TOOLHEAD wrote", OUT_JSON)






def signed_gap(solids, line):
    """Distance from a line (rod axis) to the solids; if it passes through them, minus the depth (the deepest
    point of the line inside, measured to the nearest surface)."""
    d = min(s.distToShape(line)[0] for s in solids)
    if d > 1e-6:
        return d
    p0, p1 = line.Vertexes[0].Point, line.Vertexes[1].Point
    depth = 0.0
    n = int((p1 - p0).Length / 0.5)
    for s in solids:
        bb = s.BoundBox
        for sol in (s.Solids or [s]):
            for k in range(n + 1):
                q = p0 + (p1 - p0) * (k / n)
                if not bb.isInside(q) or not sol.isInside(q, 0.01, False):
                    continue
                depth = max(depth, sol.Shells[0].distToShape(Part.Vertex(q))[0] if sol.Shells else 0.0)
    return -depth


def sweep(parts=("extruder", "mmu_hub", "motor"), step=15, yaws=None):
    """Signed distance to the rod AXES (no rod radius) over the jog disk, for each motor direction."""
    C0 = rs.C0
    grid = []
    for r in (0, 20, 40, 60, 80, 100, 115, 125, 142):
        n = 1 if r == 0 else 72
        for k in range(n):
            a = 2 * math.pi * k / n
            x, y = C0.x + r * math.cos(a), C0.y + r * math.sin(a)
            if rs.carriages(x, y, 0.0) is not None:
                grid.append((x, y, r))
    rods = {}
    for (x, y, r) in grid:
        rr, _ = rs.arms_and_carriages(x, y, 0.0)
        out = []
        for ln in rr:
            l2 = ln.copy()
            l2.translate(V(-x, -y, -rs.Z_BED))
            out.append(l2)
        rods[(x, y)] = out
    res = {}
    for yaw in (yaws or range(0, 360, step)):
        th = toolhead(yaw)
        sol = [th[p] for p in parts]
        comp = Part.makeCompound(sol)
        best = {"print": (1e9, None), "jog": (1e9, None)}
        for (x, y, r) in grid:
            for ln in rods[(x, y)]:
                if comp.distToShape(ln)[0] > 25:
                    continue
                d = signed_gap(sol, ln)
                for tag, R in (("print", rs.R_PRINT), ("jog", rs.R_JOG)):
                    if r <= R + 0.01 and d < best[tag][0]:
                        best[tag] = (d, (round(x - C0.x), round(y - C0.y)))
        res[yaw] = best
        print("SWEEP %s towards %3d deg: rod axis gap printing %5.1f (at %s), jogging %5.1f (at %s)" % (
            "+".join(parts), yaw, best["print"][0], best["print"][1], best["jog"][0], best["jog"][1]))
    return res



def safe_radius(parts=("extruder", "mmu_hub", "motor"), yaws=(0, 180, 270, 90), rod_r=(3.0, 4.0, 6.0), real=True):
    """For each motor direction: the largest nozzle radius out to which no rod (radius rod_r) touches the parts,
    checked in every direction (5 deg) and every 5 mm of radius. Real STEP shapes; the boxes only pre-filter."""
    C0 = rs.C0
    out = {}
    for yaw in yaws:
        box = Part.makeCompound([toolhead(yaw, real=False)[p] for p in parts])
        sol = Part.makeCompound([toolhead(yaw, real=real)[p] for p in parts])
        first = {rr: (1e9, None) for rr in rod_r}       # smallest radius with contact
        worst_in_print = 1e9
        for k in range(72):
            a = 2 * math.pi * k / 72
            for r in range(0, 143, 5):
                x, y = C0.x + r * math.cos(a), C0.y + r * math.sin(a)
                if rs.carriages(x, y, 0.0) is None:
                    continue
                rods, _ = rs.arms_and_carriages(x, y, 0.0)
                dmin = 1e9
                for ln in rods:
                    l2 = ln.copy()
                    l2.translate(V(-x, -y, -rs.Z_BED))
                    if box.distToShape(l2)[0] > max(rod_r) + 1:
                        continue
                    dmin = min(dmin, sol.distToShape(l2)[0])
                if r <= rs.R_PRINT:
                    worst_in_print = min(worst_in_print, dmin)
                for rr in rod_r:
                    if dmin < rr and r < first[rr][0]:
                        first[rr] = (r, (round(x - C0.x), round(y - C0.y)))
        out[yaw] = {"first_contact": first, "min_axis_gap_print": worst_in_print}
        print("SAFE motor towards %3d deg: rod axis min gap within r 115: %5.1f | first contact at nozzle r: %s" % (
            yaw, worst_in_print, ", ".join("rod Ø%.0f -> %s" % (2 * rr, ("r %d at %s" % first[rr]) if first[rr][1] else "none <= 142")
                                           for rr in rod_r)))
    return out



def cloud(shape, spacing=0.6):
    """Points over the surface of a shape, about `spacing` apart (numpy array, n x 3)."""
    import numpy as np
    verts, tris = shape.tessellate(0.1)
    P_ = np.array([(v.x, v.y, v.z) for v in verts])
    out = [P_]
    for a, b, c in tris:
        A, B, C = P_[a], P_[b], P_[c]
        L = max(np.linalg.norm(B - A), np.linalg.norm(C - B), np.linalg.norm(A - C))
        n = int(math.ceil(L / spacing))
        if n < 2:
            continue
        u, v = np.meshgrid(np.arange(n + 1), np.arange(n + 1))
        m = (u + v) <= n
        u, v = u[m] / n, v[m] / n
        out.append(A + np.outer(u, B - A) + np.outer(v, C - A))
    pts = np.vstack(out)
    q = np.unique(np.round(pts / (spacing / 2)).astype(np.int64), axis=0, return_index=True)[1]
    return pts[q]


def seg_dist(pts, a, b):
    import numpy as np
    d = b - a
    tt = np.clip(((pts - a) @ d) / (d @ d), 0.0, 1.0)
    return np.sqrt(((pts - a - np.outer(tt, d)) ** 2).sum(axis=1)).min()


def fast_sweep(parts=("extruder", "mmu_hub", "motor"), yaws=range(0, 360, 15), rod_r=None, real=True, label=""):
    """Gap from the toolhead to the rod surfaces (rod radius rs.ARM_D / 2) over the jog disk, per motor direction:
    the smallest gap while printing (r <= 115) and jogging, and the nozzle radius of the first contact."""
    import numpy as np
    rod_r = rs.ARM_D / 2 if rod_r is None else rod_r
    C0 = rs.C0
    grid = []
    for k in range(72):
        a = 2 * math.pi * k / 72
        for r in range(0, 143, 5):
            if r == 0 and k:
                continue
            x, y = C0.x + r * math.cos(a), C0.y + r * math.sin(a)
            if rs.carriages(x, y, 0.0) is None:
                continue
            rods, _ = rs.arms_and_carriages(x, y, 0.0)
            segs = [(np.array([e.Vertexes[0].Point.x - x, e.Vertexes[0].Point.y - y, e.Vertexes[0].Point.z - rs.Z_BED]),
                     np.array([e.Vertexes[1].Point.x - x, e.Vertexes[1].Point.y - y, e.Vertexes[1].Point.z - rs.Z_BED])) for e in rods]
            grid.append((x - C0.x, y - C0.y, r, segs))
    res = {}
    for yaw in yaws:
        th = toolhead(yaw, real=real)
        pts = np.vstack([cloud(th[p]) for p in parts])
        lo, hi = pts.min(axis=0) - 10, pts.max(axis=0) + 10
        best = {"print": (1e9, None), "jog": (1e9, None)}
        first = (1e9, None)
        for (x, y, r, segs) in grid:
            dmin = 1e9
            for a, b in segs:
                # only the part of the rod inside the toolhead's height band matters
                if max(a[2], b[2]) < lo[2] or min(a[2], b[2]) > hi[2]:
                    continue
                t0 = (lo[2] - a[2]) / (b[2] - a[2])
                t1 = (hi[2] - a[2]) / (b[2] - a[2])
                t0, t1 = max(0.0, min(t0, t1)), min(1.0, max(t0, t1))
                aa, bb = a + (b - a) * t0, a + (b - a) * t1
                if (max(aa[0], bb[0]) < lo[0] or min(aa[0], bb[0]) > hi[0] or
                        max(aa[1], bb[1]) < lo[1] or min(aa[1], bb[1]) > hi[1]):
                    continue
                dmin = min(dmin, seg_dist(pts, aa, bb))
            g = dmin - rod_r
            for tag, R in (("print", rs.R_PRINT), ("jog", rs.R_JOG)):
                if r <= R + 0.01 and g < best[tag][0]:
                    best[tag] = (g, (round(x), round(y)))
            if g < 0 and r < first[0]:
                first = (r, (round(x), round(y)))
        res[yaw] = {"print": best["print"], "jog": best["jog"], "first_contact_r": first}
        print("FAST %s motor towards %3d deg: rod gap printing %5.1f (nozzle at %s) | jogging %5.1f (at %s) | first contact %s" % (
            label, yaw, best["print"][0], best["print"][1], best["jog"][0], best["jog"][1],
            ("at nozzle r %d %s" % first) if first[1] else "none"))
    return res


def gap_at(yaw, x, y, parts=("motor",)):
    """Gap from the parts to the nearest rod surface for the nozzle at (x, y) from the centre."""
    import numpy as np
    th = toolhead(yaw)
    pts = np.vstack([cloud(th[p]) for p in parts])
    X, Y = rs.C0.x + x, rs.C0.y + y
    rods, _ = rs.arms_and_carriages(X, Y, 0.0)
    out = []
    for e in rods:
        a = np.array([e.Vertexes[0].Point.x - X, e.Vertexes[0].Point.y - Y, e.Vertexes[0].Point.z - rs.Z_BED])
        b = np.array([e.Vertexes[1].Point.x - X, e.Vertexes[1].Point.y - Y, e.Vertexes[1].Point.z - rs.Z_BED])
        out.append(seg_dist(pts, a, b) - rs.ARM_D / 2)
    return min(out)



# ---------------- SHT36 edge-on between one arm pair ----------------
RAIL = {"h": 8.0, "w": 12.0}      # MGN12 rail on each tower's inner face (assumed), r 177.2..185.2


def slot_rin(yaw, tower_deg, half_t, z0, z1, parts=("extruder", "mmu_hub", "motor"), gap=1.0):
    """Nearest radius (from the nozzle axis, towards tower_deg) where the strip |t| <= half_t, z0..z1 is clear."""
    import numpy as np
    th = toolhead(yaw)
    pts = np.vstack([cloud(th[p]) for p in parts])
    a = math.radians(tower_deg)
    u = np.array([math.cos(a), math.sin(a), 0.0])
    tv = np.array([-math.sin(a), math.cos(a), 0.0])
    s, tt = pts @ u, pts @ tv
    m = (np.abs(tt) <= half_t) & (pts[:, 2] >= z0) & (pts[:, 2] <= z1)
    return (s[m].max() if m.any() else 0.0) + gap


def board_solid(tower_deg, r_in, rad, height, z0, thick):
    """Board envelope standing in the radial plane towards tower_deg (nozzle frame)."""
    b = Part.makeBox(rad, thick, height, V(r_in, -thick / 2, z0))
    b.rotate(V(0, 0, 0), V(0, 0, 1), tower_deg)
    return b


def board_study(yaw=0.0, thick=12.6 + 2.0, z0=None):
    """For each tower slot and both board orientations: start radius, rods, rail/tower and fabric clearance."""
    import numpy as np
    z0 = TH["eff_top"] + 2.0 if z0 is None else z0
    C0 = rs.C0
    fface = outline_face(P["pipe_d"] / 2)
    fwire = fface.OuterWire
    out = {}
    tower_r = 195.18
    for tw in rs.TOWERS:
        for rad, hgt in ((45.8, 51.3), (51.3, 45.8)):
            r_in = slot_rin(yaw, tw, thick / 2 + 0.5, z0, z0 + hgt)
            b = board_solid(tw, r_in, rad, hgt, z0, thick)
            # rails / tower faces, as obstacles in the global frame
            rails = []
            for tw2 in rs.TOWERS:
                a2 = math.radians(tw2)
                rb = Part.makeBox(RAIL["h"] + 10.0 + 10.0, RAIL["w"], 800, V(tower_r - 10.0 - RAIL["h"], -RAIL["w"] / 2, 0))
                rb.rotate(V(0, 0, 0), V(0, 0, 1), tw2)
                rb.translate(V(C0.x, C0.y, 0))
                rails.append(rb)
            rails = Part.makeCompound(rails)
            pts = np.array([(v.X, v.Y, v.Z) for v in b.Vertexes])
            worst = {"rods_print": (1e9, None), "rods_jog": (1e9, None), "rail_print": (1e9, None), "rail_jog": (1e9, None),
                     "fabric_print": (1e9, None), "fabric_jog": (1e9, None)}
            bc = cloud(b, 1.0)
            for k in range(72):
                a = 2 * math.pi * k / 72
                for r in range(0, 143, 5):
                    if r == 0 and k:
                        continue
                    x, y = C0.x + r * math.cos(a), C0.y + r * math.sin(a)
                    if rs.carriages(x, y, 0.0) is None:
                        continue
                    rods, _ = rs.arms_and_carriages(x, y, 0.0)
                    dr = 1e9
                    for e in rods:
                        aa = np.array([e.Vertexes[0].Point.x - x, e.Vertexes[0].Point.y - y, e.Vertexes[0].Point.z - rs.Z_BED])
                        bb_ = np.array([e.Vertexes[1].Point.x - x, e.Vertexes[1].Point.y - y, e.Vertexes[1].Point.z - rs.Z_BED])
                        dr = min(dr, seg_dist(bc, aa, bb_) - rs.ARM_D / 2)
                    g = b.copy()
                    g.translate(V(x, y, rs.Z_BED))
                    drail = g.distToShape(rails)[0]
                    df = 1e9
                    for p in pts:
                        q = V(p[0] + x, p[1] + y, 0)
                        dd = fwire.distToShape(Part.Vertex(q))[0]
                        df = min(df, dd if fface.isInside(q, 0.01, True) else -dd)
                    for tag, R in (("print", rs.R_PRINT), ("jog", rs.R_JOG)):
                        if r > R + 0.01:
                            continue
                        for key, val in (("rods", dr), ("rail", drail), ("fabric", df)):
                            if val < worst[key + "_" + tag][0]:
                                worst[key + "_" + tag] = (val, (round(x - C0.x), round(y - C0.y)))
            key = "tower %.0f, %s radial" % (tw, "45.8" if rad < 50 else "51.3")
            out[key] = {"r_in": r_in, "r_out": r_in + rad, "z": (z0, z0 + hgt), "worst": worst}
            print("BOARD %-24s r %.1f-%.1f z %.1f-%.1f | rods print %5.1f jog %5.1f | rail print %5.1f jog %5.1f (at %s) | fabric print %5.1f jog %5.1f" % (
                key, r_in, r_in + rad, z0, z0 + hgt, worst["rods_print"][0], worst["rods_jog"][0],
                worst["rail_print"][0], worst["rail_jog"][0], worst["rail_jog"][1], worst["fabric_print"][0], worst["fabric_jog"][0]), flush=True)
    return out


if not os.environ.get("TOOLHEAD_NO_MAIN"):
    main()
