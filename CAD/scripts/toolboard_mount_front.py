"""SHT36 V3 toolboard mount, FRONT mount (was "option 2"): board upright in front of the MMU hub's column,
above the hub's switch box (SPEC.md 5.14). Alternative to toolboard_mount_back.py.

DRAFT for owner review (2026-12-06).

Board: front (RP2040, connectors) faces +x, away from the hub; XT30 on the top edge pointing up. Its back parts
(deepest 2.62) sit 0.9 in front of the hub's 12 x 12 column, so nothing can go between the two: the mount is a
saddle round the column with a wing on each side of it.
  - saddle: back wall behind the column + a wall on each side, 0.3 clear, standing on the plane of the hub
    screw's seat (z 103.6)
  - tongue: drops into the cup of the hub's own M3 screw at (4.6, -9.8); that screw (7 mm longer) clamps it.
    The channel above it is for the screw and the key.
  - lip: in front of the column's front-right corner, under the board's bottom edge, so a push on the board's
    connectors is taken by the column and not by the tongue alone. With the lip the saddle goes on from above:
    unplug the 4 PTFE tubes from the hub first.
  - wings: 5.2 plates beside the column up to the board's two holes (43.84 apart), M3x5x4 inserts from the front.
  - 2 loose spacers (5.8 x 3.3 x 3.4) between wing and board: bosses on the wings would need support in this
    print pose (the board's rear pins sit right under the left hole), and the tongue only prints this way up.

Frame: nozzle tip at the origin, motor left (pointing -x), +x = front of the extruder.
Print: as it stands on the printer (z up), on the saddle's underside. Nothing beyond 45 deg; the insert holes
are teardrops.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/toolboard_mount_front.py"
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

TF = {
    # hub (toolhead.py, motor left): column x, y -6..6 with r 3.55 corners round (+-2.4, +-2.4), top 133.1;
    # its M3 screw at (4.6, -9.8), head seat z 103.6 in a cup r 3.1 (walls up to 108.9, open towards -y);
    # switch box in front (x <= 16.4, |y| < 5.5, top 109.6; x <= 9.7 up to 116.7)
    "col": 6.0, "col_r": 3.55, "col_c": 2.4, "clr": 0.3,
    "screw": (4.6, -9.8), "seat_z": 103.6,
    "cup_x": (1.8, 7.4),              # cup inside is x 1.5..7.7; tongue and outer left wall reach x 7.4
    # the cup's mouth towards -y has a sill (top 105.0) and side walls (top 105.8) out to y -14.1: the tongue's
    # neck passes over them, its underside rising 45 deg from the outer left wall (106.1 at y -14.1)
    "tongue_t": 7.0, "tongue_r": 2.8, "screw_d": 3.4, "channel_r": 3.2,
    # saddle
    "wall_t": 3.2, "saddle_top": 116.0,
    "left_y": (-19.8, -16.6),         # outer left wall
    "left_in_x1": 0.2,                # inner left wall stops behind the cup's wall
    "right_flat_x": 1.0,              # right wall: underside rises 45 deg from here (hub rib and extruder tab, top 104.1)
    "front_x": 9.3,                   # right wall and lip reach this far forward, under the board
    "lip_y": 4.0, "lip_z": 115.0,     # lip: in to y 4.0, from z 115 (hub's front part ends at 114.7 there)
    # wings and board
    "wing_x0": 0.9, "standoff": 3.4, "insert_d": 4.4, "top_above_hole": 4.4,
    "half_w": 25.4, "wing_in": 4.5,
    "hole_dx": 21.92, "hole_y": 18.16, "pcb_t": 1.33, "board_cx": 25.75, "board_y0": 2.144,
    "edge_gap": 0.6,                  # lip / right wall top under the board's bottom (PCB edge is >= 0.4 higher there)
    "spacer": (5.8, 3.3),
    # placement (from the clearance study): PCB back face x, board centre y, board bottom z
    # zb 117.5 since 2026-12-11 (owner: lower; was 120.0). Rod gap changes by 0.1; board 2.8 above the hub's front part.
    "xb": 9.5, "y0": 0.6, "zb": 117.5,
}


def board_placement(t=TF):
    """Placement of the SHT36 model (its own frame) in the nozzle frame: +x -> +y, +y -> +z, +z (front) -> +x."""
    m = App.Matrix(0, 0, 1, t["xb"] + t["pcb_t"],
                   1, 0, 0, t["y0"] - t["board_cx"],
                   0, 1, 0, t["zb"] - t["board_y0"],
                   0, 0, 0, 1)
    return App.Placement(m)


def hole_centres(t=TF):
    z = t["zb"] + t["hole_y"]
    return ((t["y0"] - t["hole_dx"], z), (t["y0"] + t["hole_dx"], z))


def _box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def _prism_yz(pts, x0, x1):
    """Polygon in (y, z) -> solid between x0 and x1."""
    f = Part.Face(Part.makePolygon([V(x0, y, z) for y, z in pts] + [V(x0, pts[0][0], pts[0][1])]))
    return f.extrude(V(x1 - x0, 0, 0))


def _prism_xz(pts, y0, y1):
    f = Part.Face(Part.makePolygon([V(x, y0, z) for x, z in pts] + [V(pts[0][0], y0, pts[0][1])]))
    return f.extrude(V(0, y1 - y0, 0))


def _teardrop_x(c, r, x0, x1):
    """Hole along x at (y, z) = c that prints with +z up: circle + 45 deg point towards +z."""
    k = r / R2
    cyl = Part.makeCylinder(r, x1 - x0, V(x0, c[0], c[1]), V(1, 0, 0))
    tip = _prism_yz(((c[0] - k, c[1] + k), (c[0] + k, c[1] + k), (c[0], c[1] + r * R2)), x0, x1)
    return cyl.fuse(tip)


def build(t=TF):
    ci = t["col"] + t["clr"]
    w = t["wall_t"]
    zb0, zs = t["seat_z"], t["saddle_top"]
    xb0, xb1 = -ci - w, -ci                        # back wall
    ly0, ly1 = t["left_y"]
    sx, sy = t["screw"]
    zl = t["zb"] - t["edge_gap"]
    fx = t["front_x"]
    wx0, wx1 = t["wing_x0"], t["xb"] - t["standoff"]
    (hl, hz), (hr, _) = hole_centres(t)
    ztop = hz + t["top_above_hole"]
    yol, yor = t["y0"] - t["half_w"], t["y0"] + t["half_w"]
    # saddle
    s = _box(xb0, xb1, ly0, ci + w, zb0, zs)                              # back wall
    s = s.fuse(_box(xb0, t["cup_x"][1], ly0, ly1, zb0, zs))               # outer left wall
    s = s.fuse(_box(xb0, t["left_in_x1"], -ci - w, -ci, zb0, zs))         # inner left wall
    s = s.fuse(_box(xb0, wx1, ci, ci + w, zb0, zs))                       # right wall
    s = s.fuse(_box(wx1 - 0.01, fx, ci, ci + w, zb0, zl))                 # ... forward, under the board
    # lip round the column's front-right corner
    lip = _box(t["lip_y"], fx, t["lip_y"], ci + 0.01, t["lip_z"], zl)
    lip = lip.cut(Part.makeCylinder(t["col_r"] + t["clr"], 60, V(t["col_c"], t["col_c"], 90)))
    lip = lip.cut(_box(-20, ci, -20, ci, 90, 150).cut(_box(t["col_c"], 20, t["col_c"], 20, 80, 160)))
    lip = lip.cut(_prism_yz(((ci, t["lip_z"]), (t["lip_y"] - 1, t["lip_z"]), (t["lip_y"] - 1, t["lip_z"] + ci - t["lip_y"] + 1)), 0, 20))
    s = s.fuse(lip)
    # wings
    lw = ((ly1, zb0), (ly0, zb0), (yol, zb0 + 20.4), (yol, ztop), (hl + t["wing_in"], ztop), (ly1, ztop - 9.5))
    rw = ((ci, 109.0), (ci + w, 109.0), (yor, 126.0), (yor, ztop), (hr - t["wing_in"], ztop), (ci, ztop - 20.5))
    s = s.fuse(_prism_yz(lw, wx0, wx1)).fuse(_prism_yz(rw, wx0, wx1))
    # tongue
    tx0, tx1 = t["cup_x"]
    tg = _box(tx0, tx1, ly1 - 0.01, sy, zb0, zb0 + t["tongue_t"])
    tg = tg.cut(_prism_yz(((ly1, zb0 - 1), (sy + 1, zb0 - 1), (sy + 1, zb0 + sy + 1 - ly1), (ly1, zb0)), tx0 - 1, tx1 + 1))
    tg = tg.fuse(Part.makeCylinder(t["tongue_r"], t["tongue_t"], V(sx, sy, zb0)))
    s = s.fuse(tg).removeSplitter()
    # right wall: 45 deg underside over the hub's rib and the extruder's tab
    xf = t["right_flat_x"]
    s = s.cut(_prism_xz(((xf, zb0 - 1), (fx + 5, zb0 - 1), (fx + 5, zb0 + fx + 5 - xf), (xf, zb0)), ci - 0.5, ci + w + 0.5))
    # screw hole and channel
    s = s.cut(Part.makeCylinder(t["screw_d"] / 2, 20, V(sx, sy, zb0 - 5)))
    s = s.cut(Part.makeCylinder(t["channel_r"], 80, V(sx, sy, zb0 + t["tongue_t"])))
    # insert holes
    for c in ((hl, hz), (hr, hz)):
        s = s.cut(_teardrop_x(c, t["insert_d"] / 2, wx0 - 1, wx1 + 1))
    return s.removeSplitter()


def build_filleted(t=TF, r=1.0, log=None):
    """build() + cosmetic fillets that print without support (print direction +z). The tongue, the lip and the
    faces round the insert holes stay as designed."""
    import fillet_util
    sx, sy = t["screw"]
    ci = t["col"] + t["clr"]
    hs = hole_centres(t)

    def skip(p):
        if p.z < t["seat_z"] + t["tongue_t"] + 0.5 and math.hypot(p.x - sx, p.y - sy) < 8.0:
            return True                                   # tongue, its neck and the cup
        if p.x > t["xb"] - t["standoff"] - 0.01 and p.y < ci + 0.01:
            return True                                   # lip
        if abs(p.x) < ci + 0.01 and abs(p.y) < ci + 0.01:
            return True                                   # faces on the column
        return any(math.hypot(p.y - c[0], p.z - c[1]) < 3.6 for c in hs)
    return fillet_util.soft_fillet(build(t), V(0, 0, 1), r, skip, log=log)


def spacer(t=TF):
    od, idd = t["spacer"]
    return Part.makeCylinder(od / 2, t["standoff"]).cut(Part.makeCylinder(idd / 2, t["standoff"] + 2, V(0, 0, -1)))


def spacers_placed(t=TF):
    out = []
    for y, z in hole_centres(t):
        g = spacer(t)
        g.rotate(V(0, 0, 0), V(0, 1, 0), 90.0)
        g.translate(V(t["xb"] - t["standoff"], y, z))
        out.append(g)
    return out


def xt30_plug_estimate(t=TF):
    """ESTIMATE of the XT30(2+2) plug + cable start on the board's top tab: 6.5 x 12 x 22, pointing up."""
    xf = t["xb"] + t["pcb_t"]
    return Part.makeBox(6.5, 12.0, 22.0, V(xf + 1.3, t["y0"] - 6.0, t["zb"] + 47.903 - t["board_y0"]))


def print_pose(s, t=TF):
    g = s.copy()
    bb = g.BoundBox
    g.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    sp = [spacer(t), spacer(t)]
    sp[0].translate(V(bb.XLength + 6, 4, 0))
    sp[1].translate(V(bb.XLength + 6, 13, 0))
    return g, sp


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
    g, sp = print_pose(s)
    bb = g.BoundBox
    vol = s.Volume + 2 * sp[0].Volume
    print("toolboard_mount_front: %.1f x %.1f x %.1f (print pose), %.2f cm3, %.1f g ABS (with the 2 spacers)" % (
        bb.XLength, bb.YLength, bb.ZLength, vol / 1000, vol / 1000 * 1.05))
    import fillet_util
    g0 = print_pose(build())[0]
    print("toolboard_mount_front: bed contact %.0f mm2; before fillets, largest area starting beyond 45 deg: %.3f mm2 (at height %.1f); "
          "with fillets, surface facing down beyond 45 deg: %.2f mm2" % (
              (Part.makeFace(g.slice(V(0, 0, 1), 0.11), "Part::FaceMakerBullseye").Area,) + check_overhang(g0) + (fillet_util.facet_overhang(g),)))
    out = os.path.join(os.path.dirname(CAD), "STLs", "Effector", "toolboard_front_mount_x1.stl")     # approved 2026-12-24
    m = MeshPart.meshFromShape(Shape=Part.makeCompound([g] + sp), LinearDeflection=0.0005, AngularDeflection=0.1, Relative=False)
    m.write(out)
    print("wrote", out, m.CountFacets, "facets")


if not os.environ.get("MOUNT_NO_MAIN"):
    main()
