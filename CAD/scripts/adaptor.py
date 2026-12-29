"""Simplified effector -> Sherpa Mini adaptor (toolhead study, SPEC.md 5.14).

Approved by the owner 2026-12-24 (first draft 2026-12-05; tapered and flat-head screws 2026-12-22).

Replaces reference/effector/Dragon_fullbody_effector_-_direct_sherpa_mini_adaptor.stl. The original is an
inverted three-sided pyramid: narrow on the effector, where the fan shroud and the fans sit against its three
sloped faces, and with a wide decorative flare on top that reaches x > 13 and blocks a toolboard hung low in
front of the extruder. This one keeps every interface and the 9.4 mm height, as a centre block plus two arms,
and its block stays inside the original's three sloped faces over the whole height (owner, 2026-12-22: with
straight walls it does not go on with the fans fitted). Both arms are full ones, 5 thick, for the inserts (1.3 mm
wall, hole 5 deep); the original's -y arm is tapered too, but a full one clears the fans (checked below against
three 30 x 30 x 10 fans on the effector's seats):
  - d 5 filament hole on the nozzle axis
  - 4 x d 3.4 through holes with a 90 deg countersink from the top for flat-head M3 (owner, 2026-12-22; the
    original has d 3 holes with a d 5 x 3 counterbore, too small for a socket head), same positions
  - 2 x M3x5x4 insert holes (d 4.4, through the 5 mm arms) for the extruder, 43.6 apart (ProtoXtruder mount holes)
Dropped: the flare and the two d 3 holes on the original's motor-side tab.

Frame: nozzle tip at the origin, mounted (z 52.5-61.9), motor left: the arms run along Y.
Print: top face (extruder side) on the bed - no overhangs (the taper narrows upwards, the countersinks are 45 deg).

Licence of the part: CC BY-NC-SA, as the original it is traced from (owner, 2026-12-28); this script is MIT.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/adaptor.py"
"""
import os

import FreeCAD as App
import Part

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)

AD = {
    "z0": 52.5, "t": 9.4,                 # effector top, adaptor height (unchanged)
    "block_x": 12.0,                      # half width: countersink edge 10.1 + 1.9 wall; under 13 (toolboard)
    "block_y": (-15.0, 10.5),
    "arm_x": (-3.8, 4.2), "arm_t": 5.0,   # the original's +y arm: 8 wide, 0.2 off the axis, 5 thick; insert 4 long, hole through 5
    "arm_end_y": 21.3,                    # centre of its rounded end (r 4): the arm ends 25.3 from the nozzle axis, 1.3 beyond the insert hole
    "sherpa_y": 21.8,                     # ProtoXtruder mount holes (0, +-21.8)
    "insert_d": 4.4,
    "fil_d": 5.0,
    "screws": ((-6.85, 0.16), (6.75, -0.34), (-0.15, 6.26), (0.0, -11.0)),
    "screw_d": 3.4, "csk_d": 6.5,         # M3 clearance, 90 deg countersink for a flat head (as the door edge covers)
    # the original's three sloped faces, measured on its STL: outward normal and distance, from the nozzle axis at
    # the effector's top face (42.8 deg from vertical). The part stays this far inside them:
    "faces": (((-0.6326, -0.3699, -0.6804), 5.41), ((0.6326, -0.3699, -0.6804), 5.33), ((0.0, 0.7360, -0.6769), 5.57)),
    "face_inset": 0.2,
    # the effector's three fan seats (30 x 30, 33.2 deg from vertical), measured on its model in the nozzle frame:
    # outward normal, distance, extent up the slope, extent across. A 30 x 30 x 10 fan stands on each.
    "fan_seats": (((0.0, 0.8371, 0.5471), 36.049, (9.35, 39.22), (-14.95, 15.05)),
                  ((0.7250, -0.4185, 0.5471), 35.934, (9.42, 39.29), (-14.97, 15.03)),
                  ((-0.7249, -0.4186, 0.5471), 36.010, (9.37, 39.24), (-15.08, 14.92))),
    "fan_t": 10.0,
    "fan_gap": 0.5,                       # relief cut for the fans: the +y arm crosses the +y fan's outer top edge (1.2 mm; the
}                                         # owner filed a channel there into the original, 2026-12-22)


def fans(a=AD, grow=0.0):
    """The three fans as plain boxes on their seats (no rounded corners: a little larger than the real ones);
    grow: this much larger all round, except into the seat."""
    out = []
    for n, d, (u0, u1), (s0, s1) in a["fan_seats"]:
        nv = V(*n)
        up = V(0, 0, 1) - nv * nv.z
        up.normalize()
        side = up.cross(nv)
        pts = [nv * d + up * p + side * q for p, q in ((u0 - grow, s0 - grow), (u1 + grow, s0 - grow), (u1 + grow, s1 + grow), (u0 - grow, s1 + grow))]
        out.append(Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(nv * (a["fan_t"] + grow)))
    return out


def _inside_face(n, d, a):
    """The half-space on the body's side of one sloped face, as a big solid."""
    nv = V(*n)
    nv.normalize()
    p0 = V(0, 0, a["z0"]) + nv * (d - a["face_inset"])
    u = nv.cross(V(0, 0, 1))
    u.normalize()
    w = nv.cross(u)
    L = 200.0
    pts = [p0 + u * (sx * L) + w * (sy * L) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(nv * -L)


def build(a=AD):
    z0, z1 = a["z0"], a["z0"] + a["t"]
    bx, (y0, y1) = a["block_x"], a["block_y"]
    block = Part.makeBox(2 * bx, y1 - y0, a["t"], V(-bx, y0, z0))
    block = block.makeFillet(3.0, [e for e in block.Edges if abs(e.Vertexes[0].Z - e.Vertexes[1].Z) > 1])
    za = z1 - a["arm_t"]
    (ax0, ax1), ey, sy = a["arm_x"], a["arm_end_y"], a["sherpa_y"]
    w = ax1 - ax0

    def arm(sgn):
        return Part.makeBox(w, ey, a["arm_t"], V(ax0, 0 if sgn > 0 else -ey, za)).fuse(Part.makeCylinder(w / 2, a["arm_t"], V((ax0 + ax1) / 2, sgn * ey, za)))

    core = block
    for i, (n, d) in enumerate(a["faces"]):
        core = core.common(_inside_face(n, d, a))
    s = core.fuse(arm(1)).fuse(arm(-1)).removeSplitter()      # the arms pass over the sloped faces (the +y one as on the original)
    s = s.cut(Part.makeCompound(fans(a, a["fan_gap"])))        # a channel across the +y arm's underside, where the fan's edge is
    s = s.cut(Part.makeCylinder(a["fil_d"] / 2, a["t"] + 2, V(0, 0, z0 - 1)))
    ck = (a["csk_d"] - a["screw_d"]) / 2
    for x, y in a["screws"]:
        s = s.cut(Part.makeCylinder(a["screw_d"] / 2, a["t"] + 2, V(x, y, z0 - 1)))
        s = s.cut(Part.makeCone(a["screw_d"] / 2, a["csk_d"] / 2 + 0.01, ck + 0.01, V(x, y, z1 - ck)))
    for y in (-sy, sy):
        s = s.cut(Part.makeCylinder(a["insert_d"] / 2, a["arm_t"] + 2, V(0, y, za - 1)))
    return s.removeSplitter()


def checks(s, a=AD):
    """Wall left round each screw hole against the sloped faces, and round the -y insert."""
    import math
    r = a["screw_d"] / 2
    for k, (x, y) in enumerate(a["screws"]):
        best = None
        for n, d in a["faces"]:
            hz = math.hypot(n[0], n[1])
            d0 = (d - a["face_inset"] - n[0] * x - n[1] * y) / hz       # axis to the face at the effector, in plan
            grow = -n[2] / hz                                            # per mm of height
            if best is None or d0 < best[0]:
                best = (d0, grow)
        d0, grow = best
        open_h = max(0.0, (r - d0) / grow)
        print("CHECK screw %d at (%.2f, %.2f): axis %.2f mm from the nearest sloped face at the effector; d %.1f hole is open to the side for the first %.2f mm (d 3.0 as the original: %.2f), wall 1.0 mm from %.1f mm up, %.1f mm at mid height" % (
            k + 1, x, y, d0, a["screw_d"], open_h, max(0.0, (1.5 - d0) / grow), max(0.0, (r + 1.0 - d0) / grow), d0 + grow * a["t"] / 2 - r))
    for nm, f in zip(("+y", "+x/-y", "-x/-y"), fans(a)):
        ov = s.common(f).Volume
        print("CHECK fan %-6s (30 x 30 x %.0f box on its seat): %s" % (nm, a["fan_t"], "overlap %.1f mm3" % ov if ov > 0.01 else "clear by %.2f mm" % s.distToShape(f)[0]))
    z1 = a["z0"] + a["t"]
    (ax0, ax1) = a["arm_x"]
    full = Part.makeBox(ax1 - ax0, 30, a["arm_t"], V(ax0, 0, z1 - a["arm_t"]))
    ch = full.common(Part.makeCompound(fans(a, a["fan_gap"])))
    if ch.Volume > 0.01:
        cb = ch.BoundBox
        print("CHECK channel in the +y arm for the fan: y %.1f..%.1f from the nozzle axis (%.1f..%.1f from the arm's tip), %.1f deep, %.1f mm of arm left above it; %.1f mm from the insert hole" % (
            cb.YMin, cb.YMax, a["arm_end_y"] + (ax1 - ax0) / 2 - cb.YMax, a["arm_end_y"] + (ax1 - ax0) / 2 - cb.YMin, cb.ZMax - (z1 - a["arm_t"]), z1 - cb.ZMax,
            a["sherpa_y"] - a["insert_d"] / 2 - cb.YMax))
    for sgn in (-1, 1):
        ring = Part.makeCylinder(a["insert_d"] / 2 + 1.3, a["arm_t"], V(0, sgn * a["sherpa_y"], z1 - a["arm_t"])).cut(
            Part.makeCylinder(a["insert_d"] / 2, a["arm_t"] + 2, V(0, sgn * a["sherpa_y"], z1 - a["arm_t"] - 1)))
        print("CHECK insert at y %+.1f: %.0f %% of a 1.3 mm wall round the 4.4 hole over %.1f mm is there" % (
            sgn * a["sherpa_y"], 100 * s.common(ring).Volume / ring.Volume, a["arm_t"]))


def print_pose(s, a=AD):
    g = s.copy()
    g.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    g.translate(V(0, 0, a["z0"] + a["t"]))
    return g


def main():
    import MeshPart
    s = build()
    assert s.isValid() and len(s.Solids) == 1
    bb = s.BoundBox
    print("CHECK adaptor_simple: %.1f x %.1f x %.1f, %.2f cm3 (original 6.95 cm3), valid %s, solids %d" % (bb.XLength, bb.YLength, bb.ZLength, s.Volume / 1000, s.isValid(), len(s.Solids)))
    checks(s)
    out = os.path.join(os.path.dirname(CAD), "STLs", "Effector", "adaptor_simple_x1.stl")     # approved 2026-12-24
    m = MeshPart.meshFromShape(Shape=print_pose(s), LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    m.write(out)
    print("wrote", out)


if not os.environ.get("ADAPTOR_NO_MAIN"):
    main()
