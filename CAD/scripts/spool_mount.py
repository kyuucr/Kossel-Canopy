"""Spool mount for cage draft D (SPEC.md section 5.7): a block that sits on the lid at a tower corner, screws to
the cage's corner flat and carries the owner's Elegoo Neptune 2 style spool holder
(reference/filament_roller/EN2_Filament_Roller_Body.3mf) in a threaded socket.

DRAFT for owner review (2026-12-08). Four M3 screws from inside the cage go through the corner piece's flat
(cage_d.py) into the inserts on its back face.

Thread measured on the holder model: external, right-hand, one start, pitch 1.5, major dia 29.84, minor dia 28.14,
11.75 long, behind a 32 dia x 2 collar. The socket has the matching internal thread with 0.15-0.23 mm clearance;
the collar seats on the block's outer face.

  spool_mount_x1              the block. Prints standing on its back face, thread axis up, no supports.
  spool_mount_thread_test_x1  a 10 mm ring with the same thread: print this first and try the holder in it.

Local frame: x across, y outwards from the cage's corner flat (y 0) to the socket face, z up from the lid top.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/spool_mount.py"
Writes CAD/build/spool_mount.FCStd, spool_mount_x1.stl and spool_mount_thread_test_x1.stl (both approved: STLs/Top_Cage).
"""
import math
import os
import sys

import numpy as np

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
ROOT = os.path.dirname(CAD)
sys.path.insert(0, HERE)
from enclosure_geom import P, V, fits, min_rect, stl_path  # noqa: E402

HOLDER = os.path.join(ROOT, "reference", "filament_roller", "EN2_Filament_Roller_Body.3mf")
OUT = os.path.join(CAD, "build", "spool_mount.FCStd")
REVIEW = os.path.join(CAD, "review")

SM = {
    # the holder's thread (measured on the model, see check_holder)
    "pitch": 1.5, "ext_major_r": 14.92, "ext_minor_r": 14.07, "ext_len": 11.75, "collar_r": 16.0,
    # the socket's thread: groove cut into a plain bore
    "bore_r": 14.30,               # nut minor radius (0.23 over the holder's root)
    "root_r": 15.15,               # groove bottom (0.23 over the holder's crest)
    "root_half": 0.33, "top_half": 0.60,     # half widths of the groove along the axis, at the bottom and at the bore
    "depth": 13.5,                 # socket depth (thread 11.75 + 1.75 spare)
    "lead_in": 0.8,
    # the block
    "r_back": 186.0,               # the cage's corner flat (cage_concepts.py, storey())
    "r_face": 242.0,               # socket face: 7 mm outside the lid edge at a tower (r 235)
    "half_w": 22.0,
    "axis_z": 23.0,                # thread axis above the lid top; the block's top is a half cylinder round it
    "insert_d": 4.4, "insert_depth": 5.5,
    "inserts": ((-14.0, 9.0), (14.0, 9.0), (-11.0, 27.0), (11.0, 27.0)),      # (x, z) on the back face = the holes in cage_corner (cage_d.py)
    "tension_notch": (6.5, 2.0),   # radius, height: clears the belt-tension screw head (0.4 above the lid, at r 185.6)
    "test_od": 40.0, "test_h": 10.0,
}


def cut_thread(body, z0, length):
    """Cut the internal thread into body: bore, helical groove and lead-in, axis +z from z0 (the socket's open end
    is at z0 + length). The three cuts are made one after the other: fusing them first fails in OCC."""
    s = SM
    turns_h = length + s["pitch"]                       # from just above the floor to past the open end
    # The groove is built from flat facets (48 steps per turn, 0.03 mm off the true helix): a swept helix makes
    # a valid-looking solid that OCC's boolean cuts then silently ignore.
    r0, r1 = s["bore_r"] - 0.3, s["root_r"]
    prof = ((r0, -s["top_half"] - 0.11), (r1, -s["root_half"]), (r1, s["root_half"]), (r0, s["top_half"] + 0.11))
    per = 48
    n = int(math.ceil(turns_h / s["pitch"] * per))
    rings = []
    for i in range(n + 1):
        a = 2 * math.pi * i / per
        rings.append([V(r * math.cos(a), r * math.sin(a), u + s["pitch"] * i / per) for r, u in prof])
    faces = [Part.Face(Part.makePolygon(rings[0] + [rings[0][0]])), Part.Face(Part.makePolygon(rings[-1] + [rings[-1][0]]))]
    for i in range(n):
        for k in range(4):
            p0, p1, q0, q1 = rings[i][k], rings[i][(k + 1) % 4], rings[i + 1][k], rings[i + 1][(k + 1) % 4]
            faces.append(Part.Face(Part.makePolygon([p0, p1, q1, p0])))
            faces.append(Part.Face(Part.makePolygon([p0, q1, q0, p0])))
    groove = Part.Solid(Part.Shell(faces))
    if groove.Volume < 0:
        groove.reverse()
    print("CHECK thread groove: valid %s, volume %.1f mm3 (%.1f turns, %d facets)" % (groove.isValid(), groove.Volume, turns_h / s["pitch"], len(faces)))
    groove.translate(V(0, 0, z0 + s["top_half"] + 0.1))
    bore = Part.makeCylinder(s["bore_r"], length + 1, V(0, 0, z0))
    lead = Part.makeCone(s["bore_r"], s["root_r"] + 0.3, s["lead_in"] + 0.01, V(0, 0, z0 + length - s["lead_in"]))
    out = body.cut(bore)
    v1 = out.Volume
    out = out.cut(groove)
    v2 = out.Volume
    out = out.cut(lead)
    if not out.isValid() or len(out.Solids) != 1 or v1 - v2 < 0.25 * groove.Volume:
        raise RuntimeError("thread cut failed (groove removed %.1f of %.1f mm3, solids %d)" % (v1 - v2, groove.Volume, len(out.Solids)))
    print("CHECK thread cut: bore %.0f mm3, groove %.0f mm3 outside the bore" % (body.Volume - v1, v1 - v2))
    return out


def build_mount():
    """The block in its print pose: back face on z 0, thread axis +z; x across, -y = down when installed."""
    s = SM
    L = s["r_face"] - s["r_back"]
    hw, az = s["half_w"], s["axis_z"]
    # the axis is the origin of the section; y = height above the lid top - axis_z
    body = Part.makeCylinder(hw, L).fuse(Part.makeBox(2 * hw, az, L, V(-hw, -az, 0))).removeSplitter()
    body = cut_thread(body, L - s["depth"], s["depth"])
    for x, z in s["inserts"]:
        body = body.cut(Part.makeCylinder(s["insert_d"] / 2, s["insert_depth"] + 0.01, V(x, z - az, -0.01)))
    nr, nh = s["tension_notch"]
    body = body.cut(Part.makeCylinder(nr, nh + 0.01, V(0, -az - 0.01, 0), V(0, 1, 0)))
    return body


def build_test():
    s = SM
    ring = Part.makeCylinder(s["test_od"] / 2, s["test_h"])
    return cut_thread(ring, -1.0, s["test_h"] + 1.0)


def socket_radius(theta, z):
    """Radius of the socket's thread surface at angle theta and height z above the socket floor (analytic)."""
    s = SM
    u = (z - theta / (2 * math.pi) * s["pitch"]) % s["pitch"]
    u = np.minimum(u, s["pitch"] - u)                     # distance along the axis to the groove's centre line
    r = np.where(u <= s["root_half"], s["root_r"],
                 np.where(u >= s["top_half"], s["bore_r"],
                          s["root_r"] - (u - s["root_half"]) / (s["top_half"] - s["root_half"]) * (s["root_r"] - s["bore_r"])))
    return r


def check_holder():
    """Measure the holder's thread on its mesh and check it against the socket: smallest gap over all turns."""
    import Mesh
    m = Mesh.Mesh(HOLDER)
    pts = np.array([[p.x, p.y, p.z] for p in m.Points])
    zt = m.BoundBox.ZMax
    th = pts[(pts[:, 2] > zt - SM["ext_len"] + 0.01)]
    r = np.hypot(th[:, 0], th[:, 1])
    print("CHECK holder thread: %d mesh points, radius %.2f..%.2f (expected %.2f..%.2f), length %.2f" % (
        len(th), r.min(), r.max(), SM["ext_minor_r"], SM["ext_major_r"], SM["ext_len"]))
    # screwed in: the holder is turned end for end (its tip near the socket floor, collar on the face). Turning it
    # over about a horizontal axis flips z and the sense of the angle together, which keeps the thread's hand.
    edge = th[r > SM["bore_r"] - 0.3]                       # the part of the thread that reaches into the grooves
    ang = -np.arctan2(edge[:, 1], edge[:, 0])
    zs = SM["depth"] - (edge[:, 2] - (zt - SM["ext_len"]))  # height above the socket floor
    er = np.hypot(edge[:, 0], edge[:, 1])
    gaps = {}
    for hand in (1, -1):                                    # -1 = what a left-hand socket would give, for comparison
        gaps[hand] = max((socket_radius(hand * (ang + ph), zs) - er).min() for ph in np.linspace(0, 2 * math.pi, 361))
    best = (gaps[1],)
    print("CHECK holder in the socket, collar seated: smallest radial gap %+.2f mm at the best turn angle (a left-hand socket would give %+.2f)" % (
        gaps[1], gaps[-1]))
    core = SM["bore_r"] - SM["ext_minor_r"]
    print("CHECK thread overlap (holding depth) %.2f mm radially; clearances %.2f over the crest, %.2f at the root" % (
        SM["ext_major_r"] - SM["bore_r"], SM["root_r"] - SM["ext_major_r"], core))
    return best[0]


def _export(shape, name):
    import MeshPart
    path = stl_path(os.path.join(REVIEW, name))
    MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False).write(path)
    return path


def main():
    doc = App.newDocument("spool_mount")
    mount, test = build_mount(), build_test()
    L = SM["r_face"] - SM["r_back"]
    for n, sh in (("spool_mount", mount), ("spool_mount_thread_test", test)):
        o = doc.addObject("Part::Feature", n)
        o.Shape = sh
        bb = sh.BoundBox
        if len(sh.Solids) > 1:
            print("CHECK   solids:", ["%.1f mm3" % q.Volume for q in sh.Solids])
        print("CHECK %-24s valid %s solids %d  %.1f x %.1f x %.1f mm (print pose)  %s  ~%.0f g at 30 %% infill" % (
            n, sh.isValid(), len(sh.Solids), bb.XLength, bb.YLength, bb.ZLength, fits(min_rect(sh)) or "TOO BIG",
            sh.Volume / 1000 * 1.04 * 0.45))
    print("CHECK block: back face r %.0f (cage corner flat), socket face r %.0f, %.0f long, axis %.0f above the lid top; lid edge at a tower r 235" % (
        SM["r_back"], SM["r_face"], L, SM["axis_z"]))
    print("CHECK spool on the holder: axle z %.0f, a 200 mm spool spans z %.0f..%.0f, all of it outside r %.0f" % (
        P["lid_z0"] + P["lid_t"] + SM["axis_z"], P["lid_z0"] + P["lid_t"] + SM["axis_z"] - 100,
        P["lid_z0"] + P["lid_t"] + SM["axis_z"] + 100, SM["r_face"] + 2))
    wall = SM["half_w"] - SM["root_r"]
    print("CHECK socket: depth %.1f, wall round the thread %.1f mm, solid behind it %.1f mm" % (SM["depth"], wall, L - SM["depth"]))
    check_holder()
    doc.recompute()
    doc.saveAs(OUT)
    os.makedirs(REVIEW, exist_ok=True)
    print("CHECK saved", OUT, _export(mount, "spool_mount_x1.stl"), _export(test, "spool_mount_thread_test_x1.stl"))


if not os.environ.get("SPOOL_MOUNT_NO_MAIN"):
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
