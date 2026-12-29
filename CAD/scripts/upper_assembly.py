"""Generate CAD/build/upper.FCStd: the parts of the upper printer that kossel.FCStd lacks (reference geometry,
nothing here is printed). assemble_kossel.py merges them into kossel.FCStd.

  TopCorners  completed top corners (top_corner.py) with the idler, its M3 screw, the M4 belt-tension screw + nut
              and the M4 mount screw, at the three towers
  Motion      linear rails and blocks, carriages (third-party STL, archive/STLs/Extras/Opticalcarriagexyz.stl, with its
              integrated endstop flag), GT2 belts, the six arms
              optical endstops: the switch (reference/Optical Endstop Switch.STEP) on its printed mount
              (archive/STLs/Extras/Anycubic_Optical_PCBMount.stl) in the tower's inner slot, on top of the rail's end
  BedMount    bed-levelling knob (third-party, archive/STLs/Extras/Bed Levelling Knob Offset.3mf), its screw and nut, in
              the frame of kossel.FCStd's "Corner Bed Mount" parts: assemble_kossel.py puts one set in each
  Toolhead    effector, adaptor, extruder, MMU hub, motor and both toolboard mounts with the SHT36, copied from
              CAD/review/toolboard_mounts_r2.FCStd (the front mount is hidden: it is the alternative)

Pose: nozzle on the bed centre, POSE_Z above the bed. The arms (267) run between the effector joints and the
carriage's rod-end holes as modelled, with the towers at their nominal 90 / 210 / 330 deg; the carriage height
follows from that.

The rail is a standard MGN12 x 475 with an MGN12H block (owner, 2026-12-06): its top is 45 below the top of the
top frame. ASSUMED values are marked in UA.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/upper_assembly.py"
"""
import math
import os
import re
import sys
import traceback

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ["SOCKET_NO_MAIN"] = "1"
os.environ["TC_NO_MAIN"] = "1"
os.environ["ADAPTOR_NO_MAIN"] = "1"
import adaptor  # noqa: E402
import fasteners  # noqa: E402
os.environ["MOUNT_NO_MAIN"] = "1"
import toolboard_mount_back
import pillar_socket as ps  # noqa: E402
import top_corner as tc  # noqa: E402
from enclosure_geom import P, add  # noqa: E402

V = App.Vector
OUT = os.path.join(CAD, "build", "upper.FCStd")
MOUNTS = os.path.join(CAD, "review", "toolboard_mounts_r2.FCStd")
TOWERS = (("C", 90.0), ("A", 210.0), ("B", 330.0))

UA = {
    "pose_z": 50.0,                 # nozzle above the bed in this model
    # Klipper kinematics and measured arm geometry (SPEC 3, 5.14)
    "arm_l": 267.0, "delta_r": 142.24,
    "eff_offset": 25.0, "joint_h": 23.5, "arm_s": 53.5, "arm_d": 5.0,
    "joint_ball_d": 8.0,            # placeholder for the rod ends
    # MGN12 rail on the tower's inner face (local y -10), standard sizes
    "rail_w": 12.0, "rail_h": 8.0,
    "rail_len": 475.0, "rail_top_drop": 45.0,      # owner: MGN12 x 475, top 45 below the top of the top frame
    "block_w": 27.0, "block_l": 45.4, "block_h": 10.0, "block_gap": 3.0,   # MGN12H: 13 from the rail seat to its top
    # carriage: Opticalcarriagexyz.stl holds three copies; one is 48 x 40 x 13 (mesh x up, y across, z off the block).
    # Measured on the mesh: block holes 20 x 20 round (16, 20), rod-end hole along y at x 35, z 6.5, flag x 40..48
    "car_stl": os.path.join("archive", "STLs", "Extras", "Opticalcarriagexyz.stl"),
    "car_block_c": (16.0, 20.0), "car_joint": (35.0, 6.5), "car_t": 13.0,
    "car_screw_len": 12.0,          # ASSUMED: 4x M3 into the block
    # optical endstop. Mount (mesh: x off the extrusion with a 2 mm slot key, y across, z along the slot; M4 at
    # y 13.15, z 6.5; PCB screws at y 3.6 / 22.7, z 5.8, PCB on the face x 8.9). Switch STEP: PCB 33 x 10 x 1.6 with
    # its holes at x 2.7 / 21.7, z -5; the sensor stands 12.4 off the PCB, its slot midway between the holes.
    "es_mount_stl": os.path.join("archive", "STLs", "Extras", "Anycubic_Optical_PCBMount.stl"),
    "es_switch_step": os.path.join("reference", "Optical Endstop Switch.STEP"),
    "es_key": 2.0, "es_face": 8.9, "es_m4": (13.15, 6.5), "es_pcb_z": 5.8, "es_sw_mid": (12.2, -5.0),
    "es_gap": 0.0,                  # ASSUMED: the mount sits directly on the rail's top end
    "es_plug_side": 1,              # ASSUMED: JST plug towards local +x (-1 = the other side)
    # bed-levelling knob: on top of the bed mount, on the owner's M3x25 countersunk screw that comes up through the
    # cover, the silicone spacer and the mount (kossel.FCStd, "Corner Bed Mount" frame; the screw ends at z 84.95)
    "knob_3mf": os.path.join("archive", "STLs", "Extras", "Bed Levelling Knob Offset.3mf"),
    "knob_axis": (126.02, -72.76), "knob_seat_z": 78.0,
    "knob_nut_z": 5.7,              # floor of the nut pocket, from the knob's wide face (measured on the mesh)
    # belt: GT2, 6 wide, round the motor pulley (kossel.FCStd: axis at local y -28.4, z 30.15) and the idler
    "belt_w": 6.0, "belt_t": 1.4, "belt_r": 6.1,
    "pulley": (-28.4, 30.15),
}


def _rod(a, b, d, ball):
    r = Part.makeCylinder(d / 2, (b - a).Length, a, b - a)
    return r.fuse([Part.makeSphere(ball / 2, a), Part.makeSphere(ball / 2, b)]).removeSplitter()


def _half_ring(r0, r1, w, centre, up):
    """Half ring round an axis along y, on the upper (up) or lower side."""
    ring = Part.makeCylinder(r1, w, V(0, -w / 2, 0), V(0, 1, 0)).cut(Part.makeCylinder(r0, w + 2, V(0, -w / 2 - 1, 0), V(0, 1, 0)))
    half = Part.makeBox(4 * r1, w + 2, 2 * r1, V(-2 * r1, -w / 2 - 1, 0 if up else -2 * r1))
    h = ring.common(half)
    h.translate(centre)
    return h


def belt(u=UA):
    """Closed GT2 loop in the local tower frame."""
    t = tc.TC
    yi = (t["boss_in"][1] + t["boss_out"][1]) / 2          # idler centre
    top = V(0, yi, t["z_mid"])
    bot = V(0, u["pulley"][0], u["pulley"][1])
    r0, r1, w = u["belt_r"], u["belt_r"] + u["belt_t"], u["belt_w"]
    parts = [_half_ring(r0, r1, w, top, True), _half_ring(r0, r1, w, bot, False)]
    for sx in (-1, 1):
        x0, x1 = sorted((sx * r0, sx * r1))
        f = Part.Face(Part.makePolygon([V(x0, bot.y - w / 2, bot.z), V(x1, bot.y - w / 2, bot.z),
                                        V(x1, bot.y + w / 2, bot.z), V(x0, bot.y + w / 2, bot.z), V(x0, bot.y - w / 2, bot.z)]))
        parts.append(f.extrude(top - bot))
    return Part.makeCompound(parts)


def mesh_solid(mesh, matrix=None):
    """A mesh as a solid, moved by `matrix`."""
    mesh = mesh.copy()
    if matrix is not None:
        mesh.transform(matrix)
    sh = Part.Shape()
    sh.makeShapeFromMesh(mesh.Topology, 0.05)
    solid = Part.Solid(Part.Shell(sh.Faces))
    if solid.Volume < 0:
        solid.reverse()
    out = solid.removeSplitter()
    if not out.isValid():                        # some downloaded meshes are not watertight: sew, then repair
        sh.sewShape()
        out = Part.Solid(Part.Shell(sh.Faces)) if sh.Faces else solid
        if not out.isValid():
            out.fix(0.01, 0.01, 0.01)
        if out.Volume < 0:
            out.reverse()
        print("REPORT mesh repaired: valid %s, volume %.0f (mesh %.0f)" % (out.isValid(), out.Volume, mesh.Volume))
    return out


def carriage(z_block, u=UA):
    """One carriage from the STL, local tower frame: back on the block, flag up, block centre at z_block."""
    import Mesh
    comps = Mesh.Mesh(os.path.join(os.path.dirname(CAD), u["car_stl"])).getSeparateComponents()
    one = [c for c in comps if abs(c.BoundBox.YMin) < 0.1][0]
    bx, by = u["car_block_c"]
    y_top = -ps.SP["tower_half"] - u["block_gap"] - u["block_h"]
    return mesh_solid(one, App.Matrix(0, -1, 0, by,  0, 0, -1, y_top,  1, 0, 0, z_block - bx,  0, 0, 0, 1))


def button_screw(d, length, p, direction, head_d=None, head_h=None):
    """Button-head screw (Fasteners workbench): p = under the head, direction = into the material."""
    return fasteners.button(d, length, p, direction)


def hex_nut(af, t, hole, p, direction):
    return fasteners.nut(p, direction, af=af, t=t, hole=hole)


STUDY_FASTENER = r"^(back_ear_nut|(back|front)_\w*screw_head)"


def study_fastener(o, mounts):
    """The toolboard study draws its nuts and screw heads as plain discs: the workbench's nut or M3x6 button head screw
    in the same place. The screw points into the mount (the nearer side)."""
    bb = o.Shape.BoundBox
    ax = [f.Surface.Axis for f in o.Shape.Faces if f.Surface.TypeId == "Part::GeomCylinder"][0]
    ax = V(abs(round(ax.x)), abs(round(ax.y)), abs(round(ax.z)))
    c = bb.Center
    half = (V(bb.XLength, bb.YLength, bb.ZLength).dot(ax)) / 2
    lo, hi = c - ax * half, c + ax * half
    if "nut" in o.Name:
        return fasteners.nut(lo, ax)
    cands = ((lo, ax * -1), (hi, ax))
    dist = [min(m.distToShape(Part.Vertex(p + d * 3.0))[0] for m in mounts) for p, d in cands]
    p, d = cands[0] if dist[0] < dist[1] else cands[1]
    return fasteners.button(3.0, 6.0, p, d)



def bed_knob(u=UA):
    """Knob and its nut in the frame of a "Corner Bed Mount" part of kossel.FCStd. {name: (solid, colour)}"""
    import Mesh
    m = Mesh.Mesh(os.path.join(os.path.dirname(CAD), u["knob_3mf"]))
    bb = m.BoundBox
    x, y = u["knob_axis"]
    z0 = u["knob_seat_z"]
    # as printed the wide face with the nut pocket is down; on the printer it is up and the narrow boss sits on the mount
    k = mesh_solid(m, App.Matrix(-1, 0, 0, x + bb.Center.x,  0, 1, 0, y - bb.Center.y,  0, 0, -1, z0 + bb.ZMax,  0, 0, 0, 1))
    kb = k.BoundBox
    print("REPORT knob z %.2f..%.2f, d %.1f, %d faces, valid %s" % (kb.ZMin, kb.ZMax, kb.XLength, len(k.Faces), k.isValid()))
    nut_t = 2.4
    return {"bed_knob": (k, "#ef6c00"),
            "bed_knob_nut_M3": (hex_nut(5.5, nut_t, 3.0, V(x, y, z0 + bb.ZMax - u["knob_nut_z"]), V(0, 0, 1)), "#cfd8dc")}


def endstop(z0, u=UA):
    """Mount, switch and their screws in the local tower frame, mount bottom at z0. {name: (solid, colour)}"""
    import Mesh
    root = os.path.dirname(CAD)
    y_face = -ps.SP["tower_half"]
    my, mz = u["es_m4"]
    # mount: mesh x -> -y (key in the slot), mesh y -> x (centred on the M4), mesh z -> z
    mount = mesh_solid(Mesh.Mesh(os.path.join(root, u["es_mount_stl"])),
                       App.Matrix(0, 1, 0, -my,  -1, 0, 0, y_face + u["es_key"],  0, 0, 1, z0,  0, 0, 0, 1))
    y_pcb = y_face - (u["es_face"] - u["es_key"])              # PCB back
    zc = z0 + u["es_pcb_z"]                                    # PCB holes = optical axis height
    sw = Part.Shape()
    sw.read(os.path.join(root, u["es_switch_step"]))
    sx, sz = u["es_sw_mid"]
    side = u["es_plug_side"]
    # switch: x along the PCB (plug at the high end), y off the PCB (sensor side), z across the PCB
    sw = sw.transformGeometry(App.Matrix(side, 0, 0, -side * sx,  0, -1, 0, y_pcb,  0, 0, -side, zc + side * sz,  0, 0, 0, 1))
    out = {"endstop_mount": (mount, "#fdd835"), "endstop_switch": (sw, "#2e7d32")}
    # M4 into a T-nut in the inner slot (head in the mount's pocket), 2 self-tapping screws for the PCB
    out["endstop_screw_M4x8"] = (button_screw(4.0, 8.0, V(0, y_face - 2.9 + u["es_key"], z0 + mz), V(0, 1, 0), 7.6, 2.2), "#263238")
    for i, dx in enumerate((-9.5, 9.5)):
        out["endstop_pcb_screw_%d" % (i + 1)] = (button_screw(3.0, 6.0, V(dx, y_pcb - 1.6, zc), V(0, 1, 0)), "#263238")
    return out, zc


def light(shape, min_vol=2.0):
    """A vendor model without its small parts (the SHT36 STEP is 110 MB as BREP: far too heavy for the assembly)."""
    big = [x for x in shape.Solids if x.Volume >= min_vol]
    return Part.makeCompound(big) if big else shape


def main():
    u = UA
    doc = App.newDocument("upper")
    g_tc = doc.addObject("App::DocumentObjectGroup", "TopCorners")
    g_mo = doc.addObject("App::DocumentObjectGroup", "Motion")
    g_th = doc.addObject("App::DocumentObjectGroup", "Toolhead")
    g_bm = doc.addObject("App::DocumentObjectGroup", "BedMount")

    y_rail = -ps.SP["tower_half"]
    yb1 = y_rail - u["block_gap"]
    yc1 = yb1 - u["block_h"]                                                 # block top = carriage back
    yj = yc1 - u["car_joint"][1]                                             # carriage joints, local y
    r_car = ps.SP["tower_r"] + yj
    span = r_car - u["eff_offset"]                                           # horizontal run of an arm
    zj_eff = P["bed_top_z"] + u["pose_z"] + u["joint_h"]
    zj_car = zj_eff + math.sqrt(u["arm_l"] ** 2 - span ** 2)
    z_block = zj_car - (u["car_joint"][0] - u["car_block_c"][0])
    print("REPORT pose: nozzle %.0f above the bed; carriage joints z %.1f, local y %.2f (r %.2f)" % (u["pose_z"], zj_car, yj, r_car))
    print("REPORT arm run in the CAD %.2f, Klipper delta_radius %.2f (difference %.2f)" % (span, u["delta_r"], span - u["delta_r"]))

    corner = tc.build()
    hw = tc.hardware()
    rz1 = P["tower_top_z"] - u["rail_top_drop"]
    rz0 = rz1 - u["rail_len"]
    rail = Part.makeBox(u["rail_w"], u["rail_h"], u["rail_len"], V(-u["rail_w"] / 2, y_rail - u["rail_h"], rz0))
    block = Part.makeBox(u["block_w"], u["block_h"], u["block_l"], V(-u["block_w"] / 2, yb1 - u["block_h"], z_block - u["block_l"] / 2))
    car = carriage(z_block)
    cb = car.BoundBox
    print("REPORT carriage x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f, vol %.0f, valid %s; block z %.1f..%.1f; rail z %.0f..%.0f" % (
        cb.XMin, cb.XMax, cb.YMin, cb.YMax, cb.ZMin, cb.ZMax, car.Volume, car.isValid(),
        z_block - u["block_l"] / 2, z_block + u["block_l"] / 2, rz0, rz1))
    blt = belt()
    block = block.cut(rail)                                   # the block straddles the rail
    print("REPORT belt/carriage overlap %.1f mm3 (the belt is drawn as a plain loop; one run is clamped in the carriage)" % blt.common(car).Volume)
    # 4x M3 through the carriage into the block (heads on the carriage's front face)
    car_screws = [button_screw(3.0, u["car_screw_len"], V(sx * 10.0, yc1 - u["car_t"], z_block + sz * 10.0), V(0, 1, 0))
                  for sx in (-1, 1) for sz in (-1, 1)]

    c0 = V(P["cx"], P["cy"], 0)
    es, z_axis = endstop(rz1 + u["es_gap"])
    z_flag_trig = P["bed_top_z"] + 292.0 + math.sqrt(u["arm_l"] ** 2 - u["delta_r"] ** 2) + u["joint_h"] - (
        u["car_joint"][0] - u["car_block_c"][0]) + (48.0 - u["car_block_c"][0])
    print("REPORT endstop: optical axis z %.1f (mount on the rail end); flag tip with the carriage on Klipper's endstop (292) z %.1f" % (
        z_axis, z_flag_trig))
    for k, (s, col) in es.items():
        if k != "endstop_switch":
            print("REPORT   %s overlap: corner %.2f, rail %.2f, switch %.2f" % (
                k, s.common(corner).Volume, s.common(rail).Volume, s.common(es["endstop_switch"][0]).Volume))
    sw = es["endstop_switch"][0]
    print("REPORT   switch overlap: corner %.2f, rail %.2f; %d faces, %.2f MB" % (
        sw.common(corner).Volume, sw.common(rail).Volume, len(sw.Faces), len(sw.exportBrepToString()) / 1e6))
    sb = sw.BoundBox
    print("REPORT   switch x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (sb.XMin, sb.XMax, sb.YMin, sb.YMax, sb.ZMin, sb.ZMax))

    for n, deg in TOWERS:
        for k, (s, col) in es.items():
            add(doc, g_mo, "%s_%s" % (k, n), ps.place(s, deg), col)
        add(doc, g_tc, "top_corner_" + n, ps.place(corner, deg), "#90a4ae")
        for k, s in hw.items():
            add(doc, g_tc, "top_corner_%s_%s" % (n, k), ps.place(s, deg), "#263238" if k != "idler" else "#cfd8dc")
        add(doc, g_mo, "rail_MGN12_" + n, ps.place(rail, deg), "#b0bec5")
        add(doc, g_mo, "block_MGN12H_" + n, ps.place(block, deg), "#78909c")
        add(doc, g_mo, "carriage_" + n, ps.place(car, deg), "#fdd835")
        for i, s in enumerate(car_screws):
            add(doc, g_mo, "carriage_%s_screw_M3x%d_%d" % (n, u["car_screw_len"], i + 1), ps.place(s, deg), "#263238")
        add(doc, g_mo, "belt_GT2_" + n, ps.place(blt, deg), "#212121")
        a = math.radians(deg)
        ur, ut = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        for i, sgn in enumerate((-1, 1)):
            e = c0 + ur * u["eff_offset"] + ut * (sgn * u["arm_s"] / 2) + V(0, 0, zj_eff)
            c = c0 + ur * r_car + ut * (sgn * u["arm_s"] / 2) + V(0, 0, zj_car)
            assert abs((c - e).Length - u["arm_l"]) < 1e-6
            add(doc, g_mo, "arm_%s_%d" % (n, i + 1), _rod(e, c, u["arm_d"], u["joint_ball_d"]), "#424242")

    # toolhead: copied from the mounts study (nozzle tip at the origin there), moved to the pose
    src = App.openDocument(MOUNTS, True)
    move = V(P["cx"], P["cy"], P["bed_top_z"] + u["pose_z"])
    cols = {"effector": "#ef6c00", "adaptor_simple": "#ef6c00", "extruder": "#546e7a", "mmu_hub": "#8d6e63", "motor_LDO": "#37474f"}
    skip = ("filament_axis", "nozzle_tip")
    for gname, visible in (("toolhead", True), ("back_mount", True), ("front_mount", False)):
        mounts = [m.Shape for m in src.getObject(gname).Group if m.Name.startswith("toolboard_mount")]
        for o in src.getObject(gname).Group:
            if o.TypeId == "App::DocumentObjectGroup" or o.Name in skip:
                continue                                    # rod sets of the clearance study
            s = o.Shape.copy()
            if re.match(STUDY_FASTENER, o.Name) and mounts:
                s = study_fastener(o, mounts)
            if o.Name == "adaptor_simple":                  # the study file has the first draft (straight walls): use adaptor.py's
                s = adaptor.build()
            if o.Name == "toolboard_mount_back":            # the study file has the 2026-12-06 draft (no gear relief)
                s = toolboard_mount_back.build_filleted()
            if "SHT36" in o.Name:
                n0 = len(s.Solids)
                s = light(s)
                print("REPORT %s: %d of %d solids kept, %.1f MB as BREP" % (o.Name, len(s.Solids), n0, len(s.exportBrepToString()) / 1e6))
            s.translate(move)
            col = cols.get(o.Name, "#2e7d32" if "SHT36" in o.Name else "#1565c0" if o.Name.startswith("toolboard_mount") else "#9e9e9e")
            n = add(doc, g_th, o.Name, s, col)
            n.Visibility = visible
    App.closeDocument(src.Name)
    gear = toolboard_mount_back.extruder_gear()             # the extruder's reduction gear (not in the study file)
    gear.translate(move)
    add(doc, g_th, "extruder_gear", gear, "#212121")

    for k, (s, col) in bed_knob().items():
        add(doc, g_bm, k, s, col)

    doc.recompute()
    bad = [o.Name for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull() and not o.Shape.isValid()]
    print("REPORT %d objects (TopCorners %d, Motion %d, Toolhead %d, BedMount %d); invalid: %s" % (
        len(doc.Objects), len(g_tc.Group), len(g_mo.Group), len(g_th.Group), len(g_bm.Group), bad))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if os.path.exists(OUT):
        os.remove(OUT)
    doc.saveAs(OUT)
    print("REPORT saved", OUT)


if not os.environ.get("UPPER_NO_MAIN"):
    try:
        main()
        print("done OK")
    except Exception:
        traceback.print_exc()
        print("done FAILED")
