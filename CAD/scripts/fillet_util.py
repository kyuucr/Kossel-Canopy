"""Cosmetic fillets that keep a part printable without support.

soft_fillet(shape, up, r, skip) rounds every edge whose fillet surface would stay within 45 deg of vertical in the
print pose (up = print direction in the part's own frame). Edges on the bed face, edges of small holes and edges
for which skip(midpoint) is true are left sharp. Edges are done one at a time; one that fails stays sharp.
"""
import math

import FreeCAD as App
import Part

V = App.Vector
LIMIT = -math.sin(math.radians(45.0)) - 0.01


def _key(e):
    try:
        c = e.Curve
    except Exception:
        return None
    n = c.__class__.__name__
    if n == "Line":
        d = c.Direction
        if (d.x, d.y, d.z) < (-d.x, -d.y, -d.z):
            d = d * -1
        p = e.Vertexes[0].Point
        q = p - d * p.dot(d)
        return ("L", round(d.x, 2), round(d.y, 2), round(d.z, 2), round(q.x, 1), round(q.y, 1), round(q.z, 1))
    if n == "Circle":
        return ("C", round(c.Radius, 2), round(c.Center.x, 1), round(c.Center.y, 1), round(c.Center.z, 1))
    return None


def _candidates(s, up, min_len, min_area, hole_r, skip):
    out = []
    faces_of = {}
    for f in s.Faces:
        for e in f.Edges:
            faces_of.setdefault(e.hashCode(), []).append(f)
    seen = set()
    for e in s.Edges:
        h = e.hashCode()
        if h in seen:
            continue
        seen.add(h)
        k = _key(e)
        fs = faces_of.get(h, [])
        if k is None or len(fs) != 2 or e.Length < min_len:
            continue
        bad = False
        for f in fs:
            su = f.Surface.__class__.__name__
            if f.Area < min_area or su not in ("Plane", "Cylinder"):
                bad = True
            elif su == "Cylinder" and f.Surface.Radius < hole_r:
                bad = True
        if bad:
            continue
        mid = e.valueAt(e.FirstParameter + 0.5 * (e.LastParameter - e.FirstParameter))
        if skip is not None and skip(mid):
            continue
        ok = True
        for i in range(5):
            p = e.valueAt(e.FirstParameter + (0.1 + 0.2 * i) * (e.LastParameter - e.FirstParameter))
            ns = []
            for f in fs:
                u, v = f.Surface.parameter(p)
                n = f.normalAt(u, v)
                ns.append(n)
            if ns[0].getAngle(ns[1]) < math.radians(20.0):          # tangent edge
                ok = False
                break
            for j in range(11):
                n = ns[0] * (1 - j / 10.0) + ns[1] * (j / 10.0)
                if n.Length < 1e-6 or n.normalize().dot(up) < LIMIT:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append((k, e))
    return out


def _bad_heights(s, up, step=0.1):
    """Heights (along up) at which the shape does not slice into clean layers."""
    hs = [v.Point.dot(up) for v in s.Vertexes]
    bad = []
    h = min(hs) + 0.0537
    while h < max(hs) - 0.05:
        try:
            ws = s.slice(up, h)
            if not ws:
                raise ValueError("empty")
            Part.makeFace(ws, "Part::FaceMakerBullseye")
        except Exception:
            bad.append(h)
        h += step
    return bad


def soft_fillet(shape, up, r=1.0, skip=None, min_len=2.5, min_area=12.0, hole_r=5.0, log=None):
    """Fillet, then check every layer; edges near a layer that no longer slices cleanly are left sharp."""
    avoid = [h for h in _bad_heights(shape, up)]          # layers that already fail are not the fillets' fault
    base_bad = set(round(h, 3) for h in avoid)
    avoid = []
    for attempt in range(4):
        def skip2(p, e=None):
            return skip is not None and skip(p)
        s = _fillet_pass(shape, up, r, skip, min_len, min_area, hole_r, avoid, log)
        bad = [h for h in _bad_heights(s, up) if round(h, 3) not in base_bad]
        if not bad:
            return s
        if log:
            log("soft_fillet: layers %.1f..%.1f do not slice cleanly, leaving the edges there sharp" % (min(bad), max(bad)))
        avoid += bad
    raise RuntimeError("soft_fillet: could not get clean layers")


def _fillet_pass(shape, up, r, skip, min_len, min_area, hole_r, avoid, log):
    s = shape
    failed = set()
    done = 0
    while True:
        cand = [(k, e) for k, e in _candidates(s, up, min_len, min_area, hole_r, skip) if k not in failed]
        if not cand:
            break
        k, e = cand[0]
        bb = e.BoundBox
        hh = [V(x, y, z).dot(up) for x in (bb.XMin, bb.XMax) for y in (bb.YMin, bb.YMax) for z in (bb.ZMin, bb.ZMax)]
        if any(min(hh) - 2.5 * r < h < max(hh) + 2.5 * r for h in avoid):
            failed.add(k)
            continue
        try:
            n = s.makeFillet(r, [e])
            if n.isNull() or not n.isValid() or len(n.Solids) != 1:
                raise ValueError("bad result")
            if abs(n.Volume - s.Volume) > 0.35 * r * r * e.Length + 0.5:      # a fillet moves 0.215 r^2 per mm
                raise ValueError("volume jump")
            b0, b1 = s.BoundBox, n.BoundBox
            if (b1.XMin < b0.XMin - 1e-3 or b1.YMin < b0.YMin - 1e-3 or b1.ZMin < b0.ZMin - 1e-3 or
                    b1.XMax > b0.XMax + 1e-3 or b1.YMax > b0.YMax + 1e-3 or b1.ZMax > b0.ZMax + 1e-3):
                raise ValueError("grew")
            hs = [v.Point.dot(up) for v in e.Vertexes]
            h0, h1 = min(hs) - r, max(hs) + r
            h = h0 + 0.0137
            while h < h1:                                 # the result must still slice into clean layers
                ws = n.slice(up, h)
                if not ws:
                    if s.slice(up, h):
                        raise ValueError("no slice")
                else:
                    Part.makeFace(ws, "Part::FaceMakerBullseye")
                h += 0.1
            s = n
            done += 1
            failed.add(k)                 # its remains (if any) are not tried again
        except Exception:
            failed.add(k)
    if log:
        log("soft_fillet: %d edges rounded, %d left sharp" % (done, len(failed) - done))
    return s


def facet_overhang(g, deg=45.0, bed=0.05):
    """Print pose (z up): area in mm2 of surface that faces down more steeply than deg from vertical, off the bed.
    Works on the mesh, so it is safe on filleted shapes (slicing those in OCC sometimes drops a wire)."""
    import MeshPart
    m = MeshPart.meshFromShape(Shape=g, LinearDeflection=0.01, AngularDeflection=0.1, Relative=False)
    lim = -math.sin(math.radians(deg)) - 0.02
    a = 0.0
    for f in m.Facets:
        if f.Normal.z < lim and min(p[2] for p in f.Points) > bed:
            a += f.Area
    return a
