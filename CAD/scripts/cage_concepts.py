"""Cage concept drafts (SPEC.md section 5.7, "Refinement"): rough shapes to choose a direction from, drawn as
pictures. Nothing here is a printable part.

  current   the hex cage as drafted (cage.py), with its roller spool holder
  A storey  a second storey that follows the lid outline, set in; Filamentalist along the front of its deck
  B hex     a tapered hex with three fins running out to the towers; Filamentalist across the back of its deck
  C arm     A, lower, with nothing on the deck: the spool hangs on an arm behind the back tower
  D low     C at the lowest height the electronics allow (45 mm), the TFT upright in a hood that stands up through
            the deck; the spool arm bolts to the two free M4 holes the lid already has beside each tower (the old
            cage-post holes, r 131.5 at 60 and 120 degrees for the back tower), so it fits any of the three corners

All have an open chimney over the lid hub with an exit collar in the deck (umbilical study, section 5.16) and a
cable channel from the back wall down the back pillar.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/cage_concepts.py"
Reads CAD/build/enclosure.FCStd and reference/filamentalist_v3/*.step (cached as CAD/build/filamentalist.FCStd).
Writes docs/images/cage-concepts.png (current, A, B, C) and docs/images/cage-concept-d.png. Env CONCEPTS=D draws only the second. The pictures come from a small software renderer (no FreeCAD window needed).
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
from enclosure_geom import P, V, pol, outline_face  # noqa: E402

MAIN, ACCENT, FABRIC, PIPE, DARK, UNIT, SPOOL = "#727980", "#ad2723", "#1b1b1b", "#d6d6d6", "#15181a", "#c9a227", "#e8e8e8"
Z0 = P["lid_z0"] + P["lid_t"]            # lid top, 684
C0 = V(P["cx"], P["cy"], 0)
FIL = {"mount": (122.5, 80.0), "holes": (70.3, 66.0), "len": (-151.0, 48.0), "base_z": -48.1, "mid_x": -51.5}


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def turned(shape, deg):
    s = shape.copy()
    s.rotate(C0, V(0, 0, 1), deg)
    return s


def radial_box(deg, r0, r1, half_w, z0, z1):
    """Box from radius r0 to r1 in direction deg, 2 x half_w wide."""
    b = box(P["cx"] + r0, P["cx"] + r1, P["cy"] - half_w, P["cy"] + half_w, z0, z1)
    return turned(b, deg)


# ---------------------------------------------------------------- context from the enclosure and the Filamentalist

def context(with_cage):
    doc = App.openDocument(os.path.join(CAD, "build", "enclosure.FCStd"), True)
    cut = box(-400, 400, -400, 400, 520, 1200)
    out = []
    for o in doc.Objects:
        if o.TypeId != "Part::Feature" or o.Shape.isNull():
            continue
        n = o.Name
        if n.startswith(("lid_sector", "lid_hub", "PillarSocket_top")):
            out.append((o.Shape, MAIN, 1.0))
        elif n.startswith("clamp_strip") and o.Shape.BoundBox.ZMin > 500:
            out.append((o.Shape, ACCENT, 1.0))
        elif n.startswith("Fabric_"):
            out.append((o.Shape.common(cut), FABRIC, 1.0))
        elif n.startswith("Pillar_"):
            out.append((o.Shape.common(cut), PIPE, 1.0))
        elif with_cage and n.startswith(("cage_", "spool_")):
            out.append((o.Shape, MAIN if n.startswith("cage_") else UNIT, 1.0))
    return out


def filamentalist(deck_z, y_mid, flip=False):
    """The real unit on its standalone centre mount, long axis along x, plus a 200 mm spool (translucent)."""
    cache = os.path.join(CAD, "build", "filamentalist.FCStd")
    if not os.path.exists(cache):
        import Import
        d = App.newDocument("filamentalist")
        Import.insert(os.path.join(ROOT, "reference", "filamentalist_v3", "Filamentalist_V3_608_Bearing_v1.1.1.step"), "filamentalist")
        d.saveAs(cache)
    d = App.openDocument(cache, True)
    skip = ("2020_Mnt", "Encl_Mnt", "RepRak", "Standalone_Mnt_Front", "Standalone_Mnt_Rear", "(reference)", "Microswitch", "COMPOUND")
    shapes = []
    for o in d.Objects:
        if o.TypeId != "Part::Feature" or o.Shape.isNull() or not o.Shape.Faces:
            continue
        names = [o.Label] + [p.Label for p in o.InListRecursive]
        if any(k in nm for nm in names for k in skip):
            continue
        s = o.Shape.copy()
        s.Placement = o.getGlobalPlacement()
        if s.BoundBox.DiagonalLength > 8:
            shapes.append(s)
    unit = Part.makeCompound(shapes)
    spool = Part.makeCylinder(100, 66, V(-64, -33, 120.6), V(0, 1, 0)).cut(Part.makeCylinder(27, 70, V(-64, -35, 120.6), V(0, 1, 0)))
    res = []
    for s, col, alpha in ((unit, UNIT, 1.0), (spool, SPOOL, 0.45)):
        s = s.copy()
        if flip:
            s.rotate(V(FIL["mid_x"], 0, 0), V(0, 0, 1), 180)
        s.translate(V(P["cx"] - FIL["mid_x"], P["cy"] + y_mid, deck_z - FIL["base_z"]))
        res.append((s, col, alpha))
    return res


# ---------------------------------------------------------------- shared concept pieces

def chimney(deck_z):
    c = V(P["cx"], P["cy"], deck_z)
    collar = Part.makeCylinder(38, 8, c).cut(Part.makeCylinder(30, 10, c - V(0, 0, 1)))
    bundle = Part.makeCylinder(6.5, 150, c - V(0, 0, 60))
    return [(collar, ACCENT, 1.0), (bundle, "#f2f2f2", 1.0)]


def cable_channel(r_wall, top_z):
    """From the back wall across the lid to the back pillar, then down outside the pipe."""
    over = radial_box(90, r_wall - 2, P["pillar_r"] + 22, 13, Z0, Z0 + 12)
    down = radial_box(90, P["pillar_r"] + 10, P["pillar_r"] + 22, 13, 520, Z0 + 12)
    return [(over.fuse(down), ACCENT, 1.0)]


def tft(y_face, z_mid):
    w, h, _ = P["tft"]
    return [(box(P["cx"] - w / 2, P["cx"] + w / 2, y_face - 2, y_face + 1, z_mid - h / 2, z_mid + h / 2), DARK, 1.0),
            (box(P["cx"] - 40, P["cx"] + 40, y_face - 2.6, y_face, z_mid - 26, z_mid + 26), "#2f6f9f", 1.0)]


def _slots(body, dirs, r0, r1, z0, z1, n, pitch):
    cuts = []
    for d in dirs:
        for i in range(n):
            off = (i - (n - 1) / 2) * pitch
            b = box(P["cx"] + r0, P["cx"] + r1, P["cy"] + off - 2.5, P["cy"] + off + 2.5, z0, z1)
            cuts.append(turned(b, d))
    return body.cut(Part.makeCompound(cuts))


# ---------------------------------------------------------------- concept A / C: second storey on the lid outline

def storey(h, inset=16.0, flat=24.0):
    pr = P["pipe_d"] / 2
    mid_r = P["orca_r"] + P["eff_r"] + P["wall_margin"]            # fabric inner face at the mid-sides
    fp = outline_face(pr - inset)
    for d in (30, 150, 270):                                       # a flat facet at each mid-side (front: the TFT)
        fp = fp.cut(turned(Part.Face(Part.makePolygon([V(P["cx"] + mid_r - flat, P["cy"] - 400), V(P["cx"] + 600, P["cy"] - 400),
                                                       V(P["cx"] + 600, P["cy"] + 400), V(P["cx"] + mid_r - flat, P["cy"] + 400),
                                                       V(P["cx"] + mid_r - flat, P["cy"] - 400)])), d))
    for d in (90, 210, 330):                                       # blunt the three points next to the pillars
        fp = fp.cut(turned(Part.Face(Part.makePolygon([V(P["cx"] + 186, P["cy"] - 400), V(P["cx"] + 600, P["cy"] - 400),
                                                       V(P["cx"] + 600, P["cy"] + 400), V(P["cx"] + 186, P["cy"] + 400),
                                                       V(P["cx"] + 186, P["cy"] - 400)])), d))
    fp = max(fp.Faces, key=lambda f: f.Area)
    bevel = 10.0
    body = fp.extrude(V(0, 0, h - bevel))
    body.translate(V(0, 0, Z0))
    steps = 5                                                      # bevelled roof edge, as thin steps
    for k in range(steps):
        f = fp.makeOffset2D(-bevel * (k + 0.5) / steps)
        s = f.extrude(V(0, 0, bevel / steps + 0.01))
        s.translate(V(0, 0, Z0 + h - bevel + k * bevel / steps))
        body = body.fuse(s)
    inner = fp.makeOffset2D(-3.0).extrude(V(0, 0, h - 4))
    inner.translate(V(0, 0, Z0 - 1))
    body = body.cut(inner).cut(Part.makeCylinder(30, 30, V(P["cx"], P["cy"], Z0 + h - 20)))
    body = _slots(body, (30, 150), 100, 200, Z0 + 14, Z0 + h - 22, 9, 12.0)
    body = _slots(body, (60, 120, 180, 240, 300, 0), 100, 200, Z0 + 14, Z0 + h - 22, 5, 12.0)
    return body.removeSplitter(), mid_r - flat


def concept_a():
    h = 78.0
    body, flat_r = storey(h)
    parts = [(body, MAIN, 1.0)] + chimney(Z0 + h) + cable_channel(186, Z0 + h) + tft(P["cy"] - flat_r, Z0 + h / 2 - 2)
    return parts + filamentalist(Z0 + h, -92.0)


def concept_c():
    h = 66.0
    body, flat_r = storey(h)
    parts = [(body, MAIN, 1.0)] + chimney(Z0 + h) + cable_channel(186, Z0 + h) + tft(P["cy"] - flat_r, Z0 + h / 2)
    r0 = P["pillar_r"] + 22
    foot = radial_box(90, 150, r0 + 6, 26, Z0, Z0 + 14)                 # on the lid over the back tower, bolted into the frame
    post = radial_box(90, r0 - 14, r0 + 6, 26, Z0, Z0 + 40)
    ax = pol(r0, 90, Z0 + 26)
    axle = Part.makeCylinder(13, 86, ax, V(0, 1, 0))
    stop = Part.makeCylinder(22, 4, ax + V(0, 84, 0), V(0, 1, 0))
    spool = Part.makeCylinder(100, 66, ax + V(0, 12, 0), V(0, 1, 0)).cut(Part.makeCylinder(27, 70, ax + V(0, 10, 0), V(0, 1, 0)))
    return parts + [(foot.fuse([post, axle, stop]), ACCENT, 1.0), (spool, SPOOL, 0.45)]


# ---------------------------------------------------------------- concept D: lowest storey, TFT hood, bolt-on spool arm

POST_R = 113.9 / math.cos(math.radians(30))       # 131.5: the lid's six plain M4 holes over the top-frame slots (lid.py)


def spool_arm(tower_deg, ghost=False):
    """Wishbone foot on the two lid holes beside a tower, post outside the pipe, axle pointing outwards."""
    def loc(r, deg, z):
        return V(P["cx"] + r * math.cos(math.radians(deg)), P["cy"] + r * math.sin(math.radians(deg)), z)
    r0 = P["pillar_r"] + 22
    legs = []
    for sgn in (-1, 1):
        a = loc(POST_R, 90 + sgn * 30, Z0)
        b = loc(r0 - 4, 90, Z0)
        d = b - a
        ln = d.Length
        leg = box(0, ln, -9, 9, 0, 5)
        leg.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(d.y, d.x)))
        leg.translate(a)
        legs.append(leg.fuse(Part.makeCylinder(11, 5, a)))
    post = radial_box(90, r0 - 14, r0 + 6, 22, Z0, Z0 + 40)
    ax = pol(r0, 90, Z0 + 26)
    axle = Part.makeCylinder(13, 86, ax, V(0, 1, 0))
    stop = Part.makeCylinder(22, 4, ax + V(0, 84, 0), V(0, 1, 0))
    arm = legs[0].fuse([legs[1], post, axle, stop])
    spool = Part.makeCylinder(100, 66, ax + V(0, 12, 0), V(0, 1, 0)).cut(Part.makeCylinder(27, 70, ax + V(0, 10, 0), V(0, 1, 0)))
    arm, spool = turned(arm, tower_deg - 90), turned(spool, tower_deg - 90)
    if ghost:
        return [(arm, ACCENT, 0.3)]
    return [(arm, ACCENT, 1.0), (spool, SPOOL, 0.45)]


def concept_d():
    h = 45.0
    body, flat_r = storey(h)
    w, th, _ = P["tft"]
    yf = P["cy"] - flat_r                       # front flat
    top = Z0 + 4 + th + 6                       # hood top: the bezel stands on a 4 mm sill, 6 mm above it
    hw, depth = w / 2 + 8, 24.0
    prof = [(yf - 1, Z0 + h - 8), (yf - 1, top), (yf + depth, top), (yf + depth + (top - Z0 - h), Z0 + h), (yf + depth, Z0 + h - 8)]
    hood = Part.Face(Part.makePolygon([V(P["cx"] - hw, y, z) for y, z in prof] + [V(P["cx"] - hw, prof[0][0], prof[0][1])])).extrude(V(2 * hw, 0, 0))
    parts = [(body, MAIN, 1.0), (hood, MAIN, 1.0)] + chimney(Z0 + h) + cable_channel(186, Z0 + h) + tft(yf - 1, Z0 + 4 + th / 2)
    lugs = Part.makeCompound([Part.makeCylinder(4.2, 3, pol(POST_R, 60 * k, Z0 + h)) for k in range(6)])       # screw positions, shown on the deck
    return parts + [(lugs, ACCENT, 1.0)] + spool_arm(90) + spool_arm(210, ghost=True) + spool_arm(330, ghost=True)


# ---------------------------------------------------------------- concept B: tapered hex with fins

def _hex_wire(r, z):
    pts = [pol(r, 60 * k, z) for k in range(6)]
    return Part.makePolygon(pts + [pts[0]])


def concept_b():
    h, r0, r1 = 80.0, 166.0, 138.0
    outer = Part.makeLoft([_hex_wire(r0, Z0), _hex_wire(r1, Z0 + h)], True)
    inner = Part.makeLoft([_hex_wire(r0 - 4, Z0 - 1), _hex_wire(r1 - 4, Z0 + h - 4)], True)
    body = outer.cut(inner).cut(Part.makeCylinder(30, 30, V(P["cx"], P["cy"], Z0 + h - 20)))
    body = _slots(body, (30, 150, 210, 330), 90, 200, Z0 + 16, Z0 + h - 16, 7, 13.0)
    fins = []
    for d in (90, 210, 330):                                       # towards the towers, over the lid's joint lines
        prof = [(118, Z0), (212, Z0), (212, Z0 + 10), (124, Z0 + h - 6), (118, Z0 + h - 6)]
        f = Part.Face(Part.makePolygon([V(P["cx"] + r, P["cy"] - 7, z) for r, z in prof] + [V(P["cx"] + prof[0][0], P["cy"] - 7, prof[0][1])]))
        fins.append(turned(f.extrude(V(0, 14, 0)), d))
    apo0 = r0 * math.cos(math.radians(30))
    parts = [(body, MAIN, 1.0), (Part.makeCompound(fins), ACCENT, 1.0)] + chimney(Z0 + h)
    parts += [(radial_box(90, P["pillar_r"] + 10, P["pillar_r"] + 22, 13, 520, Z0 + 12).fuse(radial_box(90, 205, P["pillar_r"] + 22, 13, Z0, Z0 + 12)), ACCENT, 1.0)]
    front = tft(P["cy"] - apo0 + 9, Z0 + h / 2)                    # on the leaning front flat (drawn upright)
    return parts + front + filamentalist(Z0 + h, 72.0, flip=True)


# ---------------------------------------------------------------- software renderer (orthographic, z-buffer)

def _rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=float) / 255.0


def _mesh(shape, defl):
    pts, tris = shape.tessellate(defl)
    if not tris:
        return None
    return np.array([[p.x, p.y, p.z] for p in pts]), np.array(tris, dtype=int)


def render(parts, az, el, size, centre, span):
    w, h = size
    a, e = math.radians(az), math.radians(el)
    fwd = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])      # towards the viewer
    right = np.array([-math.sin(a), math.cos(a), 0.0])
    up = np.cross(fwd, right)
    light = np.array([0.35, -0.45, 0.82])
    light = light / np.linalg.norm(light)
    img = np.ones((h, w, 3))
    zbuf = np.full((h, w), -1e18)
    scale = w / span

    def raster(parts, alpha_pass):
        for shape, col, alpha in parts:
            if (alpha < 1.0) != alpha_pass or shape.isNull():
                continue
            m = _mesh(shape, 0.6)
            if m is None:
                continue
            v, t = m
            p = v - centre
            sx = p @ right * scale + w / 2
            sy = h / 2 - p @ up * scale
            sz = p @ fwd
            tri = v[t]
            nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            ln = np.linalg.norm(nrm, axis=1)
            ok = ln > 1e-9
            nrm[ok] /= ln[ok, None]
            shade = 0.42 + 0.58 * np.abs(nrm @ light) * 0.55 + 0.58 * np.clip(nrm @ light, 0, 1) * 0.45
            base = _rgb(col)
            X, Y, Zs = sx[t], sy[t], sz[t]
            for i in np.nonzero(ok)[0]:
                x, y, z = X[i], Y[i], Zs[i]
                x0, x1 = max(int(math.floor(x.min())), 0), min(int(math.ceil(x.max())), w - 1)
                y0, y1 = max(int(math.floor(y.min())), 0), min(int(math.ceil(y.max())), h - 1)
                if x0 > x1 or y0 > y1:
                    continue
                det = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
                if abs(det) < 1e-12:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / det
                l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / det
                l2 = 1 - l0 - l1
                zz = l0 * z[0] + l1 * z[1] + l2 * z[2]
                sub = zbuf[y0:y1 + 1, x0:x1 + 1]
                m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6) & (zz > sub)
                if not m.any():
                    continue
                c = base * shade[i]
                px = img[y0:y1 + 1, x0:x1 + 1]
                if alpha_pass:
                    px[m] = px[m] * (1 - alpha) + c * alpha
                else:
                    px[m] = c
                    sub[m] = zz[m]

    raster(parts, False)
    # outlines where the depth jumps
    gz = np.zeros_like(zbuf)
    zc = np.where(zbuf < -1e17, -1e4, zbuf)
    gz[1:-1, 1:-1] = np.maximum.reduce([np.abs(zc[1:-1, 1:-1] - zc[:-2, 1:-1]), np.abs(zc[1:-1, 1:-1] - zc[2:, 1:-1]),
                                        np.abs(zc[1:-1, 1:-1] - zc[1:-1, :-2]), np.abs(zc[1:-1, 1:-1] - zc[1:-1, 2:])])
    img[gz > 6.0] *= 0.35
    raster(parts, True)
    return img


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ctx = context(False)
    if True:
        parts = ctx + concept_d()
        dviews = [("D from the front right", -62.0, 24.0), ("D from the back left", 118.0, 24.0),
                  ("D from the left side", 180.0, 4.0), ("D from above (front at the bottom)", -90.0, 89.0)]
        fig, axes = plt.subplots(2, 2, figsize=(13, 10.6))
        for ax, (vn, az, el) in zip(axes.flat, dviews):
            ax.imshow(render(parts, az, el, (900, 740), np.array([P["cx"], P["cy"] + 30, 715.0]), 700.0))
            ax.set_axis_off()
            ax.set_title(vn, fontsize=10)
        fig.suptitle("D: 45 mm storey, upright TFT in a hood, spool arm on the lid's free M4 holes (ghosts: the other two corners)", fontsize=11)
        fig.tight_layout()
        out = os.path.join(ROOT, "docs", "images", "cage-concept-d.png")
        fig.savefig(out, dpi=100)
        print("CHECK saved", out)
        if os.environ.get("CONCEPTS", "").upper() == "D":
            return
    sets = [("Current draft: hex cage, roller spool holder", context(True)),
            ("A: second storey on the lid outline,\nFilamentalist along the front", ctx + concept_a()),
            ("B: tapered hex with fins to the towers,\nFilamentalist across the back", ctx + concept_b()),
            ("C: as A but lower, spool on an arm\nbehind the back tower", ctx + concept_c())]
    views = [("from the front right", -62.0, 24.0), ("from the back left", 118.0, 24.0), ("from the left side", 180.0, 4.0)]
    centre = np.array([P["cx"], P["cy"] + 20, 740.0])
    fig, axes = plt.subplots(len(views), len(sets), figsize=(5.0 * len(sets), 4.1 * len(views)))
    for j, (title, parts) in enumerate(sets):
        for i, (vn, az, el) in enumerate(views):
            img = render(parts, az, el, (760, 620), centre, 640.0)
            ax = axes[i][j]
            ax.imshow(img)
            ax.set_axis_off()
            ax.set_title(title if i == 0 else vn, fontsize=10 if i == 0 else 8)
        print("CHECK drawn:", title.replace("\n", " "))
    fig.tight_layout()
    out = os.path.join(ROOT, "docs", "images", "cage-concepts.png")
    fig.savefig(out, dpi=100)
    print("CHECK saved", out)


if not os.environ.get("CONCEPTS_NO_MAIN"):
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        raise
