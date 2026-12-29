"""Cage D (SPEC.md section 5.7): a low second storey on the lid, replacing the hex cage of cage.py.

DRAFT for owner review (2026-12-09).

The footprint follows the lid outline, set in 16 mm, with a flat at each mid-side (front: the TFT) and a blunt
corner flat at each tower (the spool mount goes there). 42 mm tall: the Pi 4 + FLY-G2T stack is 23 mm
(reference/fly_g2t/Fly_G2T.step, plugs leave sideways) and lies flat on a tray.

  cage_corner_back_x1, cage_corner_x2
                        wall piece round a tower corner, 38 mm tall (the back one has the cable notch). Two lugs on the lid's free M4 holes (r 131.5;
                        M4x12 + T-nut in the top frame): these hold the whole cage. Deck bosses (M3 inserts), a
                        joint tab at each end, vents, 4 holes for the spool mount, a cable notch.
  cage_side_x2          wall piece on the two rear mid-side flats, joined to the corners by M3x12 + nyloc.
  cage_front_x1         the front flat with the TFT standing upright in a hood (window, 4 standoffs).
  cage_deck_a_x2, _b_x2, cage_deck_front_a_x1, _b_x1
                        the deck, 4 mm, in six sectors with joint ribs underneath, screwed to the wall bosses.
                        Hexagonal holes, and M3 insert points on a 40 mm grid for later add-ons.
                        Ø60 hole in the middle: the chimney for the sliding umbilical (section 5.16).
  tft_fit_test_x1       test print: the front wall's window and standoffs on a 106 x 64 plate.
  lid_hub_guide_x1      replaces lid_hub: hub plate with a Ø22 throat that flares out underneath (the guide).
  hub_seal_tpu_x1       TPU petal disc over the throat; hub_seal_ring_x1 clamps it (3x M3x8 into inserts).
  tray_blank_x2         the same plate without standoffs, for the other corners: parts are tied on through its holes.
  pi_tray_x1            plate with hexagonal holes and 4 standoffs (M2.5 tap-drill holes, no inserts) for the Pi + G2T, lying on the two lugs of the back corner (M4x16 there).
  cable_clip_x4         C-clip for the back pipe (over the fabric) with a hook for the 24 V pair and the USB cable.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/cage_d.py"
Reads CAD/build/enclosure.FCStd (lid, for the checks and the picture). Writes CAD/build/enclosure_cage_d.FCStd,
CAD/review/*.stl (approved parts: STLs/Top_Cage or STLs/Enclosure) and docs/images/cage-d-views.png.
"""
import math
import os
import sys

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
ROOT = os.path.dirname(CAD)
sys.path.insert(0, HERE)
os.environ["SPOOL_MOUNT_NO_MAIN"] = "1"
os.environ["CONCEPTS_NO_MAIN"] = "1"
from enclosure_geom import P, V, pol, outline_face, wedge, min_rect, fits, stl_path  # noqa: E402
import spool_mount as sm  # noqa: E402

OUT = os.path.join(CAD, "build", "enclosure_cage_d.FCStd")
REVIEW = os.path.join(CAD, "review")
Z0 = P["lid_z0"] + P["lid_t"]                     # lid top, 684
C0 = V(P["cx"], P["cy"], 0)

D = {
    "h": 42.0, "deck_t": 4.0, "wall_t": 3.0,
    "inset": 16.0, "mid_flat": 24.0, "corner_r": sm.SM["r_back"],          # 186
    "post_r": 113.9 / math.cos(math.radians(30)),                          # 131.5: the lid's free M4 holes (lid.py)
    "m4": 4.5, "m3": 3.4, "insert_d": 4.4, "insert_depth": 5.5,
    "lug_t": 4.0, "lug_half_w": 9.0, "lug_fan": 10.0, "lug_fillet": 4.0,
    "tab_t": 3.0, "tab_len": 14.0, "tab_z": (6.0, 32.0),
    "boss": 8.0,                                   # deck boss: 8 x 8, 45 deg underside
    "rib_t": 3.0, "rib_h": 6.0, "rib_r0": 40.0,
    "rib_holes": (52.0, 120.0),                    # joint screws: clear of the mounting inserts at r 69.3 and 138.6 (owner, approved 2026-12-19);
                                                   # the outer one no further out than 10 mm from the rib's end
    "chimney_r": 30.0,
    "vent_w": 5.0,
    "notch": (26.0, 12.0),                         # cable notch, width x height
    # TFT (reference/fly_tft): board 98 x 56, holes 92.5 x 50.5 measured (Mellow's STEP says 92.33 x 50.42), bezel 106 x 64
    "tft_window": (76.5, 52.0), "tft_window_dx": -3.4,   # the dark area in Mellow's size photo: 75.8 x 52, 3.4 off centre
    "tft_module": (84.52, 55.5),                      # display module on the PCB, centred (same photo)
    "tft_holes": (92.5, 50.5), "tft_standoff": 4.5, "tft_boss_d": 7.2,       # holes (89.3 / 47.3 between the edges of 3.2 holes) and standoff 4.5: measured on the real TFT (owner, 2026-12-19)
    "tft_tap_d": 2.5, "tft_tap_chamfer": 0.5, "tft_tap_skin": 1.0,          # fit test only: M3 tap drill, blind, this much of the wall left (cage_front has inserts)
    "tft_window_chamfer": 2.5,                     # 45 deg all round the window's outer edge, for the viewing angle: the most a 3 mm wall allows (0.5 land)
    "tft_sill": 4.0, "tft_bezel": (106.0, 64.0), "hood_over": 6.0, "hood_side": 8.0, "hood_depth": 26.0, "hood_corner": 8.0,
    "hood_hex": (15.0, 3.5),                          # holes in the hood's slanted back: across flats, web (the trays: 18 / 3.5; 15 is the most that gives two rows)
    # Pi 4 + G2T (reference/fly_g2t): PCB 85 x 56, holes 58 x 49, stack 23.0 tall, 2.1 of it under the PCB
    "pi_holes": (58.0, 49.0), "pi_standoff": 2.5, "pi_boss_d": 6.5, "pi_tap_d": 2.05, "pi_tap_chamfer": 0.5, "pi_usbc": (31.5, 61.0),   # gap in the inner rib, centre from the SD end and width: USB-C, both micro HDMI and the audio jack (other Pi models have theirs in the same stretch)   # M2.5 tap drill: the screw cuts its own thread (owner, 2026-12-13)
    "tray_t": 2.5, "pi_stack": (85.0, 56.0, 23.0, 2.1), "pi_in": 24.0,     # Pi centre this far inside the lug line
    # lid hub with guide and seal
    "hub_r": 75.0, "hub_t": 3.0, "hub_screw_r": 67.5, "throat_r": 10.0, "guide_boss_r": 24.5, "guide_boss_h": 10.0,
    "flare": 7.0, "seal_r": 23.0, "seal_t": 0.8, "seal_screw_r": 17.5, "ring_t": 3.0, "petals": 8,
    # bundle (owner, 2026-12-11): 4-tube PTFE clip, a rounded 11.2 mm square, + the XT30 cable, 5.5 mm: together
    # inside a 18.6 mm circle. Throat 20; the seal's hole is 12, so its petals (5 long) bend up to 3.3 mm.
    "seal_hole_r": 6.0,
    # deck: hexagonal holes on a 23.09 mm grid (= 40 / sqrt 3) centred on the hub; every third cell stays solid
    # and takes an M3 insert: mounting points 40 mm apart on a triangular grid, one row on each sector's midline
    "hex_pitch": 40.0 / math.sqrt(3), "hex_web": 3.6, "mount_boss_d": 7.6, "mount_boss_h": 2.0,
}
WALL_H = D["h"] - D["deck_t"]
TOP = Z0 + WALL_H                                  # wall top = deck underside


def turned(shape, deg):
    s = shape.copy()
    s.rotate(C0, V(0, 0, 1), deg)
    return s


def lbox(r0, r1, t0, t1, z0, z1):
    """Box in the frame of direction 0: r radial (+x), t tangential (+y)."""
    return Part.makeBox(r1 - r0, t1 - t0, z1 - z0, V(P["cx"] + r0, P["cy"] + t0, z0))


def lpt(r, t, z):
    return V(P["cx"] + r, P["cy"] + t, z)


def _half_plane(dist):
    return Part.Face(Part.makePolygon([lpt(dist, -500, 0), lpt(700, -500, 0), lpt(700, 500, 0), lpt(dist, 500, 0), lpt(dist, -500, 0)]))


def footprint():
    pr = P["pipe_d"] / 2
    mid_r = P["orca_r"] + P["eff_r"] + P["wall_margin"]
    fp = outline_face(pr - D["inset"])
    for d in (30, 150, 270):
        fp = fp.cut(turned(_half_plane(mid_r - D["mid_flat"]), d))
    for d in (90, 210, 330):
        fp = fp.cut(turned(_half_plane(D["corner_r"]), d))
    return max(fp.Faces, key=lambda f: f.Area), mid_r - D["mid_flat"]


FP, MID_D = footprint()


def ray_r(deg):
    """Distance from the centre to the footprint's edge in direction deg."""
    ln = Part.makeLine(pol(1, deg), pol(600, deg))
    return sum(e.Length for e in ln.common(FP).Edges) + 1.0


def _flat_half_angle(dist):
    """Half angle (deg) of a flat at distance dist from the centre, from where the footprint leaves it."""
    lo, hi = 0.0, 59.0
    for _ in range(40):
        m = (lo + hi) / 2
        if ray_r(m + 1e-9) * math.cos(math.radians(m)) > dist - 0.01 and abs(ray_r(m) * math.cos(math.radians(m)) - dist) < 0.02:
            lo = m
        else:
            hi = m
    return lo


def prism(z0, z1, face=None):
    s = (face or FP).extrude(V(0, 0, z1 - z0))
    s.translate(V(0, 0, z0))
    return s


RING = None
INNER = None
MID_HALF = None      # half angle of a mid-side flat
COR_HALF = None      # half angle of a corner flat


def _init():
    global RING, MID_HALF, COR_HALF, INNER
    inner = INNER = max(FP.makeOffset2D(-D["wall_t"]).Faces, key=lambda f: f.Area)
    RING = prism(Z0, TOP).cut(prism(Z0 - 1, TOP + 1, inner))
    f30 = turned(FP, -30)                            # mid flat now at direction 0
    f90 = turned(FP, -90)
    def half(face, dist):
        ys = [abs(v.Point.y - P["cy"]) for v in face.Vertexes if abs(v.Point.x - P["cx"] - dist) < 0.05]
        return math.degrees(math.atan2(max(ys), dist))
    MID_HALF = half(f30, MID_D)
    COR_HALF = half(f90, D["corner_r"])


def tab(split_deg, side):
    """Joint tab on a wall piece at a radial split; side +1 = the piece lies counter-clockwise of the split.
    Its underside rises at 45 deg from the wall, so it prints without support and clears the lug below."""
    r = ray_r(split_deg) - D["wall_t"]
    t0, t1 = (0.0, D["tab_t"]) if side > 0 else (-D["tab_t"], 0.0)
    z0, z1, n = Z0 + D["tab_z"][0], Z0 + D["tab_z"][1], D["tab_len"]
    prof = Part.Face(Part.makePolygon([lpt(r + 1.5, t0, z0 - 1.5), lpt(r - n, t0, z0 + n), lpt(r - n, t0, z1), lpt(r + 1.5, t0, z1), lpt(r + 1.5, t0, z0 - 1.5)]))
    b = prof.extrude(V(0, t1 - t0, 0))
    hole = Part.makeCylinder(D["m3"] / 2, 10, lpt(r - n + 5.5, -5, (z0 + n - 5.5 + z1) / 2), V(0, 1, 0))
    return turned(b, split_deg).common(prism(Z0, TOP)), turned(hole, split_deg)


def deck_boss(deg):
    """8 x 8 block at the wall top with a 45 deg underside and an M3 insert hole from above."""
    r = ray_r(deg) - D["wall_t"]
    b = D["boss"]
    prof = Part.Face(Part.makePolygon([lpt(r + 1.5, -b / 2, TOP), lpt(r - b, -b / 2, TOP), lpt(r - b, -b / 2, TOP - b),
                                       lpt(r + 1.5, -b / 2, TOP - 2 * b - 1.5), lpt(r + 1.5, -b / 2, TOP)]))
    blk = turned(prof.extrude(V(0, b, 0)), deg).common(prism(Z0, TOP))
    p = pol(r - b / 2 - 0.2, deg, TOP - D["insert_depth"])
    return blk, Part.makeCylinder(D["insert_d"] / 2, D["insert_depth"] + 0.01, p), p


def vents(angles, z0=None, z1=None):
    z0 = Z0 + 10 if z0 is None else z0
    z1 = TOP - 10 if z1 is None else z1
    return [turned(lbox(90, 260, -D["vent_w"] / 2, D["vent_w"] / 2, z0, z1), a) for a in angles]


BOSS_POINTS = []     # deck screw positions (global), filled by the wall builders


_CORNER_BODY = []


def build_corner(notch=True):
    """Corner piece at tower 90. notch=True: the back one, with the cable notch; the two front ones have none."""
    hs = 60 - MID_HALF
    body = RING.common(wedge(V(P["cx"], P["cy"]), 90 - hs, 90 + hs))
    adds, cuts = [], []
    for a in (60, 120):                                             # lugs on the lid's free M4 holes
        lug = turned(lbox(D["post_r"] - 9, ray_r(a) - D["wall_t"] + 1.5, -D["lug_half_w"], D["lug_half_w"], Z0, Z0 + D["lug_t"]), a)
        own = wedge(V(P["cx"], P["cy"]), 90 - hs, 90 + hs)
        free = max(INNER.makeOffset2D(-0.3).Faces, key=lambda f: f.Area)
        adds.append(lug.common(prism(Z0, TOP)).common(own).fuse(lug.common(prism(Z0, TOP, free))))
        cuts.append(Part.makeCylinder(D["m4"] / 2, 20, pol(D["post_r"], a, Z0 - 5)))
        # the lug meets its own wall over half its width only (the joint runs along its middle): a gusset from
        # beside the M4 hole fans out along the corner wall, so the lug holds on to ~40 mm of wall, not 9
        sg = 1 if a < 90 else -1
        e = pol(D["post_r"] + 1.0, a, Z0) + pol(D["lug_half_w"], a + sg * 90, 0) - C0
        af = a + sg * D["lug_fan"]
        k = D["lug_fillet"]
        tri = Part.Face(Part.makePolygon([e, pol(ray_r(af) - D["wall_t"], af, Z0), pol(300, af, Z0), pol(300, a, Z0),
                                          pol(D["post_r"] + 1.0, a, Z0), e])).extrude(V(0, 0, D["lug_t"] + k))
        reach = max(FP.makeOffset2D(-(D["wall_t"] - 1.5)).Faces, key=lambda f: f.Area)
        plan = tri.common(prism(Z0, TOP, reach)).common(own)                  # gusset's footprint, lug_t + k tall
        adds.append(plan.common(prism(Z0, Z0 + D["lug_t"], reach)))
        # 45 deg chamfer between the gusset and the wall: the wall's root does not step from gusset + wall to the
        # bare 3 mm wall in one layer
        z4 = Z0 + D["lug_t"]
        pb = plan.BoundBox
        pb.enlarge(1.0)
        pb.ZMin = -1.0                                              # the footprint's edges lie at z 0
        for ed in INNER.OuterWire.Edges:                            # one wedge along each straight run of the wall's inner face
            q0, q1 = ed.Vertexes[0].Point, ed.Vertexes[-1].Point
            if not pb.intersect(ed.BoundBox) or (q1 - q0).Length < 0.5:
                continue
            if ed.Curve.__class__.__name__ == "Circle":             # arc of the wall: the same section, revolved
                cc, R = ed.Curve.Center, ed.Curve.Radius
                sg_in = -1 if (V(P["cx"], P["cy"], 0) - cc).Length < R else 1     # which way is the cage's inside
                pts = [V(R - sg_in * 0.5, 0, z4 - 0.01), V(R + sg_in * k, 0, z4 - 0.01), V(R, 0, z4 + k), V(R - sg_in * 0.5, 0, z4 + k)]
                sec = Part.Face(Part.makePolygon([V(cc.x + q.x, cc.y, q.z) for q in pts + pts[:1]]))
                adds.append(sec.revolve(V(cc.x, cc.y, 0), V(0, 0, 1), 360).common(plan))
                continue
            d = (q1 - q0).normalize()
            n = V(-d.y, d.x, 0)
            mid = (q0 + q1) * 0.5
            if n.dot(V(P["cx"], P["cy"], 0) - mid) < 0:
                n = n * -1
            b0 = q0 - d * k + V(0, 0, z4 - 0.01)
            sec = Part.Face(Part.makePolygon([b0 - n * 0.5, b0 + n * k, b0 + V(0, 0, k + 0.01), b0 - n * 0.5 + V(0, 0, k + 0.01), b0 - n * 0.5]))
            adds.append(sec.extrude(d * ((q1 - q0).Length + 2 * k)).common(plan))
    for s, side in ((90 - hs, 1), (90 + hs, -1)):
        t, h = tab(s, side)
        adds.append(t)
        cuts.append(h)
    for a in (90 - 0.62 * hs, 90 + 0.62 * hs):
        blk, hole, p = deck_boss(a)
        adds.append(blk)
        cuts.append(hole)
        BOSS_POINTS.append(p)
    wall_v = body.Volume
    # both corner variants share the fused body: the same fuse a second time in one run comes out broken (OCC)
    fused = _CORNER_BODY[0].copy() if _CORNER_BODY else body.fuse(adds).removeSplitter()
    if len(fused.Solids) != 1 or not fused.isValid() or fused.Volume < wall_v:               # OCC drops pieces now and then: fuse one by one
        fused = body
        for x in adds:
            fused = fused.fuse(x)
        fused = fused.removeSplitter()
        print("CHECK corner (notch %s): fused one by one; valid %s, solids %d, %.1f cm3 (the bare wall: %.1f)" % (notch, fused.isValid(), len(fused.Solids), fused.Volume / 1000, wall_v / 1000))
    body = fused
    if not _CORNER_BODY:
        _CORNER_BODY.append(fused.copy())
    # the cable notch takes the place of three vents on one side of the back piece; the other two are symmetric
    cuts += vents([90 + f * hs for f in (0.27, 0.36, 0.45, 0.76, 0.85)] + [90 - f * hs for f in ((0.76, 0.85) if notch else (0.27, 0.36, 0.45, 0.76, 0.85))])
    nw, nh = D["notch"]
    na = 90 - math.degrees(math.atan2(sm.SM["half_w"] + 8 + nw / 2, D["corner_r"]))          # beside the spool mount
    if notch:
        cuts.append(turned(lbox(120, 260, -nw / 2, nw / 2, Z0 - 1, Z0 + nh), na))
    for x, z in sm.SM["inserts"]:                                   # screws into the spool mount's inserts
        cuts.append(turned(Part.makeCylinder(D["m3"] / 2, 20, lpt(D["corner_r"] - 10, x, Z0 + z), V(1, 0, 0)), 90))
    cuts.append(Part.makeCylinder(6.5, 3.0, pol(P["pillar_r"] - 27.8 - 9.4, 90, Z0 - 1)))    # belt-tension screw head
    out = body.cut(Part.makeCompound(cuts)).removeSplitter()
    if len(out.Solids) != 1 or not out.isValid() or out.Volume < 0.7 * body.Volume:          # OCC drops pieces now and then: cut one by one
        out = body
        for c in cuts:
            out = out.cut(c)
        out = out.removeSplitter()
        print("CHECK corner (notch %s): cut one by one; valid %s, solids %d, %.1f of %.1f cm3 left" % (notch, out.isValid(), len(out.Solids), out.Volume / 1000, body.Volume / 1000))
    return out


def notch_support():
    """Break-away print support for the back corner's cable notch: the wall turns over the notch, so its roof
    cannot bridge. A 0.8 mm strip on the wall's mid line, 0.4 short of the notch's sides and one layer (0.2)
    under its roof. It stands on the bed by itself (it is bent, like the wall) and goes into the STL only."""
    nw, nh = D["notch"]
    na = 90 - math.degrees(math.atan2(sm.SM["half_w"] + 8 + nw / 2, D["corner_r"]))
    a, b = (max(FP.makeOffset2D(-o).Faces, key=lambda f: f.Area) for o in (1.1, 1.9))
    strip = prism(Z0, Z0 + nh - 0.2, a).cut(prism(Z0 - 1, Z0 + nh + 1, b))
    return strip.common(turned(lbox(120, 260, -nw / 2 + 0.4, nw / 2 - 0.4, Z0 - 1, Z0 + nh + 1), na))


def build_side(front=False):
    """Mid-side flat piece at direction 30 (turned to 150 for the other); front=True: the plain base of the front."""
    body = RING.common(wedge(V(P["cx"], P["cy"]), 30 - MID_HALF, 30 + MID_HALF))
    adds, cuts = [], []
    for s, side in ((30 - MID_HALF, 1), (30 + MID_HALF, -1)):
        t, h = tab(s, side)
        adds.append(t)
        cuts.append(h)
    if not front:
        for a in (30 - 0.55 * MID_HALF, 30 + 0.55 * MID_HALF):
            blk, hole, p = deck_boss(a)
            adds.append(blk)
            cuts.append(hole)
            BOSS_POINTS.append(p)
        cuts += vents([30 + f * MID_HALF for f in (-0.3, -0.18, -0.06, 0.06, 0.18, 0.3)])
    body = body.fuse(adds).removeSplitter()
    return body.cut(Part.makeCompound(cuts)).removeSplitter()


HOOD_HEX = []


def build_front():
    """Front flat with the TFT hood. Built at 270: x across, the outer face at y = yf, inwards = +y."""
    base = turned(build_side(front=True), 240)
    bw, bh = D["tft_bezel"]
    hw = bw / 2 + D["hood_side"]
    yf = P["cy"] - MID_D
    top = Z0 + D["tft_sill"] + bh + D["hood_over"]
    deck_top = Z0 + D["h"]
    rise = top - deck_top
    dp, t = D["hood_depth"], D["wall_t"]
    x0, x1 = P["cx"] - hw, P["cx"] + hw

    def xprism(poly, xa, xb):
        f = Part.Face(Part.makePolygon([V(xa, y, z) for y, z in poly] + [V(xa, poly[0][0], poly[0][1])]))
        return f.extrude(V(xb - xa, 0, 0))

    outer = xprism([(yf, TOP), (yf, top), (yf + dp, top), (yf + dp + rise, deck_top), (yf + dp, deck_top), (yf + dp, TOP)], x0, x1)
    k = t * math.sqrt(2)
    inner = xprism([(yf + t, TOP - 1), (yf + t, top - t), (yf + dp - k + t, top - t), (yf + dp - k + rise, deck_top),
                    (yf + dp, deck_top), (yf + dp, TOP - 1)], x0 + t, x1 - t)
    # the hood's two top corners are cut at 45 deg, wall thickness kept: sharp corners on the bed lifted in ABS (owner, 2026-12-19)
    c = D["hood_corner"]
    ci = c - (2 - math.sqrt(2)) * t

    def corner(xc, zt, leg, sx):
        tri = Part.Face(Part.makePolygon([V(xc - sx * (leg + 1), yf - 1, zt + 1), V(xc + sx, yf - 1, zt - leg - 1),
                                          V(xc + sx, yf - 1, zt + 1), V(xc - sx * (leg + 1), yf - 1, zt + 1)]))
        return tri.extrude(V(0, dp + rise + 2, 0))

    outer = outer.cut(Part.makeCompound([corner(x0, top, c, -1), corner(x1, top, c, 1)]))
    inner = inner.cut(Part.makeCompound([corner(x0 + t, top - t, ci, -1), corner(x1 - t, top - t, ci, 1)]))
    body = base.fuse(outer.cut(inner)).removeSplitter()
    ww, wh = D["tft_window"]
    zc = Z0 + D["tft_sill"] + bh / 2
    # the window is centred on the hood (owner, 2026-12-19), so the board sits TFT_DX off centre
    cuts = [Part.makeBox(ww, t + 2, wh, V(P["cx"] - ww / 2, yf - 1, zc - wh / 2))]
    wc = _window_chamfer(ww, wh)                                     # local: outer face z 0, widening towards -z... built +z up
    wc.rotate(V(0, 0, 0), V(1, 0, 0), -90)                           # its +z (into the wall) -> +y
    wc.translate(V(P["cx"], yf, zc))
    cuts.append(wc)
    adds = []
    hx, hz = D["tft_holes"]
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = V(P["cx"] + TFT_DX + sx * hx / 2, yf + t - 0.01, zc + sz * hz / 2)
            adds.append(Part.makeCylinder(D["tft_boss_d"] / 2, D["tft_standoff"] + 0.01, p, V(0, 1, 0)))
            # M3 heat-set inserts (the fit test has tap-drill holes instead)
            cuts.append(Part.makeCylinder(D["insert_d"] / 2, D["insert_depth"], p + V(0, D["tft_standoff"] + 0.02, 0), V(0, -1, 0)))
    body = body.fuse(adds).removeSplitter()
    # hexagonal holes in the slanted back, like the blank tray's: reach for the two top inserts and screws (owner, 2026-12-19).
    # Two staggered rows centred on the hood; the first row lies in line with the top screws, seen along them. A point of
    # each hexagon faces up the slope, so in print (front face down) every hole closes at 45 deg or steeper.
    w, web = D["hood_hex"]
    pitch, rc = w + web, w / math.sqrt(3)
    s2 = math.sqrt(2)
    u, n = V(0, -1 / s2, 1 / s2), V(0, 1 / s2, 1 / s2)              # up the slope; out of it
    s1 = (top - (zc + hz / 2)) * s2 - t / 2                          # down the slope from its top edge: the opening seen along the screws is centred on them
    rows = [(s1, [(i - 2.5) * pitch for i in range(6)]), (s1 + pitch * math.sqrt(3) / 2, [(i - 2) * pitch for i in range(5)])]
    for s, xs in rows:
        for dx in xs:
            c = V(P["cx"] + dx, yf + dp, top) - u * s
            pv = [c + V(rc * math.sin(math.radians(60 * q)), 0, 0) + u * (rc * math.cos(math.radians(60 * q))) - n * (t + 1.5) for q in range(6)]
            cuts.append(Part.Face(Part.makePolygon(pv + [pv[0]])).extrude(n * (t + 2.5)))
    HOOD_HEX[:] = [w, web, len(rows[0][1]) + len(rows[1][1]), s1 - rc, rows[1][0] + rc, rise * s2,
                   min(abs(P["cx"] + TFT_DX + sx * hx / 2 - (P["cx"] + dx)) for dx in rows[0][1] for sx in (-1,)),
                   min(abs(P["cx"] + TFT_DX + sx * hx / 2 - (P["cx"] + dx)) for dx in rows[0][1] for sx in (1,)),
                   (x1 - t) - (P["cx"] + max(rows[0][1]) + w / 2), w / s2 * 2 / math.sqrt(3) - t / s2]
    half_flat = MID_D * math.tan(math.radians(MID_HALF))
    for sx in (-1, 1):                                               # vents beside the hood
        for i in range(3):
            xv = P["cx"] + sx * (hw + 10 + i * 9)
            if abs(xv - P["cx"]) < half_flat - 12:
                cuts.append(Part.makeBox(D["vent_w"], 20, WALL_H - 20, V(xv - D["vent_w"] / 2, yf - 5, Z0 + 10)))
    return body.cut(Part.makeCompound(cuts)).removeSplitter(), (x0, x1, yf, top)


TFT_DX = -D["tft_window_dx"]                       # board centre from the hood's centre line, in the cage's x


def _window_chamfer(ww, wh):
    """Cut for the 45 deg chamfer round the window: centred on the origin, outer face at z 0, into the wall +z."""
    c = D["tft_window_chamfer"]

    def rect(w, h, z):
        return Part.makePolygon([V(-w / 2, -h / 2, z), V(w / 2, -h / 2, z), V(w / 2, h / 2, z), V(-w / 2, h / 2, z), V(-w / 2, -h / 2, z)])
    e = 0.5                                                           # start below the face so the cut is clean
    return Part.makeLoft([rect(ww + 2 * (c + e), wh + 2 * (c + e), -e), rect(ww, wh, c)], True)


def build_tft_test():
    """Fit test for the TFT: a plate as thick as the front wall with the window and the four standoffs of
    cage_front, in print pose (outer face on the bed). X is mirrored against the cage's x so it is the same part,
    not its mirror image: the window sits 3.4 mm towards +X here."""
    t = D["wall_t"]
    bw, bh = D["tft_bezel"]
    ww, wh = D["tft_window"]
    hx, hz = D["tft_holes"]
    plate = Part.makeBox(bw, bh, t, V(-bw / 2, -bh / 2, 0))
    adds, cuts = [], [Part.makeBox(ww, wh, t + 2, V(-D["tft_window_dx"] - ww / 2, -wh / 2, -1))]
    cuts.append(_window_chamfer(ww, wh).translated(V(-D["tft_window_dx"], 0, 0)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = V(sx * hx / 2, sy * hz / 2, t - 0.01)
            adds.append(Part.makeCylinder(D["tft_boss_d"] / 2, D["tft_standoff"] + 0.01, p))
            dep, ch = D["tft_standoff"] + t - D["tft_tap_skin"], D["tft_tap_chamfer"]
            tip = V(p.x, p.y, t + D["tft_standoff"] + 0.01)
            cuts.append(Part.makeCylinder(D["tft_tap_d"] / 2, dep, tip, V(0, 0, -1)))
            cuts.append(Part.makeCone(D["tft_tap_d"] / 2 + ch, D["tft_tap_d"] / 2, ch, tip, V(0, 0, -1)))
    return plate.fuse(adds).removeSplitter().cut(Part.makeCompound(cuts)).removeSplitter()


def build_deck(hood):
    """The joint screws sit away from the mounting inserts on the joints (owner, 2026-12-13; approved 2026-12-19
    after printing): two per joint, between and inside them. The outer end of each joint is held by the deck's
    screws into the walls."""
    x0, x1, yf, _ = hood
    deck = prism(TOP, TOP + D["deck_t"])
    try:                                                             # bevelled top edge
        top_edges = [e for e in deck.Edges if abs(e.BoundBox.ZMin - (TOP + D["deck_t"])) < 1e-6 and abs(e.BoundBox.ZMax - (TOP + D["deck_t"])) < 1e-6]
        deck = deck.makeChamfer(D["deck_t"] - 1.0, top_edges)
    except Exception as e:
        print("CHECK deck bevel skipped:", e)
    cuts = [Part.makeCylinder(D["chimney_r"], 20, V(P["cx"], P["cy"], TOP - 5)),
            Part.makeBox(x1 - x0 + 0.6, D["hood_depth"] + 0.3 + 5, 20, V(x0 - 0.3, yf - 5, TOP - 5))]
    cuts += [Part.makeCylinder(D["m3"] / 2, 20, V(p.x, p.y, TOP - 5)) for p in BOSS_POINTS]
    ch = D["deck_t"] - 1.0                                           # top edge of the centre hole chamfered at 45 deg, as the
    cuts.append(Part.makeCone(D["chimney_r"], D["chimney_r"] + ch + 0.01, ch + 0.01, V(P["cx"], P["cy"], TOP + 1.0)))   # seal ring's: bare filament slides over it
    # hexagonal holes and mounting points (the cage is outside the chamber: the deck need not be closed)
    pitch = D["hex_pitch"]
    rc = (pitch - D["hex_web"]) / math.sqrt(3)
    inner = max(FP.makeOffset2D(-13.0).Faces, key=lambda f: f.Area)
    def free(x, y, m):
        """Point m clear of the edge zone, the chimney, the joint ribs and the hood."""
        if math.hypot(x, y) < D["chimney_r"] + 4.0 + m:
            return False
        if any(abs(x * math.sin(math.radians(a)) - y * math.cos(math.radians(a))) < D["rib_t"] + 1.5 + m for a in (30, 90, 150)):
            return False
        if x0 - 4.0 - m < P["cx"] + x < x1 + 4.0 + m and P["cy"] + y < yf + D["hood_depth"] + 4.0 + m:
            return False
        return inner.isInside(V(P["cx"] + x, P["cy"] + y, 0), 0.01, True)
    n_hex, mounts, bosses, mcuts = 0, [], [], []
    for i in range(-12, 13):
        for j in range(-12, 13):
            x = pitch * i * math.cos(math.radians(30))
            y = pitch * (i * 0.5 + j)
            if math.hypot(x, y) > 230:
                continue
            ring = [(x + rc * math.cos(math.radians(60 * k)), y + rc * math.sin(math.radians(60 * k))) for k in range(6)]
            if not all(free(u, v, 0.0) for u, v in ring):
                continue
            # a hole needs its centre and edge midpoints clear too: a cell astride a joint has all six corners
            # clear of the ribs, and as a hole it would leave the joint ribs hanging (the deck prints top down)
            probe = [(x, y)] + [((ring[k][0] + ring[(k + 1) % 6][0]) / 2, (ring[k][1] + ring[(k + 1) % 6][1]) / 2) for k in range(6)]
            if (i - j) % 3 != 0 and not all(free(u, v, 0.0) for u, v in probe):
                continue
            if (i - j) % 3 == 0:                                     # mounting point: solid cell, M3 insert from above
                c = V(P["cx"] + x, P["cy"] + y, TOP)
                bosses.append(Part.makeCylinder(D["mount_boss_d"] / 2, D["mount_boss_h"] + 0.01, c - V(0, 0, D["mount_boss_h"])))
                mcuts.append(Part.makeCylinder(D["insert_d"] / 2, D["insert_depth"] + 0.01, c + V(0, 0, D["deck_t"] - D["insert_depth"])))
                mcuts.append(Part.makeCylinder(D["m3"] / 2, 20, c - V(0, 0, 10)))
                mounts.append((x, y))
            else:
                pts = [V(P["cx"] + u, P["cy"] + v, TOP - 5) for u, v in ring]
                cuts.append(Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, 20)))
                n_hex += 1
    solid_v = deck.cut(Part.makeCompound(cuts[:2])).Volume
    deck = deck.fuse(bosses).removeSplitter().cut(Part.makeCompound(cuts + mcuts))
    rr = sorted(set(round(math.hypot(x, y), 1) for x, y in mounts))
    print("CHECK deck: %d hexagonal holes (%.1f across flats, %.1f webs), %d mounting points (M3 inserts, 40.0 mm triangular grid, at r %s); volume %.0f -> %.0f cm3" % (
        n_hex, pitch - D["hex_web"], D["hex_web"], len(mounts), rr, solid_v / 1000, deck.Volume / 1000))
    sectors = {}
    for a0 in (30, 90, 150, 210, 270, 330):
        sec = deck.common(wedge(V(P["cx"], P["cy"]), a0, a0 + 60))
        ribs, holes = [], []
        for s, side in ((a0, 1), (a0 + 60, -1)):
            r1 = ray_r(s) - D["wall_t"] - D["tab_len"] - 6
            if s % 360 == 270:
                r1 = MID_D - D["hood_depth"] - 8
            t0, t1 = (0.0, D["rib_t"]) if side > 0 else (-D["rib_t"], 0.0)
            ribs.append(turned(lbox(D["rib_r0"], r1, t0, t1, TOP - D["rib_h"], TOP + 0.5), s))
            rs = [D["rib_holes"][0], min(D["rib_holes"][1], r1 - 10.0)]
            if side > 0:
                jm = sorted(set(round(math.hypot(x, y), 1) for x, y in mounts if abs(x * math.sin(math.radians(s)) - y * math.cos(math.radians(s))) < 1.0))
                print("CHECK deck joint at %d: rib r %.1f..%.1f, screws at r %s, mounting inserts on the joint at r %s, nearest %.1f mm apart" % (
                    s % 360, D["rib_r0"], r1, [round(r, 1) for r in rs], jm, min(abs(r - m) for r in rs for m in jm)))
            for r in rs:
                holes.append(turned(Part.makeCylinder(D["m3"] / 2, 10, lpt(r, -5, TOP - D["rib_h"] / 2 - 0.2), V(0, 1, 0)), s))
        sec = sec.fuse(ribs).removeSplitter().cut(Part.makeCompound(holes + mcuts))      # mounting holes on a joint stay open through the ribs
        kind = "a" if a0 in (90, 210, 330) else "b"
        front = a0 in (210, 270)
        sectors["cage_deck_%s%s_%d" % ("front_" if front else "", kind, a0)] = sec
    return sectors


def build_hub():
    """Lid hub with the guide: plate as lid.py's hub, a boss underneath with a throat that flares out downwards."""
    c = V(P["cx"], P["cy"], Z0)
    hub = Part.makeCylinder(D["hub_r"], D["hub_t"], c)
    hub = hub.fuse(Part.makeCylinder(D["guide_boss_r"], D["guide_boss_h"] + 0.01, c - V(0, 0, D["guide_boss_h"]))).removeSplitter()
    zb = Z0 - D["guide_boss_h"]
    cuts = [Part.makeCylinder(D["throat_r"], D["guide_boss_h"] + D["hub_t"] + 2, c - V(0, 0, D["guide_boss_h"] + 1)),
            Part.makeCone(D["throat_r"] + D["flare"], D["throat_r"], D["flare"], V(P["cx"], P["cy"], zb - 0.01))]
    for k in range(6):
        cuts.append(Part.makeCylinder(D["m3"] / 2, 10, pol(D["hub_screw_r"], 60 * k, Z0 - 1)))
        # countersunk for M3 flat heads: a tray lies 1 mm above the hub plate
        cuts.append(Part.makeCone(D["m3"] / 2, 3.25, 1.55, pol(D["hub_screw_r"], 60 * k, Z0 + D["hub_t"] - 1.54)))
    for k in range(3):
        cuts.append(Part.makeCylinder(D["insert_d"] / 2, D["insert_depth"] + 0.01, pol(D["seal_screw_r"], 120 * k + 90, Z0 + D["hub_t"] - D["insert_depth"])))
    hub = hub.cut(Part.makeCompound(cuts))
    zs = Z0 + D["hub_t"]
    seal = Part.makeCylinder(D["seal_r"], D["seal_t"], V(P["cx"], P["cy"], zs))
    scut = [Part.makeCylinder(D["seal_hole_r"], 5, V(P["cx"], P["cy"], zs - 1))]
    for k in range(D["petals"]):
        scut.append(turned(lbox(2.0, D["throat_r"] + 1.0, -0.3, 0.3, zs - 1, zs + 3), 360.0 * k / D["petals"]))
    for k in range(3):
        scut.append(Part.makeCylinder(D["m3"] / 2, 10, pol(D["seal_screw_r"], 120 * k + 90, zs - 2)))
    seal = seal.cut(Part.makeCompound(scut))
    zr = zs + D["seal_t"]
    ring = Part.makeCylinder(D["seal_r"], D["ring_t"], V(P["cx"], P["cy"], zr)).cut(Part.makeCylinder(D["throat_r"] + 1.0, 10, V(P["cx"], P["cy"], zr - 1)))
    ring = ring.cut(Part.makeCone(D["throat_r"] + 1.0, D["throat_r"] + 3.0, 2.0 + 0.01, V(P["cx"], P["cy"], zr + D["ring_t"] - 2.0)))
    ring = ring.cut(Part.makeCompound([Part.makeCylinder(D["m3"] / 2, 10, pol(D["seal_screw_r"], 120 * k + 90, zr - 2)) for k in range(3)]))
    return hub, seal, ring


def _hexes(plate_face, z, keep, bands, web=3.5, edge=3.5):
    """Hexagonal lightening holes with webs web between them; none within edge of the outline, inside a keep
    circle (x, y, r) or crossing a band (y0, y1) (the ribs). Size and grid offset are searched for the most
    area removed."""
    inner = max(plate_face.makeOffset2D(-edge).Faces, key=lambda f: f.Area)
    bb = plate_face.BoundBox
    best = (0.0, [], 0.0)
    for af in (17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0):
        rc = af / math.sqrt(3)
        px, py = af + web, (af + web) * math.sqrt(3) / 2
        for ix in range(5):
            for iy in range(5):
                got = []
                j, y = 0, bb.YMin + py * iy / 5
                while y < bb.YMax:
                    x = bb.XMin - px + px * ix / 5 + (px / 2 if j % 2 else 0)
                    while x < bb.XMax:
                        if (all(math.hypot(x - kx, y - ky) > kr + rc for kx, ky, kr in keep)
                                and all(y + rc < b0 or y - rc > b1 for b0, b1 in bands)):
                            pts = [V(x + rc * math.cos(math.radians(60 * k + 30)), y + rc * math.sin(math.radians(60 * k + 30)), z) for k in range(6)]
                            if all(inner.isInside(q, 0.01, True) for q in pts):
                                got.append(pts)
                        x += px
                    y += py
                    j += 1
                if len(got) * af * af > best[0]:
                    best = (len(got) * af * af, got, af)
    out = []
    for pts in best[1]:
        h = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, 20))
        h.translate(V(0, 0, -10))
        out.append(h)
    return out, best[2]


def build_tray(posts=True):
    """Tray at a tower corner (here: the back one): a flat plate lying on the corner piece's two lugs, under their
    M4 screws. It bridges the hub plate with 1 mm to spare (flat-head screws there). posts=True: standoffs for
    the Pi; False: blank, parts are tied on through the hexagonal holes."""
    a, b = pol(D["post_r"], 60, 0), pol(D["post_r"], 120, 0)
    yl = a.y
    px, py, ph, under = D["pi_stack"]
    yc = yl - D["pi_in"]                                             # Pi centre
    zt = Z0 + D["lug_t"]
    hw = a.x - P["cx"] + 11                                          # 11 mm of plate round the M4 holes
    y0, y1, c = yc - py / 2 - 4, yl + 11, 9.0
    pts = [(-hw, y0), (hw, y0), (hw, y1 - c), (hw - c, y1), (-hw + c, y1), (-hw, y1 - c), (-hw, y0)]
    face = Part.Face(Part.makePolygon([V(P["cx"] + x, y, zt) for x, y in pts]))
    tray = face.extrude(V(0, 0, D["tray_t"]))
    rib_y = (y0, y1 - 2.5)                                           # a rib along each long edge
    keep = [(p.x, p.y, 7.0) for p in (a, b)]
    cuts = [Part.makeCylinder(D["m4"] / 2, 20, V(p.x, p.y, Z0 - 2)) for p in (a, b)]
    adds = [Part.makeBox(2 * hw - 2 * c, 2.5, 4.0, V(P["cx"] - hw + c, y, zt + D["tray_t"] - 0.01)) for y in rib_y]
    hx, hy = D["pi_holes"]
    x_off = -px / 2 + 3.5 + hx / 2                                   # the Pi's holes start 3.5 from its SD-card end
    if posts:
        for sx in (-1, 1):
            for sy in (-1, 1):
                q = V(P["cx"] + x_off + sx * hx / 2, yc + sy * hy / 2, zt + D["tray_t"] - 0.01)
                adds.append(Part.makeCylinder(D["pi_boss_d"] / 2, D["pi_standoff"] + 0.01, q))
                top = q + V(0, 0, D["pi_standoff"] + 0.01)
                ch = D["pi_tap_chamfer"]                             # no insert: tap-drill hole through post and plate, chamfered for the screw to bite
                cuts.append(Part.makeCylinder(D["pi_tap_d"] / 2, D["pi_standoff"] + D["tray_t"] + 2, q - V(0, 0, D["tray_t"] + 1)))
                cuts.append(Part.makeCone(D["pi_tap_d"] / 2, D["pi_tap_d"] / 2 + ch, ch + 0.01, top - V(0, 0, ch)))
                keep.append((q.x, q.y, D["pi_boss_d"] / 2 + 1.5))
        # the Pi's USB-C plug hit the inner rib (owner, 2026-12-18): gap in the rib along the power / HDMI / audio sockets
        xn = P["cx"] - px / 2 + D["pi_usbc"][0]
        cuts.append(Part.makeBox(D["pi_usbc"][1], 4.5, 5.0, V(xn - D["pi_usbc"][1] / 2, y0 - 1.0, zt + D["tray_t"])))
    hexes, af = _hexes(face, zt, keep, [(y - 1.0, y + 3.5) for y in rib_y])
    tray = tray.cut(Part.makeCompound(hexes)).fuse(adds).removeSplitter().cut(Part.makeCompound(cuts))
    zp = zt + D["tray_t"] + D["pi_standoff"] - under
    stack = Part.makeBox(px, py, ph, V(P["cx"] - px / 2, yc - py / 2, zp))
    plugs = Part.makeBox(35, py, 16, V(P["cx"] + px / 2, yc - py / 2, zp + under + 1.6))   # USB / LAN plugs with a bend
    return tray, stack, plugs, "%d x %.0f mm" % (len(hexes), af)


def build_clip():
    """C-clip for the pipe over the fabric (bore as the pillar clamp), with a cable hook opposite its opening."""
    bore = P["pipe_d"] / 2 + 0.3 + 0.15
    ro, h = bore + 2.5, 14.0
    c = Part.makeCylinder(ro, h).cut(Part.makeCylinder(bore, h + 2, V(0, 0, -1)))
    half = math.radians(55)
    L = 2 * ro + 4
    c = c.cut(Part.Face(Part.makePolygon([V(0, 0, -1), V(L * math.cos(half), L * math.sin(half), -1), V(L, 0, -1),
                                          V(L * math.cos(half), -L * math.sin(half), -1), V(0, 0, -1)])).extrude(V(0, 0, h + 2)))
    hr = 6.0                                                         # hook: room for two 18 AWG wires and a USB cable
    hc = V(-(ro + hr - 0.5), 0, 0)
    hook = Part.makeCylinder(hr + 2.0, h, hc).cut(Part.makeCylinder(hr, h + 2, hc - V(0, 0, 1)))
    hook = hook.cut(Part.makeBox(2 * hr, 5.0, h + 2, V(hc.x - hr - 4, 3.0, -1)))          # entry slot on one side
    return c.fuse(hook.cut(Part.makeCylinder(bore, h + 2, V(0, 0, -1)))).removeSplitter()


CLIP_Z = (149.5, 286.5, 437.5, 574.5)       # the four clips on the back pipe (owner, 2026-12-28); heights as the door's clips


def placed_clips():
    """The four cable clips where they sit: on the back pipe (tower C, 90 deg), opening towards the chamber, hook outside."""
    out = {}
    for k, z in enumerate(CLIP_Z):
        c = build_clip()
        c.translate(V(0, 0, -7.0))
        c.rotate(V(0, 0, 0), V(0, 0, 1), -90)       # opening (+x as built) -> -y, towards the centre
        c.translate(pol(P["pillar_r"], 90, z))
        out["cable_clip_%d" % (k + 1)] = c
    return out


# ---------------------------------------------------------------- vendor models (reference only)

def _model(step, cache):
    """Solids of a vendor STEP file in its own frame; the import is cached in CAD/build."""
    cache = os.path.join(CAD, "build", cache)
    if not os.path.exists(cache):
        import Import
        d = App.newDocument("vendor")
        Import.insert(os.path.join(ROOT, "reference", step), "vendor")
        d.saveAs(cache)
        App.closeDocument(d.Name)
    d = App.openDocument(cache, True)
    out = []
    for o in d.Objects:
        if o.TypeId == "Part::Feature" and not o.Shape.isNull() and o.Shape.Solids:
            sh = o.Shape.copy()
            sh.Placement = o.getGlobalPlacement()
            out.append(sh)
    App.closeDocument(d.Name)
    return out


def electronics(stack, hood):
    """Pi 4 and FLY-G2T (Mellow's model, on the tray's posts) and the FLY-TFT (on the hood's standoffs)."""
    px, py, ph, under = D["pi_stack"]
    sb = stack.BoundBox
    # model: Pi PCB x 49.2..134.2, y 26.8..82.8, underside z -11.1; parts under it reach -13.2; G2T PCB z -1.8..0
    mv = V(sb.XMin - 49.2, sb.YMin - 26.8, sb.ZMin + 13.2)
    pi, g2t = [], []
    for sh in _model(os.path.join("fly_g2t", "Fly_G2T.step"), "fly_g2t.FCStd"):
        (pi if sh.BoundBox.ZMin < -2.0 else g2t).append(sh)
    pi, g2t = Part.makeCompound(pi), Part.makeCompound(g2t)
    pi.translate(mv)
    g2t.translate(mv)
    # TFT model: PCB x 70.5..126.5 (56), y 26.5..124.5 (98), z -0.41..0, parts on +z. Its y -> across (x), its
    # x -> up, its +z -> into the cage (+y). The display itself is not in the model: a 4 mm block stands in for it.
    x0, x1, yf, top = hood
    zc = Z0 + D["tft_sill"] + D["tft_bezel"][1] / 2
    yb = yf + D["wall_t"] + D["tft_standoff"]                        # the PCB's front face
    m = App.Matrix(0, 1, 0, P["cx"] + TFT_DX - 75.5, 0, 0, 1, yb + 0.41, 1, 0, 0, zc - 98.5, 0, 0, 0, 1)
    tft = Part.makeCompound(_model(os.path.join("fly_tft", "Fly_TFT.step"), "fly_tft.FCStd"))
    tft.Placement = App.Placement(m)
    # seen from the front the flex tails are on the right (reference/fly_tft/tft11.webp), as the model's FPC sockets
    mw, mh = D["tft_module"]
    glass = Part.makeBox(mw, D["tft_standoff"] - 0.2, mh, V(P["cx"] + TFT_DX - mw / 2, yf + D["wall_t"] + 0.1, zc - mh / 2))
    return {"elec_Raspberry_Pi_4": (pi, "#2e7d32"), "elec_FLY_G2T": (g2t, "#263238"),
            "elec_FLY_TFT": (Part.makeCompound([tft, glass]), "#1565c0")}


# ---------------------------------------------------------------- output

def lay(shape, rot=None):
    """Print pose: optional rotation (axis, deg), then on the bed turned to its smallest rectangle."""
    s = shape.copy()
    if rot:
        s.rotate(V(0, 0, 0), rot[0], rot[1])
    best = None
    for deg in range(0, 180, 3):
        q = s.copy()
        q.rotate(V(0, 0, 0), V(0, 0, 1), deg)
        bb = q.BoundBox
        if best is None or bb.XLength * bb.YLength < best[0]:
            best = (bb.XLength * bb.YLength, deg)
    s.rotate(V(0, 0, 0), V(0, 0, 1), best[1])
    bb = s.BoundBox
    s.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    return s


def _export(shape, name):
    import MeshPart
    path = stl_path(os.path.join(REVIEW, name))
    MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.03, AngularDeflection=0.15, Relative=False).write(path)


def build_all():
    _init()
    parts = {}
    corner = build_corner()
    n = len(BOSS_POINTS)
    plain = build_corner(notch=False)
    del BOSS_POINTS[n:]
    parts["cage_corner_back_90"] = corner
    for t in (210, 330):
        parts["cage_corner_%d" % t] = turned(plain, t - 90)
    pts = list(BOSS_POINTS)
    for rot in (120, 240):
        for p in pts:
            q = Part.Vertex(p)
            q.rotate(C0, V(0, 0, 1), rot)
            BOSS_POINTS.append(q.Point)
    side = build_side()
    n0 = len(BOSS_POINTS)
    parts["cage_side_30"] = side
    parts["cage_side_150"] = turned(side, 120)
    for p in BOSS_POINTS[n0 - 2:n0]:
        q = Part.Vertex(p)
        q.rotate(C0, V(0, 0, 1), 120)
        BOSS_POINTS.append(q.Point)
    front, hood = build_front()
    parts["cage_front"] = front
    parts.update(build_deck(hood))
    hub, seal, ring = build_hub()
    parts["lid_hub_guide"], parts["hub_seal_tpu"], parts["hub_seal_ring"] = hub, seal, ring
    tray, stack, plugs, nh = build_tray()
    blank, _, _, nb = build_tray(posts=False)
    parts["pi_tray"] = tray
    parts["tray_blank_210"] = turned(blank, 120)
    parts["tray_blank_330"] = turned(blank, 240)
    print("CHECK trays: hexagonal holes %s with the Pi posts, %s blank; volume %.0f / %.0f cm3 (a solid plate: %.0f)" % (
        nh, nb, tray.Volume / 1000, blank.Volume / 1000, (tray.BoundBox.XLength * tray.BoundBox.YLength * D["tray_t"]) / 1000))
    print("CHECK tray plate edge to the M4 holes: %.1f mm of plastic" % (min(11.0, (22 - 9.0) / math.sqrt(2)) - D["m4"] / 2))
    return parts, (corner, plain, blank), side, (stack, plugs), hood


def main():
    parts, (corner, plain, blank), side, (stack, plugs), hood = build_all()
    print("CHECK footprint: mid flats at %.1f from the centre, half angle %.1f deg (%.0f mm wide); corner flats at %.0f, half angle %.1f deg (%.0f mm wide)" % (
        MID_D, MID_HALF, 2 * MID_D * math.tan(math.radians(MID_HALF)), D["corner_r"], COR_HALF, 2 * D["corner_r"] * math.tan(math.radians(COR_HALF))))
    enc = App.openDocument(os.path.join(CAD, "build", "enclosure.FCStd"), True)
    lid = [o.Shape for o in enc.Objects if o.TypeId == "Part::Feature" and o.Name.startswith("lid_sector")]
    lid_c = Part.makeCompound(lid)
    names = list(parts)
    for n in names:
        sh = parts[n]
        hits = []
        for m in names:
            if m != n and sh.BoundBox.intersect(parts[m].BoundBox):
                v = sh.common(parts[m]).Volume
                if v > 0.01:
                    hits.append("%s %.1f" % (m, v))
        v = sh.common(lid_c).Volume
        if v > 0.01:
            hits.append("lid %.1f" % v)
        r = min_rect(sh)
        print("CHECK %-24s valid %s solids %d  %4.0f x %4.0f x %3.0f  %s  ~%3.0f g  overlaps: %s" % (
            n, sh.isValid(), len(sh.Solids), r[0], r[1], sh.BoundBox.ZLength, fits(r) or "TOO BIG", sh.Volume / 1000 * 1.04 * 0.7, ", ".join(hits) or "none"))
    deck_all = Part.makeCompound([parts[n] for n in names if n.startswith("cage_deck")])
    walls_all = Part.makeCompound([parts[n] for n in names if n.startswith(("cage_corner", "cage_side", "cage_front"))])
    print("CHECK Pi + G2T stack (%.0f x %.0f x %.1f): top at %.1f above the lid, %.1f under the deck ribs/plate, %.1f from the walls, %.1f from the chimney hole" % (
        D["pi_stack"][0], D["pi_stack"][1], D["pi_stack"][2], stack.BoundBox.ZMax - Z0, stack.distToShape(deck_all)[0], stack.distToShape(walls_all)[0],
        math.hypot(0, stack.BoundBox.YMin - P["cy"]) - D["chimney_r"]))
    print("CHECK plug space (35 mm beyond the USB end): %.1f from the walls, %.1f under the deck" % (plugs.distToShape(walls_all)[0], plugs.distToShape(deck_all)[0]))
    x0, x1, yf, top = hood
    # the Pi tray at the two front corners: against the front piece and the space behind the TFT (to the hood's depth)
    tft_zone = Part.makeBox(98, D["hood_depth"] - D["wall_t"], 56, V(P["cx"] + TFT_DX - 49, yf + D["wall_t"], Z0 + D["tft_sill"] + 4))   # board 98 x 56
    for t in (210, 330):
        tr, st, pl = (turned(q, t - 90) for q in (parts["pi_tray"], stack, plugs))
        print("CHECK Pi tray at corner %d: tray %.1f / stack %.1f / plug space %.1f from the front piece; %.1f / %.1f / %.1f from the TFT's space; plug space %.1f from the walls" % (
            t, tr.distToShape(parts["cage_front"])[0], st.distToShape(parts["cage_front"])[0], pl.distToShape(parts["cage_front"])[0],
            tr.distToShape(tft_zone)[0], st.distToShape(tft_zone)[0], pl.distToShape(tft_zone)[0], pl.distToShape(walls_all)[0]))
    print("CHECK TFT hood: %.0f wide, top %.0f above the lid (%.0f above the deck); board 98 x 56 inside %.0f wide" % (
        x1 - x0, top - Z0, top - Z0 - D["h"], x1 - x0 - 2 * D["wall_t"]))
    bl, br = P["cx"] + TFT_DX - 49 - (x0 + D["wall_t"]), (x1 - D["wall_t"]) - (P["cx"] + TFT_DX + 49)
    print("CHECK TFT board: window centred on the hood, board %.1f off centre: %.1f / %.1f mm to the hood's side walls (inside faces); window %.1f x %.1f, %.1f x %.1f at the outer face" % (
        TFT_DX, bl, br, D["tft_window"][0], D["tft_window"][1], D["tft_window"][0] + 2 * D["tft_window_chamfer"], D["tft_window"][1] + 2 * D["tft_window_chamfer"]))
    fr = parts["cage_front"]
    pcb = Part.makeBox(98, 1.6, 56, V(P["cx"] + TFT_DX - 49, yf + D["wall_t"] + D["tft_standoff"], Z0 + D["tft_sill"] + 4))
    print("CHECK TFT board (98 x 56 x 1.6 on the standoffs): overlap with cage_front %.2f mm3, nearest %.2f mm (0 = it rests on the posts)" % (fr.common(pcb).Volume, fr.distToShape(pcb)[0]))
    print("CHECK hood back: %d hexagonal holes %.0f across flats, %.1f webs, from %.1f to %.1f mm down the %.1f mm slope; top screws %.1f / %.1f mm off a hole's middle (hole half width %.1f); %.1f mm to the side walls; opening seen along the screws %.0f wide x %.1f high" % (
        HOOD_HEX[2], HOOD_HEX[0], HOOD_HEX[1], HOOD_HEX[3], HOOD_HEX[4], HOOD_HEX[5], HOOD_HEX[6], HOOD_HEX[7], HOOD_HEX[0] / 2, HOOD_HEX[8], HOOD_HEX[0], HOOD_HEX[9]))
    ci = D["hood_corner"] - (2 - math.sqrt(2)) * D["wall_t"]                                   # the cut corner's leg on the inside
    dz = (top - D["wall_t"]) - (Z0 + D["tft_sill"] + 4 + 56)
    print("CHECK hood corners cut %.1f mm at 45 deg (%.1f inside): board's top corners %.1f above, %.1f / %.1f beside -> %.1f / %.1f mm from the cut" % (
        D["hood_corner"], ci, dz, bl, br, (bl + dz - ci) / math.sqrt(2), (br + dz - ci) / math.sqrt(2)))
    side = Part.makeBox(98, 12.0, 56, V(P["cx"] + TFT_DX - 49, yf + D["wall_t"] + D["tft_standoff"] + 1.7, Z0 + D["tft_sill"] + 4))
    print("CHECK TFT board + 12 mm of parts behind it: %.1f mm from cage_front" % fr.distToShape(side)[0])
    print("CHECK deck screws: %d M3x8 into wall inserts; lugs: 6 on r %.1f; wall joints: 6 x M3x12 + nyloc; deck joints: 12 x M3x12 + nyloc" % (len(BOSS_POINTS), D["post_r"]))
    mount = sm.build_mount()                        # print pose: back face z 0, axis +z, lid-down = -y
    mount.rotate(V(0, 0, 0), V(1, 0, 0), 90)        # axis -> -y... then turn it to point outwards (+y)
    mount.rotate(V(0, 0, 0), V(0, 0, 1), 180)
    mount.translate(V(P["cx"], P["cy"] + D["corner_r"], Z0 + sm.SM["axis_z"]))
    print("CHECK spool mount at the back corner: bbox z %.1f..%.1f above the lid, y %.1f..%.1f from the centre; overlap with the walls %.2f mm3, with the lid %.2f mm3" % (
        mount.BoundBox.ZMin - Z0, mount.BoundBox.ZMax - Z0, mount.BoundBox.YMin - P["cy"], mount.BoundBox.YMax - P["cy"],
        mount.common(walls_all).Volume, mount.common(lid_c).Volume))

    elec = electronics(stack, hood)
    for n, (sh, _) in elec.items():
        bb = sh.BoundBox
        hits = ["%s %.1f" % (m, sh.common(parts[m]).Volume) for m in names if bb.intersect(parts[m].BoundBox) and sh.common(parts[m]).Volume > 0.05]
        print("CHECK %-22s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f above the lid; overlaps: %s" % (
            n, bb.XMin - P["cx"], bb.XMax - P["cx"], bb.YMin - P["cy"], bb.YMax - P["cy"], bb.ZMin - Z0, bb.ZMax - Z0, ", ".join(hits) or "none"))
    doc = App.newDocument("enclosure_cage_d")
    main_c, accent_c = "#727980", "#ad2723"
    cols = {}                                       # every cage part in the base colour (owner, 2026-12-09)
    items = list(parts.items()) + [("spool_mount", mount), ("ref_pi_g2t_stack", stack), ("ref_plug_space", plugs)]
    items += [(n, sh) for n, (sh, _) in elec.items()]
    items += list(placed_clips().items())
    for n, sh in items:
        o = doc.addObject("Part::Feature", n)
        o.Shape = sh
        o.addProperty("App::PropertyString", "ViewColor", "Concept").ViewColor = "%s,0" % (elec[n][1] if n in elec else cols.get(n, main_c))
    doc.recompute()
    doc.saveAs(OUT)
    os.makedirs(REVIEW, exist_ok=True)
    flip = (V(1, 0, 0), 180)
    sup = notch_support()
    print("CHECK notch support: valid %s, solids %d, %.1f x %.1f x %.1f, %.2f cm3; %.2f mm from the corner piece; roof gap %.2f" % (
        sup.isValid(), len(sup.Solids), sup.BoundBox.XLength, sup.BoundBox.YLength, sup.BoundBox.ZLength, sup.Volume / 1000,
        sup.distToShape(corner)[0], Z0 + D["notch"][1] - sup.BoundBox.ZMax))
    exports = [("cage_corner_back_x1", Part.makeCompound([corner, sup]), None), ("cage_corner_x2", plain, None), ("tray_blank_x2", blank, None), ("cage_side_x2", side, None), ("cage_front_x1", parts["cage_front"], (V(1, 0, 0), 90)),
               ("cage_deck_a_x2", parts["cage_deck_a_90"], flip), ("cage_deck_b_x2", parts["cage_deck_b_30"], flip),
               ("cage_deck_front_a_x1", parts["cage_deck_front_a_210"], flip), ("cage_deck_front_b_x1", parts["cage_deck_front_b_270"], flip),
               ("lid_hub_guide_x1", parts["lid_hub_guide"], flip), ("hub_seal_tpu_x1", parts["hub_seal_tpu"], None),
               ("hub_seal_ring_x1", parts["hub_seal_ring"], None), ("pi_tray_x1", parts["pi_tray"], None), ("cable_clip_x4", build_clip(), None)]
    test = build_tft_test()
    _export(test, "tft_fit_test_x1.stl")
    print("CHECK print %-22s %5.1f x %5.1f x %5.1f  valid %s solids %d  ~%.0f g" % (
        "tft_fit_test_x1", test.BoundBox.XLength, test.BoundBox.YLength, test.BoundBox.ZLength, test.isValid(), len(test.Solids), test.Volume / 1000 * 1.04))
    for n, sh, rot in exports:
        p = lay(sh, rot)
        bb = p.BoundBox
        print("CHECK print %-22s %5.1f x %5.1f x %5.1f  %s" % (n, bb.XLength, bb.YLength, bb.ZLength, fits((max(bb.XLength, bb.YLength), min(bb.XLength, bb.YLength))) or "TOO BIG"))
        _export(p, n + ".stl")
    print("CHECK saved", OUT, "and STLs in", REVIEW)
    picture(parts, stack, mount)


def picture(parts, stack, mount):
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import cage_concepts as cc
    ctx = [p for p in cc.context(False)]
    enc_hub = None
    walls = [(sh, cc.MAIN, 1.0) for n, sh in parts.items() if n.startswith(("cage_corner", "cage_side", "cage_front"))]
    deck = [(sh, cc.MAIN, 1.0) for n, sh in parts.items() if n.startswith("cage_deck")]
    hubp = [(parts["lid_hub_guide"], cc.MAIN, 1.0), (parts["hub_seal_tpu"], "#101010", 1.0), (parts["hub_seal_ring"], cc.ACCENT, 1.0)]
    inside = [(parts["pi_tray"], cc.ACCENT, 1.0), (stack, "#2e7d32", 1.0)]
    r0 = D["corner_r"] + (sm.SM["r_face"] - sm.SM["r_back"])
    ax = V(P["cx"], P["cy"] + r0, Z0 + sm.SM["axis_z"])
    holder = Part.makeCylinder(15, 100, ax, V(0, 1, 0)).fuse(Part.makeCylinder(22.5, 2, ax + V(0, 100, 0), V(0, 1, 0)))
    spool = Part.makeCylinder(100, 66, ax + V(0, 12, 0), V(0, 1, 0)).cut(Part.makeCylinder(27, 70, ax + V(0, 10, 0), V(0, 1, 0)))
    extra = [(mount, cc.ACCENT, 1.0), (holder, "#c9a227", 1.0), (spool, cc.SPOOL, 0.4), (Part.makeCylinder(6.5, 150, V(P["cx"], P["cy"], Z0 - 40)), "#f2f2f2", 1.0)]
    full = ctx + walls + deck + hubp + extra
    opened = ctx + walls + hubp + inside + extra[:2]
    views = [("front right", full, -62.0, 24.0), ("back left", full, 118.0, 24.0),
             ("deck off, from above the back", opened, 100.0, 55.0), ("deck off, from above (front at the bottom)", opened, -90.0, 89.0)]
    fig, axes = plt.subplots(2, 2, figsize=(13, 10.6))
    for a, (vn, pp, az, el) in zip(axes.flat, views):
        a.imshow(cc.render(pp, az, el, (900, 740), np.array([P["cx"], P["cy"] + 30, 712.0]), 700.0))
        a.set_axis_off()
        a.set_title(vn, fontsize=10)
    fig.suptitle("Cage D as parts (draft): %d mm storey" % D["h"] + ", TFT hood, lid hub with guide and TPU seal, Pi + G2T on a tray, spool mount at the back corner", fontsize=11)
    fig.tight_layout()
    out = os.path.join(ROOT, "docs", "images", "cage-d-views.png")
    fig2, a2 = plt.subplots(1, 1, figsize=(11, 9))
    trays = [(sh, cc.ACCENT, 1.0) for n, sh in parts.items() if "tray" in n]
    a2.imshow(cc.render(ctx + walls + hubp + trays, -90.0, 89.0, (1100, 900), np.array([P["cx"], P["cy"] + 30, 712.0]), 520.0))
    a2.set_axis_off()
    a2.set_title("Deck off, from above (front at the bottom): Pi tray at the back, blank trays at the front corners", fontsize=10)
    fig2.tight_layout()
    fig2.savefig(os.path.join(ROOT, "docs", "images", "cage-d-trays.png"), dpi=100)
    fig.savefig(out, dpi=100)
    print("CHECK picture", out)


if not os.environ.get("CAGE_D_NO_MAIN"):
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
