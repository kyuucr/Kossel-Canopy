"""Screws, nuts, washers, inserts and T-nuts as solids, shared by hardware.py, top_corner.py and upper_assembly.py.

Shapes come from FreeCAD's Fasteners workbench (owner, 2026-12-28: real screw models in place of plain cylinders; all
scripts since v0.64). Each helper takes a reference point and a direction (+direction = into the part)."""
import math

import FreeCAD as App
import Part

V = App.Vector


def _place(s, p, d):
    s.Placement = App.Placement(V(p), App.Rotation(V(0, 0, 1), V(d)))
    return s


# Shapes from FreeCAD's Fasteners workbench (owner, 2026-12-28: real screw models in place of plain cylinders). The
# workbench is an add-on; without it every helper below falls back to its plain shape, so the script still runs.
try:
    import FastenersCmd
except Exception:
    FastenersCmd = None
_FS_CACHE = {}
_FS_DOC = []                                # the scratch document, made at the first use
_FLIP = App.Rotation(V(1, 0, 0), 180)       # the workbench draws a screw pointing down (-z); the helpers here point +z


def fs(typ, dia, ln=None, **props):
    """A copy of the workbench's shape for (type, "M3", length), or None if the workbench is not there or fails."""
    if FastenersCmd is None:
        return None
    key = (typ, dia, ln, tuple(sorted(props.items())))
    if key not in _FS_CACHE:
        try:
            if not _FS_DOC:
                _FS_DOC.append(App.newDocument("fs_scratch"))
            o = _FS_DOC[0].addObject("Part::FeaturePython", "f")
            FastenersCmd.FSScrewObject(o, typ, None)
            o.Diameter = dia
            _FS_DOC[0].recompute()
            if ln is not None:
                try:
                    o.Length = "%g" % ln
                except Exception:
                    o.Length = "Custom"
                    o.LengthCustom = ln
            for k, v in props.items():
                setattr(o, k, v)
            _FS_DOC[0].recompute()
            _FS_CACHE[key] = o.Shape.copy() if o.Shape.isValid() and o.Shape.Solids else None
        except Exception as e:
            print("REPORT fasteners workbench: %s %s %s failed (%s), plain shape used" % (typ, dia, ln, e))
            _FS_CACHE[key] = None
    return _FS_CACHE[key].copy() if _FS_CACHE[key] is not None else None


def _place_fs(s, p, d, flip=True):
    s.Placement = App.Placement(V(p), App.Rotation(V(0, 0, 1), V(d))).multiply(App.Placement(V(), _FLIP if flip else App.Rotation()))
    return s


def button(d, ln, p, direction, head_d=None, head_h=None):
    """Button-head screw (ISO 7380). p = under the head."""
    if head_d is None and head_h is None:
        s = fs("ISO7380-1", "M%g" % d, ln)
        if s is not None:
            return _place_fs(s, p, direction)
    head_d = head_d or {3.0: 5.7, 4.0: 7.6, 2.5: 4.7, 5.0: 9.5}[d]
    head_h = head_h or {3.0: 1.65, 4.0: 2.2, 2.5: 1.4, 5.0: 2.75}[d]
    return _place(Part.makeCylinder(d / 2, ln).fuse(Part.makeCylinder(head_d / 2, head_h, V(0, 0, -head_h))).removeSplitter(), p, direction)


def cap(d, ln, p, direction):
    """Socket-head cap screw (DIN 912). p = under the head."""
    s = fs("ISO4762", "M%g" % d, ln)
    if s is not None:
        return _place_fs(s, p, direction)
    return button(d, ln, p, direction, head_d=1.83 * d, head_h=d)


def countersunk(d, ln, p, direction, head_d=8.0, head_h=2.0):
    """Countersunk screw (DIN 7991), default M4: head d 8. p = top of the head (flush face); ln includes the head."""
    s = fs("ISO10642", "M%g" % d, ln)
    if s is not None:
        return _place_fs(s, p, direction)
    return _place(Part.makeCone(head_d / 2, d / 2, head_h).fuse(Part.makeCylinder(d / 2, ln)).removeSplitter(), p, direction)


def hexagon(af, t, hole):
    w = Part.makePolygon([V(af / math.sqrt(3) * math.cos(math.radians(60 * k)), af / math.sqrt(3) * math.sin(math.radians(60 * k)), 0)
                          for k in range(7)])
    return Part.Face(w).extrude(V(0, 0, t)).cut(Part.makeCylinder(hole / 2, t + 2, V(0, 0, -1)))


def nut(p, direction, af=5.5, t=2.4, hole=3.0):
    """p = the nut's first face, +direction = its thickness."""
    s = fs("DIN985" if t >= 4.0 else "ISO4032", "M%g" % hole)        # the thick ones here are the nylocs
    if s is not None:
        return _place_fs(s, p, direction, flip=False)
    return _place(hexagon(af, t, hole), p, direction)


def ring(od, idia, t, p, direction):
    s = None
    if (od, t) in ((7.0, 0.5), (9.0, 0.8)):                           # the M3 and M4 washers
        s = fs("ISO7089", "M%d" % int(idia))
    elif (od, idia, t) == (4.6, 3.0, 4.0):                            # M3 x 5 x 4 heat-set insert
        s = fs("IUTHeatInsert", "M3", 4, ExternalDiam=5.0)
        if s is not None:
            return _place_fs(s, p, direction)                         # the workbench's insert hangs below z 0
    if s is not None:
        return _place_fs(s, p, direction, flip=False)
    return _place(Part.makeCylinder(od / 2, t).cut(Part.makeCylinder(idia / 2, t + 2, V(0, 0, -1))), p, direction)


def tnut(p, direction, along, size="M4"):
    """Drop-in T-nut (M4 unless told), 10 x 6 x 3.5, long side along the slot. p = its face towards the screw head."""
    b = fs("GN505", size, SlotWidth="20 series")                      # neck at z 0, body below, long side along x
    flip = b is not None
    if b is None:
        b = Part.makeBox(10.0, 6.0, 3.5, V(-5, -3, 0)).cut(Part.makeCylinder(2.0, 6, V(0, 0, -1)))
    z = V(direction)
    z.normalize()
    x = V(along) - z * V(along).dot(z)
    x.normalize()
    y = z.cross(x)
    b.Placement = App.Placement(App.Matrix(x.x, y.x, z.x, p.x, x.y, y.y, z.y, p.y, x.z, y.z, z.z, p.z, 0, 0, 0, 1))
    if flip:
        b.Placement = b.Placement.multiply(App.Placement(V(), _FLIP))
    return b
