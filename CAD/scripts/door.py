"""Door fixing (SPEC.md section 5): holds the fabric door (the whole front arc) shut, and open.

DRAFT for owner review (2026-12-04).

The door is the front arc of fabric, between the two front pillars (towers A and B). Its top edge
is clamped at the lid skirt like the other walls (clamp strips, clip_strip.py). This script makes
the parts for its other three edges. Every fabric edge is clamped between two printed strips
with M3 screws through holes punched in the fabric: no sewing.

  door_jamb_clip_x8     4 per front pipe. A C-clip that snaps onto the pipe from outside,
                        with a tab along the door line holding an 8x2 magnet. The tab face is
                        6 mm inside the fabric line, so the door's edge bar sits flush with it.
  door_edge_base_x8,    the door's two vertical edges, 4 segments each (one per clip). The fabric
  door_edge_cover_x8    is clamped between base and cover (2x M3x8 flat head, countersunk in the cover, + M3 nut per segment).
                        A magnet in the base meets the clip magnet: the door closes itself.
                        A magnet in the cover: when the door is folded up, segment 1 lands on
                        segment 4 and 2 on 3, cover to cover, and the fold holds itself.
                        Base and cover are symmetric, so left and right use the same parts.
  door_bottom_base_x5,   the bottom edge, in five equal pieces (short, so the folded door lies against
  door_bottom_cover_x5   the upper half). The base hooks over the floor-ledge lip (its weight keeps it
                         there, it cannot swing out); the lip keeps the arc shape at the bottom.

To open: lift the bottom bar from the middle, fold the lower half up outside the upper half,
press the edge bars together. The bottom 300 mm of the front is then open (bed and PEI sheet).
To close: unfold, hook the bottom bar over the lip, press the edge bars onto the clips.

Run headless (writes CAD/build/enclosure_door.FCStd, CAD/review/*.stl or STLs/Enclosure/*.stl, prints CHECK lines):
  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD \
      "<project>/CAD/scripts/door.py"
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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pillar_socket as ps  # noqa: E402
import floor_ledge as fl  # noqa: E402
import lid as lid_mod  # noqa: E402
from enclosure_geom import P, V, pol, outline_face, min_rect, fits, finish, x_plane, LEDGE_MAG, ledge_mag_s, radial_teardrop  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
KOSSEL = os.path.join(CAD, "kossel.FCStd")
OUT = os.path.join(CAD, "build", "enclosure_door.FCStd")
REVIEW = os.path.join(CAD, "review")

PR = P["pipe_d"] / 2
DR = {
    "fab": 0.3,                    # tent fabric, measured 0.3 mm (owner)
    # magnets: 8 x 2 mm discs (owner has 60), glued into pockets
    "mag_d": 8.2, "mag_h": 2.1,
    # M3 clamp screws: M3x8 button head + M3 nut in a hex pocket (stack 3 + 0.3 + 6: the tip ends flush with the nut)
    "m3": 3.4, "nut_af": 5.7, "nut_depth": 3.7,
    "csk_d": 6.5,                  # countersink in the edge covers for M3 flat-head (head 5.6-6.0)
    # edge bar, in the pillar frame (X along the door line from the pipe centre, Y outward normal)
    "bar_x": (13.0, 31.0),         # 18 wide; starts clear of the clip ring and the sockets
    "base_t": 6.0,                 # Y pr-6 .. pr: fabric stays on the fabric line
    "cover_t": 3.0,
    "ridge_r": 0.6, "groove_r": 0.9, "ridge_x": (15.0, 29.0),
    "seg_z0": 82.0, "seg_z1": 642.0,   # above the bottom bar, below the skirt (z 650)
    "seg_gap": 2.0, "fold_gap": 16.0,  # the fold gap lets the fabric turn 180 deg (~9 mm loop)
    "screw_dz": (-50.0, 50.0),     # from the segment centre (magnet at the centre)
    # jamb clip
    "clip_h": 20.0,
    "clip_bore": 16.6,             # pipe 16.2-16.3 + 0.15 per side (owner's snug-fit test)
    "clip_wall": 3.0,
    "clip_open": 14.5,             # snap opening, faces outward (radially)
    "tab_x": (9.0, 33.0),
    "tab_t": 4.0,                  # Y pr-10 .. pr-6
    # bottom bar, profile in (n = outward from the fabric line, z)
    "bb_gap": 0.3,                 # to the lip's outer face
    "bb_base_t": 6.0,
    "bb_z0": 64.0,
    "bb_flange_t": 2.0,
    "bb_cover_z1": 76.0,
    "bb_screw_z": 67.5,
    "bb_ridge_z": (71.0, 74.5),
    "bb_end_s": 26.0,              # bar ends this far from the pipe tangent point: clears the ledge screw boss + washer on the socket ear
    "bb_cover_slot": 0.5,          # cover holes are slots this much longer than round, along the bar
    "bb_pieces": 5, "bb_piece_gap": 0.4,   # five equal pieces, two screws each (owner, 2026-12-18)
}
LIP_TOP = fl.LP["z0"] + fl.LP["t"] + fl.LP["lip_h"]   # 78.15


def _seg_ranges():
    D = DR
    L = (D["seg_z1"] - D["seg_z0"] - 2 * D["seg_gap"] - D["fold_gap"]) / 4
    z = D["seg_z0"]
    out = []
    for k in range(4):
        out.append((z, z + L))
        z += L + (D["fold_gap"] if k == 1 else D["seg_gap"])
    return out


SEGS = _seg_ranges()
Z_FOLD = (SEGS[1][1] + SEGS[2][0]) / 2


def front_arc():
    """Centre and radius of the front arc (through the pipe centres)."""
    m = pol(P["orca_r"] + P["eff_r"] + P["wall_margin"] - PR, 270)
    for e in outline_face().Edges:
        if e.distToShape(Part.Vertex(m))[0] < 0.01:
            return e.Curve.Center, e.Curve.Radius
    raise RuntimeError("front arc not found")


AC, AR = front_arc()
RF = AR + PR                                   # fabric line (inner face) radius around AC


def pillar_frame(deg):
    """(C, d, n): pipe centre, unit vector along the door line towards the door, outward normal."""
    c = pol(P["pillar_r"], deg)
    n = c.sub(AC)
    n.z = 0
    n.normalize()
    d = V(-n.y, n.x, 0)
    mid = pol(150, 270)
    if d.dot(mid.sub(c)) < 0:
        d = d.negative()
    return c, d, n


def to_pillar(shape, deg):
    """Local pillar frame (X = d, Y = n, Z) -> global. Built for the right pillar, mirrored for the left."""
    c, d, n = pillar_frame(330)
    m = App.Matrix(d.x, n.x, 0, c.x, d.y, n.y, 0, c.y, 0, 0, 1, 0, 0, 0, 0, 1)
    g = shape.copy()
    g.transformShape(m)
    if deg == 210:
        g = g.mirror(V(P["cx"], P["cy"], 0), V(1, 0, 0))
    return g


def _hex_y(x, z, y0, depth, rot=0.0):
    """Hex nut pocket, axis along Y (rot=30: flats top and bottom)."""
    r = DR["nut_af"] / math.sqrt(3)
    pts = [V(x + r * math.cos(math.radians(60 * i + rot)), y0, z + r * math.sin(math.radians(60 * i + rot))) for i in range(6)]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, depth, 0))


def _nut_bridge_y(x, z, y_top, rot=0.0):
    """Two 0.2 mm stepped-bridge layers above a hex pocket (axis Y, pocket ends at y_top), so the
    roof round the screw hole prints without sagging: first a slot as wide as the screw hole across
    the hex, then a square."""
    r = DR["nut_af"] / math.sqrt(3)
    m = DR["m3"]
    lh = 0.2
    slot = ps._box(x - r, x + r, y_top - 0.01, y_top + lh, z - m / 2, z + m / 2)
    sq = ps._box(x - m / 2, x + m / 2, y_top + lh - 0.01, y_top + 2 * lh, z - m / 2, z + m / 2)
    return slot.fuse(sq)


def _teardrop_y(x, z, y0, depth, d):
    """Pocket of diameter d, axis along Y (from y0, depth may be negative), with a 45 deg peaked
    roof (+Z) so it prints sideways without a flat ceiling."""
    r = d / 2
    k = r / math.sqrt(2)
    cyl = Part.makeCylinder(r, abs(depth), V(x, y0, z), V(0, 1 if depth > 0 else -1, 0))
    tri = Part.Face(Part.makePolygon([V(x - k, y0, z + k), V(x + k, y0, z + k), V(x, y0, z + r * math.sqrt(2)),
                                      V(x - k, y0, z + k)])).extrude(V(0, depth, 0))
    return cyl.fuse(tri).removeSplitter()


def jamb_clip(zc=0.0):
    z0, z1 = SEGS[0]
    # the bore's edges stay sharp: rounding them would widen the snap opening you tested
    bore = Part.makeCylinder(DR["clip_bore"] / 2, 400, V(0, 0, zc - 200)).Faces[0]
    return finish(_jamb_clip_raw(zc), V(0, 0, 1), avoid=[_edge_base_raw(zc - (z1 - z0) / 2, zc + (z1 - z0) / 2), bore],
                  label="door_jamb_clip")


def _jamb_clip_raw(zc=0.0):
    D = DR
    h = D["clip_h"]
    ro = D["clip_bore"] / 2 + D["clip_wall"]
    z0 = zc - h / 2
    ring = Part.makeCylinder(ro, h, V(0, 0, z0))
    ty0, ty1 = PR - D["base_t"] - D["tab_t"], PR - D["base_t"]
    tab = ps._box(D["tab_x"][0], D["tab_x"][1], ty0, ty1, z0, z0 + h)
    clip = ring.fuse(tab).removeSplitter()
    clip = clip.cut(Part.makeCylinder(D["clip_bore"] / 2, h + 2, V(0, 0, z0 - 1)))
    # snap opening, centred on the radial direction (outward), in the local frame
    c, d, n = pillar_frame(330)
    r = c.sub(V(P["cx"], P["cy"], 0))
    r.normalize()
    ang = math.degrees(math.atan2(r.dot(n), r.dot(d)))
    w = D["clip_open"]
    slot = ps._box(0, ro + 2, -w / 2, w / 2, z0 - 1, z0 + h + 1)
    slot.rotate(V(0, 0, 0), V(0, 0, 1), ang)
    clip = clip.cut(slot)
    xm = sum(DR["bar_x"]) / 2
    clip = clip.cut(_teardrop_y(xm, zc, ty1 + 0.01, -(D["mag_h"] + 0.01), D["mag_d"]))   # prints standing
    # round the outer corners of the tab end a little
    return clip.removeSplitter()


def edge_base(z0, z1):
    return finish(_edge_base_raw(z0, z1), V(0, 1, 0), avoid=[_edge_cover_raw(z0, z1)], label="door_edge_base")   # inner face down


def edge_cover(z0, z1):
    return finish(_edge_cover_raw(z0, z1), V(0, -1, 0), avoid=[_edge_base_raw(z0, z1)], label="door_edge_cover")  # outer face down


def _edge_base_raw(z0, z1):
    D = DR
    x0, x1 = D["bar_x"]
    xm = (x0 + x1) / 2
    y0, y1 = PR - D["base_t"], PR
    zc = (z0 + z1) / 2
    b = ps._box(x0, x1, y0, y1, z0, z1)
    for x in D["ridge_x"]:
        b = b.fuse(Part.makeCylinder(D["ridge_r"], z1 - z0, V(x, y1, z0)))
    b = b.removeSplitter()
    b = b.cut(Part.makeCylinder(D["mag_d"] / 2, D["mag_h"], V(xm, y0 - 0.01, zc), V(0, 1, 0)))
    for dz in D["screw_dz"]:
        b = b.cut(Part.makeCylinder(D["m3"] / 2, 20, V(xm, y0 - 1, zc + dz), V(0, 1, 0)))
        b = b.cut(_hex_y(xm, zc + dz, y0 - 0.01, D["nut_depth"]))
        b = b.cut(_nut_bridge_y(xm, zc + dz, y0 - 0.01 + D["nut_depth"]))
    return b


def _edge_cover_raw(z0, z1):
    D = DR
    x0, x1 = D["bar_x"]
    xm = (x0 + x1) / 2
    y0 = PR + D["fab"]
    y1 = y0 + D["cover_t"]
    zc = (z0 + z1) / 2
    c = ps._box(x0, x1, y0, y1, z0, z1)
    for x in D["ridge_x"]:
        c = c.cut(Part.makeCylinder(D["groove_r"], z1 - z0 + 2, V(x, y0, z0 - 1)))
    c = c.cut(Part.makeCylinder(D["mag_d"] / 2, D["mag_h"], V(xm, y1 + 0.01, zc), V(0, -1, 0)))
    cs = (D["csk_d"] - D["m3"]) / 2                 # 90 deg countersink, from the outer face
    for dz in D["screw_dz"]:
        c = c.cut(Part.makeCylinder(D["m3"] / 2, 20, V(xm, y0 - 1, zc + dz), V(0, 1, 0)))
        # flat-head screws (owner, 2026-12-18): button heads kept the folded covers, and their magnets, apart
        c = c.cut(Part.makeCone(D["csk_d"] / 2 + 0.01, D["m3"] / 2, cs + 0.01, V(xm, y1 + 0.01, zc + dz), V(0, -1, 0)))
    return c


# ---------------- bottom bar (revolved around the front arc's centre) ----------------

def _ang_270():
    """Angle (deg, around AC) of the door's middle, and the half angle of the bar."""
    mid = math.degrees(math.atan2(pol(150, 270).y - AC.y, pol(150, 270).x - AC.x))
    c, d, n = pillar_frame(330)
    a_pipe = math.degrees(math.atan2(c.y - AC.y, c.x - AC.x))
    half = abs(a_pipe - mid) - math.degrees(DR["bb_end_s"] / RF)
    return mid, half


def _revolve(poly_nz, a0, a1):
    a = math.radians(a0)
    u = V(math.cos(a), math.sin(a), 0)
    pts = [V(AC.x + u.x * (RF + nn), AC.y + u.y * (RF + nn), zz) for nn, zz in poly_nz]
    face = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return face.revolve(V(AC.x, AC.y, 0), V(0, 0, 1), a1 - a0)


def _radial(a_deg, n0, n1, z, rad):
    a = math.radians(a_deg)
    u = V(math.cos(a), math.sin(a), 0)
    p = AC.add(V(u.x * (RF + n0), u.y * (RF + n0), z))
    return Part.makeCylinder(rad, n1 - n0, p, u)


def _radial_slot(a_deg, n0, n1, z, rad, extra):
    """Like _radial, but a pill-shaped slot, extra mm longer along the bar."""
    a = math.radians(a_deg)
    u = V(math.cos(a), math.sin(a), 0)
    tv = V(-u.y, u.x, 0) * (extra / 2)
    p = AC.add(V(u.x * (RF + n0), u.y * (RF + n0), z))
    mid = Part.makeLine(p - tv, p + tv).extrude(u * (n1 - n0)).extrude(V(0, 0, 2 * rad)).translated(V(0, 0, -rad))
    return Part.makeCylinder(rad, n1 - n0, p - tv, u).fuse(Part.makeCylinder(rad, n1 - n0, p + tv, u)).fuse(mid)


def _radial_hex(a_deg, n0, depth, z):
    h = _hex_y(0, 0, 0, depth, 30.0)        # local: axis +Y, flats top/bottom 
    h.rotate(V(0, 0, 0), V(0, 0, 1), a_deg - 90)
    a = math.radians(a_deg)
    h.translate(V(AC.x + math.cos(a) * (RF + n0), AC.y + math.sin(a) * (RF + n0), z))
    return h


def _ridge(a0, a1, n, z, r):
    a = math.radians(a0)
    u = V(math.cos(a), math.sin(a), 0)
    circ = Part.Face(Part.Wire(Part.makeCircle(r, AC.add(V(u.x * (RF + n), u.y * (RF + n), z)), V(-u.y, u.x, 0))))
    return circ.revolve(V(AC.x, AC.y, 0), V(0, 0, 1), a1 - a0)


def bottom_pieces():
    """Finished (rounded) bottom-bar piece, the middle one of N: (base, cover, angle step). The others are this one
    turned round the arc's centre. The base prints flange down, the cover as installed."""
    base, cover, step = _bottom_piece_raw()
    return (finish(base, V(0, 0, -1), avoid=[cover], label="door_bottom_base"),
            finish(cover, V(0, 0, 1), avoid=[base], label="door_bottom_cover"), step)


def _bottom_piece_raw():
    """The bar in bb_pieces equal pieces (owner, 2026-12-18): folding the door turns the bar inside out, so its curve
    bows the wrong way against the upper half; the mismatch goes with the length squared (two 178 mm halves: 18 mm,
    71 mm pieces: 3 mm). The screws stay where the two halves had them, so the fabric holes are unchanged."""
    D = DR
    mid, half = _ang_270()
    k = D["bb_pieces"]
    step = 2 * half / k
    trim = math.degrees(D["bb_piece_gap"] / 2 / RF)
    a0, a1 = mid - step / 2 + trim, mid + step / 2 - trim
    g = D["bb_gap"]
    nb1 = g + D["bb_base_t"]
    zt = LIP_TOP + 0.2 + D["bb_flange_t"]
    lip_in = -fl.LP["lip_t"]
    base = _revolve([(g, D["bb_z0"]), (nb1, D["bb_z0"]), (nb1, zt), (lip_in, zt), (lip_in, LIP_TOP + 0.2),
                     (g, LIP_TOP + 0.2)], a0, a1)
    nc0 = nb1 + D["fab"]
    cover = _revolve([(nc0, D["bb_z0"]), (nc0 + D["cover_t"], D["bb_z0"]), (nc0 + D["cover_t"], D["bb_cover_z1"]),
                      (nc0, D["bb_cover_z1"])], a0, a1)
    for zr in D["bb_ridge_z"]:
        base = base.fuse(_ridge(a0, a1, nb1, zr, D["ridge_r"]))
        cover = cover.cut(_ridge(a0 - 1, a1 + 1, nc0, zr, D["groove_r"]))
    base = base.removeSplitter()
    for a in (mid - step / 4, mid + step / 4):     # two per piece = the old ten positions
        base = base.cut(_radial(a, g - 1, nb1 + 1, D["bb_screw_z"], D["m3"] / 2))
        base = base.cut(_radial_hex(a, g - 0.01, D["nut_depth"], D["bb_screw_z"]))
        # slots in the cover (owner, 2026-12-06: as on the clamp strips, the fabric shifts the holes slightly)
        cover = cover.cut(_radial_slot(a, nc0 - 1, nc0 + D["cover_t"] + 1, D["bb_screw_z"], D["m3"] / 2, D["bb_cover_slot"]))
    # magnet to the floor-ledge lip (owner, 2026-12-18): one pocket at the middle, between the two screws; the
    # front ledge has a magnet opposite every piece but the middle one, which sits over the ledge joint
    if LEDGE_MAG["pieces"] != D["bb_pieces"] or LEDGE_MAG["end_s"] != D["bb_end_s"]:
        raise RuntimeError("enclosure_geom.LEDGE_MAG does not match the bar")
    base = base.cut(radial_teardrop(AC, mid, RF + g - 0.01, LEDGE_MAG["z"], LEDGE_MAG["d"], -(LEDGE_MAG["h"] + 0.01), -1))   # prints flange down
    return base, cover, step


def _turned(s, deg):
    g = s.copy()
    g.rotate(V(AC.x, AC.y, 0), V(0, 0, 1), deg)
    return g


def build_all():
    """Returns {name: solid (global)} for everything in place (door closed)."""
    parts = {}
    base, cover, step = bottom_pieces()
    k = DR["bb_pieces"]
    for i in range(k):
        parts["door_bottom_base_%d" % (i + 1)] = _turned(base, (i - (k - 1) / 2) * step)
        parts["door_bottom_cover_%d" % (i + 1)] = _turned(cover, (i - (k - 1) / 2) * step)
    for deg, side in ((210, "left"), (330, "right")):
        for k, (z0, z1) in enumerate(SEGS):
            zc = (z0 + z1) / 2
            parts["door_jamb_clip_%s_%d" % (side, k + 1)] = to_pillar(jamb_clip(zc), deg)
            parts["door_edge_base_%s_%d" % (side, k + 1)] = to_pillar(edge_base(z0, z1), deg)
            parts["door_edge_cover_%s_%d" % (side, k + 1)] = to_pillar(edge_cover(z0, z1), deg)
    return parts


def fabric_closed():
    """Thin stand-in for the door fabric (closed), for views. It comes down the fabric line from the
    skirt, turns out over the top of the bottom bar's base, and goes down between base and cover,
    where it is clamped (it does NOT go between the base and the ledge lip: that 0.3 mm gap is only
    clearance so the bar lifts off)."""
    mid, half = _ang_270()
    h2 = half + math.degrees(DR["bb_end_s"] / RF)
    f = DR["fab"]
    nb1 = DR["bb_gap"] + DR["bb_base_t"]
    zt = LIP_TOP + 0.2 + DR["bb_flange_t"]
    full = _revolve([(0, zt + f), (f, zt + f), (f, P["lid_z0"]), (0, P["lid_z0"])], mid - h2, mid + h2)
    top = _revolve([(0, zt), (nb1 + f, zt), (nb1 + f, zt + f), (0, zt + f)], mid - half, mid + half)
    down = _revolve([(nb1, DR["bb_z0"]), (nb1 + f, DR["bb_z0"]), (nb1 + f, zt), (nb1, zt)], mid - half, mid + half)
    return full.fuse([top, down]).removeSplitter()


# ---------------- print orientation / export ----------------

def _export(shape, path):
    from enclosure_geom import stl_path
    path = stl_path(path)                 # approved parts go to STLs/Enclosure, the rest stay in CAD/review
    import MeshPart
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    m.write(path)


def _on_bed(s):
    bb = s.BoundBox
    s.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    return s


def print_parts():
    """Local-frame parts in their print orientation."""
    z0, z1 = SEGS[0]
    out = {}
    out["door_jamb_clip_x8"] = _on_bed(jamb_clip(0.0))                       # standing, ring axis up
    b = edge_base(z0, z1)
    b.rotate(V(0, 0, 0), V(1, 0, 0), 90)       # inner face (Y min) down
    out["door_edge_base_x8"] = _on_bed(b)
    c = edge_cover(z0, z1)
    c.rotate(V(0, 0, 0), V(1, 0, 0), -90)      # outer face (Y max) down
    out["door_edge_cover_x8"] = _on_bed(c)
    base, cover, step = bottom_pieces()
    n = DR["bb_pieces"]
    for name, s, flip in (("door_bottom_base_x%d" % n, base, True), ("door_bottom_cover_x%d" % n, cover, False)):
        s = s.copy()
        if flip:                               # flange down
            s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        out[name] = _on_bed(s)
    return out


def references(kdoc):
    refs = lid_mod.references(kdoc)
    refs["bottom sockets"] = Part.makeCompound([ps.place(ps.build("bottom"), d) for d in (210, 330)])
    pieces, brackets = fl.build_all(kdoc)
    refs["floor ledge"] = Part.makeCompound(list(pieces.values()) + list(brackets.values()))
    sectors, hub, info = lid_mod.build_all()
    refs["lid"] = Part.makeCompound(list(sectors.values()))
    refs["top corners"] = Part.makeCompound(info["corners"])
    bottom = []
    for c in kdoc.getObject("Part001").Group:
        sh = Part.getShape(c, transform=False).copy()
        sh.Placement = c.getGlobalPlacement()
        if not sh.isNull():
            bottom.append(sh)
    refs["bottom section"] = Part.makeCompound(bottom)
    return refs


def main():
    kdoc = App.openDocument(KOSSEL, True)
    if App.listDocuments().get("enclosure_door"):
        App.closeDocument("enclosure_door")
    doc = App.newDocument("enclosure_door")

    def add(name, shape, color):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        o.addProperty("App::PropertyString", "ViewColor", "Concept").ViewColor = color
        return o

    parts = build_all()
    refs = references(kdoc)
    for n, sh in parts.items():
        hits = []
        for rn, rs in refs.items():
            if rs.isNull() or not sh.BoundBox.intersect(rs.BoundBox):
                continue
            v = sh.common(rs).Volume
            if v > 0.01:
                hits.append("%s %.1f mm3" % (rn, v))
        for m, other in parts.items():
            if m < n and sh.BoundBox.intersect(other.BoundBox):
                v = sh.common(other).Volume
                if v > 0.01:
                    hits.append("%s %.1f mm3" % (m, v))
        if hits or not sh.isValid() or "_1" in n or "bottom" in n:
            print("CHECK %-34s valid %s solids %d  ~%.0f g  overlaps: %s" % (
                n, sh.isValid(), len(sh.Solids), sh.Volume / 1000 * 1.27 * 0.7, ", ".join(hits) or "none"))
    for n, sh in print_parts().items():
        r = min_rect(sh)
        print("CHECK print %-26s %4.0f x %4.0f x %4.0f mm %s  ~%.0f g" % (
            n, r[0], r[1], sh.BoundBox.ZLength, fits(r) or "TOO BIG", sh.Volume / 1000 * 1.27 * 0.7))

    # clearances that matter
    pipes = refs["pipes"]
    for side in ("left", "right"):
        clips = Part.makeCompound([parts["door_jamb_clip_%s_%d" % (side, k)] for k in (1, 2, 3, 4)])
        bars = Part.makeCompound([parts["door_%s_%s_%d" % (w, side, k)] for k in (1, 2, 3, 4) for w in ("edge_base", "edge_cover")])
        print("CHECK %-5s clips: bore %.1f on the pipe; clip <-> tower %.1f mm; edge bars <-> pipe %.1f, <-> tower %.1f, "
              "<-> top socket %.1f, <-> bottom socket %.1f, <-> lid skirt %.1f mm" % (
                  side, DR["clip_bore"], clips.distToShape(refs["towers"])[0], bars.distToShape(pipes)[0],
                  bars.distToShape(refs["towers"])[0], bars.distToShape(refs["top sockets"])[0],
                  bars.distToShape(refs["bottom sockets"])[0], bars.distToShape(refs["lid"])[0]))
        base1 = parts["door_edge_base_%s_1" % side]
        print("CHECK %-5s edge base sits on its clip tab: gap %.2f mm" % (side, base1.distToShape(parts["door_jamb_clip_%s_1" % side])[0]))
    bb = Part.makeCompound([parts[k] for k in parts if k.startswith("door_bottom")])
    print("CHECK bottom bar <-> lip top %.2f mm, <-> lip outer face %.2f mm, <-> bottom sockets %.1f mm, "
          "<-> bottom section %.1f mm" % (bb.distToShape(refs["floor ledge"])[0], DR["bb_gap"],
                                         bb.distToShape(refs["bottom sockets"])[0], bb.distToShape(refs["bottom section"])[0]))
    L = RF * math.radians(2 * _ang_270()[1] / DR["bb_pieces"]) - DR["bb_piece_gap"]
    print("CHECK bottom bar: %d pieces of %.1f mm along the fabric line, %.1f mm apart; folded (curve reversed) each stands %.1f mm off the arc at its ends" % (
        DR["bb_pieces"], L, DR["bb_piece_gap"], L * L / (4 * RF)))
    step_s = RF * math.radians(2 * _ang_270()[1] / DR["bb_pieces"])
    print("CHECK bar magnets: one pocket at each piece's middle, %.1f mm from the screws (centres); ledge magnets at %s mm from the door's middle" % (
        step_s / 4, ", ".join("%.1f" % q for q in ledge_mag_s())))
    lg = refs["floor ledge"]
    bases = Part.makeCompound([parts[k] for k in parts if k.startswith("door_bottom_base")])
    for s_ in ledge_mag_s():
        for sg in (-1, 1):                      # an 8 x 4.3 probe through both pockets: must touch neither part
            a = math.radians(_ang_270()[0] + sg * math.degrees(s_ / RF))
            u = V(math.cos(a), math.sin(a), 0)
            pr_ = Part.makeCylinder(4.0, 4.3, AC + u * (RF - 2.0) + V(0, 0, LEDGE_MAG["z"]), u)
            print("CHECK magnet pair at %+.1f mm: probe hits ledge %.2f mm3, bar %.2f mm3 (want 0, 0); lip wall behind the pocket %.1f mm" % (
                sg * s_, pr_.common(lg).Volume, pr_.common(bases).Volume, fl.LP["lip_t"] + LEDGE_MAG["boss_in"] - LEDGE_MAG["h"]))
    # effector: the flange over the lip is inside the fabric line; how far from the printing keep-out?
    keep = P["orca_r"] + P["eff_r"]
    c0 = V(P["cx"], P["cy"], 0)
    rmin = min(math.hypot(v.Point.x - c0.x, v.Point.y - c0.y) for v in bb.Vertexes)
    pts = []
    for e in bb.Edges:
        pts += e.discretize(40)
    rmin = min(rmin, min(math.hypot(p.x - c0.x, p.y - c0.y) for p in pts))
    print("CHECK bottom bar: top z %.2f (bed top %.1f); nearest to the centre r %.1f vs printing keep-out r %.1f -> %.1f mm clear" % (
        bb.BoundBox.ZMax, P["bed_top_z"], rmin, keep, rmin - keep))
    # door geometry
    mid, half = _ang_270()
    c, d, n = pillar_frame(330)
    a_pipe = math.degrees(math.atan2(c.y - AC.y, c.x - AC.x))
    arc = RF * math.radians(2 * abs(a_pipe - mid))
    print("CHECK front arc: centre (%.1f, %.1f), R %.1f (fabric line R %.1f); door width along the fabric line %.0f mm "
          "between the pipe tangent points" % (AC.x, AC.y, AR, RF, arc))
    print("CHECK edge segments z: %s; fold line z %.1f" % (", ".join("%.0f-%.0f" % s for s in SEGS), Z_FOLD))
    for k in (0, 1):
        a, b = SEGS[k], SEGS[3 - k]
        print("CHECK fold: segment %d (z %.0f-%.0f) lands on segment %d (z %.0f-%.0f): centre offset %.2f mm" % (
            k + 1, 2 * Z_FOLD - a[1], 2 * Z_FOLD - a[0], 4 - k, b[0], b[1], (2 * Z_FOLD - (a[0] + a[1]) / 2) - (b[0] + b[1]) / 2))
    print("CHECK folded: bottom bar ends up at z %.0f-%.0f; open below z %.0f (fold loop) = %.0f mm above the bed" % (
        2 * Z_FOLD - bb.BoundBox.ZMax, 2 * Z_FOLD - DR["bb_z0"], Z_FOLD - 5, Z_FOLD - 5 - P["bed_top_z"]))
    D = DR
    stack = D["cover_t"] + D["fab"] + D["base_t"]
    nut0 = stack - D["nut_depth"]
    print("CHECK clamp stack %.1f mm: nut at %.1f-%.1f from the cover face, M3x8 tip at 8.0 (engages %.1f of 2.4, %.1f inside the inner face)" % (
        stack, nut0, nut0 + 2.4, min(2.4, 8 - nut0), stack - 8))
    print("CHECK door fabric to cut: ~%.0f wide (incl. 10 mm past each tangent point) x ~%.0f tall (lip to lid + 25 for the top clamp)" % (
        arc + 20, P["lid_z0"] - DR["bb_z0"] + 25))

    for nme, sh in parts.items():
        add(nme, sh, "#ef6c00,0" if "base" in nme or "clip" in nme else "#ffb74d,0")
    add("ref_Door_fabric", fabric_closed(), "#c62828,60")
    add("ref_Pipes", pipes, "#6a1b9a,40")
    add("ref_Towers", refs["towers"], "#37474f,60")
    add("ref_Sockets", Part.makeCompound([refs["top sockets"], refs["bottom sockets"]]), "#ef6c00,30")
    add("ref_Floor_ledge", refs["floor ledge"], "#ef6c00,40")
    add("ref_Lid", refs["lid"], "#ffb74d,50")
    doc.recompute()
    doc.saveAs(OUT)
    os.makedirs(REVIEW, exist_ok=True)
    for n, sh in print_parts().items():
        _export(sh, os.path.join(REVIEW, n + ".stl"))
    print("CHECK saved", OUT, "and STLs in", REVIEW)


if not os.environ.get("DOOR_NO_MAIN"):
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
