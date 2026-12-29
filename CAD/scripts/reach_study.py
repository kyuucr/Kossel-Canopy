"""Reach study: does anything that moves (effector + hotend + probe, arms, carriages) touch the enclosure?

DRAFT for owner review (2026-12-05). Read-only: builds the enclosure parts from the other generators and
prints a clearance report; writes nothing except docs/images/reach-study.png's data (CAD/review/reach_study.json).

Model
- Kinematics from Klipper (SPEC §3, read 2026-12-03): arm 267.0, delta radius 142.24, towers A 210.64,
  B 330.31, C 90.00 deg, position_endstop 292 (nozzle height at the centre with the carriages on the
  endstops). Klipper's origin = the frame centre; nozzle z 0 = bed top (global z 78.7).
- Effector: every visible solid in CAD/effector/effector setup.FCStd (Dragon, TZ hotend, FlowSupport,
  FLY Eddy and its mount), turned into a radial envelope: for each height above the nozzle, the largest
  distance from the nozzle axis. That is the effector spun through every rotation, so its real
  orientation on the printer does not matter (conservative).
- Toolhead (adaptor, extruder, MMU hub, motor, back toolboard mount with the SHT36 and its plug): the solids of
  CAD/build/upper.FCStd (run upper_assembly.py first) in their real orientation, motor to the left. For each
  height the footprint (convex hull, seen from above) of everything at or below it is moved over the reach
  disk and measured against the enclosure.
- Arms: two rods per tower, Ø ARM_D, ARM_S apart (measured by the owner), from the effector joints
  (EFF_OFFSET from the nozzle axis, EFF_JOINT_H above the nozzle) to the carriage joints.
- Carriage: a block CARRIAGE round the joint on each tower's rail, sized from Opticalcarriagexyz.stl with its
  rod ends and the MGN12H block behind it.
- Enclosure: all printed parts (sockets, floor ledge + brackets, lid + hub, door bars and clips, clamp
  strips, pillar clamps) and the fabric (everything outside the fabric line, z 63-680).

Reach
- printing: nozzle anywhere within r 115 (OrcaSlicer bed Ø230)
- jogging/probing: within r 142 (Klipper print_radius)
- height: from the bed up to the most the carriages allow at that spot (carriages stop at the endstops)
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
for k in ("SOCKET_NO_MAIN", "LEDGE_NO_MAIN", "LID_NO_MAIN", "DOOR_NO_MAIN", "CLIP_NO_MAIN"):
    os.environ[k] = "1"

import pillar_socket as ps  # noqa: E402
import floor_ledge as fl  # noqa: E402
import lid as lid_mod  # noqa: E402
import door as dr  # noqa: E402
import clip_strip as cs  # noqa: E402
from enclosure_geom import P, V, outline_face  # noqa: E402

KOSSEL = os.path.join(CAD, "kossel.FCStd")
EFFECTOR = os.path.join(CAD, "effector", "effector setup.FCStd")
OUT_JSON = os.path.join(CAD, "review", "reach_study.json")

ARM_L = 267.0
DELTA_R = 142.24
TOWERS = (210.64, 330.31, 90.0)
ENDSTOP = 292.0
R_PRINT, R_JOG = 115.0, 142.0
EFF_OFFSET = 25.0            # nozzle axis to the line through a pair's ball centres (effector model; SPEC 5.14)
EFF_JOINT_H = 23.5           # joint height above the nozzle tip (owner confirmed 2026-12-06)
ARM_S, ARM_D = 53.5, 5.0     # rod pair centre spacing (owner, 2026-12-06), rod diameter
# carriage block (tangential width, radial inward of the joints, radial outward, below, above the joints):
# Opticalcarriagexyz.stl on an MGN12H block. 62 wide with the rod ends; 6.5 in front of the joints; back to 3 mm
# off the tower's inner face (block included); the block's bottom is 41.7 below the joints, the flag tip 13 above.
CARRIAGE = (62.0, 6.5, (ps.SP["tower_r"] - ps.SP["tower_half"] - 3.0) - (142.24 + EFF_OFFSET), 42.0, 13.0)
NOZZLE_LABEL = "COMPOUND003"           # the TZ nozzle in effector setup.FCStd
UPPER = os.path.join(CAD, "build", "upper.FCStd")
UPPER_POSE_Z = 50.0          # nozzle above the bed in upper.FCStd (upper_assembly.py, UA["pose_z"])
Z_BED = P["bed_top_z"]
C0 = V(P["cx"], P["cy"], 0)


# ---------------- moving parts ----------------

def effector_profile(step=1.0):
    """[(h0, h1, r)] above the nozzle tip: max radius from the nozzle axis in each height band."""
    d = App.openDocument(EFFECTOR, True)
    shapes = []
    for o in d.Objects:
        if o.TypeId in ("App::Part", "App::Origin", "App::Line", "App::Plane", "PartDesign::Body") or not hasattr(o, "Shape"):
            continue
        try:
            vis = o.Visibility and all(p.Visibility for p in o.InListRecursive if p.TypeId in ("App::Part", "PartDesign::Body"))
        except Exception:
            vis = o.Visibility
        if not vis or o.Shape.isNull() or not o.Shape.Solids:
            continue
        sh = Part.getShape(o, transform=False).copy()
        sh.Placement = o.getGlobalPlacement()
        shapes.append((o.Label, sh))
    noz = [s for n, s in shapes if n == NOZZLE_LABEL][0]       # the nozzle itself (TZ hotend)
    tip_z = noz.BoundBox.ZMin
    ax = V(noz.BoundBox.Center.x, noz.BoundBox.Center.y, tip_z)
    pts = []
    for n, s in shapes:
        verts, _ = s.tessellate(0.2)
        pts += verts
    top = max(p.z for p in pts) - tip_z
    nb = int(math.ceil(top / step))
    rmax = [0.0] * nb
    for p in pts:
        k = min(nb - 1, max(0, int((p.z - tip_z) / step)))
        rmax[k] = max(rmax[k], math.hypot(p.x - ax.x, p.y - ax.y))
    prof = [(k * step, (k + 1) * step, rmax[k]) for k in range(nb)]
    App.closeDocument(d.Name)
    return prof, [n for n, _ in shapes], ax, top


def toolhead_points():
    """[(h above the nozzle tip, x, y from the nozzle axis)] of the toolhead above the effector, real orientation."""
    d = App.openDocument(UPPER, True)
    pts = []
    names = []
    for o in d.getObject("Toolhead").Group:
        if o.TypeId != "Part::Feature" or o.Name == "effector" or "front" in o.Name:
            continue
        names.append(o.Name)
        verts, _ = o.Shape.tessellate(0.3)
        pts += [(p.z - Z_BED - UPPER_POSE_Z, p.x - C0.x, p.y - C0.y) for p in verts]
    App.closeDocument(d.Name)
    pts.sort()
    return pts, names


def _hull(pts):
    """Convex hull of (x, y) tuples, counter-clockwise."""
    pts = sorted(set(pts))

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def tower_xy(i, r):
    a = math.radians(TOWERS[i])
    return C0.x + r * math.cos(a), C0.y + r * math.sin(a)


C_MAX = ENDSTOP + math.sqrt(ARM_L ** 2 - DELTA_R ** 2)       # carriage height (Klipper frame) at the endstops


def carriages(x, y, z):
    """Klipper carriage heights for nozzle (x, y, z) in global xy, z above the bed; None if out of reach."""
    out = []
    for i in range(3):
        tx, ty = tower_xy(i, DELTA_R)
        d2 = (tx - x) ** 2 + (ty - y) ** 2
        if d2 >= ARM_L ** 2:
            return None
        out.append(z + math.sqrt(ARM_L ** 2 - d2))
    return out


def z_max(x, y):
    tx = [tower_xy(i, DELTA_R) for i in range(3)]
    dmin2 = min((a - x) ** 2 + (b - y) ** 2 for a, b in tx)
    return C_MAX - math.sqrt(ARM_L ** 2 - dmin2)


def arms_and_carriages(x, y, z):
    """Solids (global) of the 6 rods and 3 carriages for nozzle at (x, y, z above the bed)."""
    cz = carriages(x, y, z)
    zn = Z_BED + z
    rods, cars = [], []
    for i in range(3):
        a = math.radians(TOWERS[i])
        u = V(math.cos(a), math.sin(a), 0)
        t = V(-u.y, u.x, 0)
        ej = V(x, y, zn + EFF_JOINT_H) + u * EFF_OFFSET
        cj = V(C0.x, C0.y, Z_BED + cz[i] + EFF_JOINT_H) + u * (DELTA_R + EFF_OFFSET)
        for s in (-1, 1):
            # the rod axis as a line: distance - ARM_D / 2 (OCC's distance to a cylinder solid can
            # come back 0 for shapes whose boxes don't even overlap)
            rods.append(Part.makeLine(ej + t * (s * ARM_S / 2), cj + t * (s * ARM_S / 2)))
        w, inw, dp, below, above = CARRIAGE
        b = Part.makeBox(w, inw + dp, below + above, V(-w / 2, -inw, -below))
        b.rotate(V(0, 0, 0), V(0, 0, 1), TOWERS[i] - 90)
        b.translate(cj)
        cars.append(b)
    return rods, cars


# ---------------- enclosure ----------------

def enclosure(kdoc):
    parts = {}
    for d in (90, 210, 330):
        parts["pillar_socket_bottom_%d" % d] = ps.place(ps.build("bottom"), d)
        parts["pillar_socket_top_%d" % d] = ps.place(ps.build("top"), d)
    pieces, brackets = fl.build_all(kdoc)
    parts.update(pieces)
    parts.update(brackets)
    sectors, hub, _ = lid_mod.build_all()
    parts.update(sectors)
    parts["lid_hub"] = hub
    parts.update(dr.build_all())
    parts.update(cs.build_all())
    return parts


def fabric_outside(z0=63.0, z1=680.0):
    big = Part.Face(Part.Wire(Part.makeCircle(600, V(C0.x, C0.y, 0))))
    f = big.cut(outline_face(P["pipe_d"] / 2))
    return f.extrude(V(0, 0, z1 - z0)).translated(V(0, 0, z0))


# ---------------- study ----------------

def main():
    prof, eff_names, ax, eff_top = effector_profile()
    r_eff = max(r for _, _, r in prof[:-1])
    print("REACH effector solids: %s" % ", ".join(eff_names))
    print("REACH effector envelope: %.1f mm tall above the nozzle tip, max radius %.1f mm (nozzle axis at %.1f, %.1f in the model)"
          % (eff_top, r_eff, ax.x, ax.y))
    th, th_names = toolhead_points()
    th_top = th[-1][0]
    print("REACH toolhead (real orientation): %s" % ", ".join(th_names))
    print("REACH toolhead: %.1f..%.1f above the nozzle tip; reaches x %.1f..%.1f, y %.1f..%.1f from the nozzle axis" % (
        th[0][0], th_top, min(q[1] for q in th), max(q[1] for q in th), min(q[2] for q in th), max(q[2] for q in th)))
    print("REACH carriage joints at the endstops: z %.1f; nozzle max z at the centre %.1f above the bed (global %.1f)"
          % (Z_BED + C_MAX + EFF_JOINT_H, ENDSTOP, Z_BED + ENDSTOP))
    for r in (R_PRINT, R_JOG):
        zs = [z_max(C0.x + r * math.cos(math.radians(a)), C0.y + r * math.sin(math.radians(a))) for a in range(0, 360, 2)]
        print("REACH nozzle max height at r %.0f: %.1f-%.1f above the bed" % (r, min(zs), max(zs)))

    kdoc = App.openDocument(KOSSEL, True)
    parts = enclosure(kdoc)
    fab = fabric_outside()
    obst = dict(parts)
    obst["fabric"] = fab

    # 1) effector: per height slice, distance from the reachable disk to every obstacle, minus the
    #    widest part of the effector that can be at that height
    rows = []
    z_top = Z_BED + ENDSTOP + th_top
    hull_cache = {}

    def footprint(h):
        """Offset faces {tag: face at z 0} of the toolhead parts at or below h, moved over the reach disks."""
        k = min(int(h / 4.0), int(th_top / 4.0) + 1)
        if k not in hull_cache:
            sel = [(q[1], q[2]) for q in th if q[0] <= (k + 1) * 4.0]
            faces = None
            if len(sel) >= 3:
                hp = _hull(sel)
                f = Part.Face(Part.makePolygon([V(C0.x + x, C0.y + y) for x, y in hp + [hp[0]]]))
                faces = {tag: f.makeOffset2D(R) for tag, R in (("print", R_PRINT), ("jog", R_JOG))}
            hull_cache[k] = faces
        return hull_cache[k]

    zs = [Z_BED + 0.5 + 2.0 * k for k in range(int((z_top - Z_BED) / 2.0) + 1)]
    for zg in zs:
        h = zg - Z_BED                       # nozzle can be anywhere from the bed up: effector height bands 0..h
        r_here = max([r for h0, h1, r in prof if h0 <= h] or [0.0])
        secs = {}
        for n, s in obst.items():
            bb = s.BoundBox
            if not (bb.ZMin <= zg <= bb.ZMax):
                continue
            ws = s.slice(V(0, 0, 1), zg)
            if ws:
                secs[n] = Part.makeCompound(ws)
        row = {"z": round(zg, 1), "r_eff": round(r_here, 1)}
        for tag, R in (("print", R_PRINT), ("jog", R_JOG)):
            disk = Part.Face(Part.Wire(Part.makeCircle(R, V(C0.x, C0.y, zg))))
            best = (1e9, "-")
            for n, w in secs.items():
                dd = disk.distToShape(w)[0]
                if dd < best[0]:
                    best = (dd, n)
            row[tag] = round(best[0] - r_here, 1) if best[1] != "-" else None
            row[tag + "_by"] = best[1]
        fp = footprint(h)
        for tag in ("print", "jog"):
            best = (1e9, "-")
            if fp:
                f = fp[tag].translated(V(0, 0, zg))
                for n, w in secs.items():
                    dd = f.distToShape(w)[0]
                    if dd < 1e-6 and f.common(w).Length > 0.01:
                        dd = -1.0                       # inside the footprint: contact (depth not measured)
                    if dd < best[0]:
                        best = (dd, n)
            row["th_" + tag] = round(best[0], 1) if best[1] != "-" else None
            row["th_" + tag + "_by"] = best[1]
        rows.append(row)

    print("REACH effector clearance by height (global z; negative = contact if driven there):")
    worst = {"print": (1e9, None), "jog": (1e9, None)}
    last = None
    for row in rows:
        for tag in ("print", "jog"):
            if row[tag] is not None and row[tag] < worst[tag][0]:
                worst[tag] = (row[tag], row)
        key = (row["print_by"], row["jog_by"], round(row["r_eff"]))
        if key != last or row is rows[-1]:
            print("REACH   z %6.1f  eff r %4.1f  print %6s (%s)  jog %6s (%s)" % (
                row["z"], row["r_eff"], row["print"], row["print_by"], row["jog"], row["jog_by"]))
            last = key
    for tag in ("print", "jog"):
        v, row = worst[tag]
        print("REACH WORST effector %-5s %.1f mm at z %.1f against %s" % (tag, v, row["z"], row[tag + "_by"]))
    for tag in ("th_print", "th_jog"):
        cand = [r_ for r_ in rows if r_[tag] is not None]
        if cand:
            row = min(cand, key=lambda r_: r_[tag])
            print("REACH WORST toolhead %-5s %.1f mm at z %.1f against %s (-1 = contact)" % (tag[3:], row[tag], row["z"], row[tag + "_by"]))
            byp = {}
            for r_ in cand:
                g = r_[tag + "_by"]
                byp[g] = min(byp.get(g, 1e9), r_[tag])
            print("REACH   toolhead %s nearest per part: %s" % (tag[3:], ", ".join("%s %.1f" % kv for kv in sorted(byp.items(), key=lambda kv: kv[1])[:8])))

    # 2) arms and carriages: sweep the nozzle over the jog disk at several heights
    near = {}
    worst_arm, worst_car = (1e9, None), (1e9, None)
    names = list(obst.keys())
    comp_bb = {n: obst[n].BoundBox for n in names}
    for r in (0.0, 60.0, R_PRINT, R_JOG):
        for a in range(0, 360, 10 if r else 360):
            x, y = C0.x + r * math.cos(math.radians(a)), C0.y + r * math.sin(math.radians(a))
            zm = z_max(x, y)
            for z in [0.0, 50.0, 100.0, 150.0, 200.0, 250.0, zm]:
                if z > zm or carriages(x, y, z) is None:
                    continue
                rods, cars = arms_and_carriages(x, y, z)
                for kind, sol in [("arm", s) for s in rods] + [("carriage", s) for s in cars]:
                    sb = sol.BoundBox
                    pad = ARM_D / 2 if kind == "arm" else 0.0
                    for n in names:
                        ob = comp_bb[n]
                        if (sb.XMin - 30 > ob.XMax or sb.XMax + 30 < ob.XMin or sb.YMin - 30 > ob.YMax or
                                sb.YMax + 30 < ob.YMin or sb.ZMin - 30 > ob.ZMax or sb.ZMax + 30 < ob.ZMin):
                            continue
                        dd = sol.distToShape(obst[n])[0] - pad
                        if kind == "carriage" and sol.common(obst[n]).Volume > 0.01:
                            dd = -1.0
                        rec = (dd, (n, round(r), a, round(z, 1)))
                        if kind == "arm" and dd < worst_arm[0]:
                            worst_arm = rec
                        if kind == "carriage" and dd < worst_car[0]:
                            worst_car = rec
                        near[n] = min(near.get(n, 1e9), dd)
    for kind, (dd, info) in (("arms", worst_arm), ("carriages", worst_car)):
        if info:
            n, r, a, z = info
            print("REACH WORST %-9s %.1f mm to %s (nozzle at r %d, %d deg, %.0f above the bed)" % (kind, dd, n, r, a, z))
        else:
            print("REACH WORST %-9s nothing within 30 mm" % kind)
    zc = []
    for r in (R_PRINT, R_JOG):
        for a in range(0, 360, 2):
            x, y = C0.x + r * math.cos(math.radians(a)), C0.y + r * math.sin(math.radians(a))
            c = carriages(x, y, 0.0)
            zc.append(min(c) if c else 1e9)          # some r 142 spots opposite a tower are out of arm reach
    print("REACH lowest carriage joint z %.1f (print reach), %.1f (jog reach); carriage bottom %.1f / %.1f; top on the endstop %.1f"
          % (Z_BED + min(zc[:180]) + EFF_JOINT_H, Z_BED + min(zc) + EFF_JOINT_H, Z_BED + min(zc[:180]) + EFF_JOINT_H - CARRIAGE[3],
             Z_BED + min(zc) + EFF_JOINT_H - CARRIAGE[3], Z_BED + C_MAX + EFF_JOINT_H + CARRIAGE[4]))
    groups = {}
    for n, dd in near.items():
        g = n.split("_to_")[0].rstrip("0123456789_")
        for pre in ("lid_sector", "floor_ledge", "clamp_strip", "pillar_clamp", "door_jamb_clip", "door_edge"):
            if n.startswith(pre):
                g = pre
        groups[g] = min(groups.get(g, 1e9), dd)
    print("REACH nearest arm/carriage approach per part: " + ", ".join("%s %.1f" % kv for kv in sorted(groups.items(), key=lambda kv: kv[1])))
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump({"profile": prof, "rows": rows, "near": near}, open(OUT_JSON, "w"), indent=0)
    print("REACH wrote", OUT_JSON)


if not os.environ.get("REACH_NO_MAIN"):
    main()
