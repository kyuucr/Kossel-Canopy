"""Fabric clamp strips (SPEC.md section 5.9): clamp the fabric's top and bottom edges, and the side
walls' ends at the front pipes.

DRAFT for owner review (2026-12-04).

  clamp_strip_x10       curved strip, 178 mm along the fabric line, 10 x 3 mm section, from the middle
                        of an arc to 26 mm short of the pipe. The fabric is clamped between the strip
                        and the outer face of the lid skirt (z 665) or the floor-ledge lip (z 72.5) by
                        4 M3x8 button heads into M3x5x4 heat-set inserts in bosses on the inside of the
                        skirt / lip (lid.py, floor_ledge.py; enclosure_geom.CLAMP). Two V ridges on the
                        strip pinch the fabric. Holes punched in the fabric (hot nail), as for the door.
                        One part fits every place: 6 on the skirt (both sides and the door's top edge),
                        4 on the lip (the sides; the door has its bottom bar there). Prints standing,
                        as installed: no overhangs beyond 45 deg.
                        Replaced the snap-on bead clips (owner, 2026-12-04): their lips had to bend
                        0.35 mm over ~3 mm, 7-13 % strain, and ABS takes 2-3 %, so they could not snap on.
  pillar_clamp_x6       C-clamp, 25 mm tall, 3 per front pipe between the door's jamb clips. It
                        snaps over the pipe with the side wall's end wrapped round it, from the
                        door side. The fabric's end then runs on under the door's edge bars.

The rear pipe needs nothing: the side + back band runs round it in one piece.

Run headless (writes CAD/build/enclosure_clip_strips.FCStd, CAD/review/*.stl or STLs/Enclosure/*.stl, prints CHECK lines):
  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD \
      "<project>/CAD/scripts/clip_strip.py"
It READS CAD/kossel.FCStd and never saves it. enclosure_skeleton.py imports build_all().
"""
import math
import os
import sys

import FreeCAD as App
import Part

os.environ["SOCKET_NO_MAIN"] = "1"
os.environ["LEDGE_NO_MAIN"] = "1"
os.environ["LID_NO_MAIN"] = "1"
os.environ["DOOR_NO_MAIN"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pillar_socket as ps  # noqa: E402
import door as dr  # noqa: E402
from enclosure_geom import (P, V, CLAMP, prof_face, revolve_prof, front_arc_frame, arc_span_deg,  # noqa: E402
                            clamp_screw_angles, min_rect, fits, finish, x_plane)

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
KOSSEL = os.path.join(CAD, "kossel.FCStd")
OUT = os.path.join(CAD, "build", "enclosure_clip_strips.FCStd")
REVIEW = os.path.join(CAD, "review")

PR = P["pipe_d"] / 2
CS = {
    "fab": 0.3,                  # tent fabric (owner)
    "clear": 0.15,               # owner's snug fit, per side
    # pillar clamp
    "pc_h": 25.0,
    "pc_wall": 2.5,
    "pc_open_deg": 110.0,        # opening, centred on the door direction
}

AC, AR = front_arc_frame()
RF = AR + PR


def strip_profile():
    """(n, t) face of the clamp strip: a 3 x 10 bar off the fabric, with two 45 deg V ridges facing it."""
    C = CLAMP
    n0, n1 = C["strip_n0"], C["strip_n0"] + C["strip_t"]
    h = C["strip_h"] / 2
    rh = C["ridge_h"]
    pts = [(n1, -h), (n1, h), (n0, h)]
    for tz in (C["ridge_tz"], -C["ridge_tz"]):
        pts += [(n0, tz + rh), (n0 - rh, tz), (n0, tz - rh)]
    pts += [(n0, -h)]
    return prof_face(pts)


def strip_right_half(z):
    return finish(_strip_right_half_raw(z), V(0, 0, 1), avoid=[x_plane(P["cx"])], label="clamp_strip_%.1f" % z)


def _strip_right_half_raw(z):
    """Strip from the front arc's middle to near the front-right pipe, at height z, with its screw holes."""
    a_lo, a_hi, mid = arc_span_deg(AC)
    c = V(P["cx"] + P["pillar_r"] * math.cos(math.radians(330)), P["cy"] + P["pillar_r"] * math.sin(math.radians(330)))
    a_pipe = math.degrees(math.atan2(c.y - AC.y, c.x - AC.x))
    end = a_pipe - math.copysign(math.degrees(CLAMP["end_s"] / RF), a_pipe - mid)
    a0, a1 = sorted((mid, end))
    s = revolve_prof(strip_profile(), AC, RF, z, a0 + 0.02, a1)   # 0.02 deg: the two halves don't touch
    for a in clamp_screw_angles(AC, RF):
        if a0 < a < a1:
            u = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
            p = V(AC.x, AC.y, z) + u * (RF - 2)
            # pill-shaped slot along the strip (owner, 2026-12-06: with the fabric in between the round holes
            # were slightly off the inserts)
            tv = V(-u.y, u.x, 0) * (CLAMP["hole_slot"] / 2)
            ln = CLAMP["strip_n0"] + CLAMP["strip_t"] + 4
            ends = [Part.makeCylinder(CLAMP["hole"] / 2, ln, p + tv * sg, u) for sg in (-1, 1)]
            s = s.cut(ends[0].fuse(ends[1]).fuse(Part.makeLine(p - tv, p + tv).extrude(u * ln).extrude(
                V(0, 0, CLAMP["hole"])).translated(V(0, 0, -CLAMP["hole"] / 2))))
    return s


def place_arcs(right_half, arcs):
    """right_half on the front arc -> both halves on each arc in arcs (0 = front, 1 = rear-right, 2 = rear-left)."""
    cm = V(P["cx"], P["cy"], 0)
    left = right_half.mirror(cm, V(1, 0, 0))
    out = []
    for k in arcs:
        for h in (left, right_half):
            g = h.copy()
            g.rotate(cm, V(0, 0, 1), 120 * k)
            out.append(g)
    return out


def pillar_clamp(zc):
    # the bore's edges stay sharp: rounding them would widen the snap opening you tested
    bore = Part.makeCylinder(P["pipe_d"] / 2 + CS["fab"] + CS["clear"], 400, V(0, 0, zc - 200)).Faces[0]
    return finish(_pillar_clamp_raw(zc), V(0, 0, 1), avoid=[bore], label="pillar_clamp")


def _pillar_clamp_raw(zc):
    """Local pillar frame (door.py): X along the door line, Y outward. Bore = pipe + fabric + clearance."""
    bore = P["pipe_d"] / 2 + CS["fab"] + CS["clear"]
    ro = bore + CS["pc_wall"]
    z0 = zc - CS["pc_h"] / 2
    c = Part.makeCylinder(ro, CS["pc_h"], V(0, 0, z0)).cut(Part.makeCylinder(bore, CS["pc_h"] + 2, V(0, 0, z0 - 1)))
    half = math.radians(CS["pc_open_deg"] / 2)
    L = ro + 2
    wedge = Part.Face(Part.makePolygon([V(0, 0, z0 - 1), V(L * 2 * math.cos(half), L * 2 * math.sin(half), z0 - 1),
                                        V(L * 2, 0, z0 - 1), V(L * 2 * math.cos(half), -L * 2 * math.sin(half), z0 - 1),
                                        V(0, 0, z0 - 1)])).extrude(V(0, 0, CS["pc_h"] + 2))
    c = c.cut(wedge)
    return c.removeSplitter()


def clamp_heights():
    s = dr.SEGS
    clips = [(a + b) / 2 for a, b in s]
    return [(clips[k] + clips[k + 1]) / 2 for k in range(3)]


def build_all():
    """Returns {name: solid (global)}."""
    parts = {}
    arcname = {0: "front", 1: "rear_right", 2: "rear_left"}
    for where, z, arcs in (("top", CLAMP["z_top"], (0, 1, 2)), ("bottom", CLAMP["z_bot"], (1, 2))):
        for i, sh in enumerate(place_arcs(strip_right_half(z), arcs)):
            parts["clamp_strip_%s_%s_%s" % (where, arcname[arcs[i // 2]], "ab"[i % 2])] = sh
    for deg, side in ((210, "left"), (330, "right")):
        for k, zc in enumerate(clamp_heights()):
            parts["pillar_clamp_%s_%d" % (side, k + 1)] = dr.to_pillar(pillar_clamp(zc), deg)
    return parts


def _export(shape, path):
    from enclosure_geom import stl_path
    path = stl_path(path)                 # approved parts go to STLs/Enclosure, the rest stay in CAD/review
    import MeshPart
    # 0.0005: at 0.02 OCC meshes the long arcs in 6 mm chords and the 0.8 mm top fillet (a thin torus) comes out as
    # sawtooth facets up to 0.2 mm off; the fine edge tolerance brings it to < 0.02 mm (23k facets for a strip)
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.0005, AngularDeflection=0.1, Relative=False)
    m.write(path)


def _on_bed(s):
    bb = s.BoundBox
    s.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    return s


def print_parts():
    out = {}
    s = strip_right_half(0.0)          # standing as installed: arc flat on the bed, 10 mm tall
    out["clamp_strip_x10"] = _on_bed(s)
    out["pillar_clamp_x6"] = _on_bed(pillar_clamp(0.0))
    return out


def main():
    kdoc = App.openDocument(KOSSEL, True)
    if App.listDocuments().get("enclosure_clip_strips"):
        App.closeDocument("enclosure_clip_strips")
    doc = App.newDocument("enclosure_clip_strips")

    def add(name, shape, color):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        o.addProperty("App::PropertyString", "ViewColor", "Concept").ViewColor = color
        return o

    parts = build_all()
    refs = dr.references(kdoc)
    door = dr.build_all()
    refs["door parts"] = Part.makeCompound(list(door.values()))
    for n, sh in parts.items():
        hits = []
        for rn, rs in refs.items():
            if rs.isNull() or not sh.BoundBox.intersect(rs.BoundBox):
                continue
            v = sh.common(rs).Volume
            if v > 0.01:
                hits.append("%s %.1f mm3" % (rn, v))
        for m, other in parts.items():
            if m < n and sh.BoundBox.intersect(other.BoundBox) and sh.common(other).Volume > 0.01:
                hits.append(m)
        print("CHECK %-34s valid %s solids %d  ~%.1f g  overlaps: %s" % (
            n, sh.isValid(), len(sh.Solids), sh.Volume / 1000 * 1.27 * 0.7, ", ".join(hits) or "none"))
    for n, sh in print_parts().items():
        r = min_rect(sh)
        print("CHECK print %-22s %4.0f x %4.0f x %4.0f mm %s  ~%.1f g" % (
            n, r[0], r[1], sh.BoundBox.ZLength, fits(r) or "TOO BIG", sh.Volume / 1000 * 1.27 * 0.7))
    tops = Part.makeCompound([s for k, s in parts.items() if "top" in k])
    bots = Part.makeCompound([s for k, s in parts.items() if "bottom" in k])
    print("CHECK top strips: z %.2f-%.2f (skirt z 650-680, lid plate from 680); <-> lid %.2f mm; <-> top sockets %.1f; <-> door edge bars %.1f mm" % (
        tops.BoundBox.ZMin, tops.BoundBox.ZMax, tops.distToShape(refs["lid"])[0], tops.distToShape(refs["top sockets"])[0],
        tops.distToShape(refs["door parts"])[0]))
    print("CHECK bottom strips: z %.2f-%.2f; <-> floor ledge %.2f mm; <-> bottom sockets %.1f; <-> bottom section %.1f mm" % (
        bots.BoundBox.ZMin, bots.BoundBox.ZMax, bots.distToShape(refs["floor ledge"])[0],
        bots.distToShape(refs["bottom sockets"])[0], bots.distToShape(refs["bottom section"])[0]))
    # every strip hole must line up with an insert hole in the lid / ledge
    import enclosure_geom as eg
    for where, z, ref, arcs in (("top", CLAMP["z_top"], refs["lid"], (0, 1, 2)), ("bottom", CLAMP["z_bot"], refs["floor ledge"], (1, 2))):
        pins = eg._rot_arcs([Part.makeCylinder(0.5, 2.0, V(AC.x, AC.y, z) + V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0) * (RF - 3.0),
                                               V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
                             for a in clamp_screw_angles(AC, RF)], arcs)
        hit = sum(1 for p in pins.Solids if p.common(ref).Volume > 1e-6)
        print("CHECK %s: %d screw axes, %d hit solid plastic in the insert hole (want 0: the holes are there)" % (where, len(pins.Solids), hit))
    cl = Part.makeCompound([s for k, s in parts.items() if k.startswith("pillar_clamp")])
    print("CHECK pillar clamps at z %s: <-> pipe %.2f (fabric %.1f + %.2f); <-> jamb clips %.1f; <-> door edge bars %.1f; <-> towers %.1f mm" % (
        ", ".join("%.0f" % z for z in clamp_heights()), cl.distToShape(refs["pipes"])[0], CS["fab"], CS["clear"],
        cl.distToShape(Part.makeCompound([s for k, s in door.items() if "jamb" in k]))[0],
        cl.distToShape(Part.makeCompound([s for k, s in door.items() if "edge" in k]))[0],
        cl.distToShape(refs["towers"])[0]))
    a_lo, a_hi, mid = arc_span_deg(AC)
    half = RF * math.radians(abs(a_hi - mid))
    print("CHECK each strip %.0f mm; per arc the 2 strips clamp %.0f of %.0f mm; screws at %s mm from the arc middle" % (
        half - CLAMP["end_s"], 2 * (half - CLAMP["end_s"]), 2 * half, ", ".join("%.0f" % x for x in CLAMP["screw_s"])))
    n0 = CLAMP["strip_n0"] - CLAMP["ridge_h"]
    print("CHECK clamp: fabric %.1f; ridge tips %.1f off the wall (squeeze %.1f), flat face %.1f off; M3x8 from the head face: %.1f into the insert hole (depth %.1f)" % (
        CS["fab"], n0, CS["fab"] - n0, CLAMP["strip_n0"], 8 - CLAMP["strip_n0"] - CLAMP["strip_t"], CLAMP["insert_depth"]))

    for n, sh in parts.items():
        add(n, sh, "#8d6e63,0")
    add("ref_Lid", refs["lid"], "#ffb74d,50")
    add("ref_Floor_ledge", refs["floor ledge"], "#ef6c00,40")
    add("ref_Door", refs["door parts"], "#ef6c00,30")
    add("ref_Pipes", refs["pipes"], "#6a1b9a,40")
    add("ref_Sockets", Part.makeCompound([refs["top sockets"], refs["bottom sockets"]]), "#ef6c00,30")
    doc.recompute()
    doc.saveAs(OUT)
    os.makedirs(REVIEW, exist_ok=True)
    for n, sh in print_parts().items():
        _export(sh, os.path.join(REVIEW, n + ".stl"))
    print("CHECK saved", OUT, "and STLs in", REVIEW)


if not os.environ.get("CLIP_NO_MAIN"):
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
