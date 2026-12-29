"""Electronics cage on the lid, with the spool holder on top (SPEC.md sections 5 and 6).

DRAFT for owner review (2026-12-03). DV-style hex prism standing on the lid. It is outside the
chamber and vented.

  cage_post_x6           corner posts (one per hex vertex). Each stands over a top-frame
                         extrusion and is held by 1x M4x16 button head through the post foot and
                         the lid into a drop-in T-nut in the extrusion's top slot. The screw
                         head sits in a pocket that opens into the cage, so a hex key reaches it.
                         M3 heat-set inserts: 4 for the wall panels, 1 on top for the top plate.
  cage_panel_*           6 wall panels, 3 mm, mitred at the corners, 4x M3x8 into the posts:
                           tft      front (270): window for the FLY-TFT 3.5" V2 and 4 standoffs
                                    with M3 inserts on its hole pattern 92.33 x 50.42
                           pi       back (90): Raspberry Pi 4 standoffs (58 x 49, M2.5 inserts),
                                    hex vents, and a notch at the bottom for the 24 V + USB cables.
                                    The FLY-G2T sits on the Pi as a HAT; 45 mm stack clearance is kept free.
                           mount x2 rear-left / rear-right (150 / 30): hex vents and a 5 x 3 grid of
                                    M3 insert bosses (20 mm across, 25 mm up): the 5 V buck on one,
                                    the other free (e.g. an EBB42 for the Pico MMU, or any add-on)
                           vent x2  front-left / front-right (210 / 330): hex vents
  cage_top_*             top plate in 3 pieces, 4 mm, with joint ribs bolted together like the
                         lid. A PC4-M10 push-fit fitting for the PTFE sits in front of the spool.
  spool_frame_x2,        roller spool holder: 2 frames, 2 rollers (each with two 608 bearings) on
  spool_roller_x2        M8 bolts. Any spool from about 140 to 250 mm across and up to about 95 mm
                         wide rests on the two rollers. It needs no hub adapter.

Run headless (writes CAD/build/enclosure_cage.FCStd, CAD/review/*.stl or STLs/Enclosure/*.stl, prints CHECK lines):
  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD \
      "<project>/CAD/scripts/cage.py"
"""
import math
import os
import sys

import FreeCAD as App
import Part

for k in ("SOCKET_NO_MAIN", "LEDGE_NO_MAIN", "LID_NO_MAIN"):
    os.environ[k] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pillar_socket as ps  # noqa: E402
import lid as lidmod  # noqa: E402
from enclosure_geom import P, V, pol, min_rect, fits, wedge, finish, radial_plane  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
KOSSEL = os.path.join(CAD, "kossel.FCStd")
OUT = os.path.join(CAD, "build", "enclosure_cage.FCStd")
REVIEW = os.path.join(CAD, "review")

CG = {
    "R": P["cage_R"],             # 141: vertex radius. Apothem 122.1, so the M4 post screw lands on the extrusion slot
    "h": P["cage_h"],             # 90, walls z 684..774
    "t": P["cage_t"],             # 3
    "z0": P["lid_z0"] + P["lid_t"],
    "top_t": 4.0,
    "gap": 0.2,
    "post_r": 21.0,               # post = inner hex corner within 21 mm of the vertex
    "post_screw_r": lidmod.LD["cage_post_r"],   # 131.5 on the vertex bisector = slot centreline (n 113.9)
    "post_foot": 8.0,             # M4 head pocket above the foot
    "pocket_h": 16.0,
    "pocket_w": 9.0,
    "panel_screw_u": 17.0,        # from the outer vertex
    "panel_screw_z": (20.0, 70.0),
    "top_insert_r": 128.0,
    "insert_d": 4.4, "insert_depth": 5.5, "m3": 3.4, "m4": 4.5,   # M3x5x4 inserts (owner), hole as pillar_socket.SP
    # vents
    "vent_af": 8.0, "vent_rib": 2.5, "vent_margin_u": 25.0, "vent_margin_z": 9.0,
    # TFT (FLY-TFT V2 3.5": board 98 x 56, M3 holes 92.33 x 50.42, reference/fly_tft)
    "tft_holes": (92.33, 50.42),
    "tft_window": (80.0, 52.0),   # >= the 3.5" 480x320 visible area 73.4 x 49.0; check against the real screen
    "tft_standoff": 4.0,          # = display module thickness in front of the PCB (measure)
    "tft_boss_d": 7.2,             # 1.4 wall round the 4.4 insert hole
    # Pi 4: 85 x 56, M2.5 holes 58 x 49
    "pi_holes": (58.0, 49.0),
    "pi_standoff": 6.0,
    "pi_stack": 45.0,             # Pi 4 + FLY-G2T HAT on the GPIO header: clearance depth from the Pi's back to the HAT top, plus cables
    "pi_insert_d": 3.6, "pi_insert_depth": 4.0,
    "pi_boss_d": 6.5,
    "cable_notch": (26.0, 14.0, 28.0),   # width, height, u position (24 V pair + 2 USB), clear of the post
    # universal mount grid
    "grid_u": (-40.0, -20.0, 0.0, 20.0, 40.0),
    "grid_z": (20.0, 45.0, 70.0),
    "grid_boss_d": 8.0, "grid_boss_h": 4.0,
    # top plate
    "rib_t": 3.0, "rib_h": 10.0, "rib_r0": 10.0, "joint_gap": 0.15,
    "rib_bolts_r": (40.0, 95.0),
    "ptfe_xy": (10.0, -30.0),     # from the centre; PC4-M10 fitting
    "ptfe_hole": 10.2,
    # spool holder (rollers along x, spool axis along x)
    "roll_y": (0.0, 80.0),        # roller axes, y from the centre
    "roll_z": 20.0,               # roller axis above the top plate
    "roll_od": 28.0, "brg_od": 22.0, "brg_w": 7.0,
    "frame_in_x": 50.0,           # frames' inner faces at x = +-50 (spool up to ~95 mm wide)
    "frame_t": 6.0, "frame_y": (-22.0, 95.0), "frame_h": 36.0,
    "foot_w": 14.0, "foot_t": 5.0, "foot_holes_y": (-12.0, 85.0),
}
FLATS = {30: "mount", 90: "pi", 150: "mount", 210: "vent", 270: "tft", 330: "vent"}
FLAT_NAMES = {30: "rear_right", 90: "back", 150: "rear_left", 210: "front_left", 270: "front", 330: "front_right"}


def C():
    return V(P["cx"], P["cy"], 0)


def apothem():
    return CG["R"] * math.cos(math.radians(30))


def hex_face(R, z=0.0):
    pts = [pol(R, 60 * k, z) for k in range(6)]
    return Part.Face(Part.makePolygon(pts + [pts[0]]))


def to_flat(shape, phi):
    """Panel-local (x = u along the flat, y = w outward, w = 0 on the outer face; z from the cage floor) -> global."""
    g = shape.copy()
    g.rotate(V(0, 0, 0), V(0, 0, 1), phi - 90)
    a = math.radians(phi)
    g.translate(V(P["cx"] + apothem() * math.cos(a), P["cy"] + apothem() * math.sin(a), CG["z0"]))
    return g


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def hex_prism(u, z, af, w0, w1):
    """Hexagonal hole along w (flat-to-flat af, pointy top), centred at (u, z) in panel-local coords."""
    r = af / math.sqrt(3)
    pts = [V(u + r * math.cos(math.radians(30 + 60 * k)), w0, z + r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    f = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return f.extrude(V(0, w1 - w0, 0))


def panel_blank():
    R, t, h, g = CG["R"], CG["t"], CG["h"], CG["gap"]
    half = R / 2 - g
    k = math.tan(math.radians(30))           # mitre: inner face is shorter by t*tan30 each end
    pts = [V(-half, 0, 0), V(half, 0, 0), V(half - t * k, -t, 0), V(-half + t * k, -t, 0)]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, h))


def panel_screw_points():
    """(u, z) of the 4 panel screws, panel-local."""
    u = CG["R"] / 2 - CG["panel_screw_u"]
    return [(s * u, z) for s in (-1, 1) for z in CG["panel_screw_z"]]


def vents(keep):
    """Hex vent prisms over the vent area, skipping circles keep = [(u, z, r)]."""
    L = CG
    pitch = L["vent_af"] + L["vent_rib"]
    dz = pitch * math.sqrt(3) / 2
    u0, u1 = -L["R"] / 2 + L["vent_margin_u"], L["R"] / 2 - L["vent_margin_u"]
    z0, z1 = L["vent_margin_z"], L["h"] - L["vent_margin_z"]
    r = L["vent_af"] / math.sqrt(3)
    out = []
    row = 0
    z = z0 + r
    while z + r <= z1:
        u = -((u1 - u0) // pitch) * pitch / 2 + (pitch / 2 if row % 2 else 0)
        while u <= u1 - L["vent_af"] / 2:
            if u >= u0 + L["vent_af"] / 2 and all(math.hypot(u - ku, z - kz) > kr + r for ku, kz, kr in keep):
                out.append(hex_prism(u, z, L["vent_af"], -L["t"] - 1, 1))
            u += pitch
        z += dz
        row += 1
    return out


def build_panel(kind):
    """Returns the panel in panel-local coords."""
    L = CG
    t, h = L["t"], L["h"]
    p = panel_blank()
    cuts, adds = [], []
    keep = [(u, z, 5.0) for u, z in panel_screw_points()]
    if kind == "tft":
        ww, wh = L["tft_window"]
        cuts.append(box(-ww / 2, ww / 2, -t - 1, 1, h / 2 - wh / 2, h / 2 + wh / 2))
        hx, hz = L["tft_holes"]
        for su in (-1, 1):
            for sz in (-1, 1):
                u, z = su * hx / 2, h / 2 + sz * hz / 2
                adds.append(Part.makeCylinder(L["tft_boss_d"] / 2, L["tft_standoff"] + 0.01, V(u, -t + 0.01, z), V(0, -1, 0)))
                cuts.append(Part.makeCylinder(L["insert_d"] / 2, L["insert_depth"], V(u, -t - L["tft_standoff"] - 0.01, z), V(0, 1, 0)))
    elif kind == "pi":
        hx, hz = L["pi_holes"]
        pts = [(su * hx / 2, h / 2 + 3 + sz * hz / 2) for su in (-1, 1) for sz in (-1, 1)]
        for u, z in pts:
            adds.append(Part.makeCylinder(L["pi_boss_d"] / 2, L["pi_standoff"] + 0.01, V(u, -t + 0.01, z), V(0, -1, 0)))
            cuts.append(Part.makeCylinder(L["pi_insert_d"] / 2, L["pi_insert_depth"], V(u, -t - L["pi_standoff"] - 0.01, z), V(0, 1, 0)))
            keep.append((u, z, 5.0))
        nw, nh, nu = L["cable_notch"]
        cuts.append(box(nu - nw / 2, nu + nw / 2, -t - 1, 1, -1, nh))
        keep.append((nu, nh / 2, nw / 2 + 3))
        cuts += vents(keep)
    elif kind == "mount":
        for u in L["grid_u"]:
            for z in L["grid_z"]:
                adds.append(Part.makeCylinder(L["grid_boss_d"] / 2, L["grid_boss_h"] + 0.01, V(u, -t + 0.01, z), V(0, -1, 0)))
                cuts.append(Part.makeCylinder(L["insert_d"] / 2, L["insert_depth"], V(u, -t - L["grid_boss_h"] - 0.01, z), V(0, 1, 0)))
                keep.append((u, z, 5.0))
        cuts += vents(keep)
    else:
        cuts += vents(keep)
    for u, z in panel_screw_points():
        cuts.append(Part.makeCylinder(L["m3"] / 2, t + 2, V(u, -t - 1, z), V(0, 1, 0)))
    if adds:
        p = p.fuse(adds)
    if cuts:
        p = p.cut(Part.makeCompound(cuts))
    return p.removeSplitter()


def build_post(k):
    """Post at hex vertex k (angle 60k), global."""
    L = CG
    vtx = pol(L["R"], 60 * k)
    inner = hex_face(L["R"]).makeOffset2D(-(L["t"] + L["gap"]))
    disk = Part.Face(Part.Wire(Part.makeCircle(L["post_r"], vtx)))
    f = inner.common(disk)
    f.translate(V(0, 0, L["z0"]))
    post = f.extrude(V(0, 0, L["h"]))
    ang = 60 * k
    sp = pol(L["post_screw_r"], ang, L["z0"] - 1)
    cuts = [Part.makeCylinder(L["m4"] / 2, L["post_foot"] + 2, sp)]
    pz0 = L["z0"] + L["post_foot"]
    cuts.append(Part.makeCylinder(L["pocket_w"] / 2, L["pocket_h"], V(sp.x, sp.y, pz0)))
    a = math.radians(ang)
    pk = box(-40, 0, -L["pocket_w"] / 2, L["pocket_w"] / 2, 0, L["pocket_h"])   # opens towards the centre
    pk.rotate(V(0, 0, 0), V(0, 0, 1), ang)
    pk.translate(V(sp.x, sp.y, pz0))
    cuts.append(pk)
    tp = pol(L["top_insert_r"], ang, L["z0"] + L["h"] - L["insert_depth"])
    cuts.append(Part.makeCylinder(L["insert_d"] / 2, L["insert_depth"] + 0.01, tp))
    # panel inserts: from the skin's inner face into the post, for both adjacent flats
    for phi in (ang + 30, ang - 30):
        for u, z in panel_screw_points():   # the far end of each flat misses this post and cuts nothing
            c = Part.makeCylinder(L["insert_d"] / 2, L["insert_depth"] + L["gap"], V(u, -L["t"], z), V(0, -1, 0))
            cuts.append(to_flat(c, phi))
    post = post.cut(Part.makeCompound(cuts)).removeSplitter()
    skin = hex_face(L["R"]).makeOffset2D(-L["t"]).OuterWire      # the panels' inner faces (a shell, not a solid)
    skin.translate(V(0, 0, L["z0"] - 1))
    return finish(post, V(0, 0, 1), avoid=[skin.extrude(V(0, 0, L["h"] + 2))], label="cage_post_%d" % k)


def radial_box(theta, r0, r1, s0, s1, z0, z1):
    return lidmod.radial_box(theta, r0, r1, s0, s1, z0, z1)


def spool_frame(side):
    """side = +1 / -1 (x). Global."""
    L = CG
    zt = L["z0"] + L["h"] + L["top_t"]
    y0, y1 = L["frame_y"]
    xi = side * L["frame_in_x"]
    xo = side * (L["frame_in_x"] + L["frame_t"])
    xa, xb = min(xi, xo), max(xi, xo)
    fr = box(xa, xb, y0, y1, 0, L["frame_h"])
    ry0, ry1 = L["roll_y"]
    fr = fr.cut(box(xa - 1, xb + 1, ry0 + 16, ry1 - 16, 14, L["frame_h"] + 1))
    foot = box(min(xo, xo + side * L["foot_w"]), max(xo, xo + side * L["foot_w"]), y0, y1, 0, L["foot_t"])
    fr = fr.fuse(foot)
    for ry in L["roll_y"]:
        fr = fr.cut(Part.makeCylinder(4.2, abs(xb - xa) + 2, V(xa - 1, ry, L["roll_z"]), V(1, 0, 0)))
    for fy in L["foot_holes_y"]:
        fr = fr.cut(Part.makeCylinder(L["m3"] / 2, 20, V(xo + side * L["foot_w"] / 2, fy, -5)))
    fr = fr.removeSplitter()
    fr.translate(V(P["cx"], P["cy"], zt))
    return finish(fr, V(side, 0, 0), label="spool_frame_%d" % side)     # prints on its side


def foot_hole_points():
    L = CG
    return [V(P["cx"] + s * (L["frame_in_x"] + L["frame_t"] + L["foot_w"] / 2), P["cy"] + fy, 0)
            for s in (-1, 1) for fy in L["foot_holes_y"]]


def spool_roller(ry):
    L = CG
    zt = L["z0"] + L["h"] + L["top_t"]
    ln = 2 * L["frame_in_x"] - 2.0
    r = Part.makeCylinder(L["roll_od"] / 2, ln, V(-ln / 2, ry, L["roll_z"]), V(1, 0, 0))
    r = r.cut(Part.makeCylinder(4.75, ln + 2, V(-ln / 2 - 1, ry, L["roll_z"]), V(1, 0, 0)))
    for x0 in (-ln / 2 - 0.01, ln / 2 - L["brg_w"]):
        r = r.cut(Part.makeCylinder(L["brg_od"] / 2 + 0.05, L["brg_w"] + 0.01, V(x0, ry, L["roll_z"]), V(1, 0, 0)))
    r.translate(V(P["cx"], P["cy"], zt))
    return r.removeSplitter()


def build_top():
    L = CG
    z1 = L["z0"] + L["h"]
    plate = hex_face(L["R"], z1).extrude(V(0, 0, L["top_t"]))
    gp, rt = L["joint_gap"], L["rib_t"]
    r1 = apothem() - L["t"] - 1.0
    ribs = []
    joints = (30, 150, 270)
    for th in joints:
        for s0, s1 in ((gp, gp + rt), (-gp - rt, -gp)):
            ribs.append(radial_box(th, L["rib_r0"], r1, s0, s1, z1 - L["rib_h"], z1 + 0.01))
    plate = plate.fuse(ribs)
    cuts = []
    for th in joints:
        cuts.append(radial_box(th, 0, 400, -gp, gp, z1 - 50, z1 + 50))
        a = math.radians(th)
        nrm = V(-math.sin(a), math.cos(a), 0)
        for r in L["rib_bolts_r"]:
            p = pol(r, th, z1 - L["rib_h"] / 2) - nrm * (gp + rt + 1)
            cuts.append(Part.makeCylinder(L["m3"] / 2, 2 * (gp + rt + 1), p, nrm))
    for k in range(6):
        cuts.append(Part.makeCylinder(L["m3"] / 2, 20, pol(L["top_insert_r"], 60 * k, z1 - 10)))
    px, py = L["ptfe_xy"]
    cuts.append(Part.makeCylinder(L["ptfe_hole"] / 2, 20, V(P["cx"] + px, P["cy"] + py, z1 - 10)))
    for p in foot_hole_points():
        cuts.append(Part.makeCylinder(L["m3"] / 2, 20, V(p.x, p.y, z1 - 10)))
    plate = plate.cut(Part.makeCompound(cuts))
    pieces = {}
    names = {30: "back", 150: "front_left", 270: "front_right"}
    for i, th in enumerate(joints):
        a1 = joints[(i + 1) % 3] + (360 if i == 2 else 0)
        pc = plate.common(wedge(C(), th, a1))
        sols = [s for s in pc.Solids if s.Volume > 50]
        pc = sols[0] if len(sols) == 1 else Part.makeCompound(sols)
        pieces["cage_top_%s" % names[th]] = finish(pc, V(0, 0, -1), avoid=[radial_plane(C(), j) for j in joints],
                                                   label="cage_top_%s" % names[th])   # prints top face down
    return pieces


def build_all():
    panels = {}
    local = {}
    for phi, kind in FLATS.items():
        if kind not in local:
            local[kind] = build_panel(kind)
        panels["cage_panel_%s_%s" % (kind, FLAT_NAMES[phi])] = to_flat(local[kind], phi)
    posts = {"cage_post_%d" % (60 * k): build_post(k) for k in range(6)}
    top = build_top()
    spool = {"spool_frame_right": spool_frame(1), "spool_frame_left": spool_frame(-1)}
    for i, ry in enumerate(CG["roll_y"]):
        spool["spool_roller_%s" % ("front", "back")[i]] = spool_roller(ry)
    return panels, posts, top, spool, local


def _export(shape, path):
    from enclosure_geom import stl_path
    path = stl_path(path)                 # approved parts go to STLs/Enclosure, the rest stay in CAD/review
    import MeshPart
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    m.write(path)


def centred(s):
    s = s.copy()
    bb = s.BoundBox
    s.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    return s


def main():
    kdoc = App.openDocument(KOSSEL, True)
    if App.listDocuments().get("enclosure_cage"):
        App.closeDocument("enclosure_cage")
    doc = App.newDocument("enclosure_cage")

    def add(name, shape, color):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        o.addProperty("App::PropertyString", "ViewColor", "Concept").ViewColor = color
        return o

    panels, posts, top, spool, local = build_all()
    sectors, hub, _ = lidmod.build_all()
    refs = lidmod.references(kdoc)
    lid_c = Part.makeCompound(list(sectors.values()) + [hub])
    parts = dict(panels)
    parts.update(posts)
    parts.update(top)
    parts.update(spool)
    names = list(parts)
    for n in names:
        sh = parts[n]
        hits = []
        for m in names:
            if m == n or not sh.BoundBox.intersect(parts[m].BoundBox):
                continue
            v = sh.common(parts[m]).Volume
            if v > 0.01:
                hits.append("%s %.1f" % (m, v))
        v = sh.common(lid_c).Volume
        if v > 0.01:
            hits.append("lid %.1f" % v)
        r = min_rect(sh)
        print("CHECK %-30s valid %s solids %d  print %4.0f x %4.0f x %3.0f %s ~%.0f g  overlaps: %s" % (
            n, sh.isValid(), len(sh.Solids), r[0], r[1], sh.BoundBox.ZLength, fits(r) or "TOO BIG",
            sh.Volume / 1000 * 1.27 * 0.6, ", ".join(hits) or "none"))
    cage_c = Part.makeCompound(list(posts.values()) + list(panels.values()))
    print("CHECK cage resting on the lid: gap %.2f mm" % cage_c.distToShape(lid_c)[0])
    # post screws on the extrusion slot
    for k in range(6):
        sp = pol(CG["post_screw_r"], 60 * k)
        best = min(abs((sp - C()).dot(V(math.cos(math.radians(m)), math.sin(math.radians(m)), 0)) - lidmod.LD["ext_n"])
                   for m in (30, 150, 270))
        if k == 0:
            print("CHECK post screw %.2f mm off the top-slot centreline (slot opening 6.2)" % best)
    print("CHECK apothem %.1f, across flats %.0f, vertex to vertex %.0f, wall panel %.0f x %.0f" % (
        apothem(), 2 * apothem(), 2 * CG["R"], CG["R"], CG["h"]))
    zt = CG["z0"] + CG["h"] + CG["top_t"]
    for D in (140.0, 200.0, 250.0):
        dy = (CG["roll_y"][1] - CG["roll_y"][0]) / 2
        zc = zt + CG["roll_z"] + math.sqrt((D / 2 + CG["roll_od"] / 2) ** 2 - dy ** 2)
        print("CHECK spool D%.0f on the rollers: bottom %.1f mm above the roller axes, top at z %.0f (%.0f mm above the table)" % (
            D, zc - D / 2 - zt - CG["roll_z"], zc + D / 2, zc + D / 2 - P["table_z"]))
    print("CHECK top plate z %.0f..%.0f; cage top %.0f mm above the table" % (zt - CG["top_t"], zt, zt - P["table_z"]))

    for n, sh in parts.items():
        col = "#26a69a,0" if n.startswith("cage") else "#00897b,0"
        add(n, sh, col)
    add("lid_sectors", Part.makeCompound(list(sectors.values())), "#ffb74d,40")
    add("lid_hub", hub, "#ef6c00,40")
    add("ref_TopFrame", refs["top frame"], "#90a4ae,50")
    # TFT and Pi placeholders (boards) for context
    t = CG["t"]
    hx, hz = CG["tft_holes"]
    add("ref_FLY_TFT_board", to_flat(box(-49, 49, -t - CG["tft_standoff"] - 1.6, -t - CG["tft_standoff"], CG["h"] / 2 - 28, CG["h"] / 2 + 28), 270), "#1565c0,30")
    add("ref_Pi4_board", to_flat(box(-42.5, 42.5, -t - CG["pi_standoff"] - 1.6, -t - CG["pi_standoff"], CG["h"] / 2 + 3 - 28, CG["h"] / 2 + 3 + 28), 90), "#1565c0,30")
    stack = to_flat(box(-42.5, 42.5, -t - CG["pi_standoff"] - CG["pi_stack"], -t - CG["pi_standoff"] - 1.6,
                        CG["h"] / 2 + 3 - 28, CG["h"] / 2 + 3 + 28), 90)
    add("zone_Pi4_G2T_stack", stack, "#1565c0,70")
    hits = [n for n, sh in parts.items() if sh.common(stack).Volume > 0.01]
    print("CHECK Pi 4 + G2T stack zone (%.0f mm deep from the Pi): overlaps %s; gap to the lid hub %.1f mm, to the top-plate ribs %.1f mm" % (
        CG["pi_stack"], ", ".join(hits) or "none", stack.distToShape(hub)[0],
        stack.distToShape(Part.makeCompound(list(top.values())))[0]))
    doc.recompute()
    doc.saveAs(OUT)

    os.makedirs(REVIEW, exist_ok=True)
    for kind, n in (("tft", 1), ("pi", 1), ("mount", 2), ("vent", 2)):
        p = local[kind].copy()
        p.rotate(V(0, 0, 0), V(1, 0, 0), -90)      # outer face (w = 0) down on the bed
        _export(centred(p), os.path.join(REVIEW, "cage_panel_%s_x%d.stl" % (kind, n)))
    _export(centred(posts["cage_post_0"]), os.path.join(REVIEW, "cage_post_x6.stl"))
    for n, sh in top.items():
        s = sh.copy()
        s.rotate(V(0, 0, 0), V(1, 0, 0), 180)       # top face down
        _export(centred(s), os.path.join(REVIEW, n + "_x1.stl"))
    fr = spool["spool_frame_right"].copy()
    fr.rotate(V(0, 0, 0), V(0, 1, 0), -90)           # outer face down
    _export(centred(fr), os.path.join(REVIEW, "spool_frame_x2.stl"))
    ro = spool["spool_roller_front"].copy()
    ro.rotate(V(0, 0, 0), V(0, 1, 0), -90)           # standing on its end
    _export(centred(ro), os.path.join(REVIEW, "spool_roller_x2.stl"))
    print("CHECK saved", OUT, "and STLs in", REVIEW)


if not os.environ.get("CAGE_NO_MAIN"):
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
