"""Lid and top skirt (SPEC.md section 5): closes the top of the chamber and holds the fabric's top edge.

DRAFT for owner review (2026-12-03).

  lid_sector_a_x3,   6 sectors (a and its mirror b, 3 each), split at the tower and mid-side
  lid_sector_b_x3    directions like the floor ledge. Each is a 4 mm plate (z 680..684) resting
                     on the top frame, the top corners and the tower tops, with three things
                     hanging under it, all printed in one piece (top face down, no supports):
                       - the TOP SKIRT: a 2.4 mm wall, 30 mm deep, along the outer edge. Its
                         outer face is the fabric's inner face (same as the floor-ledge lip). The
                         fabric hangs outside it and is clipped there (clip strips come later).
                         The plate overhangs the fabric by 4 mm, a drip edge over the clip.
                       - JOINT RIBS, 3 x 12 mm, along both radial edges. Neighbouring sectors are
                         bolted rib to rib (M3x12 + nyloc), so the six sectors and the hub become
                         one stiff ring. Ribs stop clear of the top extrusions and the corners.
                       - a boss with an M3 heat-set insert for the hub screw.
                     A Ø10 through hole over each tower's inner face clears the head of the
                     corner's belt-tension screw (top_corner.py), which stands above z 680.
                     Fixing to the printer: 2x M4x10 countersunk (DIN 7991) per sector through the
                     plate into drop-in T-nuts in the TOP slot of the top-frame extrusion under it.
                     The heads sit flush, so the cage can stand anywhere on the lid. 6 more plain
                     M4 holes under the cage posts (cage.py) take the cage's screws into the same slots.
  lid_hub_x1         Ring Ø150 / Ø50 on top of the sector tips, 6x M3x8 into the sector inserts.
                     The Ø50 hole is the umbilical / PTFE pass-through; 3 Ø3.4 holes take a
                     gland or brush plate later (designed with the toolhead).

The pipe pillars are now 616 mm (z 63..679), 1 mm under the lid: the lid stops them lifting.
To take a pipe out: unbolt the two sectors over it from each other, lift them, lift the pipe.

Run headless (writes CAD/build/enclosure_lid.FCStd, CAD/review/*.stl or STLs/Enclosure/*.stl, prints CHECK lines):
  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD \
      "<project>/CAD/scripts/lid.py"
It READS CAD/kossel.FCStd and never saves it. enclosure_skeleton.py imports build_all().
"""
import math
import os
import sys

import FreeCAD as App
import Part

os.environ["SOCKET_NO_MAIN"] = "1"
os.environ["LEDGE_NO_MAIN"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pillar_socket as ps  # noqa: E402
os.environ["TC_NO_MAIN"] = "1"
import top_corner as tc  # noqa: E402
import floor_ledge as fl  # noqa: E402
from enclosure_geom import P, SIX, TOWER_ANGLES, V, pol, outline_face, wedge, min_rect, fits, CLAMP, clamp_bosses, clamp_insert_holes, finish, radial_plane  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
KOSSEL = os.path.join(CAD, "kossel.FCStd")
OUT = os.path.join(CAD, "build", "enclosure_lid.FCStd")
REVIEW = os.path.join(CAD, "review")

LD = {
    "z0": P["lid_z0"],           # 680: tops of towers, top corners and top frame
    "t": P["lid_t"],             # 4
    "overhang": 3.0,             # plate edge 3 mm outside the fabric's outer face
    "skirt_t": fl.LP["lip_t"],   # 2.4, same profile as the floor-ledge lip (one clip strip for both)
    "skirt_h": P["top_skirt_h"], # 30 -> skirt bottom z 650
    "joint_gap": 0.15,           # each side of a joint line
    "rib_t": 3.0,
    "rib_h": 12.0,               # ribs z 668..680 (carriages stop at the endstops, ~z 648)
    "hub_open_r": 60.0,          # sector tips end here
    "hub_r": 75.0,
    "hub_hole_r": P["hub_r"],    # 25: pass-through
    "hub_t": 3.0,
    "hub_screw_r": 67.5,
    "hub_boss_d": 8.0,
    "gland_r": 35.0,
    # top-frame extrusion under each sector: slot centreline at 113.9 from the centre
    "ext_n": 113.9,
    "ext_in": 103.9 - 0.5,       # rib clearance either side of the extrusion (20 wide)
    "ext_out": 123.9 + 0.5,
    "m4_t": (20.0, 80.0),        # screw positions along the extrusion from its middle
    "m4_hole": 4.5,
    "m4_csk_d": 8.6,             # DIN 7991 M4 head 8.0 + clearance
    # rib bolts (M3x12 + nyloc), radius from the centre
    "bolt_tower": (85.0, 115.0),
    "bolt_mid": (82.0, 145.0),
    "rib_tower_r1": 125.0,       # tower-direction rib ends 8 mm before the top corner (r 133)
    "m3_hole": 3.4,
    "cage_post_r": 113.9 / math.cos(math.radians(30)),   # 131.5: cage post screws (cage.py), on the slot under each hex vertex
    "gap": 0.5,                  # clearance to the top sockets, pipes and corners
}
NAMES = fl.NAMES
MIDS = fl.MIDS


def radial_box(theta, r0, r1, s0, s1, z0, z1):
    """Box in the frame of the radial line at angle theta (x radial from the centre, y = side offset)."""
    b = Part.makeBox(r1 - r0, s1 - s0, z1 - z0, V(r0, s0, z0))
    b.rotate(V(0, 0, 0), V(0, 0, 1), theta)
    b.translate(V(P["cx"], P["cy"], 0))
    return b


def ext_point(m, t, z):
    """Point on the top-frame extrusion with mid-side normal m (deg), t mm along it from its middle."""
    a = math.radians(m)
    n = V(math.cos(a), math.sin(a), 0)
    tv = V(-math.sin(a), math.cos(a), 0)
    return V(P["cx"], P["cy"], z) + n * LD["ext_n"] + tv * t


def top_socket_clearance(deg):
    """Vertical prism around the top pillar socket, pipe and tower, below the lid (local tower frame)."""
    s = ps.SP
    pc = s["pillar_r"] - s["tower_r"]
    g = LD["gap"]
    R = s["pipe_d"] / 2 + 0.2 + s["ring_wall"] + g
    th = s["tower_half"] + s["clear"] + s["top_cheek_t"] + g
    yo = s["tower_half"] + s["front_t"] + g
    z0, z1 = 550.0, LD["z0"] - 0.01
    shp = Part.makeCylinder(R, z1 - z0, V(0, pc, z0))
    shp = shp.fuse(ps._box(-th, th, s["cheek_back"] - g, yo, z0, z1))
    shp = shp.fuse(ps._box(-s["web_w"] / 2 - g, s["web_w"] / 2 + g, yo - 1, pc, z0, z1))
    return ps.place(shp, deg)


def corner_clearance(corner):
    """Vertical prism of the top corner's outline (+gap), below the lid."""
    ws = corner.slice(V(0, 0, 1), 670.0)
    outer = max(ws, key=lambda w: Part.Face(w).Area)
    f = Part.Face(outer).makeOffset2D(LD["gap"])
    f.translate(V(0, 0, 600.0 - f.BoundBox.ZMin))
    return f.extrude(V(0, 0, LD["z0"] - 0.01 - 600.0))


def build_all():
    """Returns ({name: lid sector solid (global)}, hub solid (global), info dict)."""
    L = LD
    pr = P["pipe_d"] / 2
    c0 = V(P["cx"], P["cy"])
    z0, z1 = L["z0"], L["z0"] + L["t"]
    corners = [ps.place(ps.angle_small(), d) for d in TOWER_ANGLES]

    # plate
    plate2d = outline_face(pr + P["fabric_t"] + L["overhang"]).cut(
        Part.Face(Part.Wire(Part.makeCircle(L["hub_open_r"], V(P["cx"], P["cy"], 0)))))
    plate2d.translate(V(0, 0, z0))
    lid = plate2d.extrude(V(0, 0, L["t"]))

    # skirt (outer face = fabric inner face)
    sk2d = outline_face(pr).cut(outline_face(pr - L["skirt_t"]))
    sk2d.translate(V(0, 0, z0 - L["skirt_h"]))
    skirt = sk2d.extrude(V(0, 0, L["skirt_h"]))
    # insert bosses for the fabric clamp strips (clip_strip.py), inside the skirt; 45 deg top face,
    # because the lid prints upside down
    skirt = skirt.fuse(clamp_bosses(CLAMP["z_top"], L["skirt_t"], chamfer_up=True).Solids)

    # joint ribs, one each side of every joint line
    gp, rt, rz0 = L["joint_gap"], L["rib_t"], z0 - L["rib_h"]
    skirt_in_mid = P["orca_r"] + P["eff_r"] + P["wall_margin"] - L["skirt_t"]   # 162.2 at the mid-sides
    ribs = []
    for th in SIX:
        if th in TOWER_ANGLES:
            spans = [(L["hub_open_r"], L["rib_tower_r1"])]
        else:
            spans = [(L["hub_open_r"], L["ext_in"]), (L["ext_out"], skirt_in_mid + 0.5)]
        for r0, r1 in spans:
            for side in (1, -1):
                s0, s1 = (gp, gp + rt) if side > 0 else (-gp - rt, -gp)
                ribs.append(radial_box(th, r0, r1, s0, s1, rz0, z0 + 0.01))
    # hub-screw bosses on each sector's bisector
    bosses = []
    for th in SIX:
        p = pol(L["hub_screw_r"], th + 30, rz0 + 6)
        bosses.append(Part.makeCylinder(L["hub_boss_d"] / 2, z0 - (rz0 + 6) + 0.01, p))
    lid = lid.fuse([skirt] + ribs + bosses).removeSplitter()

    # clearances below the lid: top sockets + pipes, top corners
    for d, cor in zip(TOWER_ANGLES, corners):
        lid = lid.cut(top_socket_clearance(d))
        lid = lid.cut(corner_clearance(cor))
        lid = lid.cut(tc.head_clearance(d, z0, L["t"] + 1)[0])   # belt-tension screw head: through hole
    lid = lid.cut(clamp_insert_holes(CLAMP["z_top"], apex_up=-1))   # teardrop apex = print up
    # joint gaps
    for th in SIX:
        lid = lid.cut(radial_box(th, 0, 400, -gp, gp, z0 - 100, z1 + 10))
    # holes: hub inserts, M4 countersunk into the frame, rib bolts
    s = ps.SP
    for th in SIX:
        p = pol(L["hub_screw_r"], th + 30, z1 - s["insert_depth"])
        lid = lid.cut(Part.makeCylinder(s["insert_d"] / 2, s["insert_depth"] + 0.01, p))
    m4pts = []
    for m in MIDS:
        for t in L["m4_t"]:
            for sg in (1, -1):
                p = ext_point(m, sg * t, z0 - 1)
                m4pts.append(p)
                lid = lid.cut(Part.makeCylinder(L["m4_hole"] / 2, L["t"] + 2, p))
                hd = (L["m4_csk_d"] - L["m4_hole"]) / 2               # 90 deg countersink
                lid = lid.cut(Part.makeCone(L["m4_hole"] / 2, L["m4_csk_d"] / 2 + 0.01, hd + 0.01,
                                            V(p.x, p.y, z1 - hd)))
    for k in range(6):   # cage posts: plain M4 clearance, the screw comes down through the post foot
        p = pol(L["cage_post_r"], 60 * k, z0 - 1)
        m4pts.append(p)
        lid = lid.cut(Part.makeCylinder(L["m4_hole"] / 2, L["t"] + 2, p))
    for th in SIX:
        a = math.radians(th)
        nrm = V(-math.sin(a), math.cos(a), 0)
        for r in (L["bolt_tower"] if th in TOWER_ANGLES else L["bolt_mid"]):
            p = pol(r, th, rz0 + L["rib_h"] / 2 - 0.5) - nrm * (gp + rt + 1)
            lid = lid.cut(Part.makeCylinder(L["m3_hole"] / 2, 2 * (gp + rt + 1), p, nrm))

    # sector a = back tower (90) -> rear-left mid-side (150); b = its mirror; 3 of each
    a_piece = lid.common(wedge(c0, 90, 150))
    a_piece = Part.makeCompound([so for so in a_piece.Solids if so.Volume > 50]).removeSplitter()
    if len(a_piece.Solids) == 1:
        a_piece = a_piece.Solids[0]
    a_piece = finish(a_piece, V(0, 0, -1), avoid=[radial_plane(c0, 90), radial_plane(c0, 150)], label="lid_sector_a")  # prints upside down
    b_piece = a_piece.mirror(c0, V(1, 0, 0))
    sectors = {}
    for rot in (0, 120, 240):
        for kind, src, a0 in (("a", a_piece, 90), ("b", b_piece, 30)):
            g = src.copy()
            g.rotate(c0, V(0, 0, 1), rot)
            f, t = (a0 + rot) % 360, (a0 + 60 + rot) % 360
            sectors["lid_sector_%s_%s_to_%s" % (kind, NAMES[int(f)], NAMES[int(t)])] = g

    # hub
    cc = V(P["cx"], P["cy"], z1)
    hub = Part.makeCylinder(L["hub_r"], L["hub_t"], cc).cut(Part.makeCylinder(L["hub_hole_r"], L["hub_t"] + 2, cc - V(0, 0, 1)))
    for th in SIX:
        hub = hub.cut(Part.makeCylinder(L["m3_hole"] / 2, 10, pol(L["hub_screw_r"], th + 30, z1 - 1)))
    for th in TOWER_ANGLES:
        hub = hub.cut(Part.makeCylinder(L["m3_hole"] / 2, 10, pol(L["gland_r"], th, z1 - 1)))
    hub = finish(hub, V(0, 0, 1), label="lid_hub")
    info = {"m4": m4pts, "corners": corners}
    return sectors, hub, info


def _export(shape, path):
    from enclosure_geom import stl_path
    path = stl_path(path)                 # approved parts go to STLs/Enclosure, the rest stay in CAD/review
    import MeshPart
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    m.write(path)


def for_print(shape, flip):
    s = shape.copy()
    if flip:   # top face down
        s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    best = None
    for deg in range(0, 180, 2):
        q = s.copy()
        q.rotate(V(0, 0, 0), V(0, 0, 1), deg)
        bb = q.BoundBox
        if best is None or bb.XLength * bb.YLength < best[0]:
            best = (bb.XLength * bb.YLength, deg)
    s.rotate(V(0, 0, 0), V(0, 0, 1), best[1])
    bb = s.BoundBox
    s.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    return s


def references(kdoc):
    c0 = V(P["cx"], P["cy"])
    refs = {}
    tower0 = kdoc.getObjectsByLabel("2020 x 680 Base001")[0].Shape
    tw = []
    for rot in (0, 120, 240):
        t = tower0.copy()
        t.rotate(c0, V(0, 0, 1), rot)
        tw.append(t)
    refs["towers"] = Part.makeCompound(tw)
    fr = []
    for lab in ("2020 x 300_004", "2020 x 300_005", "2020 x 300_006"):
        o = kdoc.getObjectsByLabel(lab)[0]
        s = o.Shape.copy()
        s.Placement = o.getGlobalPlacement()
        s.translate(V(0, 0, P["tower_top_z"] - s.BoundBox.ZMax))   # flush with the towers (the model's Bottom is +0.147 in z)
        fr.append(s)
    refs["top frame"] = Part.makeCompound(fr)
    refs["top sockets"] = Part.makeCompound([ps.place(ps.build("top"), d) for d in TOWER_ANGLES])
    pr = P["pipe_d"] / 2
    refs["pipes"] = Part.makeCompound([Part.makeCylinder(pr, P["pipe_top_z"] - P["floor_z"], pol(P["pillar_r"], d, P["floor_z"]))
                                       for d in TOWER_ANGLES])
    return refs


def main():
    kdoc = App.openDocument(KOSSEL, True)
    if App.listDocuments().get("enclosure_lid"):
        App.closeDocument("enclosure_lid")
    doc = App.newDocument("enclosure_lid")

    def add(name, shape, color):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        o.addProperty("App::PropertyString", "ViewColor", "Concept").ViewColor = color
        return o

    sectors, hub, info = build_all()
    refs = references(kdoc)
    refs["top corners"] = Part.makeCompound(info["corners"])
    for n, sh in list(sectors.items()) + [("lid_hub", hub)]:
        r = min_rect(sh)
        hits = []
        for rn, rs in refs.items():
            if not sh.BoundBox.intersect(rs.BoundBox):
                continue
            v = sh.common(rs).Volume
            if v > 0.01:
                hits.append("%s %.1f mm3" % (rn, v))
        print("CHECK %-38s valid %s solids %d  print %4.0f x %4.0f x %3.0f mm %s  ~%.0f g  overlaps: %s" % (
            n, sh.isValid(), len(sh.Solids), r[0], r[1], sh.BoundBox.ZLength, fits(r) or "TOO BIG",
            sh.Volume / 1000 * 1.27 * 0.7, ", ".join(hits) or "none"))
    allsec = Part.makeCompound(list(sectors.values()))
    for rn in ("top frame", "top corners", "towers"):
        print("CHECK lid underside resting on %s: gap %.2f mm" % (rn, allsec.distToShape(refs[rn])[0]))
    print("CHECK lid <-> pipe tops: %.2f mm;  <-> top sockets: %.2f mm" % (
        allsec.distToShape(refs["pipes"])[0], allsec.distToShape(refs["top sockets"])[0]))
    # T-nut room: each M4 hole must land on an exposed stretch of the top slot
    cor = refs["top corners"]
    dmin = min(Part.Vertex(V(p.x, p.y, 670.0)).distToShape(cor)[0] for p in info["m4"])
    print("CHECK M4 screws: %d, nearest one to a top corner %.1f mm (T-nut needs ~6)" % (len(info["m4"]), dmin))
    pr = P["pipe_d"] / 2
    print("CHECK skirt outer face = fabric inner face (r %.1f at the mid-sides); skirt bottom z %.0f" % (
        P["orca_r"] + P["eff_r"] + P["wall_margin"], LD["z0"] - LD["skirt_h"]))
    print("CHECK pipe %.0f mm (z %.0f..%.0f), 1 mm under the lid" % (
        P["pipe_top_z"] - P["floor_z"], P["floor_z"], P["pipe_top_z"]))
    joint = list(sectors.values())
    d01 = joint[0].distToShape(joint[1])[0]
    print("CHECK gap between neighbouring sectors %.2f mm" % d01)

    for n, sh in sectors.items():
        add(n, sh, "#ffb74d,0")
    add("lid_hub", hub, "#ef6c00,0")
    add("ref_TopFrame", refs["top frame"], "#90a4ae,50")
    add("ref_TopCorners", refs["top corners"], "#90a4ae,40")
    add("ref_TopSockets", refs["top sockets"], "#ef6c00,30")
    add("ref_Pipes_upper", refs["pipes"].common(Part.makeBox(1000, 1000, 120, V(-500, -500, 560))), "#6a1b9a,50")
    add("ref_Towers_upper", refs["towers"].common(Part.makeBox(1000, 1000, 120, V(-500, -500, 560))), "#37474f,50")
    doc.recompute()
    doc.saveAs(OUT)
    os.makedirs(REVIEW, exist_ok=True)
    _export(for_print(sectors["lid_sector_a_back_to_rear_left"], True), os.path.join(REVIEW, "lid_sector_a_x3.stl"))
    _export(for_print(sectors["lid_sector_b_rear_right_to_back"], True), os.path.join(REVIEW, "lid_sector_b_x3.stl"))
    _export(for_print(hub, False), os.path.join(REVIEW, "lid_hub_x1.stl"))
    print("CHECK saved", OUT, "and STLs in", REVIEW)


if not os.environ.get("LID_NO_MAIN"):
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
