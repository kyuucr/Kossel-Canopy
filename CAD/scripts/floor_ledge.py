"""Floor ledge (SPEC.md section 5): closes the chamber floor between the bottom covers and the fabric.

DRAFT for owner review (2026-12-03).

  front_floor_ledge_a_x1, _b_x1   the front pair: as a / b, with magnet pockets in the lip for the door's bottom bar
                      (so only two each of the plain a / b)
  floor_ledge_a_x2,   6 curved plates (a and its mirror b, 3 each, the front pair as above),
  floor_ledge_b_x2 3 mm thick (z 63.15..66.15). Each runs from a tower to a
                      mid-side. Inner edge overlaps the bottom covers' rim by 6 mm and rests on it.
                      Outer edge has a 2.4 x 12 mm upstand lip on the fabric line. The fabric (or
                      the door's bottom edge) hangs outside the lip and is clamped by clip strips
                      (designed later).
  ledge_bracket_x3    one per mid-side: bolts to the outer slot of the top bottom-extrusion
                      (1x M4x10 + drop-in T-nut), runs under the cover and lifts a pad to the
                      ledge underside. 2 M3 heat-set inserts: one per ledge plate meeting there.

Ledge ends at the towers bolt to the ears of the bottom pillar socket (pillar_socket.py): a boss on
each ear passes through the ledge (locates it), and an M3x8 button head + M3 large washer
(DIN 9021, OD 9) clamps it. Fasteners: M3x8 ×12, M3 large washer ×12, M4x10 + T-nut ×3,
M3x5x4 heat-set inserts ×6 (sockets) + ×6 (brackets).

Run headless (writes CAD/build/enclosure_floor_ledge.FCStd, CAD/review/*.stl or STLs/Enclosure/*.stl, prints CHECK lines):
  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD \
      "<project>/CAD/scripts/floor_ledge.py"
"""
import math
import os
import sys

import FreeCAD as App
import Part

os.environ["SOCKET_NO_MAIN"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pillar_socket as ps  # noqa: E402
from enclosure_geom import P, SIX, TOWER_ANGLES, V, pol, outline_face, hull_face, wedge, min_rect, fits, CLAMP, clamp_bosses, clamp_insert_holes, ledge_magnet_bosses, ledge_magnet_pockets, finish, radial_plane  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
KOSSEL = os.path.join(CAD, "kossel.FCStd")
OUT = os.path.join(CAD, "build", "enclosure_floor_ledge.FCStd")
REVIEW = os.path.join(CAD, "review")

LP = {
    "z0": 63.15,                 # ledge underside = top of the front covers / socket ears
    "t": 3.0,
    "overlap": 6.0,              # onto the bottom covers' rim
    "lip_t": 2.4,
    "lip_h": 12.0,               # lip top z 78.15, just under the bed top (78.7)
    "socket_gap": 0.4,           # clearance around the bottom pillar socket
    "tower_gap": 0.5,
    # at each socket ear: a recess from below locates on the ear's boss (8 x 2.5); above it a 2 mm skin
    # (plate + a round pad on top) with an M3 hole, so an M3x8 + standard washer clamps the ledge down
    # onto the ear (owner, 2026-12-04: a washer could not span the old through hole)
    "boss_hole": 8.4, "boss_recess_h": 2.7,
    "pad_d": 12.0, "pad_h": 1.7,
    "m3_hole": 3.4,
    # mid-side bracket, profile in (radial r, z), extruded tangentially
    "ext_face_r": 124.0,         # outer face of the bottom extrusions at the mid-sides
    "slot_z": 50.1,              # top-row extrusion z 40.1..60.1
    "cover_under_z": 60.1,
    "br_w": 40.0,
    "br_tab_t": 4.0,
    "br_tab_z0": 42.0,
    "br_arm_z0": 56.0,
    "br_cover_edge_r": 151.0,    # front/rear covers end at r 150.4 (mid-sides)
    "br_pad_r1": 160.0,
    "br_insert_t": 10.0,         # inserts at +-10 mm from the joint
    "br_insert_r": 155.5,
    "m4_hole": 4.5,
}
MIDS = (150.0, 270.0, 30.0)
NAMES = {90: "back", 150: "rear_left", 210: "front_left", 270: "front", 330: "front_right", 30: "rear_right"}


def existing_floor(kdoc):
    pts = []
    import re
    # by label prefix: the owner renumbers the copies when editing kossel.FCStd (001/002 -> 003/004 on 2026-12-06)
    covers = [o for o in kdoc.Objects if re.match(r"^(Bottom Side Cover|Corner Cover Outlet)\d*$", o.Label)
              and hasattr(o, "Shape") and not o.Shape.isNull() and o.Shape.Volume > 0]
    assert len(covers) == 6, "expected 3 side covers + 3 corner covers in kossel.FCStd, found %s" % [o.Label for o in covers]
    for o in covers:
        s = o.Shape.copy()
        s.Placement = o.getGlobalPlacement()
        pts += [v.Point for v in s.Vertexes]
    return hull_face(pts)


def socket_clearance(deg):
    s = ps.SP
    pc = s["pillar_r"] - s["tower_r"]
    g = LP["socket_gap"]
    R = s["pipe_d"] / 2 + 0.2 + s["ring_wall"] + g
    th = s["tower_half"] + s["clear"] + s["cheek_t"] + g
    yo = s["tower_half"] + s["front_t"] + g
    z0, z1 = 0.0, 200.0
    shp = Part.makeCylinder(R, z1 - z0, V(0, pc, z0))
    shp = shp.fuse(ps._box(-th, th, s["cheek_back"] - g, yo, z0, z1))
    shp = shp.fuse(ps._box(-s["web_w"] / 2 - g, s["web_w"] / 2 + g, yo - 1, pc, z0, z1))
    shp = shp.fuse(ps._box(-s["tower_half"] - LP["tower_gap"], s["tower_half"] + LP["tower_gap"],
                           -s["tower_half"] - LP["tower_gap"], s["tower_half"], z0, z1))
    return ps.place(shp, deg)


def mid_frame(shape, deg):
    """Bracket local frame (x = radial from the centre, y = tangential, z) -> global at angle deg."""
    g = shape.copy()
    g.rotate(V(0, 0, 0), V(0, 0, 1), deg)
    g.translate(V(P["cx"], P["cy"], 0))
    return g


def bracket_local():
    L = LP
    w = L["br_w"]
    r0 = L["ext_face_r"]
    zt = L["cover_under_z"] - 0.1
    tab = ps._box(r0, r0 + L["br_tab_t"], -w / 2, w / 2, L["br_tab_z0"], zt)
    arm = ps._box(r0, L["br_cover_edge_r"], -w / 2, w / 2, L["br_arm_z0"], zt)
    pad = ps._box(L["br_cover_edge_r"], L["br_pad_r1"], -w / 2, w / 2, L["br_arm_z0"], L["z0"])
    b = tab.fuse([arm, pad]).removeSplitter()
    b = b.cut(Part.makeCylinder(L["m4_hole"] / 2, L["br_tab_t"] + 2, V(r0 - 1, 0, L["slot_z"]), V(1, 0, 0)))
    s = ps.SP
    for t in (-L["br_insert_t"], L["br_insert_t"]):
        b = b.cut(Part.makeCylinder(s["insert_d"] / 2, s["insert_depth"] + 0.01,
                                    V(L["br_insert_r"], t, L["z0"] - s["insert_depth"])))
    return b


def bracket_insert_points(deg):
    return [mid_frame(Part.Vertex(V(LP["br_insert_r"], t, LP["z0"])), deg).Point
            for t in (-LP["br_insert_t"], LP["br_insert_t"])]


def build_all(kdoc):
    """Returns ({name: ledge solid (global)}, {name: bracket solid (global)})."""
    L = LP
    pr = P["pipe_d"] / 2
    floor = existing_floor(kdoc)
    plate2d = outline_face(pr).cut(floor.makeOffset2D(-L["overlap"]))
    plate2d.translate(V(0, 0, L["z0"]))
    plate = plate2d.extrude(V(0, 0, L["t"]))
    lip2d = outline_face(pr).cut(outline_face(pr - L["lip_t"]))
    lip2d.translate(V(0, 0, L["z0"] + L["t"]))
    # insert bosses for the fabric clamp strips (clip_strip.py) inside the lip, standing on the plate.
    # The four plain pieces (a / b, cut from the back sector) have them at both ends' arcs; the front arc has
    # none: the door has its bottom bar there, and the front pair are their own parts (owner, 2026-12-18)
    bosses = clamp_bosses(CLAMP["z_bot"], L["lip_t"], z_floor=L["z0"] + L["t"] - 0.01, arcs=(1, 2)).Solids
    # magnets for the door's bottom bar (owner, 2026-12-18): on the front arc only, so the two front pieces are
    # their own parts (front_floor_ledge_a / _b) and the other four stay as approved
    bosses += ledge_magnet_bosses(L["lip_t"], L["z0"] + L["t"] - 0.01, L["z0"] + L["t"] + L["lip_h"] - 0.15, arcs=(0,)).Solids
    ztop = L["z0"] + L["t"]
    keep = outline_face(pr)
    keep.translate(V(0, 0, ztop - 1))
    keep = keep.extrude(V(0, 0, 10))
    pads = [Part.makeCylinder(L["pad_d"] / 2, L["pad_h"], V(p.x, p.y, ztop - 0.01)).common(keep)
            for deg in TOWER_ANGLES for p in [ps.place(Part.Vertex(q), deg).Point for q in ps.ledge_ear_points()]]
    ledge = plate.fuse([lip2d.extrude(V(0, 0, L["lip_h"]))] + bosses + pads).removeSplitter()
    ledge = ledge.cut(clamp_insert_holes(CLAMP["z_bot"], apex_up=1, arcs=(1, 2)))
    ledge = ledge.cut(ledge_magnet_pockets(arcs=(0,)))
    for deg in TOWER_ANGLES:
        ledge = ledge.cut(socket_clearance(deg))
        for p in [ps.place(Part.Vertex(q), deg).Point for q in ps.ledge_ear_points()]:
            zr = L["z0"] + L["boss_recess_h"]
            ledge = ledge.cut(Part.makeCylinder(L["boss_hole"] / 2, zr - L["z0"] + 1, V(p.x, p.y, L["z0"] - 1)))
            ledge = ledge.cut(Part.makeCylinder(L["m3_hole"] / 2, 50, V(p.x, p.y, L["z0"] - 10)))
            # stepped bridge over the recess (prints underside down): a slot as wide as the screw hole
            # across the recess, then a square, 0.2 mm each
            m, rb = L["m3_hole"], L["boss_hole"] / 2
            ledge = ledge.cut(Part.makeBox(2 * rb, m, 0.21, V(p.x - rb, p.y - m / 2, zr - 0.01)))
            ledge = ledge.cut(Part.makeBox(m, m, 0.21, V(p.x - m / 2, p.y - m / 2, zr + 0.19)))
    for deg in MIDS:
        for p in bracket_insert_points(deg):
            ledge = ledge.cut(Part.makeCylinder(L["m3_hole"] / 2, 50, V(p.x, p.y, L["z0"] - 10)))
    # cut one sector (back tower -> rear-left mid-side), then copy it: the pieces are exactly
    # symmetric, so there are only two printed parts (a, and its mirror b), 3 of each
    c0 = V(P["cx"], P["cy"])
    a_piece = ledge.common(wedge(c0, 90, 150)).removeSplitter()
    a_piece = finish(a_piece, V(0, 0, 1), avoid=[radial_plane(c0, 90), radial_plane(c0, 150)], label="floor_ledge_a")
    b_piece = a_piece.mirror(c0, V(1, 0, 0))                     # 30 -> 90
    pieces = {}
    for rot in (0, 120, 240):
        for kind, src, a0 in (("a", a_piece, 90), ("b", b_piece, 30)):
            g = src.copy()
            g.rotate(c0, V(0, 0, 1), rot)
            f, t = (a0 + rot) % 360, (a0 + 60 + rot) % 360
            pieces["floor_ledge_%s_%s_to_%s" % (kind, NAMES[int(f)], NAMES[int(t)])] = g
    fa = ledge.common(wedge(c0, 210, 270)).removeSplitter()      # the front pair, with the magnet pockets
    fa = finish(fa, V(0, 0, 1), avoid=[radial_plane(c0, 210), radial_plane(c0, 270)], label="front_floor_ledge_a")
    pieces["floor_ledge_a_front_left_to_front"] = fa
    pieces["floor_ledge_b_front_to_front_right"] = fa.mirror(c0, V(1, 0, 0))
    brackets = {"ledge_bracket_%s" % NAMES[int(d)]: mid_frame(bracket_local(), d) for d in MIDS}
    return pieces, brackets


def _export(shape, path):
    from enclosure_geom import stl_path
    path = stl_path(path)                 # approved parts go to STLs/Enclosure, the rest stay in CAD/review
    import MeshPart
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    m.write(path)


def flat_for_print(shape):
    """Lay a ledge piece flat (underside on the bed), rotated to its smallest rectangle."""
    best = None
    for deg in range(0, 180, 2):
        s = shape.copy()
        s.rotate(V(0, 0, 0), V(0, 0, 1), deg)
        bb = s.BoundBox
        if best is None or bb.XLength * bb.YLength < best[0]:
            best = (bb.XLength * bb.YLength, deg)
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(0, 0, 1), best[1])
    bb = s.BoundBox
    s.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    if s.BoundBox.YLength > s.BoundBox.XLength:
        s.rotate(V(0, 0, 0), V(0, 0, 1), 90)
    return s


def main():
    kdoc = App.openDocument(KOSSEL, True)
    if App.listDocuments().get("enclosure_floor_ledge"):
        App.closeDocument("enclosure_floor_ledge")
    doc = App.newDocument("enclosure_floor_ledge")

    def add(name, shape, color):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        o.addProperty("App::PropertyString", "ViewColor", "Concept").ViewColor = color
        return o

    pieces, brackets = build_all(kdoc)
    sockets = [ps.place(ps.build("bottom"), d) for d in TOWER_ANGLES]

    # references (global placement applied)
    refs = {}
    for c in kdoc.getObject("Part001").Group:
        sh = Part.getShape(c, transform=False).copy()
        sh.Placement = c.getGlobalPlacement()
        refs[c.Label] = sh
    tower0 = kdoc.getObjectsByLabel("2020 x 680 Base001")[0].Shape
    towers = []
    for rot in (0, 120, 240):
        t = tower0.copy()
        t.rotate(V(P["cx"], P["cy"]), V(0, 0, 1), rot)
        towers.append(t)
    refs["Towers"] = Part.makeCompound(towers)
    bedmounts = []
    for lab in ("Corner Bed Mount C", "Corner Bed Mount A", "Corner Bed Mount B"):
        for o in kdoc.getObjectsByLabel(lab):
            sh = Part.getShape(o, transform=False).copy()
            sh.Placement = o.getGlobalPlacement()
            if not sh.isNull():
                bedmounts.append(sh)
    if bedmounts:
        refs["Corner Bed Mounts"] = Part.makeCompound(bedmounts)

    for n, sh in list(pieces.items()) + list(brackets.items()):
        r = min_rect(sh)
        hits = []
        for rn, rs in refs.items():
            if rs.isNull() or not sh.BoundBox.intersect(rs.BoundBox):
                continue
            v = sh.common(rs).Volume
            if v > 0.01:
                hits.append("%s %.1f mm3" % (rn, v))
        for i, so in enumerate(sockets):
            v = sh.common(so).Volume
            if v > 0.01:
                hits.append("socket %d %.1f mm3" % (i, v))
        print("CHECK %-38s valid %s solids %d  print %4.0f x %4.0f mm %s  ~%.0f g  overlaps: %s" % (
            n, sh.isValid(), len(sh.Solids), r[0], r[1], fits(r) or "TOO BIG", sh.Volume / 1000 * 1.27 * 0.7,
            ", ".join(hits) or "none"))

    print("CHECK whole ledge is below the bed top (lip top z %.2f < %.1f): the effector cannot reach it" % (
        LP["z0"] + LP["t"] + LP["lip_h"], P["bed_top_z"]))
    print("CHECK lip inner face at the mid-sides: r %.1f (printing keep-out r %.1f)" % (
        P["orca_r"] + P["eff_r"] + P["wall_margin"] - LP["lip_t"], P["orca_r"] + P["eff_r"]))
    # pieces and brackets in place, plus context
    for n, sh in pieces.items():
        add(n, sh, "#ef6c00,0")
    for n, sh in brackets.items():
        add(n, sh, "#ffb74d,0")
    for i, so in enumerate(sockets):
        add("PillarSocket_bottom_%s" % "CAB"[i], so, "#ef6c00,30")
    add("ref_Bottom_section", Part.makeCompound([refs[k] for k in refs if k not in ("Towers",)]), "#90a4ae,60")
    add("ref_Towers_lower", refs["Towers"].common(Part.makeBox(1000, 1000, 150, V(-500, -500, 0))), "#37474f,50")
    doc.recompute()
    doc.saveAs(OUT)
    os.makedirs(REVIEW, exist_ok=True)
    _export(flat_for_print(pieces["floor_ledge_a_back_to_rear_left"]), os.path.join(REVIEW, "floor_ledge_a_x2.stl"))
    _export(flat_for_print(pieces["floor_ledge_b_rear_right_to_back"]), os.path.join(REVIEW, "floor_ledge_b_x2.stl"))
    # front pair with the magnet pockets, so two each of the plain a / b
    _export(flat_for_print(pieces["floor_ledge_a_front_left_to_front"]), os.path.join(REVIEW, "front_floor_ledge_a_x1.stl"))
    _export(flat_for_print(pieces["floor_ledge_b_front_to_front_right"]), os.path.join(REVIEW, "front_floor_ledge_b_x1.stl"))
    b = bracket_local()
    b.rotate(V(0, 0, 0), V(1, 0, 0), 90)      # profile face down on the bed
    b.translate(V(-b.BoundBox.Center.x, -b.BoundBox.Center.y, -b.BoundBox.ZMin))
    _export(b, os.path.join(REVIEW, "ledge_bracket_x3.stl"))
    print("CHECK saved", OUT, "and STLs in", REVIEW)


if not os.environ.get("LEDGE_NO_MAIN"):
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
