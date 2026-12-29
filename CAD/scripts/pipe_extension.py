"""Extension plug for a short pillar pipe (owner, 2026-12-06: one pole is 555 mm, the design length is 616).

It stands on top of the short pipe and runs up through the top socket's guide ring to 1 mm under the lid (where the
616 mm pipe would end), so the top socket, lid and fabric stay as designed. The pipe is dropped in through the ring
first, then the plug, spigot down.
  - body: same diameter as the pipe (16.3), guided by the ring (z 619.8-659.8, bore 16.9); its shoulder sits on
    the pipe's end
  - spigot: goes into the pipe and centres the pipe's top, which ends 1.8 mm below the ring. The pipe's ends are
    curled inwards (owner): opening 14.3 +- 0.3, bore behind it 15.4. Spigot 13.8, so it passes the smallest
    opening with 0.1 per side; it locates on the curled rim only.
Nothing locks it: the ring holds it sideways, the pipe below and the lid above.

Frame: z = 0 at the lid end. Print: standing on the lid end, spigot up. No overhangs.

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/pipe_extension.py"
"""
import os

import FreeCAD as App
import Part

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)

PE = {
    "pipe_d": 16.3,
    "pipe_bottom_z": 63.0, "short_len": 555.0,      # pipe top at z 618.0
    "lid_z": 680.0, "lid_gap": 1.0,
    "spigot_d": 13.8, "spigot_len": 12.0, "spigot_chamfer": 1.5,
    "chamfer": 0.6,                                 # bed edge (lid end)
}


def build(t=PE):
    r = t["pipe_d"] / 2
    rs = t["spigot_d"] / 2
    body = t["lid_z"] - t["lid_gap"] - (t["pipe_bottom_z"] + t["short_len"])
    c, cs, ls = t["chamfer"], t["spigot_chamfer"], t["spigot_len"]
    s = Part.makeCone(r - c, r, c).fuse(Part.makeCylinder(r, body - c, V(0, 0, c)))
    s = s.fuse(Part.makeCylinder(rs, ls - cs, V(0, 0, body)))
    s = s.fuse(Part.makeCone(rs, rs - cs, cs, V(0, 0, body + ls - cs)))
    return s.removeSplitter(), body


def main():
    import MeshPart
    s, body = build()
    assert s.isValid() and len(s.Solids) == 1
    print("pipe_extension: body %.2f (Ø%.1f) + spigot %.1f (Ø%.1f) = %.2f long, %.1f cm3, %.0f g ABS solid" % (
        body, PE["pipe_d"], PE["spigot_len"], PE["spigot_d"], body + PE["spigot_len"], s.Volume / 1000, s.Volume / 1000 * 1.05))
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from enclosure_geom import stl_path
    out = stl_path(os.path.join(CAD, "review", "pipe_extension_x1.stl"))     # approved 2026-12-11: STLs/Enclosure
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.0005, AngularDeflection=0.1, Relative=False)
    m.write(out)
    print("wrote", out, m.CountFacets, "facets")


if not os.environ.get("PIPE_EXT_NO_MAIN"):
    main()
