"""Top corner, completed (SPEC.md section 5.4): the owner's Angle_Small.step + the features it lacks.

DRAFT for owner review (2026-12-05). Reference geometry only (nothing here is printed), so the
enclosure parts can be checked against the real corner. The owner's STEP is read, never written.

Added, from the owner's description (local tower frame, see pillar_socket.py: origin = tower centre,
+Y = radial outward, -Y = towards the effector, Z global; the corner spans z 660..680, middle 670):

  belt-tension screw  head on the top of the tower's inner slot edge at (0, -10, 680); the shank runs
                      down through the corner, 25 deg off vertical towards -Y, and a nut caps it
                      where it comes out underneath (owner: long, to the bottom of the corner).
                      Turning it lifts the corner and tensions the belt. Head max Ø8 x 3 (owner) -> the lid needs a hole.
  mount screw hole    through the outer wall at (0, 15, 670), radial, into the tower's outer slot.
                      The STEP has a 4 x 4 square there; it is replaced by a round hole.
  idler screw         M3 x 20 along Y from the outer bar (y -42.7, head outside) into the inner boss
                      (tip y -22.7; owner: the first numbers were a draft, the real screw is shorter).
  nut seat / wall     material under the inner boss gives the tension nut a flat seat (y -17.6,
                      z 663.8); the inner wall is thickened towards -Y at the screw head, flush with
                      the top. Both sizes ESTIMATED.
  idler bosses        centre the idler: 4.3 mm from the outer bar (y -40 -> -35.7) and 12 mm from the
                      inner bar (y -15 -> -27) with a heavy root chamfer. Idler width = the 8.7 mm gap.

Owner-confirmed: screw sizes M4 / M3 / M4, idler shape. Bosses Ø8 (original Ø7.5, injection
moulded; Ø8 is stronger if it is ever reprinted). ASSUMED: tension screw M4 x 25,
idler = GT2 20T for a 6 mm belt (Ø12.2 teeth, Ø18 flanges, 6.7 mm between the flanges).

Run headless (writes CAD/build/top_corner_complete.FCStd, CAD/review/top_corner_complete.step (in the
STEP's own frame, to drop into kossel.FCStd), CAD/review/corner_sections/*.svg/png, CHECK lines):
  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD \
      "<project>/CAD/scripts/top_corner.py"
lid.py imports head_clearance().
"""
import math
import os
import sys

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ["SOCKET_NO_MAIN"] = "1"
import fasteners  # noqa: E402
import pillar_socket as ps  # noqa: E402

CAD = os.path.dirname(HERE)
OUT = os.path.join(CAD, "build", "top_corner_complete.FCStd")
REVIEW = os.path.join(CAD, "review")

TC = {
    "z_mid": 670.0,
    # belt-tension screw
    "ten_top": (0.0, -10.0, 680.0),   # where the head bears (owner: exactly 0, -10)
    "ten_tilt": 25.0,                 # deg off vertical; going down it moves towards -Y
    "ten_head_d": 8.0, "ten_head_h": 3.0,
    "ten_d": 4.0, "ten_len": 25.0,    # ASSUMED M4 x 25: through the corner + nut
    "nut_af": 7.0, "nut_t": 3.2,      # M4 nut
    "nut_seat_s": 18.0,               # flat seat, mm along the screw from the head (owner: position right)
    "nut_pad_r": 5.0,                 # ESTIMATED: material round the screw under the boss
    "wall_boss": {"w": 10.0, "dy": 3.0, "h": 6.0},   # ESTIMATED: inner wall thickened at the screw head
    "ten_hole": 4.4,                  # clearance: the nut underneath does the pulling (was a 3.3 tap hole by mistake)
    # mount screw (outer wall -> tower outer slot)
    "mount_y": 15.0, "mount_d": 4.0, "mount_hole": 4.4, "mount_head_d": 7.6, "mount_head_h": 2.2,
    "mount_len": 10.0,
    # idler
    "idl_y0": -42.5, "idl_y1": -22.7,  # head end, tip (M3 x 20 from the bar face at -42.7; owner: shorter than drafted)
    "idl_d": 3.0, "idl_hole": 3.4, "idl_tap": 2.9, "idl_head_d": 5.5, "idl_head_h": 3.0,
    "boss_d": 8.0,                     # original 7.5 (injection moulded); 8 if reprinted
    "boss_out": (-40.0, -35.7),        # 4.3 mm
    "boss_in": (-15.0, -27.0),         # 12 mm
    "boss_in_chamfer": 4.0,            # 45 deg root chamfer on the 12 mm boss
    "idler_teeth_d": 12.2, "idler_flange_d": 18.0, "idler_flange_t": 1.0,
    # lid hole round the tension-screw head
    "lid_gap": 0.75,
}
# STEP faces (measured, x = 0): outer wall y 6.96..15.31 (square hole z 668..672), slot tab + inner bar
# y -7.04..-15.81, outer bar y -39.7..-42.7


def V(x, y, z=0.0):
    return App.Vector(x, y, z)


def _ten_axis(t=TC):
    a = math.radians(t["ten_tilt"])
    return V(*t["ten_top"]), V(0, -math.sin(a), -math.cos(a))   # point, direction going down


_EXIT = {}


def ten_exit(t=TC):
    """Distance along the tension-screw axis to where it leaves the corner's material (bosses included)."""
    key = (t["boss_d"], t["ten_tilt"], t["ten_top"])
    if key not in _EXIT:
        c = build(t, holes=False)
        p0, d = _ten_axis(t)
        s, last = 0.0, 0.0
        while s < 40:
            if c.isInside(p0 + d * s, 0.001, True):
                last = s
            s += 0.05
        _EXIT[key] = last
    return _EXIT[key]


def hardware(t=TC):
    """Screws and idler (local frame), {name: solid}."""
    p0, d = _ten_axis(t)
    hw = {}
    hw["tension_screw"] = fasteners.cap(t["ten_d"], t["ten_len"], p0, d)         # head type assumed
    q = p0 + d * t["nut_seat_s"]                                    # nut seat: where the shank leaves the corner
    hw["tension_nut"] = fasteners.nut(q, d, af=t["nut_af"], t=t["nut_t"], hole=t["ten_d"])
    zm = t["z_mid"]
    y0, y1 = t["idl_y0"], t["idl_y1"]
    yb = -42.7                                              # outer bar's outer face: the head sits here
    hw["idler_screw"] = fasteners.cap(t["idl_d"], y1 - yb, V(0, yb, zm), V(0, 1, 0))
    g0, g1 = t["boss_in"][1], t["boss_out"][1]              # -27 .. -35.7
    w = g0 - g1
    ft = t["idler_flange_t"]
    hw["idler"] = Part.makeCylinder(t["idler_teeth_d"] / 2, w, V(0, g1, zm), V(0, 1, 0)).fuse([
        Part.makeCylinder(t["idler_flange_d"] / 2, ft, V(0, g1, zm), V(0, 1, 0)),
        Part.makeCylinder(t["idler_flange_d"] / 2, ft, V(0, g0 - ft, zm), V(0, 1, 0))]).cut(
        Part.makeCylinder(t["idl_hole"] / 2, w + 2, V(0, g1 - 1, zm), V(0, 1, 0)))
    yo = 15.31                                              # outer wall's outer face
    hw["mount_screw"] = fasteners.button(t["mount_d"], t["mount_len"], V(0, yo, zm), V(0, -1, 0))
    return hw


def build(t=TC, holes=True):
    """Completed corner in the local tower frame (z 660..680)."""
    c = ps.angle_small()
    c = c.Solids[0] if c.Solids else c
    zm = t["z_mid"]
    r = t["boss_d"] / 2
    # bosses (start 0.5 inside the bars)
    ob = Part.makeCylinder(r, t["boss_out"][1] - t["boss_out"][0] + 0.3, V(0, t["boss_out"][1], zm), V(0, -1, 0))
    ib0 = -15.81 + 0.5
    ib = Part.makeCylinder(r, ib0 - t["boss_in"][1], V(0, t["boss_in"][1], zm), V(0, 1, 0))
    ch = t["boss_in_chamfer"]
    cone = Part.makeCone(r + ch, r, ch, V(0, -15.81, zm), V(0, -1, 0))
    # under the inner boss: a pad round the tension screw with a flat nut seat square to the screw (owner:
    # there is more material there; seat position as first modelled, y -17.6 z 663.8)
    p0, d = _ten_axis(t)
    pad = Part.makeCylinder(t["nut_pad_r"], t["nut_seat_s"] - 10.0, p0 + d * 10.0, d)
    # near the screw head: the inner bar's wall thickened towards -Y, flush with the top (ESTIMATED size),
    # 45 deg underside
    wb = t["wall_boss"]
    yf = -15.81
    prof = Part.makePolygon([V(0, yf + 0.5, 680), V(0, yf - wb["dy"], 680), V(0, yf - wb["dy"], 680 - wb["h"]),
                             V(0, yf + 0.5, 680 - wb["h"] - wb["dy"] - 0.5), V(0, yf + 0.5, 680)])
    wall = Part.Face(prof).extrude(V(wb["w"], 0, 0))
    wall.translate(V(-wb["w"] / 2, 0, 0))
    for extra in (ob, ib, cone, pad, wall):
        c = c.fuse(extra)
    c = c.cut(Part.makeCylinder(t["nut_pad_r"], 15.0, p0 + d * t["nut_seat_s"], d))   # spot face: nut sits flat
    # mount hole: fill the STEP's 4 x 4 square, cut a round one
    c = c.fuse(Part.makeBox(4.0, 15.31 - 6.96, 4.0, V(-2.0, 6.96, zm - 2.0)))
    if not holes:
        return c
    c = c.cut(Part.makeCylinder(t["mount_hole"] / 2, 12, V(0, 17, zm), V(0, -1, 0)))
    # idler screw: clearance through the outer bar + boss, tapping in the inner boss
    c = c.cut(Part.makeCylinder(t["idl_hole"] / 2, 8.0, V(0, -43.7, zm), V(0, 1, 0)))
    c = c.cut(Part.makeCylinder(t["idl_tap"] / 2, t["idl_y1"] - t["boss_in"][1] + 1.0, V(0, t["boss_in"][1], zm), V(0, 1, 0)))
    # tension screw: clearance hole along its axis, right through
    p0, d = _ten_axis(t)
    # tilted head: its low rim dips 1.7 mm below z 680 on the -Y side -> shallow recess square to the screw
    c = c.cut(Part.makeCylinder(t["ten_head_d"] / 2 + 0.5, 6.0, p0, -d))
    c = c.cut(Part.makeCylinder(t["ten_hole"] / 2, t["ten_len"] + 3, p0 - d * 3, d))
    return c.removeSplitter()


def head_clearance(deg, z0=680.0, h=10.0, t=TC):
    """Vertical cylinder round the tension-screw head's footprint, global, for the tower at deg."""
    head = hardware(t)["tension_screw"]
    bb = head.common(Part.makeBox(60, 60, 20, V(-30, -40, z0))).BoundBox   # the part above z0
    cy = (bb.YMin + bb.YMax) / 2
    rr = max(bb.YLength, bb.XLength) / 2 + t["lid_gap"]
    return ps.place(Part.makeCylinder(rr, h, V(0, cy, z0 - 0.01)), deg), (cy, rr, bb.ZMax)


# ---------------------------------------------------------------- review output

def _svg_section(items, plane, val, rng, title, path):
    """items [(name, shape, colour)], plane 'z' (x/y view) or 'x' (y/z view, looking from -X)."""
    (X0, X1), (Y0, Y1) = rng
    SC = 6.0
    W, H = max(int((X1 - X0) * SC + 120), 900), int((Y1 - Y0) * SC + 160)

    def tx(u):
        return (u - X0) * SC + 60

    def ty(v):
        return (Y1 - v) * SC + 70

    def uv(p):
        return (p.x, p.y) if plane == "z" else (p.y, p.z)
    out = []
    for u in range(int(X0), int(X1) + 1, 5):
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ccc" stroke-width="%s"/>' % (tx(u), ty(Y1), tx(u), ty(Y0), 1 if u % 10 else 1.6))
        if u % 10 == 0:
            out.append('<text x="%.1f" y="%.1f" font-size="13" text-anchor="middle">%d</text>' % (tx(u), ty(Y0) + 18, u))
    for v in range(int(Y0), int(Y1) + 1, 5):
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ccc" stroke-width="%s"/>' % (tx(X0), ty(v), tx(X1), ty(v), 1 if v % 10 else 1.6))
        if v % 10 == 0:
            out.append('<text x="%.1f" y="%.1f" font-size="13" text-anchor="end">%d</text>' % (tx(X0) - 6, ty(v) + 4, v))
    nv = V(0, 0, 1) if plane == "z" else V(1, 0, 0)
    for name, sh, col in items:
        try:
            ws = sh.slice(nv, val)
        except Exception:
            continue
        d = ""
        for w in ws:
            pts = [uv(p) for p in w.discretize(Deflection=0.05)]
            d += "M" + " L".join("%.1f,%.1f" % (tx(a), ty(b)) for a, b in pts) + " Z "
        if d:
            out.append('<path d="%s" fill="%s" fill-opacity="0.4" fill-rule="evenodd" stroke="%s" stroke-width="1.5"/>' % (d, col, col))
    lx, leg = 60, []
    for name, sh, col in items:
        leg.append('<rect x="%d" y="%d" width="14" height="14" fill="%s" fill-opacity="0.5" stroke="%s"/><text x="%d" y="%d" font-size="13">%s</text>' % (lx, H - 30, col, col, lx + 18, H - 19, name))
        lx += 30 + 7 * len(name)
    ax = "x tangential, y radial (+ = outside)" if plane == "z" else "y radial (+ = outside, - = towards the effector), z global"
    hdr = ('<text x="60" y="20" font-size="16" font-weight="bold">%s</text>'
           '<text x="60" y="44" font-size="14">Local frame, mm: %s. Grid 5 mm.</text>' % (title, ax))
    open(path, "w").write('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="white"/>%s%s%s</svg>' % (W, H, hdr, "".join(out), "".join(leg)))


def main():
    corner = build()
    hw = hardware()
    print("CHECK corner: valid %s, solids %d, volume %.1f cm3 (STEP %.1f)" % (
        corner.isValid(), len(corner.Solids), corner.Volume / 1000, ps.angle_small().Volume / 1000))
    # clashes between hardware and the corner / each other / the tower
    tower = Part.makeBox(20, 20, 680, V(-10, -10, 0))   # solid block: the slot is ignored
    names = list(hw)
    for i, a in enumerate(names):
        print("CHECK %-14s overlap with corner %.2f mm3" % (a, hw[a].common(corner).Volume))
        for b in names[i + 1:]:
            dd = hw[a].distToShape(hw[b])[0]
            print("CHECK %-14s <-> %-14s gap %.2f mm" % (a, b, dd))
    ts = hw["tension_screw"]
    print("CHECK tension screw vs the tower as a solid block (its slot is 6.2 wide, the Ø%.0f shank runs in it at the top): %.2f mm3" % (
        TC["ten_d"], ts.common(tower).Volume))
    p0, d = _ten_axis()
    tip = p0 + d * TC["ten_len"]
    print("CHECK tension nut: across corners %.2f in a Ø%.1f spot face -> %.2f mm each side; overlap with the corner %.2f mm3" % (
        2 * TC["nut_af"] / math.sqrt(3), 2 * TC["nut_pad_r"], TC["nut_pad_r"] - TC["nut_af"] / math.sqrt(3),
        hw["tension_nut"].common(corner).Volume))
    print("CHECK tension head: overlap with the corner %.2f mm3" % hw["tension_screw"].common(corner).Volume)
    shank = Part.makeCylinder(TC["ten_d"] / 2, TC["ten_len"], p0, d)
    print("CHECK tension shank Ø%.1f in a Ø%.1f hole: overlap %.2f mm3, gap %.2f mm" % (
        TC["ten_d"], TC["ten_hole"], shank.common(corner).Volume, shank.distToShape(corner)[0]))
    q = p0 + d * ten_exit()
    print("CHECK tension screw leaves the corner at y %.1f z %.1f (nut there), tip at y %.1f z %.1f; idler screw tip y %.1f" % (
        q.y, q.z, tip.y, tip.z, TC["idl_y1"]))
    _, (cy, rr, zt) = head_clearance(90)
    print("CHECK head top z %.1f (lid plate 680..684) -> lid hole Ø%.1f at y %.2f, through the plate" % (zt, 2 * rr, cy))
    # pipe vs mount screw head
    pipe = Part.makeCylinder(ps.SP["pipe_d"] / 2, 50, V(0, ps.SP["pillar_r"] - ps.SP["tower_r"], 640))
    print("CHECK mount screw head <-> pipe gap %.2f mm" % hw["mount_screw"].distToShape(pipe)[0])

    # document
    if App.listDocuments().get("top_corner_complete"):
        App.closeDocument("top_corner_complete")
    doc = App.newDocument("top_corner_complete")
    o = doc.addObject("Part::Feature", "TopCorner")
    o.Shape = corner
    for n, sh in hw.items():
        doc.addObject("Part::Feature", n).Shape = sh
    doc.addObject("Part::Feature", "ref_STEP_original").Shape = ps.angle_small()
    doc.recompute()
    if os.path.exists(OUT):            # our own file: remove first so no .FCBak is left
        os.remove(OUT)
    doc.saveAs(OUT)
    print("CHECK saved", OUT)
    # STEP in Angle_Small.step's own frame, corner + hardware
    back = App.Placement(V(0, ps.SP["angle_small_tower_y"], -ps.SP["top_corner_z"]), App.Rotation())
    for n, sh in (("top_corner_complete", corner), ("top_corner_hardware", Part.makeCompound(list(hw.values())))):
        s = sh.copy()
        s.translate(back.Base)
        p = os.path.join(REVIEW, n + ".step")
        s.exportStep(p)
        print("CHECK wrote", p)

    # sections
    sd = os.path.join(REVIEW, "corner_sections")
    os.makedirs(sd, exist_ok=True)
    items = [("tower (block)", Part.makeBox(20, 20, 50, V(-10, -10, 630)), "#455a64"),
             ("completed corner", corner, "#ffb300"),
             ("tension screw + nut", hw["tension_screw"].fuse(hw["tension_nut"]), "#c62828"), ("idler screw", hw["idler_screw"], "#1565c0"),
             ("idler (approx.)", hw["idler"], "#2e7d32"), ("mount screw", hw["mount_screw"], "#6a1b9a")]
    _svg_section(items, "x", 0.0, ((-50, 25), (650, 690)),
                 "Completed top corner: vertical section at x = 0 (lid underside z 680)",
                 os.path.join(sd, "complete_x0.svg"))
    _svg_section(items, "z", TC["z_mid"], ((-50, 50), (-50, 25)),
                 "Completed top corner: horizontal section at z %.0f" % TC["z_mid"],
                 os.path.join(sd, "complete_z670.svg"))
    print("CHECK wrote sections in", sd)


if not os.environ.get("TC_NO_MAIN"):
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
