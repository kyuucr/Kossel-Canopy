"""Picture of the whole printer for the README: docs/kossel-canopy.png.

Reads CAD/kossel.FCStd headless (no GUI): every visible solid with its colour and transparency from the file's
view data, drawn with the small z-buffer renderer of cage_concepts.py. Nothing is written to the CAD file.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/render_kossel.py"
Env:  RENDER_VIEW="az,el" (default -62,16), RENDER_W (pixels, default 1500), RENDER_OUT (file)
"""
import os
import re
import struct
import sys
import zipfile

import numpy as np
import FreeCAD as App

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CAD = os.path.dirname(HERE)
ROOT = os.path.dirname(CAD)
os.environ["CONCEPTS_NO_MAIN"] = "1"
import cage_concepts  # noqa: E402

SRC = os.path.join(CAD, "kossel.FCStd")
FABRIC_ALPHA = 0.30        # translucent parts (the door) are drawn no more opaque than this, so the inside shows
OUT = os.environ.get("RENDER_OUT", os.path.join(ROOT, "docs", "kossel-canopy.png"))


def view_data(path):
    """{object name: (rgb 0..1, transparency 0..1)} from GuiDocument.xml and its ShapeAppearance files."""
    out = {}
    with zipfile.ZipFile(path) as z:
        xml = z.read("GuiDocument.xml").decode("utf-8")
        names = set(z.namelist())
        for m in re.finditer(r'<ViewProvider name="([^"]+)".*?</ViewProvider>', xml, re.S):
            f = re.search(r'<Property name="ShapeAppearance"[^>]*>\s*<[^>]*file="([^"]+)"', m.group(0))
            if f and f.group(1) in names:
                d = z.read(f.group(1))
                if len(d) >= 28:
                    c, tr = struct.unpack("<I", d[8:12])[0], struct.unpack("<f", d[24:28])[0]
                    out[m.group(1)] = (((c >> 24) & 255) / 255.0, ((c >> 16) & 255) / 255.0, ((c >> 8) & 255) / 255.0), tr
    return out


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cols = view_data(SRC)
    doc = App.openDocument(SRC, True)
    parent = {}
    for o in doc.Objects:
        for c in getattr(o, "Group", []) or []:
            parent[c.Name] = o

    def shown(o):
        while o is not None:
            if not getattr(o, "Visibility", True):
                return False
            o = parent.get(o.Name)
        return True

    parts, skipped = [], 0
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for o in doc.Objects:
        if not o.isDerivedFrom("Part::Feature") or o.isDerivedFrom("Part::Part2DObject"):
            continue
        p = parent.get(o.Name)
        if p is not None and p.isDerivedFrom("PartDesign::Body"):
            continue                                        # features of a body: the body itself is drawn
        if not shown(o) or o.Shape.isNull() or not o.Shape.Faces:
            continue
        s = o.Shape.copy()
        s.Placement = o.getGlobalPlacement()
        bb = s.BoundBox
        if bb.DiagonalLength > 3000:
            skipped += 1
            continue
        rgb, tr = cols.get(o.Name, ((0.62, 0.62, 0.62), 0.0))
        tip = getattr(o, "Tip", None) if o.isDerivedFrom("PartDesign::Body") else None
        if tip is not None and tip.Name in cols:
            rgb, tr = cols[tip.Name]                        # FreeCAD shows a body in its tip feature's colour
        parts.append((s, rgb, 1.0 if tr < 0.05 else min(1.0 - tr, FABRIC_ALPHA)))
        lo = np.minimum(lo, (bb.XMin, bb.YMin, bb.ZMin))
        hi = np.maximum(hi, (bb.XMax, bb.YMax, bb.ZMax))
    print("REPORT %d shapes drawn (%d translucent), %d skipped; extent x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (
        len(parts), sum(1 for p in parts if p[2] < 1.0), skipped, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    cage_concepts._rgb = lambda c: np.array(c[:3], dtype=float) if not isinstance(c, str) else _hex(c)
    az, el = [float(v) for v in os.environ.get("RENDER_VIEW", "-62,16").split(",")]
    w = int(os.environ.get("RENDER_W", "1500"))
    # frame the picture on the projected bounding box
    import math
    ra, re_ = math.radians(az), math.radians(el)
    fwd = np.array([math.cos(re_) * math.cos(ra), math.cos(re_) * math.sin(ra), math.sin(re_)])
    right = np.array([-math.sin(ra), math.cos(ra), 0.0])
    up = np.cross(fwd, right)
    corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    u, v = corners @ right, corners @ up
    centre = (lo + hi) / 2
    centre = centre + right * ((u.min() + u.max()) / 2 - centre @ right) + up * ((v.min() + v.max()) / 2 - centre @ up)
    span = 1.06 * (u.max() - u.min())
    h = int(w * 1.04 * (v.max() - v.min()) / span)
    img = cage_concepts.render(parts, az, el, (w, h), centre, span)
    plt.imsave(OUT, np.clip(img, 0, 1))
    print("REPORT wrote %s (%d x %d)" % (OUT, w, h))


def _hex(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


if not os.environ.get("RENDER_NO_MAIN"):
    main()
