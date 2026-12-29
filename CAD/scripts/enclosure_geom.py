"""Shared enclosure geometry: parameters and helpers used by every enclosure generator.

enclosure_skeleton.py (concept), floor_ledge.py, ... import this. Change PARAMS here.
"""
import math
import os

import FreeCAD as App
import Part

PARAMS = {
    # frame / bed reference (measured in kossel.FCStd)
    "cx": -1.43, "cy": 2.54,       # bed + frame centre
    "table_z": -41.0,
    "floor_z": 63.0,               # top of bottom side covers = chamber floor
    "tower_top_z": 680.0,
    "bed_top_z": 78.7,
    # effector keep-out (measured: effector edge up to 44.6 mm from nozzle, FLY Eddy side)
    "eff_r": 44.6,
    "orca_r": 115.0,               # OrcaSlicer bed limit, diameter 230
    "klipper_r": 142.0,            # print_radius (needed for screw probing toward the towers)
    "keepout_top_z": 559.0,        # nozzle max 370.7 + toolhead top 188 above the tip (XT30 plug on the front toolboard mount; back mount 170)
    "wall_margin": 5.0,
    # outline
    "pillar_r": 223.0,             # pipe centre radius at the tower directions
    "pipe_d": 16.3,
    "fabric_t": 1.0,
    # top
    "lid_z0": 680.0,               # underside of the printed lid = top of the towers, top corners and top frame
    "lid_t": 4.0,
    "top_skirt_h": 30.0,           # skirt hangs from the lid edge (part of each lid sector, lid.py)
    "pipe_top_z": 679.0,           # pipe top, 1 mm under the lid (pipe 616 mm)
    "floor_ledge_t": 3.0,
    "hub_r": 25.0,                 # umbilical / PTFE pass-through in the lid centre
    # cage (DV-style, hex perforated walls; holes not modelled yet)
    "cage_R": 141.0,               # hexagon circumradius (flat-to-flat 244): the post screws land on the top-frame slots (cage.py)
    "cage_h": 90.0,
    "cage_t": 3.0,
    "tft": (106.0, 64.0, 15.0),    # FLY-TFT V2 3.5": board 98x56x8.4, M3 holes 92.33x50.42 (reference/fly_tft); +4 mm bezel each side
    "mmu": (130.0, 90.0, 110.0),   # Pico MMU on its NEMA17, approximate
    "spool_d": 200.0, "spool_w": 75.0,
    # printer beds for the fit check
    "beds": ((195.0, 235.0),),     # Neptune 3 Switchwire (binding constraint, R1)
}
P = PARAMS
TOWER_ANGLES = (90.0, 210.0, 330.0)


def V(x, y, z=0.0):
    return App.Vector(x, y, z)


def pol(r, deg, z=0.0):
    return V(P["cx"] + r * math.cos(math.radians(deg)), P["cy"] + r * math.sin(math.radians(deg)), z)


def outline_face(extra=0.0):
    """3 arcs through the pillar centres, bowing out to the mid-side wall line. extra = outward offset."""
    pr = P["pipe_d"] / 2
    mid_r = P["orca_r"] + P["eff_r"] + P["wall_margin"] - pr  # centreline so that the fabric inner face = mid wall line
    edges = []
    for i, a in enumerate(TOWER_ANGLES):
        b = TOWER_ANGLES[(i + 1) % 3]
        m = (a + b) / 2 + (180 if b < a else 0)
        edges.append(Part.Arc(pol(P["pillar_r"], a), pol(mid_r, m), pol(P["pillar_r"], b)).toShape())
    face = Part.Face(Part.Wire(edges))
    return face.makeOffset2D(extra) if extra else face


# Printed parts the owner has test-printed and passed (SPEC.md section 6a). Their STLs are release files.
APPROVED_STLS = {
    "pillar_socket_bottom_x3.stl", "pillar_socket_top_x3.stl",
    "floor_ledge_a_x2.stl", "floor_ledge_b_x2.stl", "ledge_bracket_x3.stl",
    "front_floor_ledge_a_x1.stl", "front_floor_ledge_b_x1.stl",          # front pair with lip magnets (owner, 2026-12-26)
    "lid_sector_a_x3.stl", "lid_sector_b_x3.stl",
    "door_jamb_clip_x8.stl", "pillar_clamp_x6.stl", "clamp_strip_x10.stl",
    "door_bottom_base_x5.stl", "door_bottom_cover_x5.stl",               # five-piece bar (owner, 2026-12-26); replaces the two halves
    "door_edge_base_x8.stl", "door_edge_cover_x8.stl",
    "pipe_extension_x1.stl",
    # cage D (owner, 2026-12-19); cage_front with the real TFT (owner, 2026-12-21)
    "cage_corner_back_x1.stl", "cage_corner_x2.stl", "cage_side_x2.stl",
    "cage_deck_a_x2.stl", "cage_deck_b_x2.stl", "cage_deck_front_a_x1.stl", "cage_deck_front_b_x1.stl",
    "pi_tray_x1.stl", "tray_blank_x2.stl", "cable_clip_x4.stl",
    "lid_hub_guide_x1.stl", "hub_seal_ring_x1.stl", "hub_seal_tpu_x1.stl", "spool_mount_x1.stl", "cage_front_x1.stl",
    "tft_fit_test_x1.stl",                                               # released as a test print for the TFT (owner, 2026-12-26)
    "spool_mount_thread_test_x1.stl",                                    # released as a test print for the thread (owner, 2026-12-28)
}
# The ones printed in the accent colour (approved or still in review): their file name gets the "[a]_" prefix.
# Approved parts of the cage on the lid: these go to STLs/Top_Cage, the other approved parts to STLs/Enclosure
# (owner, 2026-12-28). The lid hub guide and its seal close the lid, so they stay with the enclosure.
CAGE_STLS = {"cage_corner_back_x1.stl", "cage_corner_x2.stl", "cage_side_x2.stl",
             "cage_deck_a_x2.stl", "cage_deck_b_x2.stl", "cage_deck_front_a_x1.stl", "cage_deck_front_b_x1.stl",
             "pi_tray_x1.stl", "tray_blank_x2.stl", "cable_clip_x4.stl", "spool_mount_x1.stl", "cage_front_x1.stl",
             "tft_fit_test_x1.stl", "spool_mount_thread_test_x1.stl"}
ACCENT_STLS = {"clamp_strip_x10.stl", "ledge_bracket_x3.stl", "door_bottom_cover_x5.stl", "door_edge_cover_x8.stl",
               "spool_mount_x1.stl", "hub_seal_ring_x1.stl", "hub_seal_tpu_x1.stl", "cage_front_x1.stl"}


def approved_prefixes():
    """{object-name prefix in enclosure.FCStd: True if accent} for the approved parts (used to colour them)."""
    import re
    out = {}
    for name in APPROVED_STLS:
        stem = re.sub(r"(_[ab])?_x\d+\.stl$", "", name)
        out[stem.replace("pillar_socket_", "PillarSocket_") + "_"] = name in ACCENT_STLS
    return out


def stl_path(path):
    """Where an exported STL belongs: STLs/Top_Cage or STLs/Enclosure once approved, otherwise the path given (CAD/review)."""
    name = os.path.basename(path)
    if name not in APPROVED_STLS:
        return os.path.join(os.path.dirname(path), ("[a]_" if name in ACCENT_STLS else "") + name)
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "STLs", "Top_Cage" if name in CAGE_STLS else "Enclosure")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, ("[a]_" if name in ACCENT_STLS else "") + name)


def add(doc, group, name, shape, color, transparency=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    group.addObject(o)
    o.addProperty("App::PropertyString", "ViewColor", "Concept").ViewColor = "%s,%d" % (color, transparency)
    return o


def min_rect(shape):
    """Smallest XY bounding rectangle over rotations (for print-bed fit)."""
    pts = [v.Point for v in shape.Vertexes]
    for e in shape.Edges:
        try:
            pts += e.discretize(12)
        except Exception:                 # some fillet seam edges refuse; their ends are in pts already
            pass
    best = None
    for deg in range(0, 180, 2):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        xs = [p.x * c - p.y * s for p in pts]
        ys = [p.x * s + p.y * c for p in pts]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        if best is None or w * h < best[0] * best[1]:
            best = (max(w, h), min(w, h))
    return best


def fits(rect):
    a, b = rect
    return [("%gx%g" % bed) for bed in P["beds"] if (a <= max(bed) and b <= min(bed))]


def wedge(c0, a0, a1):
    """Vertical prism covering the angular sector a0..a1 (deg) around c0."""
    n = max(2, int((a1 - a0) / 20) + 1)
    pts = [c0] + [pol(600, a0 + (a1 - a0) * i / (n - 1)) for i in range(n)] + [c0]
    w = Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, 3000))
    w.translate(V(0, 0, -1000))
    return w


def add_split(doc, group, name, shape, color, transparency, cuts):
    """Split shape into sectors at the given angles; returns the created objects."""
    objs = []
    for k in range(len(cuts)):
        a0, a1 = cuts[k], cuts[(k + 1) % len(cuts)]
        if a1 <= a0:
            a1 += 360
        piece = shape.common(wedge(V(P["cx"], P["cy"]), a0, a1))
        if piece.Volume > 1:
            objs.append(add(doc, group, "%s_%d" % (name, k), piece, color, transparency))
    return objs


SIX = [90, 150, 210, 270, 330, 30]


def hull_face(points):
    pts = sorted(set((round(p.x, 2), round(p.y, 2)) for p in points))

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    h = lo[:-1] + up[:-1]
    return Part.Face(Part.makePolygon([V(x, y) for x, y in h] + [V(*h[0])]))




# ---------------- fabric clamp strips (clip_strip.py) ----------------
# The fabric's top and bottom edges are clamped to the outer face of the lid skirt and of the
# floor-ledge lip by curved printed strips, screwed with M3 button heads into heat-set inserts in
# bosses on the inside of the skirt / lip (owner, 2026-12-04; replaced the snap-on bead clips, whose
# lips were far too stiff to snap). Two V ridges on the strip pinch the fabric. n = outward from the
# fabric line (= skirt / lip outer face), t = height from the strip centre.
CLAMP = {
    "z_top": 665.0,      # on the lid skirt (z 650..680)
    "z_bot": 72.5,       # on the floor-ledge lip (z 66.15..78.15)
    "strip_t": 3.0, "strip_h": 10.0,
    "strip_n0": 0.6,     # strip inner face: fabric 0.3 + 0.3; the ridges press the fabric to 0.1
    "ridge_h": 0.4, "ridge_tz": 3.0,   # V ridges (45 deg) at t = +-3
    "end_s": 26.0,       # strips stop this far from the pipe (clear of the sockets and ledge screws)
    "screw_s": (15.0, 65.0, 115.0, 165.0),   # screws along each half arc, from the arc's middle
    "hole": 3.4,
    "hole_slot": 0.5,    # strip holes are slots this much longer than round, along the strip
    "insert_d": 4.4, "insert_depth": 5.5,    # owner's M3x5x4 inserts (pillar_socket.SP)
    "boss_w": 9.0, "boss_h": 9.0, "boss_in": 4.0,   # boss on the inside face: 2.3 wall round the insert
}


def clamp_screw_angles(centre, radius):
    """Screw angles (deg, around the front arc's centre) along the front arc, both halves."""
    _, _, mid = arc_span_deg(centre)
    out = []
    for s in CLAMP["screw_s"]:
        d = math.degrees(s / radius)
        out += [mid - d, mid + d]
    return sorted(out)


def _radial_frame(centre, a_deg):
    a = math.radians(a_deg)
    u = V(math.cos(a), math.sin(a), 0)
    w = V(-math.sin(a), math.cos(a), 0)
    return u, w


def _nz_block(centre, radius, a_deg, nz_poly, width):
    """Polygon in (n, z) at angle a_deg, extruded +-width/2 along the arc tangent."""
    u, w = _radial_frame(centre, a_deg)
    base = V(centre.x, centre.y, 0)
    pts = [base + u * (radius + n) + V(0, 0, z) - w * (width / 2) for n, z in nz_poly]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(w * width)


def clamp_bosses(z, wall_t, z_floor=None, chamfer_up=False, arcs=(0, 1, 2)):
    """Insert bosses on the inside of the skirt / lip at every screw. z_floor: extend the boss down to
    this z (ledge: sits on the plate). chamfer_up: 45 deg top face (lid: printed upside down, so the
    boss's top is the print's underside)."""
    c, r = front_arc_frame()
    rf = r + P["pipe_d"] / 2
    n_in, n_out = -wall_t - CLAMP["boss_in"], -wall_t + 0.5
    hz = CLAMP["boss_h"] / 2
    z0 = z_floor if z_floor is not None else z - hz
    z1 = z + hz
    if chamfer_up:
        poly = [(n_out, z0), (n_in, z0), (n_in, z1), (-wall_t, z1 + CLAMP["boss_in"]), (n_out, z1 + CLAMP["boss_in"])]
    else:
        poly = [(n_out, z0), (n_in, z0), (n_in, z1), (n_out, z1)]
    one = [_nz_block(c, rf, a, poly, CLAMP["boss_w"]) for a in clamp_screw_angles(c, rf)]
    return _rot_arcs(one, arcs)


# Magnets between the floor-ledge lip and the door's bottom bar (owner, 2026-12-18): 8 x 2 discs, so the bar
# snaps onto the lip. One at the middle of each bar piece except the middle one (the ledge joint is there).
# The bar is "pieces" equal pieces and ends end_s from the pipe tangent points (door.py uses these two numbers).
# Front arc only: the front ledge pieces are their own parts, without the unused clamp-strip insert bosses.
LEDGE_MAG = {"pieces": 5, "end_s": 26.0, "z": 71.0, "d": 8.2, "h": 2.1, "boss_w": 11.0, "boss_in": 1.5}


def ledge_mag_s(rf=None):
    """Magnet positions along each half of the front arc, from its middle (mm on the fabric line)."""
    c, r = front_arc_frame()
    rf = r + P["pipe_d"] / 2
    a0, a1, mid = arc_span_deg(c)
    step = 2 * (rf * math.radians(a1 - mid) - LEDGE_MAG["end_s"]) / LEDGE_MAG["pieces"]
    return [k * step for k in range(1, LEDGE_MAG["pieces"] // 2 + 1)]


def _ledge_mag_angles(c, rf):
    _, _, mid = arc_span_deg(c)
    return sorted(mid + sg * math.degrees(q / rf) for q in ledge_mag_s() for sg in (-1, 1))


def radial_teardrop(c, a_deg, r_face, z, d, depth, apex_up):
    """Pocket of diameter d from the cylinder face at radius r_face around c, depth > 0 inward (towards c),
    < 0 outward, with a 45 deg peaked roof (apex_up = +1 world up, -1 down) for printing sideways."""
    u, w = _radial_frame(c, a_deg)
    rr = d / 2
    k = rr / math.sqrt(2)
    p0 = V(c.x, c.y, z) + u * r_face
    ax = u * (-1 if depth > 0 else 1)
    cyl = Part.makeCylinder(rr, abs(depth), p0, ax)
    tri = [p0 - w * k + V(0, 0, apex_up * k), p0 + w * k + V(0, 0, apex_up * k), p0 + V(0, 0, apex_up * rr * math.sqrt(2))]
    return cyl.fuse(Part.Face(Part.makePolygon(tri + [tri[0]])).extrude(ax * abs(depth)))


def ledge_magnet_bosses(wall_t, z_floor, z_top, arcs=(0,)):
    """Bosses inside the lip behind the magnet pockets, standing on the plate."""
    c, r = front_arc_frame()
    rf = r + P["pipe_d"] / 2
    M = LEDGE_MAG
    poly = [(-wall_t + 0.5, z_floor), (-wall_t - M["boss_in"], z_floor), (-wall_t - M["boss_in"], z_top), (-wall_t + 0.5, z_top)]
    return _rot_arcs([_nz_block(c, rf, a, poly, M["boss_w"]) for a in _ledge_mag_angles(c, rf)], arcs)


def ledge_magnet_pockets(arcs=(0,)):
    """Magnet pockets in the lip's outer face (teardrop roof up: the ledge prints lip up)."""
    c, r = front_arc_frame()
    rf = r + P["pipe_d"] / 2
    M = LEDGE_MAG
    return _rot_arcs([radial_teardrop(c, a, rf + 0.01, M["z"], M["d"], M["h"] + 0.01, 1) for a in _ledge_mag_angles(c, rf)], arcs)


def clamp_insert_holes(z, apex_up, arcs=(0, 1, 2)):
    """Insert holes from the outer face inward (teardrop roof: apex_up = +1 world up, -1 world down)."""
    c, r = front_arc_frame()
    rf = r + P["pipe_d"] / 2
    rr = CLAMP["insert_d"] / 2
    dep = CLAMP["insert_depth"]
    out = []
    for a in clamp_screw_angles(c, rf):
        u, w = _radial_frame(c, a)
        p0 = V(c.x, c.y, z) + u * (rf + 0.01)
        cyl = Part.makeCylinder(rr, dep + 0.01, p0, u * -1)
        k = rr / math.sqrt(2)
        tri = [p0 - w * k + V(0, 0, apex_up * k), p0 + w * k + V(0, 0, apex_up * k), p0 + V(0, 0, apex_up * rr * math.sqrt(2))]
        prism = Part.Face(Part.makePolygon(tri + [tri[0]])).extrude(u * -(dep + 0.01))
        out.append(cyl.fuse(prism))
    return _rot_arcs(out, arcs)


def _rot_arcs(shapes, arcs):
    cm = V(P["cx"], P["cy"], 0)
    res = []
    for k in arcs:
        for sh in shapes:
            g = sh.copy()
            g.rotate(cm, V(0, 0, 1), 120 * k)
            res.append(g)
    return Part.makeCompound(res)


def front_arc_frame():
    """(centre, radius) of the front arc through the pipe centres (the others are it rotated by 120/240)."""
    m = pol(P["orca_r"] + P["eff_r"] + P["wall_margin"] - P["pipe_d"] / 2, 270)
    for e in outline_face().Edges:
        if e.distToShape(Part.Vertex(m))[0] < 0.01:
            return e.Curve.Center, e.Curve.Radius
    raise RuntimeError("front arc not found")


def prof_face(prof, offset=0.0):
    """2D (n, t) profile as a face in the XY plane (x = n, y = t); offset > 0 grows it."""
    f = Part.Face(Part.makePolygon([V(a, b) for a, b in prof] + [V(*prof[0])]))
    return f.makeOffset2D(offset, join=2) if offset else f


def revolve_prof(face2d, centre, radius, z, a0, a1):
    """Sweep a (n, t) profile face around a vertical axis through centre: n -> radius + n, t -> z + t,
    from angle a0 to a1 (deg, around centre)."""
    f = face2d.copy()
    f.rotate(V(0, 0, 0), V(1, 0, 0), 90)            # (n, t, 0) -> (n, 0, t)
    f.translate(V(radius, 0, z))
    f.rotate(V(0, 0, 0), V(0, 0, 1), a0)
    f.translate(V(centre.x, centre.y, 0))
    return f.revolve(V(centre.x, centre.y, 0), V(0, 0, 1), a1 - a0)


def arc_span_deg(centre):
    """Angles (around the arc centre) of the front arc's two pipe centres and its middle."""
    a = [math.degrees(math.atan2(pol(P["pillar_r"], d).y - centre.y, pol(P["pillar_r"], d).x - centre.x)) for d in (210, 330)]
    m = math.degrees(math.atan2(pol(150, 270).y - centre.y, pol(150, 270).x - centre.x))
    return min(a), max(a), m


# ---------------- finishing pass (cosmetic rounding, print-safe) ----------------

_FINISH_CACHE = {}


def _edge_faces(shape, e):
    fs = shape.ancestorsOfType(e, Part.Face)
    out = []
    for f in fs:
        if not any(f.isSame(g) for g in out):
            out.append(f)
    return out


def _normal_at(f, p):
    u, v = f.Surface.parameter(p)
    n = f.normalAt(u, v)
    return n


def _convex(shape, e, f1, f2, eps=0.05):
    p = e.valueAt((e.FirstParameter + e.LastParameter) / 2)
    n1, n2 = _normal_at(f1, p), _normal_at(f2, p)
    if n1.getAngle(n2) < math.radians(15):          # tangent / nearly flat: nothing to round
        return False, None, None
    q = p + (n1 - n2) * eps
    return not shape.isInside(q, 1e-4, False), n1, n2


def finish(shape, up, r_side=2.0, r_top=0.8, avoid=(), gap=0.6, min_len=3.0, min_arc_r=6.5, label=""):
    """Round the corners that cannot make an overhang, in the part's PRINT orientation (up = the
    print's +Z, in the shape's own coordinates):
      - convex edges parallel to up ("vertical" corners): r_side, smaller where a face is narrow
      - convex edges where a top face (normal = up) meets a wall (normal across up): r_top
    Bottom edges are left sharp (the slicer's elephant-foot compensation handles them). Edges within
    gap of any shape in avoid (joints, mating faces) are left sharp, so are holes and small round
    features (arc radius < min_arc_r). Fillets that OCC refuses are skipped one by one."""
    import os
    if os.environ.get("NO_FINISH"):
        return shape.copy()
    up = V(up.x, up.y, up.z)
    up.normalize()
    key = (label, round(shape.Volume, 3), tuple(round(x, 3) for x in (shape.BoundBox.XMin, shape.BoundBox.YMin,
           shape.BoundBox.ZMin, shape.BoundBox.XMax, shape.BoundBox.YMax, shape.BoundBox.ZMax)),
           tuple(round(x, 4) for x in up), r_side, r_top)
    if key in _FINISH_CACHE:
        return _FINISH_CACHE[key].copy()
    av = Part.makeCompound(list(avoid)) if avoid else None

    def pick(s):
        side, top = [], []
        for e in s.Edges:
            if e.Length < min_len or e.Degenerated:
                continue
            fs = _edge_faces(s, e)
            if len(fs) != 2:
                continue
            ok, n1, n2 = _convex(s, e, fs[0], fs[1])
            if not ok:
                continue
            c = e.Curve
            if isinstance(c, (Part.Circle, Part.ArcOfCircle)) and c.Radius < min_arc_r:
                continue
            mid = e.valueAt((e.FirstParameter + e.LastParameter) / 2)
            if av is not None and Part.Vertex(mid).distToShape(av)[0] < gap:     # edge lies on a joint / mating face
                continue
            if isinstance(c, Part.Line) and abs(abs((e.Vertexes[-1].Point - e.Vertexes[0].Point).normalize().dot(up)) - 1) < 1e-4:
                w = min(f.Area / e.Length for f in fs)          # rough width of the narrower face
                r = min(r_side, 0.4 * w)
                if r >= 0.5:
                    side.append((mid, r))
                continue
            d1, d2 = n1.dot(up), n2.dot(up)
            if (d1 > 0.999 and abs(d2) < 0.05) or (d2 > 0.999 and abs(d1) < 0.05):
                if all(f.Area / e.Length > 3 * r_top for f in fs):
                    top.append((mid, r_top))
        return side, top

    def find(s, mid):
        best = None
        for e in s.Edges:
            d = e.distToShape(Part.Vertex(mid))[0]
            if d < 1e-3 and (best is None or d < best[0]):
                best = (d, e)
        return best[1] if best else None

    def apply(s, items):
        """Fillet items [(mid, r)], same r together, falling back to one at a time."""
        done = 0
        for r in sorted({round(r, 2) for _, r in items}, reverse=True):
            mids = [m for m, rr in items if round(rr, 2) == r]
            es = [e for e in (find(s, m) for m in mids) if e is not None]
            try:
                t = s.makeFillet(r, es)
                if t.isValid() and len(t.Solids) == 1 and t.Volume < s.Volume:
                    s, done = t, done + len(es)
                    continue
            except Exception:
                pass
            for m in mids:
                e = find(s, m)
                if e is None:
                    continue
                try:
                    t = s.makeFillet(r, [e])
                    if t.isValid() and len(t.Solids) == 1 and t.Volume < s.Volume:
                        s, done = t, done + 1
                except Exception:
                    pass
        return s, done

    s = shape.copy()
    if len(s.Solids) == 1:
        s = s.Solids[0]
    side, _ = pick(s)
    s, n_side = apply(s, side)
    _, top = pick(s)
    s, n_top = apply(s, top)
    s = s.removeSplitter() if hasattr(s, "removeSplitter") else s
    print("FINISH %-28s side %d/%d, top %d/%d, volume %.0f -> %.0f mm3" % (
        label, n_side, len(side), n_top, len(top), shape.Volume, s.Volume))
    _FINISH_CACHE[key] = s
    return s.copy()


def radial_plane(c0, deg, r=700.0, z0=-200.0, z1=1200.0):
    """Vertical half-plane from c0 at angle deg: marks a joint for finish(avoid=...)."""
    u = V(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)
    a, b = V(c0.x, c0.y, 0), V(c0.x + r * u.x, c0.y + r * u.y, 0)
    pts = [a + V(0, 0, z0), b + V(0, 0, z0), b + V(0, 0, z1), a + V(0, 0, z1)]
    return Part.Face(Part.makePolygon(pts + [pts[0]]))


def x_plane(x):
    """The plane x = const (the mirror plane of left/right halves)."""
    pts = [V(x, -800, -200), V(x, 800, -200), V(x, 800, 1200), V(x, -800, 1200)]
    return Part.Face(Part.makePolygon(pts + [pts[0]]))
