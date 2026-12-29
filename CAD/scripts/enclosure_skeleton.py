"""Generate CAD/build/enclosure.FCStd: concept skeleton v2 of the enclosure (SPEC.md section 5).

v2 (2026-12-03): the chamber floor is the top of the bottom panels (z 63). Three tent-pipe pillars
sit at the printer corners. The fabric sides bow out between them on printed arcs: a floor ledge
at the bottom and a top skirt at the top. Printed lid sections. A hex "cage" on top for the
Pi 4 / G2T / buck, with the FLY-TFT on its front face and room for an MMU or spool.
v1 (7-sided wrap down to the table) is archived as archive/scripts/enclosure_skeleton_v1_wrap.py.

Run headless:
  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD \
      "<project>/CAD/scripts/enclosure_skeleton.py"
Change PARAMS (in enclosure_geom.py) and rerun. It READS CAD/kossel.FCStd (never saves it) and links its "Bottom".
Concept geometry only (placeholders), not printable parts.
"""
import math
import os

import sys

import FreeCAD as App
import Part

os.environ["SOCKET_NO_MAIN"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pillar_socket  # noqa: E402  (detailed socket parts)
os.environ["LEDGE_NO_MAIN"] = "1"
import floor_ledge  # noqa: E402  (detailed floor ledge)
os.environ["LID_NO_MAIN"] = "1"
import lid as lid_mod  # noqa: E402  (detailed lid sectors with the top skirt, and the hub)
os.environ["CAGE_NO_MAIN"] = "1"
import cage as cage_mod  # noqa: E402  (detailed cage and spool holder)
os.environ["DOOR_NO_MAIN"] = "1"
import door as door_mod  # noqa: E402  (door fixing: jamb clips, edge bars, bottom bar)
os.environ["CLIP_NO_MAIN"] = "1"
import clip_strip as clip_mod  # noqa: E402  (snap-on clip strips and pillar clamps)

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
KOSSEL = os.path.join(CAD, "kossel.FCStd")
OUT = os.path.join(CAD, "build", "enclosure.FCStd")
DOCNAME = "enclosure"

from enclosure_geom import (PARAMS, P, TOWER_ANGLES, SIX, V, pol, outline_face, add,  # noqa: E402
                            min_rect, fits, wedge, add_split, hull_face)


def main():
    if App.listDocuments().get(DOCNAME):
        App.closeDocument(DOCNAME)
    kdoc = App.openDocument(KOSSEL, True)
    doc = App.newDocument(DOCNAME)
    doc.saveAs(OUT)  # cross-document links need a saved owner document

    sheet = doc.addObject("Spreadsheet::Sheet", "Params")
    for i, (k, v) in enumerate(PARAMS.items(), start=1):
        sheet.set("A%d" % i, k)
        sheet.set("B%d" % i, str(v) if isinstance(v, tuple) else "%g" % v)

    ref = doc.addObject("App::DocumentObjectGroup", "Reference")
    skel = doc.addObject("App::DocumentObjectGroup", "Skeleton")
    printed = doc.addObject("App::DocumentObjectGroup", "Printed_concept")
    zones = doc.addObject("App::DocumentObjectGroup", "Zones")

    # --- reference ---
    link = doc.addObject("App::Link", "Kossel_Bottom")
    link.LinkedObject = kdoc.getObject("Part001")  # "Bottom"
    link.Placement = kdoc.getObject("Part001").getGlobalPlacement()  # a Link drops the source placement (-1.43, 2.54, 0.15)
    ref.addObject(link)
    c0 = V(P["cx"], P["cy"])
    tower = kdoc.getObjectsByLabel("2020 x 680 Base001")[0].Shape
    towers = []
    for i, ang in enumerate((0, 120, 240)):
        s = tower.copy()
        s.rotate(c0, V(0, 0, 1), ang)
        towers.append(add(doc, ref, "ref_Tower%d" % i, s, "#37474f").Shape)
    topframe = []
    for lab in ("2020 x 300_004", "2020 x 300_005", "2020 x 300_006"):  # owner confirmed: same length as bottom rows
        o = kdoc.getObjectsByLabel(lab)[0]
        s = o.Shape.copy()
        s.Placement = o.getGlobalPlacement()  # inside "Bottom", which is offset
        s.translate(V(0, 0, P["tower_top_z"] - s.BoundBox.ZMax))  # flush with the tower tops
        topframe.append(add(doc, ref, "ref_TopFrame", s, "#90a4ae").Shape)
    asm = pillar_socket.angle_small()  # top corners (owner's recreation, archive/kossel_enclosure_wip/Angle_Small.step)
    for a_, n_ in zip(TOWER_ANGLES, "CAB"):
        add(doc, ref, "ref_TopCorner_" + n_, pillar_socket.place(asm, a_), "#90a4ae")

    # --- keep-out zones ---
    h = P["keepout_top_z"] - P["bed_top_z"]
    ko_print = Part.makeCylinder(P["orca_r"] + P["eff_r"], h, V(P["cx"], P["cy"], P["bed_top_z"]))
    ko_jog = Part.makeCylinder(P["klipper_r"] + P["eff_r"], h, V(P["cx"], P["cy"], P["bed_top_z"]))
    add(doc, zones, "Zone_Keepout_printing_Orca230", ko_print, "#2e7d32", 75)
    add(doc, zones, "Zone_Keepout_jog_print_radius142", ko_jog, "#9e9d24", 90)

    pr = P["pipe_d"] / 2
    base = outline_face()

    # --- pillars at the printer corners ---
    pil_h = P["pipe_top_z"] - P["floor_z"]
    for a, n in zip(TOWER_ANGLES, "CAB"):
        p = pol(P["pillar_r"], a, P["floor_z"])
        add(doc, skel, "Pillar_" + n, Part.makeCylinder(pr, pil_h, p), "#6a1b9a")
        # printed sockets (detailed, see pillar_socket.py): collar on the tower's side slots
        for kind in ("bottom", "top"):
            add(doc, printed, "PillarSocket_%s_%s" % (kind, n), pillar_socket.place(pillar_socket.build(kind), a), "#ef6c00")

    # --- fabric ---
    inner = outline_face(pr)
    outer = outline_face(pr + door_mod.DR["fab"])   # the real 0.3 mm (P["fabric_t"] is a 1 mm allowance)
    shell2d = outer.cut(inner)
    fz0 = P["floor_z"]
    fh = P["lid_z0"] - fz0
    sh = shell2d.copy()
    sh.translate(V(0, 0, fz0))
    fabric = sh.extrude(V(0, 0, fh))
    # door = front arc (between towers A and B, around 270 deg)
    wedge = Part.Face(Part.makePolygon([c0, pol(400, 210), pol(400, 330), c0])).extrude(V(0, 0, 2000))
    wedge.translate(V(0, 0, -500))
    band = fabric.cut(wedge)
    door = door_mod.fabric_closed()   # real path: turns out over the bottom bar, clamped between base and cover
    add(doc, skel, "Fabric_Band", band, "#212121", 40)
    add(doc, skel, "Fabric_Door", door, "#c62828", 40)

    # --- floor ledge (detailed, see floor_ledge.py): 6 plates + 3 mid-side brackets ---
    ledge_pieces, ledge_brackets = floor_ledge.build_all(kdoc)
    ledge_objs = [add(doc, printed, n, sh, "#ef6c00") for n, sh in ledge_pieces.items()]
    for n, sh in ledge_brackets.items():
        add(doc, printed, n, sh, "#8d6e63")

    # --- lid (detailed, see lid.py): 6 sectors, each with its part of the top skirt, + hub ---
    lid_sectors, lid_hub, _ = lid_mod.build_all()
    lid_objs = [add(doc, printed, n, sh, "#ffb74d", 10) for n, sh in lid_sectors.items()]
    lid_objs.append(add(doc, printed, "lid_hub", lid_hub, "#ef6c00"))
    skirt_objs = []

    # --- door fixing (detailed, see door.py): jamb clips on the front pipes, edge bars, bottom bar ---
    door_objs = [add(doc, printed, n, sh, "#ef6c00" if ("base" in n or "clip" in n) else "#ffb74d")
                 for n, sh in door_mod.build_all().items()]
    # --- clip strips (detailed, see clip_strip.py): snap over the bead on the skirt and lip, pillar clamps ---
    clip_objs = [add(doc, printed, n, sh, "#8d6e63") for n, sh in clip_mod.build_all().items()]

    # --- cage on the lid (detailed, see cage.py): posts, 6 panels, 3-piece top, roller spool holder ---
    c_panels, c_posts, c_top, c_spool, _ = cage_mod.build_all()
    cage_objs = [add(doc, printed, n, sh, "#26a69a", 30) for n, sh in list(c_panels.items()) + list(c_posts.items()) + list(c_top.items())]
    cage_objs += [add(doc, printed, n, sh, "#00897b") for n, sh in c_spool.items()]
    ctop = P["lid_z0"] + P["lid_t"] + P["cage_h"] + cage_mod.CG["top_t"]
    mx, my, mz = P["mmu"]
    add(doc, zones, "Zone_PicoMMU_optional",
        Part.makeBox(mx, my, mz, V(P["cx"] - mx / 2, P["cy"] - 25 - my, ctop)), "#00897b", 50)
    CGp = cage_mod.CG
    dy = (CGp["roll_y"][1] - CGp["roll_y"][0]) / 2
    zc = ctop + CGp["roll_z"] + math.sqrt((P["spool_d"] / 2 + CGp["roll_od"] / 2) ** 2 - dy ** 2)
    sp = Part.makeCylinder(P["spool_d"] / 2, P["spool_w"], V(P["cx"] - P["spool_w"] / 2, P["cy"] + CGp["roll_y"][0] + dy, zc), V(1, 0, 0))
    add(doc, zones, "Zone_Spool_200x75", sp, "#00897b", 70)
    add(doc, zones, "Zone_UmbilicalHub", Part.makeCylinder(P["hub_r"], 30, V(P["cx"], P["cy"], P["lid_z0"] - 30)), "#f9a825", 30)

    doc.recompute()

    # --- report ---
    bottom = Part.getShape(link)
    above = Part.makeBox(1000, 1000, 200, V(-500, -500, P["floor_z"] + 0.5))
    bottom_above = bottom.common(above)
    perim = sum(e.Length for e in base.Edges)
    arcs = [e.Length for e in base.Edges]
    print("REPORT outline (pillar centres) perimeter %.0f mm; arcs %s" % (perim, ", ".join("%.0f" % a for a in arcs)))
    print("REPORT fabric height %.0f mm (z %.0f..%.0f); band ~%.0f mm + door ~%.0f mm (+ overlaps)" % (
        fh, fz0, P["lid_z0"], perim * 2 / 3, perim / 3))
    print("REPORT clearance fabric <-> printing keep-out (Orca 230): %.1f mm" % fabric.distToShape(ko_print)[0])
    d_jog = fabric.distToShape(ko_jog)[0]
    print("REPORT clearance fabric <-> jog keep-out (print_radius 142): %s" % (
        "%.1f mm" % d_jog if d_jog > 0 else "OVERLAP (soft contact possible on manual jogs at the mid-sides)"))
    pei = Part.makeCylinder(132.5, 1, V(P["cx"], P["cy"], P["bed_top_z"]))
    pei = pei.fuse(Part.makeBox(113, P["cy"] + 140.8, 1, V(P["cx"] - 56.5, -140.8, P["bed_top_z"])))
    print("REPORT clearance fabric <-> PEI sheet incl. front tab (y -140.8): %.1f mm" % fabric.distToShape(pei)[0])
    print("REPORT clearance fabric <-> bottom section above floor: %.1f mm" % fabric.distToShape(bottom_above)[0])
    print("REPORT clearance fabric <-> towers: %.1f mm; <-> top frame: %.1f mm" % (
        min(fabric.distToShape(s)[0] for s in towers), min(fabric.distToShape(s)[0] for s in topframe)))
    for n in "CAB":
        pil = doc.getObject("Pillar_" + n).Shape
        print("REPORT pillar %s: to tower %.1f mm, to bottom section above floor %.1f mm, to top frame %.1f mm" % (
            n, min(pil.distToShape(s)[0] for s in towers), pil.distToShape(bottom_above)[0],
            min(pil.distToShape(s)[0] for s in topframe)))
    for o in lid_objs + ledge_objs + skirt_objs + cage_objs + door_objs + clip_objs:
        r = min_rect(o.Shape)
        print("REPORT print fit %-14s %4.0f x %4.0f mm -> %s" % (o.Name, r[0], r[1], fits(r) or "TOO BIG"))
    bb = outline_face(pr + P["fabric_t"] + 3).BoundBox
    print("REPORT footprint of enclosure %.0f x %.0f mm; lid top z %.0f; cage top z %.0f; total height from table %.0f mm (cage), %.0f mm with a 200 mm spool" % (
        bb.XLength, bb.YLength, P["lid_z0"] + P["lid_t"], ctop, ctop - P["table_z"], zc + P["spool_d"] / 2 - P["table_z"]))
    print("REPORT chamber air approx %.0f L (floor to lid, minus nothing)" % (inner.Area * fh / 1e6))
    doc.save()
    print("REPORT saved", OUT)


try:
    main()
except Exception:
    import traceback
    traceback.print_exc()
    raise
