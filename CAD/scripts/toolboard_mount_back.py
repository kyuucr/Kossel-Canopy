"""SHT36 V3 toolboard mount, BACK mount (was "option 4"): board upright right above the extruder motor
(SPEC.md 5.14). Alternative: toolboard_mount_front.py.

Approved by the owner 2026-12-25 (first draft 2026-12-06; revised 2026-12-24: gear relief, no connector slot).

Board orientation (owner, 2026-12-06): front (RP2040, connectors) faces the same way as the motor's flat end
cover (-x, away from the hub), XT30 on the top edge pointing up.

Why it is stepped: the arms leave room for the board only if its front parts stay inside x >= -23.5, so the board
straddles the plane of the motor's ear plate and a flat plate on the ears cannot carry it. One part, three zones:
  - ring plate (x -19.6..-15.6) on the outer face of the motor's ear plate, round the Ø36 body, held by the
    motor's own two ear screws. Those enter from the extruder side and thread through the motor's ears (M3,
    3 mm thick): use screws about 7 mm longer so they stick out through the ring plate, with an M3 nut on each. Open on the right, where a closed ring would overhang
    in the print. No slot for the motor's connector: the mount goes on from above (owner, 2026-12-24).
  - bar over the motor (z 100 up to 1.0 under the board's bottom edge), from the ring plate back to the carrier
  - carrier (x -9.9..-6.7, with a window) behind the board, 0.7 in front of the MMU hub, with two bosses (M3x5x4 inserts) for the
    board's two Ø3.2 holes (43.84 apart). The board's back is full of SMD parts (deepest 2.62): it rests on the
    two bosses only, 3.4 off the carrier.
  - relief under the bar and the carrier for the extruder's reduction gear, which sticks out of the extruder's top
    (owner, 2026-12-24: the first print hit it).

Frame: nozzle tip at the origin, motor left (pointing -x).
Print: standing on its left edge (the y = y0 - half_w face on the bed), so the step lies in the layers:
no overhang beyond 45 deg. The screw and insert holes are teardrops for that reason.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/toolboard_mount_back.py"
"""
import math
import os
import sys

import FreeCAD as App
import Part

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CAD = os.path.dirname(HERE)
R2 = math.sqrt(2.0)

TM = {
    # motor (toolhead.py, motor left): axis along x at (y, z); ear plate outer face; ear holes; flange top
    "axis": (0.2, 80.9),
    "ear_face_x": -15.6, "ext_back_x": -12.9,     # extruder's back face is at -12.6: 0.3 clear
    "ears": ((16.2, 95.8), (-15.9, 66.0)),
    "body_r": 18.0,
    "flange_top_z": 100.0,        # motor flange / ear top 99.4 + 0.6
    "ext_top_z": 102.7,           # extruder's top by the upper ear (102.06) + 0.6, for y > ext_step_y
    "ext_step_y": 9.0,
    # ring plate
    "t": 4.0,
    "hole_r": 18.4,               # motor body + 0.4
    "lobe_r": 4.5, "ear_d": 3.4,
    "ring_bottom_z": 61.5, "right_y": 21.2,
    # motor connector (LDO vendor model: towards up-left 45 deg). No slot for it in the ring plate: the mount goes
    # on from above, not from the side (owner, 2026-12-24). Only motor_plug_estimate() uses the direction.
    "conn_dir_deg": 135.0,
    # the extruder's reduction gear (HGX-Lite 2.0 part, reference/protoxtruder2.0/hgx-lite-2.0.STEP: tip r 11.5,
    # 3 thick, on a Ø9.5 pinion with a Ø3 shaft in two MR63ZZ). Its seat in the ProtoXtruder's back part
    # (protoxtruder20.step: bearing seats at x -9.92, z 28.39; pocket r 11.9 from y -7.2 to -2.4) puts its axis at
    # (y, z) here and the gear 3.5..6.5 in front of the back face. It sticks out of the body's top, into the bar
    # and the carrier: relief = gear + gear_gap (radial and towards the motor).
    "gear_axis": (-9.92, 90.29), "gear_r": 11.5, "gear_x": (-9.1, -6.1), "gear_gap": 1.0,
    # carrier and bosses
    "carrier_x1": -6.7, "carrier_t": 3.2,     # hub's face is at x -5.99: 0.7 clear (owner, 2026-12-06)
    "half_w": 25.5,               # outer edges from the board centre (board half width 25.65)
    "standoff": 3.4, "boss_r": 3.5, "boss_tip": 4.5, "insert_d": 4.4,
    # the board's back parts near the holes (model): left boss - a 2.5 tall part from 3.5 inwards and 1.8 below the
    # hole, 0.5 tall parts 3.3 below it; right boss - a 1.5 tall part from 5.0 inwards
    "boss_tip_in": 3.9, "boss_flank_in": 3.2,     # left boss, inward end: point cut at 3.9, 1.0 wall on its flanks
    "boss_step": (0.7, 2.9),                       # left boss: last 0.7 at the PCB only +-2.9 wide
    "boss_r_in": 3.2,                              # right boss: 1.0 wall on its inward side
    "relief": (-2.65, -0.45, 3.6),                 # right boss: slot through the corbel for the 1.5 tall part
                                                   # (z band from the hole, roof point this far inwards)
    "top_above_boss": 4.0,
    # window through the carrier between the bosses (less plastic, air to the board's back): from/to dy of the
    # board centre, bottom above zb, top rail left under the carrier's top. 45 deg points at both ends (print).
    "window": (-16.0, 14.0, 3.3, 3.6),
    # 45 deg chamfer on the ring plate's outer-left edge (the point nearest the rods; the bed edge in the print)
    "chamfer": 2.5,
    # board (reference/sht36_v3 model frame: PCB back z -1.33, mount holes (3.83 | 47.67, 20.3), bottom y 2.144,
    # bottom edge an arc r 18.13 round (25.76, 20.27) out to +-13.5, then flat 6.0 higher)
    "hole_dx": 21.92, "hole_y": 18.16,
    "pcb_t": 1.33, "board_cx": 25.75, "board_y0": 2.144,
    "edge_gap": 1.0,
    # bar top above the board's bottom: follows the PCB's arc (tangent line), capped under the lowest part.
    # Left (-y) the front connectors hang below the PCB edge (lowest 3.74 above the bottom), right the PCB (6.02).
    "cap_left": 2.7, "cap_right": 5.0,
    # placement (from the clearance study): board centre y, board bottom z
    "y0": 2.5, "zb": 102.2,
}


def pcb_back_x(t=TM):
    return t["carrier_x1"] - t["carrier_t"] - t["standoff"]


def board_placement(t=TM):
    """Placement of the SHT36 model (its own frame) in the nozzle frame: +x -> -y, +y -> +z, +z (front) -> -x."""
    m = App.Matrix(0, 0, -1, pcb_back_x(t) - t["pcb_t"],
                   -1, 0, 0, t["y0"] + t["board_cx"],
                   0, 1, 0, t["zb"] - t["board_y0"],
                   0, 0, 0, 1)
    return App.Placement(m)


def boss_centres(t=TM):
    z = t["zb"] + t["hole_y"]
    return ((t["y0"] - t["hole_dx"], z), (t["y0"] + t["hole_dx"], z))


def _solid(face2d, x0, x1):
    """A face drawn in (u, v) = (y, z) -> solid between x0 and x1."""
    m = App.Matrix(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1)        # u -> y, v -> z, w -> x
    f = face2d.copy()
    f.transformShape(m)
    f.translate(V(min(x0, x1), 0, 0))
    return f.extrude(V(abs(x1 - x0), 0, 0))


def _poly(pts):
    return Part.Face(Part.makePolygon([V(u, v, 0) for u, v in pts] + [V(pts[0][0], pts[0][1], 0)]))


def _disc(c, r):
    return Part.Face(Part.Wire(Part.makeCircle(r, V(c[0], c[1], 0))))


def _teardrop(c, r):
    """Hole that prints with +y up: circle + 45 deg point towards +y."""
    k = r / R2
    return _disc(c, r).fuse(_poly(((c[0], c[1]), (c[0] + k, c[1] - k), (c[0] + r * R2, c[1]), (c[0] + k, c[1] + k)))).removeSplitter()


def bar_top(dy, t=TM):
    """Top of the bar at dy from the board centre: edge_gap under the board's bottom edge (tangent line, 37 deg)."""
    cap = t["cap_left"] if dy < 0 else t["cap_right"]
    return t["zb"] - t["edge_gap"] + min(max(0.763 * (abs(dy) - 6.12), 0.0), cap + t["edge_gap"])


def _under_board(t, y_from, y_to, z_from):
    """Face: y_from..y_to, z_from..bar_top."""
    y0 = t["y0"]
    kl = 6.12 + (t["cap_left"] + t["edge_gap"]) / 0.763
    kr = 6.12 + (t["cap_right"] + t["edge_gap"]) / 0.763
    ys = sorted(set([y_from, y_to] + [y for y in (y0 - kl, y0 - 6.12, y0 + 6.12, y0 + kr) if y_from < y < y_to]))
    return _poly([(y_from, z_from)] + [(y, bar_top(y - y0, t)) for y in ys] + [(y_to, z_from)])


def faces(t=TM):
    """The three zones as (y, z) faces: ring plate, bar (ear-plate zone), bar (behind the ear plate), carrier."""
    ay, az = t["axis"]
    y0 = t["y0"]
    yl, yr = y0 - t["half_w"], y0 + t["half_w"]
    zf, ze = t["flange_top_z"], t["ext_top_z"]
    ztop = boss_centres(t)[0][1] + t["top_above_boss"]
    big = 200.0
    cap = _under_board(t, yl, yr, 0.0)                       # everything under the board's bottom edge
    # ring plate
    left = _poly(((yl, t["ring_bottom_z"]), (ay, t["ring_bottom_z"]), (ay, big), (yl, big)))
    left = left.cut(_poly(((t["ears"][1][0] + t["lobe_r"], 0), (ay + 1, 0), (ay + 1, 70.0), (t["ears"][1][0] + t["lobe_r"], 70.0))))
    k = t["hole_r"] / R2
    tp = (ay + k, az + k)                                    # tangent point at 45 deg
    zl = t["ears"][0][1] - t["lobe_r"]
    right = _poly(((ay, az), tp, (tp[0] + (tp[1] - zl), zl), (t["right_y"], zl), (t["right_y"], big), (ay, big)))
    ring = left.fuse(right).removeSplitter().common(cap)
    ring = ring.cut(_disc((ay, az), t["hole_r"]))
    for e in t["ears"]:
        ring = ring.cut(_teardrop(e, t["ear_d"] / 2))
    # bar
    bar_m = _under_board(t, yl, t["right_y"], zf)
    floor = _poly(((yl, zf), (t["ext_step_y"], zf), (t["ext_step_y"], ze), (yr, ze), (yr, big), (yl, big)))
    bar_c = cap.common(floor)
    # carrier
    car = _poly(((yl, zf), (yr, zf), (yr, ztop), (yl, ztop))).common(floor)
    return ring, bar_m, bar_c, car


def build(t=TM):
    ring, bar_m, bar_c, car = faces(t)
    xe, xb, x1 = t["ear_face_x"], t["ext_back_x"], t["carrier_x1"]
    xc = x1 - t["carrier_t"]
    xp = pcb_back_x(t)
    s = _solid(ring, xe - t["t"], xe)
    s = s.fuse(_solid(bar_m, xe, xb)).fuse(_solid(bar_c, xb, x1)).fuse(_solid(car, xc, x1))
    (ly, lz), (ry, rz) = boss_centres(t)
    r = t["boss_r"]
    yl = t["y0"] - t["half_w"]
    # left boss: a block up from the bed face; inward end = round + a cut point (room for the teardrop's tip)
    def lboss(rr, ro):
        f = _poly(((yl, lz - rr), (ly, lz - rr), (ly, lz + rr), (yl, lz + rr))).fuse(_disc((ly, lz), rr)).fuse(_teardrop((ly, lz), ro))
        return f.removeSplitter().common(_poly(((yl - 1, lz - 9), (ly + t["boss_tip_in"], lz - 9), (ly + t["boss_tip_in"], lz + 9), (yl - 1, lz + 9))))
    sd, sw = t["boss_step"]
    s = s.fuse(_solid(lboss(r, t["boss_flank_in"]), xp + sd, xc)).fuse(_solid(lboss(sw, sw), xp, xp + sd))
    # right boss: extended 4.5 outwards for the teardrop, on a 45 deg corbel (the wedge below it in the print)
    ri = t["boss_r_in"]
    rb = _poly(((ry - ri, rz - r), (ry + t["boss_tip"] - r, rz - r), (ry + t["boss_tip"], rz), (ry + t["boss_tip"] - r, rz + r), (ry - ri, rz + r)))
    s = s.fuse(_solid(rb, xp, xc))
    h = t["standoff"]
    yb = ry - ri                                             # the boss's underside in the print
    w = Part.makePolygon([V(xc, yb, rz - r), V(xp, yb, rz - r), V(xc, yb - h, rz - r), V(xc, yb, rz - r)])
    s = s.fuse(Part.Face(w).extrude(V(0, 0, 2 * r)))
    z1, z2, dp = t["relief"]
    hw = (z2 - z1) / 2
    yp = ry - dp
    relief = _solid(_poly(((yb - h - 1, rz + z1), (yp - hw, rz + z1), (yp, rz + z1 + hw), (yp - hw, rz + z2), (yb - h - 1, rz + z2))), xp - 1, xc)
    s = s.removeSplitter()
    s = s.cut(relief)
    for c in ((ly, lz), (ry, rz)):
        s = s.cut(_solid(_teardrop(c, t["insert_d"] / 2), xp - 1, x1 + 1))
    if t.get("window"):
        da, db, zlo, rail = t["window"]
        ya, yb2 = t["y0"] + da, t["y0"] + db
        w1, w2 = t["zb"] + zlo, lz + t["top_above_boss"] - rail
        hh = (w2 - w1) / 2
        win = _poly(((ya, w1 + hh), (ya + hh, w1), (yb2 - hh, w1), (yb2, w1 + hh), (yb2 - hh, w2), (ya + hh, w2)))
        s = s.cut(_solid(win, xc, x1 + 1))
    if t.get("gear_gap") is not None:                        # relief for the extruder's reduction gear
        g = t["gear_gap"]
        s = s.cut(_solid(_disc(t["gear_axis"], t["gear_r"] + g), t["gear_x"][0] - g, x1 + 1))
    c = t.get("chamfer", 0.0)
    if c > 0:
        xo = xe - t["t"]
        tri = Part.Face(Part.makePolygon([V(xo - 1, yl - 1, 0), V(xo + c + 1, yl - 1, 0), V(xo - 1, yl + c + 1, 0), V(xo - 1, yl - 1, 0)]))
        s = s.cut(tri.extrude(V(0, 0, 200)))
    return s


def build_filleted(t=TM, r=1.0, log=None):
    """build() + cosmetic fillets that print without support (print direction +y). The bosses, the relief slot and
    the faces the board and the motor sit on stay as designed."""
    import fillet_util
    xc = t["carrier_x1"] - t["carrier_t"]
    cs = boss_centres(t)

    def skip(p):
        if p.x < xc - 0.01 and any(math.hypot(p.y - c[0], p.z - c[1]) < 9.5 for c in cs):
            return True                                   # bosses and their corbel
        return abs(p.x - t["ear_face_x"]) < 0.01          # edges of the face on the motor's ear plate
    return fillet_util.soft_fillet(build(t), V(0, 1, 0), r, skip, log=log)


def extruder_gear(t=TM):
    """The extruder's reduction gear as plain cylinders (tip circle, no teeth), with its pinion, shaft and the two
    MR63ZZ bearings; sizes from the HGX-Lite 2.0 model, place from the ProtoXtruder's bearing seats."""
    c = t["gear_axis"]
    xb = t["ext_back_x"] + 0.3                               # the extruder's back face
    s = _solid(_disc(c, t["gear_r"]), *t["gear_x"])
    s = s.fuse(_solid(_disc(c, 4.75), t["gear_x"][0], xb + 14.1))          # pinion, up to the front bearing
    s = s.fuse(_solid(_disc(c, 1.5), xb + 0.2, xb + 16.4))                 # Ø3 shaft
    for x0 in (xb + 0.2, xb + 14.1):
        s = s.fuse(_solid(_disc(c, 3.0), x0, x0 + 2.5))                    # MR63ZZ
    return s.removeSplitter()


def motor_plug_estimate(t=TM):
    """ESTIMATE of the motor's cable plug + wire bend: 12.5 beyond the body x 15 wide x 6, at the connector."""
    ay, az = t["axis"]
    b = Part.makeBox(6.0, 12.5, 15.0, V(-31.5, t["body_r"] - 0.5, -7.5 - 0.7))
    b.rotate(V(0, 0, 0), V(1, 0, 0), t["conn_dir_deg"] - 90.0)
    b.translate(V(0, ay, az))
    return b


def xt30_plug_estimate(t=TM):
    """ESTIMATE of the XT30(2+2) plug + cable start on the board's top tab: 6.5 x 12 x 22, pointing up."""
    xf = pcb_back_x(t) - t["pcb_t"]          # PCB front face
    zt = t["zb"] + 47.903 - t["board_y0"]
    return Part.makeBox(6.5, 12.0, 22.0, V(xf - 7.8, t["y0"] - 6.0, zt))


def print_pose(s, t=TM):
    g = s.copy()
    g.rotate(V(0, 0, 0), V(1, 0, 0), 90.0)          # +y -> +z
    bb = g.BoundBox
    g.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    return g


def check_overhang(g, step=0.2, deg=45.0):
    """Print pose: every layer must lie inside the layer below grown by step * tan(deg) (+0.02).
    Returns (largest unsupported area in mm2, its height)."""
    bb = g.BoundBox
    grow = step * math.tan(math.radians(deg)) + 0.02
    worst = (0.0, 0.0)
    prev = None
    z = step / 2
    while z < bb.ZMax:
        f = None
        for dz in (0.0, 0.013, -0.017, 0.031, -0.043):
            try:
                f = Part.makeFace(g.slice(V(0, 0, 1), z + dz), "Part::FaceMakerBullseye")
                break
            except Exception:
                pass
        if f is None:
            raise RuntimeError("no slice at %.2f" % z)
        if prev is not None:
            f0 = f.copy()
            f0.translate(V(0, 0, -step))
            a = f0.cut(prev.makeOffset2D(grow)).Area
            if a > worst[0]:
                worst = (a, z)
        prev = f
        z += step
    return worst


def main():
    import MeshPart
    s = build_filleted(log=print)
    assert s.isValid() and len(s.Solids) == 1, (s.isValid(), len(s.Solids))
    g = print_pose(s)
    bb = g.BoundBox
    print("toolboard_mount_back: %.1f x %.1f x %.1f (print pose), %.2f cm3, %.1f g ABS" % (
        bb.XLength, bb.YLength, bb.ZLength, s.Volume / 1000, s.Volume / 1000 * 1.05))
    import fillet_util
    g0 = print_pose(build())
    print("toolboard_mount_back: bed contact %.0f mm2; before fillets, largest area starting beyond 45 deg: %.3f mm2 (at height %.1f); "
          "with fillets, surface facing down beyond 45 deg: %.2f mm2" % (
              (Part.makeFace(g.slice(V(0, 0, 1), 0.11), "Part::FaceMakerBullseye").Area,) + check_overhang(g0) + (fillet_util.facet_overhang(g),)))
    t = TM
    gear = extruder_gear()
    raw = build()
    gg = t["gear_gap"]
    old = build(dict(t, gear_gap=None))
    print("CHECK gear: tip z %.2f, y %.2f..%.2f, x %.1f..%.1f; without the relief it cuts %.1f mm3 of the mount; "
          "now %.1f mm3, closest %.2f mm" % ((t["gear_axis"][1] + t["gear_r"], t["gear_axis"][0] - t["gear_r"],
                                             t["gear_axis"][0] + t["gear_r"]) + t["gear_x"]
                                            + (old.common(gear).Volume, raw.common(gear).Volume, raw.distToShape(gear)[0])))
    zr = t["gear_axis"][1] + t["gear_r"] + gg
    print("CHECK relief: top z %.2f (%.2f into the bar's floor at z %.1f), bar left above it %.2f (at the gear's axis), "
          "carrier's bottom rail left %.2f, %.1f of bar left towards the motor; volume removed %.1f mm3" % (
              zr, zr - t["flange_top_z"], t["flange_top_z"], bar_top(t["gear_axis"][0] - t["y0"], t) - zr,
              t["zb"] + t["window"][2] - zr, t["gear_x"][0] - gg - t["ext_back_x"], old.Volume - raw.Volume))
    out = os.path.join(os.path.dirname(CAD), "STLs", "Effector", "toolboard_back_mount_x1.stl")     # approved 2026-12-25
    m = MeshPart.meshFromShape(Shape=g, LinearDeflection=0.0005, AngularDeflection=0.1, Relative=False)
    m.write(out)
    print("wrote", out, m.CountFacets, "facets")


if not os.environ.get("MOUNT_NO_MAIN"):
    main()
