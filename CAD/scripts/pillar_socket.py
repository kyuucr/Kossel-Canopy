"""Pillar sockets (SPEC.md section 5): hold the tent-pipe pillars beside each tower.

DRAFT for owner review (2026-12-03). Two printed parts, 3 of each:

  pillar_socket_bottom  collar around the tower's outer face, seated on the top of the printed
                        bottom corner (z 60.15). A blind cup carries the pipe; the pipe end sits at
                        the chamber floor (z 63).
  pillar_socket_top     the same collar right under the top corner (z 619.8-659.8), with an open ring that guides the pipe (it can
                        slide up for removal once the lid sector above it is off). Ring and web run the
                        collar's full height, so it prints standing with no overhangs.

Fixing: 2x M4x10 button head + M4 drop-in T-nut per side (4 per socket), into the tower's two
SIDE slots. The outer slot stays free and the screws remain reachable with the pipe fitted.
The cheeks stop 0.5 mm short of the tower's inner face, clear of the rail and carriage, which ride inward of it.

Local frame (used by build()): origin = tower centre, +Y = radial outward (towards the pillar),
X = tangential, Z = global height. place() maps it onto each corner.

Run headless (writes CAD/build/enclosure_pillar_socket.FCStd, CAD/review/*.stl or STLs/Enclosure/*.stl, prints CHECK lines):
  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD \
      "<project>/CAD/scripts/pillar_socket.py"
It READS CAD/kossel.FCStd and never saves it. enclosure_skeleton.py imports build()/place().
"""
import math
import os

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
KOSSEL = os.path.join(CAD, "kossel.FCStd")
OUT = os.path.join(CAD, "build", "enclosure_pillar_socket.FCStd")
REVIEW = os.path.join(CAD, "review")

SP = {
    # frame (measured in kossel.FCStd; global = "Bottom" placement applied)
    "cx": -1.43, "cy": 2.54,       # frame centre
    "tower_r": 195.18,             # tower centre radius (corner pockets)
    "tower_half": 10.0,            # 2020
    "slot_w": 6.2,                 # 2020 slot opening (side slots centred on y = 0)
    "corner_top_z": 60.15,         # top of the printed bottom corner around the tower
    "pillar_r": 223.0,             # pipe centre radius (enclosure_skeleton.py)
    "pipe_d": 16.3,
    "pipe_bottom_z": 63.0,         # = chamber floor
    "pipe_top_z": 679.0,           # 1 mm under the lid (lid.py), pipe 616 mm
    # part
    "clear": 0.2,                  # collar-to-tower clearance per side
    "cheek_t": 5.0,
    "top_cheek_t": 3.0,            # top socket only (2026-12-05, owner): the endstop's JST plug pushed against a 5 mm cheek
    "front_t": 5.0,                # wall over the tower's outer face
    "cheek_back": -9.5,            # cheeks end 0.5 short of the inner face (-10): the M4 hole (y 0) has 7.25 mm
                                   # of wall behind it (was 1.75, owner: would crack); rail + carriage ride
                                   # inward of the inner face, so nothing reaches the cheeks
    "ring_wall": 3.5,
    "cup_bore": 16.7,              # snug
    "ring_bore": 16.9,             # slides
    "web_w": 12.0,
    "bottom_h": 50.0,
    "cup_h": 25.0,
    "drain_d": 5.0,                # hole in the cup floor: push the pipe out / no trapped debris
    "top_z0": 619.8,               # top face 0.2 under the top corner (z 660-680, archive/kossel_enclosure_wip/Angle_Small.step)
    "top_corner_z": 660.0,
    "angle_small_tower_y": 42.7,   # tower pocket centre in Angle_Small.step (outer side = +Y)
    # ears on the bottom socket that carry the floor-ledge ends (M3 heat-set inserts)
    # ears: tabs off both cheeks, in front of the tower, under the floor ledge (2026-12-05: they used to
    # sit beside the pipe cup, 2.7 mm OUTSIDE the fabric line, past the ledge's edge, so nothing clamped)
    "ear_x0": 13.0, "ear_x1": 28.0,   # |x| range (starts inside the cheek, which ends at 15.2)
    "ear_y0": 7.0, "ear_y1": 19.0,
    "ear_t": 3.0,                  # z 60.15..63.15 (flush with the seat, prints flat); top = ledge underside
    "boss_d": 8.0, "boss_h": 2.5,  # locating boss in a recess under the ledge; ear + boss = 5.5 for the insert;
                                   # 1.8 wall round it. The M3 screw clamps the ledge (pad on top) down onto the ear
    "ear_hole_x": 22.0, "ear_hole_y": 13.0,   # 6.5 mm of ledge all round (checked), clear of the collar
    "insert_d": 4.4, "insert_depth": 5.5,   # owner's M3x5x4 (Voron-style) heat-set insert: hole 4.4 as on the owner's
                                   # own bottom parts and the Ruthex pack (min depth 5, min wall 1.3); depth = 4 + 1.5 for melt
    "top_h": 40.0,
    "ring_h": 40.0,                # = top_h: ring and web flush with the collar at both ends, no overhang (owner)
    "m4_hole": 4.5,
    "chamfer": 0.8,
}


def V(x, y, z=0.0):
    return App.Vector(x, y, z)


def _box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def _collar(z0, h, s, cheek_t=None):
    th = s["tower_half"] + s["clear"]
    xo = th + (s["cheek_t"] if cheek_t is None else cheek_t)
    yo = s["tower_half"] + s["front_t"]
    c = _box(-xo, xo, s["cheek_back"], yo, z0, z0 + h)
    c = c.cut(_box(-th, th, s["cheek_back"] - 1, s["tower_half"], z0 - 1, z0 + h + 1))
    # M4 holes through both cheeks on the side-slot centreline, 2 heights
    for zz in (z0 + 0.25 * h, z0 + 0.75 * h):
        c = c.cut(Part.makeCylinder(s["m4_hole"] / 2, 2 * xo + 2, V(-xo - 1, 0, zz), V(1, 0, 0)))
    return c


def build(kind, s=SP):
    """kind = 'bottom' | 'top'. Returns the solid in the local tower frame, finished (rounded)."""
    from enclosure_geom import finish
    return finish(_build_raw(kind, s), V(0, 0, 1), label="pillar_socket_" + kind)       # prints standing


def _build_raw(kind, s=SP):
    pc = s["pillar_r"] - s["tower_r"]               # pipe centre y
    R = s["pipe_d"] / 2 + 0.2 + s["ring_wall"]
    yo = s["tower_half"] + s["front_t"]
    if kind == "bottom":
        z0, h = s["corner_top_z"], s["bottom_h"]
        rz0, rh = z0, s["cup_h"]
        bore_d, bore_z0 = s["cup_bore"], s["pipe_bottom_z"]
    else:
        z0, h = s["top_z0"], s["top_h"]
        rz0, rh = z0, s["ring_h"]
        bore_d, bore_z0 = s["ring_bore"], rz0 - 1
    shape = _collar(z0, h, s, s["top_cheek_t"] if kind == "top" else None)
    web = _box(-s["web_w"] / 2, s["web_w"] / 2, yo - 1, pc, rz0, rz0 + rh)
    ring = Part.makeCylinder(R, rh, V(0, pc, rz0))
    extra = [web, ring]
    if kind == "bottom":
        ez1 = s["corner_top_z"] + 3.0                    # = ledge underside (63.15)
        for sx in (-1, 1):
            x0, x1 = sorted((sx * s["ear_x0"], sx * s["ear_x1"]))
            extra.append(_box(x0, x1, s["ear_y0"], s["ear_y1"], ez1 - s["ear_t"], ez1))
            extra.append(Part.makeCylinder(s["boss_d"] / 2, s["boss_h"], V(sx * s["ear_hole_x"], s["ear_hole_y"], ez1)))
    shape = shape.fuse(extra).removeSplitter()
    if kind == "bottom":
        for sx in (-1, 1):
            shape = shape.cut(Part.makeCylinder(s["insert_d"] / 2, s["insert_depth"] + 0.01,
                                                V(sx * s["ear_hole_x"], s["ear_hole_y"], ez1 + s["boss_h"] - s["insert_depth"])))
    shape = shape.cut(Part.makeCylinder(bore_d / 2, rh + 2, V(0, pc, bore_z0)))
    if kind == "bottom":
        shape = shape.cut(Part.makeCylinder(s["drain_d"] / 2, 10, V(0, pc, z0 - 1)))
    # lead-in chamfer on the bore mouth (pipe enters from above)
    top = rz0 + rh
    cone = Part.makeCone(bore_d / 2, bore_d / 2 + s["chamfer"] + 0.01, s["chamfer"] + 0.01,
                         V(0, pc, top - s["chamfer"]))
    shape = shape.cut(cone)
    if kind == "top":
        cone2 = Part.makeCone(bore_d / 2 + s["chamfer"] + 0.01, bore_d / 2, s["chamfer"] + 0.01, V(0, pc, rz0 - 0.01))
        shape = shape.cut(cone2)
    return shape.removeSplitter()


def place(shape, deg, s=SP):
    """Local tower frame -> global, for the tower at angle deg (90 / 210 / 330)."""
    g = shape.copy()
    g.rotate(V(0, 0, 0), V(0, 0, 1), deg - 90)
    a = math.radians(deg)
    g.translate(V(s["cx"] + s["tower_r"] * math.cos(a), s["cy"] + s["tower_r"] * math.sin(a), 0))
    return g


def angle_small(s=SP):
    """The top corner (owner's recreation, no belt-tension / idler holes) in the local tower frame."""
    a = Part.Shape()
    a.read(os.path.join(os.path.dirname(CAD), "archive", "kossel_enclosure_wip", "Angle_Small.step"))
    a.translate(V(0, -s["angle_small_tower_y"], s["top_corner_z"]))
    return a


def ledge_ear_points(s=SP):
    """Insert positions (local frame) the floor ledge screws into."""
    pc = s["pillar_r"] - s["tower_r"]
    return [V(sx * s["ear_hole_x"], s["ear_hole_y"], s["corner_top_z"] + 3.0) for sx in (-1, 1)]


def _global(kdoc, label_or_name):
    """Shape of an object in kossel.FCStd with every parent placement applied."""
    o = kdoc.getObject(label_or_name) or kdoc.getObjectsByLabel(label_or_name)[0]
    sh = Part.getShape(o, needSubElement=False, transform=False)
    sh = sh.copy()
    sh.Placement = o.getGlobalPlacement()
    return sh


def _export(shape, path):
    from enclosure_geom import stl_path
    path = stl_path(path)                 # approved parts go to STLs/Enclosure, the rest stay in CAD/review
    import MeshPart
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    m.write(path)


def main():
    kdoc = App.openDocument(KOSSEL, True)
    for n in ("enclosure_pillar_socket",):
        if App.listDocuments().get(n):
            App.closeDocument(n)
    doc = App.newDocument("enclosure_pillar_socket")

    def add(name, shape, color):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        o.addProperty("App::PropertyString", "ViewColor", "Concept").ViewColor = color
        return o

    parts = {k: build(k) for k in ("bottom", "top")}
    for k, sh in parts.items():
        print("CHECK %s: valid %s, solids %d, volume %.1f cm3, ~%.0f g PETG at 100%% (more like %.0f g printed)" % (
            k, sh.isValid(), len(sh.Solids), sh.Volume / 1000, sh.Volume / 1000 * 1.27, sh.Volume / 1000 * 1.27 * 0.6))
        bb = sh.BoundBox
        print("CHECK %s print size %.1f x %.1f x %.1f mm (prints standing, cup/ring axis vertical)" % (
            k, bb.XLength, bb.YLength, bb.ZLength))

    # context at corner C (90 deg) and global checks at all three corners
    tower0 = kdoc.getObjectsByLabel("2020 x 680 Base001")[0].Shape
    corners = _global(kdoc, "Part015")     # Bottom Corners (printed)
    skirts = _global(kdoc, "Part028")      # Skirt Corners
    c0 = V(SP["cx"], SP["cy"])
    asm = angle_small()
    for deg, rot in ((90, 120), (210, 240), (330, 0)):  # Base001 is the 330 deg tower
        t = tower0.copy()
        t.rotate(c0, V(0, 0, 1), rot)
        for k, sh in parts.items():
            g = place(sh, deg)
            top_corner = place(asm, deg)
            hits = [(n, g.common(o).Volume) for n, o in (("tower", t), ("bottom corners", corners),
                                                          ("skirt corners", skirts), ("top corner", top_corner))]
            seat = g.distToShape(corners if k == "bottom" else top_corner)[0]
            print("CHECK %3d deg %-6s overlap: %s; gap to %s corner %.2f mm" % (
                deg, k, ", ".join("%s %.2f mm3" % h for h in hits), k, seat))
            if deg == 90:
                add("PillarSocket_%s_C" % k, g, "#ef6c00,0")
        if deg == 90:
            add("ref_Tower_C", t.common(_box(-60, 60, 150, 260, 0, 700)), "#37474f,60")
            add("ref_TopCorner_C", place(asm, deg), "#90a4ae,40")
            add("ref_BottomCorner_C", corners.common(_box(-60, 60, 150, 260, -50, 100)), "#90a4ae,40")
            a = math.radians(deg)
            pcx, pcy = SP["cx"] + SP["pillar_r"] * math.cos(a), SP["cy"] + SP["pillar_r"] * math.sin(a)
            add("ref_Pipe_C", Part.makeCylinder(SP["pipe_d"] / 2, SP["pipe_top_z"] - SP["pipe_bottom_z"], V(pcx, pcy, SP["pipe_bottom_z"])),
                "#6a1b9a,50")
    # pipe fit
    pipe = Part.makeCylinder(SP["pipe_d"] / 2, SP["pipe_top_z"] - SP["pipe_bottom_z"],
                             V(0, SP["pillar_r"] - SP["tower_r"], SP["pipe_bottom_z"]))
    for k, sh in parts.items():
        print("CHECK pipe vs %s: overlap %.3f mm3, radial clearance %.2f mm" % (
            k, sh.common(pipe).Volume, sh.distToShape(pipe)[0]))
    print("CHECK pipe length %.0f mm (z %.0f..%.0f)" % (SP["pipe_top_z"] - SP["pipe_bottom_z"], SP["pipe_bottom_z"], SP["pipe_top_z"]))

    for k, sh in parts.items():  # print-ready orientation: already flat on z0
        o = sh.copy()
        o.translate(V(0, 0, -o.BoundBox.ZMin))
        add("print_%s" % k, o, "#ef6c00,0").Placement.Base = V(80 if k == "top" else 0, 0, 0)
    os.makedirs(REVIEW, exist_ok=True)
    for k, sh in parts.items():
        o = sh.copy()
        o.translate(V(-o.BoundBox.Center.x, -o.BoundBox.Center.y, -o.BoundBox.ZMin))
        p = os.path.join(REVIEW, "pillar_socket_%s_x3.stl" % k)
        _export(o, p)
        print("CHECK wrote", p)
    doc.recompute()
    doc.saveAs(OUT)
    print("CHECK saved", OUT)


if not os.environ.get("SOCKET_NO_MAIN"):  # enclosure_skeleton.py sets this before importing
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
