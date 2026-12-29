"""Generate CAD/build/hardware.FCStd: the screws, nuts, washers, heat-set inserts, T-nuts, magnets and bearings of
the enclosure and the toolhead, as plain solids, one group per item so they can be counted for the BOM.
assemble_kossel.py merges them into kossel.FCStd under "Hardware".

The positions are not typed in again: they are read from the finished parts in CAD/build/enclosure.FCStd,
CAD/build/enclosure_cage_d.FCStd and CAD/build/upper.FCStd (run enclosure_skeleton.py, cage_d.py and
upper_assembly.py first). The hex cage, roller spool holder and lid hub of enclosure.FCStd are left out: cage D
replaced them. A hole is recognised by its radius
and what lines up with it:
  insert hole (d 4.4 x 5.5)                     -> M3x5x4 heat-set insert at its open end
  M3 clearance hole in line with an insert      -> button-head screw, head on the far side; the length is the
                                                   shortest standard one that goes 3.5 mm into the insert
  two M3 clearance holes in line, no insert     -> screw + nut (door: M3x8 + plain nut in its hex pocket;
                                                   lid ribs, cage wall and deck joints: M3x12 + nyloc)
  M4 clearance hole                             -> M4 screw + drop-in T-nut in the extrusion slot behind it
                                                   (cage lugs on the lid: M4x12, M4x16 where a tray lies on the lug)
  lid hub guide                                 -> flat-head M3 in its countersinks, into the lid's inserts
  TFT standoffs of cage_front                   -> M3x6 through the 1.6 mm board into their inserts
  magnet pocket (d 8.2 x 2.1, door parts)       -> 8 x 2 magnet
  spool frame (d 8.4) and roller                -> M8x130 bolt + nyloc, two 608 bearings per roller
Holes that match nothing are listed in the log, and so are the counts per item (compare with SPEC 5.4-5.9).

Also here, although not found from a hole: the three rubber feet under the skirt corners (FEET), drawn from the
bought part's overall sizes. They replace the "Rubber Foot" models the owner had taken from another project's CAD
(GPL-3.0, which cannot be released inside kossel.FCStd; owner, 2026-12-28).

The bottom section (owner, 2026-12-28; rules as reviewed by the owner that day): the owner's own parts under
"Bottom" in kossel.FCStd are read where they stand, and a hole gets hardware only if nothing of the owner's is in it yet:
  d 4.5 hole with a d 8 counterbore, an extrusion behind it  -> M4 button head (x8 through a 2.5 wall, x10 through 4)
                                                                 + drop-in T-nut along that extrusion
  d 4.4 hole, 4 to 5.5 deep (bed mounts, board mounts,       -> M3x5x4 heat-set insert, pressed in from the end where
  cover holders; skirt corners only under the owner's screw)    the hole meets a face
  d 6.3 hole of a skirt corner                                -> M5x7.1x5.8 heat-set insert
  bed hole over a bed mount's insert                          -> M3x8 button head
  d 3.4 hole of a cover in line with an insert                -> M3 button head screw
  6020 fan hole in line with a board mount's insert           -> M3 socket head, as long as it takes (M3x25)
  rubber foot under a skirt corner's M5 insert                -> M5 button head in the foot's counterbore (M5x16)
  d 3.4 hole with nothing in line but an extrusion behind it  -> M3x8 button head + M3 drop-in T-nut (owner confirmed)
These items are named "Bottom: ..." so they stay apart from the rest. Holes that are no screw holes are in BOTTOM_IGNORE,
the old LCD parts in BOTTOM_SKIP; any other free hole there is listed in the log.

Not covered: the deck's mounting points (M3 inserts, fitted as used), the four M2.5 screws of the Pi stack (they cut
their own thread in the tray's posts; length by the stack), the spool holder that screws into the spool mount, the
effector's own hardware (hotend, probe, rod ends), which is the owner's assembly.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/hardware.py"
"""
import collections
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
import pillar_socket as ps  # noqa: E402
from enclosure_geom import P, add  # noqa: E402

V = App.Vector
ENCLOSURE = os.path.join(CAD, "build", "enclosure.FCStd")
UPPER = os.path.join(CAD, "build", "upper.FCStd")
CAGE_D = os.path.join(CAD, "build", "enclosure_cage_d.FCStd")
OLD_CAGE = ("cage_", "spool_", "lid_hub")          # of enclosure.FCStd: the hex cage, roller spool holder and lid hub that cage D replaced
CAGE_D_SKIP = ("ref_", "elec_")
LUG_PARTS = ("cage_corner", "pi_tray", "tray_blank")
OUT = os.path.join(CAD, "build", "hardware.FCStd")
BOM = os.path.join(CAD, "build", "hardware_bom.txt")

ENCLOSURE_PARTS = ("PillarSocket_", "floor_ledge_", "ledge_bracket_", "lid_", "door_", "clamp_strip_", "cage_", "spool_")
TOOLHEAD_PARTS = ("adaptor_simple", "toolboard_mount_back", "extruder")
M3_LENGTHS = (6, 8, 10, 12, 16, 20)
STEEL, BLACK, BRASS, MAGNET = "#cfd8dc", "#263238", "#c9a227", "#9e9e9e"
# rubber feet: centre x, y of each and the floor level, read from the owner's three "Rubber Foot" objects in
# kossel.FCStd (2026-12-28); the wide end stands on the floor, the screw goes up through the counterbore
FEET = ((148.57, -84.06), (-1.43, 175.75), (-151.43, -84.06))
FOOT_Z = -40.85


def rubber_foot():
    """Conical rubber foot, d 48 at the floor, d 27.5 at the top, 18 high, M5 hole with a d 8.5 counterbore."""
    body = Part.makeCylinder(24.0, 2.0).fuse(Part.makeCone(24.0, 13.75, 10.0, V(0, 0, 2.0)))
    body = body.fuse(Part.makeCylinder(13.75, 6.0, V(0, 0, 12.0))).removeSplitter()
    return body.cut(Part.makeCylinder(2.7, 18.0)).cut(Part.makeCylinder(4.25, 12.0))


# hardware that upper_assembly.py and the toolboard-mount study already put in upper.FCStd: (name pattern, BOM item)
ALREADY = (
    (r"^top_corner_._tension_screw$", "M4x25 screw, belt tension (length assumed)"),
    (r"^top_corner_._tension_nut$", "M4 nut"),
    (r"^top_corner_._idler_screw$", "M3x20 cap head screw (idler)"),
    (r"^top_corner_._idler$", "GT2 idler, 6 mm belt, 3 mm bore"),
    (r"^top_corner_._mount_screw$", "M4x10 button head screw"),
    (r"^carriage_._screw_M3x12_\d$", "M3x12 button head screw"),
    (r"^endstop_screw_M4x8_.$", "M4x8 button head screw (endstop mount, length assumed)"),
    (r"^endstop_screw_M4x8_.$", "M4 drop-in T-nut"),
    (r"^endstop_pcb_screw_\d_.$", "M3x6 self-tapping screw (endstop PCB, type assumed)"),
    (r"^back_ear_nut_\d$", "M3 nut"),
    (r"^back_board_screw_head_\d$", "M3x6 button head screw (toolboard, length assumed)"),
    (r"^bed_knob_nut_M3$", "M3 nut"),              # one per bed mount: counted x3 below
)


# ---------------------------------------------------------------- holes

Hole = collections.namedtuple("Hole", "part r p0 p1 axis")


def find_holes(name, shape, rmin=1.2, rmax=5.0):
    """Cylindrical holes (not bosses) of a shape, each with its two ends along the axis."""
    groups = {}
    for f in shape.Faces:
        s = f.Surface
        if s.TypeId != "Part::GeomCylinder" or not rmin <= s.Radius <= rmax:
            continue
        u0, u1, v0, v1 = f.ParameterRange
        p = f.valueAt((u0 + u1) / 2, (v0 + v1) / 2)
        n = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
        a = V(s.Axis)
        a.normalize()
        c0 = V(s.Center)
        radial = (p - c0) - a * ((p - c0).dot(a))
        if n.dot(radial) > 0:
            continue                                   # material inside: a boss or a pin
        for comp in (a.z, a.y, a.x):
            if abs(comp) > 1e-6:
                if comp < 0:
                    a = a * -1
                break
        c = c0 - a * c0.dot(a)
        ts = [V(v.Point).dot(a) for v in f.Vertexes]
        key = (round(a.x, 2), round(a.y, 2), round(a.z, 2), round(c.x, 1), round(c.y, 1), round(c.z, 1), round(s.Radius, 2))
        groups.setdefault(key, [a, c, s.Radius, []])[3].append((min(ts), max(ts)))
    out = []
    for a, c, r, segs in groups.values():
        segs.sort()
        merged = [list(segs[0])]
        for t0, t1 in segs[1:]:
            if t0 <= merged[-1][1] + 0.05:
                merged[-1][1] = max(merged[-1][1], t1)
            else:
                merged.append([t0, t1])
        for t0, t1 in merged:
            if t1 - t0 >= 0.3:
                out.append(Hole(name, r, c + a * t0, c + a * t1, a))
    return out


def length(h):
    return (h.p1 - h.p0).Length


def mid(h):
    return (h.p0 + h.p1) * 0.5


def lateral(h, p):
    d = p - h.p0
    return (d - h.axis * d.dot(h.axis)).Length


def in_line(a, b, tol=0.7):
    return abs(a.axis.dot(b.axis)) > 0.995 and lateral(a, mid(b)) < tol


def gap(a, b):
    """Axial distance between two in-line holes (0 if they overlap)."""
    ta = sorted(((a.p0 - a.p0).dot(a.axis), (a.p1 - a.p0).dot(a.axis)))
    tb = sorted(((b.p0 - a.p0).dot(a.axis), (b.p1 - a.p0).dot(a.axis)))
    return max(0.0, tb[0] - ta[1], ta[0] - tb[1])


def merge_slots(holes):
    """A slotted hole shows as two half holes 0.5 apart: make it one, on the slot's centre."""
    out, used = [], set()
    for i, a in enumerate(holes):
        if i in used:
            continue
        for j in range(i + 1, len(holes)):
            b = holes[j]
            if j not in used and b.part == a.part and abs(a.r - b.r) < 0.01 and in_line(a, b, 0.7) and gap(a, b) < 0.1 \
                    and lateral(a, mid(b)) > 0.05:
                used.add(j)
                a = Hole(a.part, a.r, (a.p0 + b.p0) * 0.5, (a.p1 + b.p1) * 0.5, a.axis)
                break
        out.append(a)
    return out


def far_end(h, p):
    """(end of h farther from p, unit direction from that end towards p along the axis)."""
    e = h.p0 if (h.p0 - p).Length > (h.p1 - p).Length else h.p1
    d = h.axis if (p - e).dot(h.axis) > 0 else h.axis * -1
    return e, d


# ---------------------------------------------------------------- solids (origin = reference point, +z = into the part)

from fasteners import _place, _place_fs, button, cap, countersunk, fs, hexagon, nut, ring, tnut  # noqa: E402,F401


# ---------------------------------------------------------------- bottom section (the owner's parts in kossel.FCStd)

KOSSEL = os.path.join(CAD, "kossel.FCStd")
BOTTOM_FEATURES_IN = ("Bottom Side ", "Corner Bed Mount ")     # containers whose plain Part::Features are printed parts too
BOTTOM_SKIP = ("LED",)             # the old LCD and its housing: no longer on the machine (owner, 2026-12-28)
# (part name starts with, hole d): not screw holes but fillets, the hex pattern, a slot (owner's review, 2026-12-28)
BOTTOM_IGNORE = (("Bed Mount", 5.0), ("Board Mount Rear Left", 6.0), ("Board Mount Rear Right", 5.0), ("Bottom Corner", 4.0),
                 ("Bottom Corner", 6.0), ("Corner Cover", 4.0), ("Corner Cover", 6.0), ("Skirt Corner", 5.0),
                 ("Skirt Corner", 5.2), ("Skirt Corner", 7.8), ("6020 fan housing", 6.0))
FAN, FOOT = "6020 fan housing", "Rubber foot"


def _global(o):
    s = o.Shape.copy()
    s.Placement = o.getGlobalPlacement()
    return s


def bottom_parts():
    """({label: shape} of the owner's printed parts under "Bottom", [bound box of each fastener the owner placed],
    [(point on axis, unit direction, half length) of each bottom extrusion]). The 6020 fan (merged from a STEP file by
    assemble_kossel.py) and the three rubber feet are added as parts: their screws belong to the bottom."""
    doc = App.openDocument(KOSSEL, True)
    root = [o for o in doc.Objects if o.Label == "Bottom" and o.TypeId == "App::Part" and not o.Name.startswith("KV_")][0]
    shapes, taken, beams = {}, [], []

    def walk(o):
        for c in getattr(o, "Group", []):
            if c.Name.startswith("KV_") or c.Label in BOTTOM_SKIP:
                continue
            if hasattr(c, "Diameter") and hasattr(c, "Type"):                 # a Fasteners-workbench object
                taken.append(_global(c).BoundBox)
            elif c.TypeId == "PartDesign::Body" and c.Shape.Solids:
                shapes[c.Label] = _global(c)
            elif c.TypeId == "Part::Feature" and c.Shape.Solids:
                if o.Label == "Bottom Extrusions":
                    g = _global(c)
                    e = max((x for x in g.Edges if x.Curve.TypeId == "Part::GeomLine"), key=lambda x: x.Length)
                    d = e.Vertexes[1].Point - e.Vertexes[0].Point
                    d.normalize()
                    beams.append((g.CenterOfMass, d, e.Length / 2))
                elif o.Label.startswith(BOTTOM_FEATURES_IN):
                    shapes[c.Label] = _global(c)
            elif c.TypeId in ("App::Part", "App::DocumentObjectGroup"):
                walk(c)
    walk(root)
    fan = doc.getObject("KV_fan_6020_housing")
    if fan is not None:
        shapes[FAN] = _global(fan)
    for k, (x, y) in enumerate(FEET):
        shapes["%s %d" % (FOOT, k + 1)] = rubber_foot().translated(V(x, y, FOOT_Z))
    App.closeDocument(doc.Name)
    return shapes, taken, beams


def build_bottom(b):
    shapes, taken, beams = bottom_parts()
    b.shapes.update({"bottom:" + k: v for k, v in shapes.items()})
    holes, used = [], []                         # used: holes that already hold a fastener of the owner's
    for name, s in shapes.items():
        for h in merge_slots(find_holes("bottom:" + name, s)):
            if any(name.startswith(pre) and abs(2 * h.r - dia) < 0.11 for pre, dia in BOTTOM_IGNORE):
                continue
            m = mid(h)
            if any(bb.isInside(m) or bb.Center.distanceToPoint(m) < max(bb.DiagonalLength / 2, 3) for bb in taken):
                used.append(h)
            else:
                holes.append(h)
    done = set()

    def beam_at(p):
        for c, d, half in beams:
            t = (p - c).dot(d)
            if abs(t) <= half and ((p - c) - d * t).Length < 11.5:
                return d, c
        return None

    def in_slot(face, d, beam):
        """Where the T-nut's neck sits: on the screw's axis, under the slot's 1.8 mm lip (8.2 from the extrusion's axis)."""
        along, c = beam
        q = (face - c) - along * (face - c).dot(along)
        side = q - d * q.dot(d)
        return face + d * (-q.dot(d) - math.sqrt(max(8.2 ** 2 - side.Length ** 2, 0.0)))

    def mouth(h):
        """(end, direction into the hole) of the end an insert is pressed in from: the one where the hole meets a
        face of the part. At the other end the hole goes on narrower for the screw. None if neither or both do."""
        x = h.axis.cross(V(0, 0, 1)) if abs(h.axis.z) < 0.9 else h.axis.cross(V(1, 0, 0))
        x.normalize()
        s = b.shapes[h.part]
        free = [not s.isInside(e + d * 0.3 + x * (h.r + 0.4), 0.01, True) for e, d in ((h.p0, h.axis * -1), (h.p1, h.axis))]
        if free[0] == free[1]:
            return None
        return (h.p0, h.axis) if free[0] else (h.p1, h.axis * -1)

    # M4 into an extrusion: clearance hole with a counterbore
    for h in holes:
        if abs(h.r - 2.25) > 0.06 or id(h) in done:
            continue
        cb = [c for c in holes if c.part == h.part and abs(c.r - 4.0) < 0.06 and in_line(h, c) and gap(h, c) < 0.1]
        if not cb:
            continue
        seat, d = far_end(h, mid(cb[0]))
        seat, d = h.p0 + h.p1 - seat, d * -1          # the end at the counterbore, pointing through the wall
        face = seat + d * length(h)
        beam = beam_at(face + d * 6.0)
        if beam is None:
            continue
        ln = 8 if length(h) <= 3.0 else 10
        b.put("Bottom: M4x%d button head screw" % ln, h.part, button(4.0, ln, seat, d), BLACK)
        b.put("Bottom: M4 drop-in T-nut", h.part, tnut(in_slot(face, d, beam), d, beam[0]), STEEL)
        done.update((id(h), id(cb[0])))

    # heat-set inserts: M3 (d 4.4 hole) and M5 (d 6.3 hole). In the skirt corners a d 4.4 hole gets one only where the
    # owner's power-supply bracket screw sits: its mirror twin is left empty so that both corners are one part.
    m3 = [h for h in holes if 1.6 <= h.r <= 1.73]
    opened = {}
    for i in [h for h in holes + used if abs(h.r - 2.2) < 0.03 and 3.9 <= length(h) <= 5.6]:
        if i.part.startswith("bottom:Skirt") and not any(i is u for u in used):
            done.add(id(i))
            continue
        oe = mouth(i) or b.open_end(i) or (i.p0, i.axis)
        opened[id(i)] = oe
        b.put("Bottom: M3x5x4 heat-set insert", i.part, ring(4.6, 3.0, 4.0, oe[0], oe[1]), BRASS)
        done.add(id(i))
    m5 = {}
    for i in [h for h in holes if abs(h.r - 3.15) < 0.06 and h.part.startswith("bottom:Skirt Corner")]:
        oe = mouth(i) or (i.p1, i.axis * -1)
        m5[id(i)] = (i, oe)
        s = fs("IUTHeatInsert", "M5", 5.8, ExternalDiam=7.1)
        s = _place_fs(s, oe[0], oe[1]) if s is not None else _place(Part.makeCylinder(3.55, 5.8).cut(Part.makeCylinder(2.5, 8, V(0, 0, -1))), oe[0], oe[1])
        b.put("Bottom: M5x7.1x5.8 heat-set insert", i.part, s, BRASS)
        done.add(id(i))

    def reach(seat, i, oe):
        """Screw length from its seat to the far end of the insert in hole i."""
        return max((seat - oe[0]).Length, (seat - (oe[0] + oe[1] * 4.0)).Length)

    # M3 screws into those inserts: the bed (M3x8, owner), the covers, and the fan (socket head, owner)
    for h in holes:
        if id(h) in done or h.part.startswith("bottom:" + FOOT):
            continue
        fan = h.part == "bottom:" + FAN
        if not (h in m3 or (fan and abs(h.r - 2.25) < 0.1)):
            continue
        cands = [i for i in holes + used if id(i) in opened and i.part != h.part and in_line(h, i) and gap(h, i) < 3.5]
        if not cands:
            continue
        i = min(cands, key=lambda c: gap(h, c))
        seat, d = far_end(h, mid(i))
        need = reach(seat, i, opened[id(i)])
        if fan:
            ln = [x for x in (16, 20, 25, 30, 35) if x >= need - 0.6][0]
            b.put("Bottom: M3x%d socket head screw" % ln, h.part, cap(3.0, ln, seat, d), BLACK)
        else:
            ln = 8 if h.part == "bottom:Bed" else m3_len(need - 0.6)
            b.put("Bottom: M3x%d button head screw" % ln, h.part, button(3.0, ln, seat, d), BLACK)
        done.add(id(h))
    # M5 through each rubber foot into the skirt corner's M5 insert, head in the foot's counterbore
    for h in holes:
        if not h.part.startswith("bottom:" + FOOT) or abs(h.r - 2.7) > 0.05:
            continue
        cands = [v for v in m5.values() if in_line(h, v[0])]
        if not cands:
            continue
        i, oe = cands[0]
        seat, d = far_end(h, mid(i))
        need = max((seat - oe[0]).Length, (seat - (oe[0] + oe[1] * 5.8)).Length)
        ln = [x for x in (10, 12, 16, 20, 25, 30) if x >= need - 0.6][0]
        b.put("Bottom: M5x%d button head screw" % ln, h.part, button(5.0, ln, seat, d), BLACK)
        done.update(id(c) for c in holes if c.part == h.part)
    # M3 into an extrusion: a plain d 3.4 hole of a cover with a slot right behind it (M3x8 + M3 T-nut; owner confirmed)
    for h in holes:
        if h not in m3 or id(h) in done or length(h) < 1.8:
            continue
        for face, d in ((h.p1, h.axis), (h.p0, h.axis * -1)):
            beam = beam_at(face + d * 6.0)
            if beam is not None and abs(beam[0].dot(d)) < 0.1:
                seat = h.p0 + h.p1 - face
                b.put("Bottom: M3x8 button head screw", h.part, button(3.0, 8, seat, d), BLACK)
                b.put("Bottom: M3 drop-in T-nut", h.part, tnut(in_slot(face, d, beam), d, beam[0], "M3"), STEEL)
                done.add(id(h))
                break
    return [h for h in holes if id(h) not in done]


# ---------------------------------------------------------------- rules

class Builder:
    def __init__(self, shapes):
        self.shapes = shapes                    # part name -> shape
        self.items = []                         # (item, part, solid, colour)
        self.unmatched = []
        self.hints = []                         # centres of the toolboard screw heads in upper.FCStd

    def put(self, item, part, solid, colour):
        self.items.append((item, part, solid, colour))

    def open_end(self, h):
        """(open end, direction into the hole) of a blind hole; None if both ends are open or closed."""
        s = self.shapes[h.part]
        o0 = not s.isInside(h.p0 - h.axis * 0.3, 0.01, True)
        o1 = not s.isInside(h.p1 + h.axis * 0.3, 0.01, True)
        if o0 == o1:
            return None
        return (h.p0, h.axis) if o0 else (h.p1, h.axis * -1)


def m3_len(need):
    return [x for x in M3_LENGTHS if x >= need][0]


def slot_dir_top_frame(p):
    """Direction of the top-frame extrusion under a point of the lid."""
    ang = math.degrees(math.atan2(p.y - P["cy"], p.x - P["cx"])) % 360
    side = min((30.0, 150.0, 270.0), key=lambda s: abs((ang - s + 180) % 360 - 180))
    return V(-math.sin(math.radians(side)), math.cos(math.radians(side)), 0)


def build(holes, b):
    centre = V(P["cx"], P["cy"], 0)
    ins = [h for h in holes if abs(h.r - 2.2) < 0.02 and (abs(length(h) - 5.5) < 0.6 or h.part in ("adaptor_simple", "toolboard_mount_back"))]
    deck_ins = [h for h in ins if h.part.startswith("cage_deck")]          # mounting points: inserts fitted as used
    ins = [h for h in ins if not h.part.startswith("cage_deck")]
    ins_open = {}
    for h in ins:
        oe = b.open_end(h)
        if h.part == "toolboard_mount_back":     # screw side = where the study put the board screw's head
            hd = min(b.hints, key=lambda q: lateral(h, q))
            e, d = far_end(h, hd)
            oe = (h.p0 + h.p1 - e, d * -1)
        elif oe is None:                         # the adaptor's insert holes go right through: screw side = top
            oe = (h.p1, h.axis * -1) if h.axis.z > 0 else (h.p0, h.axis)
        ins_open[id(h)] = oe
    ins_used = set()
    m3 = [h for h in holes if abs(h.r - 1.7) < 0.02]
    if True:                                     # the extruder is a vendor model: only its two feet holes count
        m3 = [h for h in m3 if h.part != "extruder" or (abs(h.axis.z) > 0.99 and length(h) > 5)]
        m3 = [h for h in m3 if h.part not in ("toolboard_mount_back", "adaptor_simple")]   # ear holes: the study's own nuts; adaptor: below
        m3 = [h for h in m3 if not any(i.part == h.part and in_line(h, i) for i in deck_ins)]   # the hole under a mounting point
        m3 = [h for h in m3 if h.part != "hub_seal_tpu"]              # the ring's screws pass through the seal
    done = set()
    for h in m3:
        if id(h) in done:
            continue
        # 1. an insert in another part, in line
        cands = [i for i in ins if i.part != h.part and in_line(h, i) and gap(h, i) < 3.5]
        if cands:
            i = min(cands, key=lambda c: gap(h, c))
            ins_used.add(id(i))
            p_open = ins_open[id(i)][0]
            seat, d = far_end(h, p_open)
            washer = h.part.startswith("floor_ledge")
            if washer:
                b.put("M3 washer", h.part, ring(7.0, 3.2, 0.5, seat - d * 0.5, d), STEEL)
                seat = seat - d * 0.5
            if h.part == "lid_hub_guide":         # flat head, flush in the countersink (the cylinder ends 1.55 below the top)
                seat = seat - d * 1.55
                ln = m3_len((p_open - seat).Length + 3.5)
                b.put("M3x%d countersunk screw" % ln, h.part, countersunk(3.0, ln, seat, d, head_d=6.0, head_h=1.65), BLACK)
                done.add(id(h))
                continue
            ln = m3_len((p_open - seat).Length + 3.5)
            if i.part == "spool_mount":           # M3x10 is what is fitted (owner, 2026-12-22); the rule alone gives M3x8
                ln = 10
            b.put("M3x%d button head screw" % ln, h.part, button(3.0, ln, seat, d), BLACK)
            done.add(id(h))
            continue
        # 2. another clearance hole in another part, in line
        cands = [o for o in m3 if o.part != h.part and id(o) not in done and in_line(h, o) and gap(h, o) < 3.5]
        if cands:
            o = min(cands, key=lambda c: gap(h, c))
            done.update((id(h), id(o)))
            pair = (h, o)
            if h.part.startswith("door_"):
                cover, base = (h, o) if "cover" in h.part else (o, h)
                seat, d = far_end(cover, mid(base))
                if "edge_cover" in cover.part:   # flat head, flush in the cover's countersink: the folded covers meet
                    seat = seat - d * 1.55       # the hole's cylinder ends at the countersink (d 6.5 -> 3.4): back to the outer face
                    b.put("M3x8 countersunk screw", cover.part, countersunk(3.0, 8, seat, d, head_d=6.0, head_h=1.65), BLACK)
                else:
                    b.put("M3x8 button head screw", cover.part, button(3.0, 8, seat, d), BLACK)
                b.put("M3 nut", base.part, nut(seat + d * (8 - 2.4), d), STEEL)        # tip flush with the nut
            elif h.part.startswith("spool_") or o.part.startswith("spool_"):
                foot, plate = (h, o) if h.part.startswith("spool_") else (o, h)
                seat, d = far_end(foot, mid(plate))
                end, _ = far_end(plate, mid(foot))
                b.put("M3x12 button head screw", foot.part, button(3.0, 12, seat, d), BLACK)
                b.put("M3 nut", plate.part, nut(end, d), STEEL)
            else:                                # lid ribs, cage-top joints
                seat, d = far_end(pair[0], mid(pair[1]))
                end, _ = far_end(pair[1], mid(pair[0]))
                b.put("M3x12 button head screw", pair[0].part, button(3.0, 12, seat, d), BLACK)
                b.put("M3 nyloc nut", pair[1].part, nut(end, d, t=4.0), STEEL)
            continue
        b.unmatched.append(h)

    # inserts: all that take a screw, and the standoffs / bosses that will (not the spare ledge bosses)
    for h in ins:
        if id(h) not in ins_used and h.part.startswith("floor_ledge"):
            continue
        p, d = ins_open[id(h)]
        b.put("M3x5x4 heat-set insert", h.part, ring(4.6, 3.0, 4.0, p, d), BRASS)
    for h in ins:                                # the TFT on its four standoffs: M3x6 through the 1.6 mm board
        if h.part == "cage_front" and abs(h.axis.z) < 0.1:
            p, d = ins_open[id(h)]
            b.put("M3x6 button head screw", h.part, button(3.0, 6, p - d * 1.6, d), BLACK)

    # adaptor to effector: flat-head M3 in the countersinks (the hole's cylinder ends 1.55 below the top face)
    for h in holes:
        if h.part == "adaptor_simple" and abs(h.r - 1.7) < 0.02 and abs(h.axis.z) > 0.99:
            seat = (h.p1 if h.axis.z > 0 else h.p0) + V(0, 0, 1.55)
            # M3x14: what the owner uses on the original adaptor, flush and holding (2026-12-22)
            b.put("M3x14 countersunk screw (adaptor to effector)", h.part, countersunk(3.0, 14, seat, V(0, 0, -1), head_d=6.0, head_h=1.65), BLACK)

    # M4
    m4 = [h for h in holes if abs(h.r - 2.25) < 0.02]
    lugs = [h for h in m4 if h.part.startswith(LUG_PARTS)]
    lug_done = set()
    for h in m4:
        up = V(0, 0, 1)
        if h.part.startswith("PillarSocket"):
            deg = {"C": 90.0, "A": 210.0, "B": 330.0}[h.part[-1]]
            tower = centre + V(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0) * ps.SP["tower_r"]
            tower.z = mid(h).z
            seat, d = far_end(h, tower)
            if "top" in h.part:                  # 3 mm cheeks: washer under the head (SPEC 5.4)
                b.put("M4 washer", h.part, ring(9.0, 4.3, 0.8, seat - d * 0.8, d), STEEL)
                seat = seat - d * 0.8
            face = h.p1 if (h.p1 - tower).Length < (h.p0 - tower).Length else h.p0
            b.put("M4x10 button head screw", h.part, button(4.0, 10, seat, d), BLACK)
            b.put("M4 drop-in T-nut", h.part, tnut(face + d * 1.8, d, up), STEEL)
        elif h.part.startswith("ledge_bracket"):
            c = V(centre.x, centre.y, mid(h).z)
            seat, d = far_end(h, c)
            face = h.p1 if (h.p1 - c).Length < (h.p0 - c).Length else h.p0
            b.put("M4x10 button head screw", h.part, button(4.0, 10, seat, d), BLACK)
            b.put("M4 drop-in T-nut", h.part, tnut(face + d * 1.8, d, up.cross(d)), STEEL)
        elif h.part.startswith("lid_sector"):
            top = h.p1 if h.p1.z > h.p0.z else h.p0
            down = V(0, 0, -1)
            under = V(top.x, top.y, P["lid_z0"])
            stack = [q for q in lugs if in_line(h, q)]
            if stack:                            # cage lug: M4x12 through the lug and the lid, M4x16 with a tray on the lug
                lug_done.update(id(q) for q in stack)
                q = max(stack, key=lambda s: max(s.p0.z, s.p1.z))
                seat = q.p1 if q.p1.z > q.p0.z else q.p0
                ln = 16 if any(not s.part.startswith("cage_corner") for s in stack) else 12
                b.put("M4x%d button head screw" % ln, q.part, button(4.0, ln, seat, down), BLACK)
            else:                                # flush countersunk screw: the cone is 2 mm above the hole
                b.put("M4x10 countersunk screw", h.part, countersunk(4.0, 10, top + V(0, 0, 2.0), down), BLACK)
            b.put("M4 drop-in T-nut", h.part, tnut(under + down * 1.8, down, slot_dir_top_frame(top)), STEEL)
        elif not h.part.startswith(LUG_PARTS):
            b.unmatched.append(h)
    b.unmatched += [h for h in lugs if id(h) not in lug_done]

    # door magnets; the bottom bar and the floor-ledge lip have spare pockets (identical parts): a magnet only
    # where a bar pocket faces a lip pocket, one in each
    mags = [h for h in holes if abs(h.r - 4.1) < 0.02 and length(h) < 3]
    for h in mags:
        pair = "floor_ledge" if h.part.startswith("door_bottom_base") else "door_bottom_base" if h.part.startswith("floor_ledge") else None
        if pair and not any(o.part.startswith(pair) and in_line(h, o) and gap(h, o) < 2.0 for o in mags):
            continue
        if h.part.startswith(("door_", "floor_ledge")):
            oe = b.open_end(h)
            if oe is None:
                b.unmatched.append(h)
                continue
            p, d = oe
            b.put("8x2 magnet", h.part, _place(Part.makeCylinder(4.0, 2.0), p + d * (length(h) - 2.0), d), MAGNET)

    # spool holder: bolt through both frames and the roller, two bearings in each roller
    frames = [h for h in holes if h.part.startswith("spool_frame") and abs(h.r - 4.2) < 0.02]
    seen = set()
    for h in frames:
        if id(h) in seen:
            continue
        others = [o for o in frames if o.part != h.part and in_line(h, o, 1.0)]
        if not others:
            b.unmatched.append(h)
            continue
        o = others[0]
        seen.update((id(h), id(o)))
        seat, d = far_end(h, mid(o))
        end, _ = far_end(o, mid(h))
        bolt = fs("ISO4014", "M8", 130)
        if bolt is not None:
            bolt = _place_fs(bolt, seat, d)
        else:
            bolt = _place(Part.makeCylinder(4.0, 130.0).fuse(hexagon(13.0, 5.3, 0).translated(V(0, 0, -5.3))), seat, d)
        b.put("M8x130 hex bolt", h.part, bolt, STEEL)
        b.put("M8 nyloc nut", o.part, nut(end, d, af=13.0, t=8.0, hole=8.0), STEEL)
    for h in holes:
        if h.part.startswith("spool_roller") and abs(h.r - 4.75) < 0.02:
            b.put("608 bearing", h.part, ring(22.0, 8.0, 7.0, h.p0, h.axis * -1), STEEL)
            b.put("608 bearing", h.part, ring(22.0, 8.0, 7.0, h.p1, h.axis), STEEL)


def main():
    shapes = {}
    for path, names in ((ENCLOSURE, ENCLOSURE_PARTS), (CAGE_D, None), (UPPER, TOOLHEAD_PARTS)):
        d = App.openDocument(path, True)
        for o in d.Objects:
            if o.TypeId != "Part::Feature" or not o.Shape.Solids:
                continue
            if path == CAGE_D:
                ok = not o.Name.startswith(CAGE_D_SKIP)
            else:
                ok = o.Name.startswith(names) and not (path == ENCLOSURE and o.Name.startswith(OLD_CAGE))
            if ok:
                shapes[o.Name] = o.Shape.copy()
    already = collections.Counter()
    hints = []
    for o in App.getDocument(os.path.splitext(os.path.basename(UPPER))[0]).Objects:
        if re.match(r"^back_board_screw_head_\d$", o.Name):
            hints.append(o.Shape.BoundBox.Center)
        for pat, item in ALREADY:
            if re.match(pat, o.Name):
                already[item] += 3 if o.Name == "bed_knob_nut_M3" else 1
    holes = []
    for name, s in shapes.items():
        holes += merge_slots(find_holes(name, s))
    print("REPORT %d parts, %d holes" % (len(shapes), len(holes)))
    b = Builder(shapes)
    b.hints = hints
    build(holes, b)
    bottom_left = build_bottom(b)
    for x, y in FEET:
        b.put("Rubber foot d48 x 18", "skirt corner", rubber_foot().translated(V(x, y, FOOT_Z)), BLACK)

    doc = App.newDocument("hardware")
    count = collections.Counter(i[0] for i in b.items)
    groups, k = {}, collections.Counter()
    for item, part, solid, colour in b.items:
        key = re.sub(r"[^A-Za-z0-9]+", "_", item.split(" (")[0]).strip("_")
        if key not in groups:
            groups[key] = doc.addObject("App::DocumentObjectGroup", "hw_" + key)
            groups[key].Label = "%s (x%d)" % (item, count[item])
        k[key] += 1
        o = add(doc, groups[key], "hw_%s_%03d" % (key, k[key]), solid, colour)
        o.Label = "%s | %s #%d" % (item.split(" (")[0], part, k[key])       # numbered: FreeCAD wants unique labels
    doc.recompute()
    bad = [o.Name for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull() and not o.Shape.isValid()]
    lines = ["Hardware in kossel.FCStd added by Claude's scripts (hardware.py). 'elsewhere' = modelled by",
             "upper_assembly.py / the toolboard-mount study (Top Corners, Motion, Toolhead, bed mounts).", "",
             "%-62s %6s %10s %6s" % ("item", "here", "elsewhere", "total")]
    for item in sorted(set(count) | set(already)):
        lines.append("%-62s %6d %10d %6d" % (item, count[item], already[item], count[item] + already[item]))
    by_part = collections.defaultdict(collections.Counter)
    for item, part, _, _ in b.items:
        by_part[re.sub(r"(_[a-z]+)*(_to_[a-z_]+)?(_\d+)?$", "", part) if not part.startswith(TOOLHEAD_PARTS) else part][item] += 1
    lines += ["", "by part family:"]
    for fam in sorted(by_part):
        lines.append("  %-28s %s" % (fam, ", ".join("%d x %s" % (n, i) for i, n in sorted(by_part[fam].items()))))
    lines += ["", "holes with no hardware (%d):" % len(b.unmatched)]
    um = collections.Counter((h.part, round(h.r, 2), round(length(h), 1)) for h in b.unmatched)
    lines += ["  %-40s d %.1f x %.1f  x%d" % (p, 2 * r, ln, n) for (p, r, ln), n in sorted(um.items())]
    lines += ["", "bottom section, free holes left alone (%d):" % len(bottom_left)]
    um = collections.Counter((h.part, round(h.r, 2), round(length(h), 1)) for h in bottom_left)
    lines += ["  %-48s d %.1f x %.1f  x%d" % (p, 2 * r, ln, n) for (p, r, ln), n in sorted(um.items())]
    open(BOM, "w").write("\n".join(lines) + "\n")
    for ln in lines:
        print("REPORT", ln)
    print("REPORT %d objects in %d groups; invalid: %s" % (len(b.items), len(groups), bad))
    if os.path.exists(OUT):
        os.remove(OUT)
    doc.saveAs(OUT)
    print("REPORT saved", OUT)


if not os.environ.get("HARDWARE_NO_MAIN"):
    try:
        main()
        print("done OK")
    except Exception:
        traceback.print_exc()
        print("done FAILED")
