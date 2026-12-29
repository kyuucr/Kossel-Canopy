"""Merge the generated parts into CAD/kossel.FCStd (the main assembly of the whole printer).

Adds plain Part::Feature copies (no sketches, no links to other files) under App::Part containers:
  Frame Upper   the two towers kossel.FCStd lacks, the top frame rows, and Top Corners (completed corners with
                idlers and their screws)
  Motion        rails, blocks, carriages, belts, arms
  Toolhead      effector, extruder, hub, motor, toolboard and both mounts (the front one hidden)
  Enclosure     Pillars and Fabric, Pillar Sockets, Floor Ledge, Lid, Door, Fabric Clamps, Cage and Spool,
                Zones (hidden)
  Hardware      screws, nuts, washers, inserts, T-nuts, magnets and bearings of the enclosure and toolhead, one
                sub-container per item with its count in the label (CAD/build/hardware.FCStd, hardware.py)
It also puts a bed-levelling knob and its nut into each of the owner's three "Corner Bed Mount" containers.
Everything it adds has an internal name starting with "KV_". A rerun deletes those and adds them again, so the
owner's own objects are never touched (the bed mount containers only gain two members), except the few the owner
asked to have removed, listed by label in OWNER_REMOVE. Sources:
CAD/build/enclosure.FCStd (enclosure_skeleton.py), CAD/build/enclosure_cage_d.FCStd (cage_d.py), CAD/build/upper.FCStd (upper_assembly.py) and
CAD/build/hardware.FCStd (hardware.py): run those first, in that order.

It runs headless. A headless save has no view data (colours, visibility in the 3D view, camera), so the script
takes GuiDocument.xml and its colour files from the file as it was, drops the entries of removed objects, writes
entries for the new ones and puts the result back into the saved file.

Before replacing kossel.FCStd it copies the old one to archive/cad_backups/. It refuses to run while FreeCAD has
kossel.FCStd open (the next save from there would overwrite the merge).

Run:  flatpak run --filesystem=home --command=freecadcmd org.freecad.FreeCAD "<project>/CAD/scripts/assemble_kossel.py"
Env:  KOSSEL_OUT=<path>  write the result there and leave kossel.FCStd alone (dry run)
"""
import hashlib
import os
import re
import shutil
import struct
import sys
import time
import traceback
import zipfile

import FreeCAD as App

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
KOSSEL = os.path.join(CAD, "kossel.FCStd")
ENCLOSURE = os.path.join(CAD, "build", "enclosure.FCStd")
CAGE_D = os.path.join(CAD, "build", "enclosure_cage_d.FCStd")      # cage_d.py: replaces the hex cage, the roller
OLD_CAGE = ("cage_", "spool_", "lid_hub", "Zone_Spool", "Zone_PicoMMU")                           # spool holder and the lid hub of enclosure.FCStd
LOG = os.path.join(CAD, "build", "assemble_kossel.log")
PREFIX = "KV_"

# (container label, name prefixes in enclosure.FCStd, visible)
ENCLOSURE_FAMILIES = [
    ("Pillars and Fabric", ("Pillar_", "Fabric_"), True),
    ("Pillar Sockets", ("PillarSocket_",), True),
    ("Floor Ledge", ("floor_ledge_", "ledge_bracket_"), True),
    ("Lid", ("lid_",), True),
    ("Door", ("door_",), True),
    ("Fabric Clamps", ("clamp_strip_", "pillar_clamp_"), True),
    ("Cage and Spool", ("cage_", "spool_", "hub_seal_", "pi_tray", "tray_blank_", "cable_clip_"), True),
    ("Electronics", ("elec_",), True),
    ("Zones", ("Zone_",), False),
]
# ref_Tower0 is left out: kossel.FCStd already has that tower ("2020 x 680 Base001"). The top corners come from
# upper.FCStd (completed, with hardware), not the bare ref_TopCorner_* of enclosure.FCStd.
FRAME = ("ref_Tower1", "ref_Tower2", "ref_TopFrame")
UPPER = os.path.join(CAD, "build", "upper.FCStd")
# (group in upper.FCStd, container label, parent container label or None)
HARDWARE = os.path.join(CAD, "build", "hardware.FCStd")
# The owner's own objects that the owner asked to have removed (2026-12-28, SPEC 8a), by label: the three feet and
# the grill came from a GPL project's CAD (the feet are redrawn in hardware.py), the Pi Zero 2 W is a leftover of an
# earlier build. Nothing else of the owner's is ever removed; a label that is no longer there is skipped.
OWNER_REMOVE = ("Rubber Foot", "Rubber Foot001", "Rubber Foot002", "GrillRearMiddle", "Raspberry Pi Zero 2 W", "6020 Fan")
# The 6020 fan of the bottom bay: the owner's first model had no source that could be found, so it is replaced by
# reference/fans/6020Fan.STEP (SPEC 8a) at the same place: axis along Y, intake side at y -96.38, screw holes 50 apart
# around x -1.43, z 30.15 (read from the old model, 2026-12-28). It goes into the owner's "Board Front" container.
FAN_STEP = os.path.join(os.path.dirname(CAD), "reference", "fans", "6020Fan.STEP")
FAN_PARENT = "Board Front"
FAN_PLACEMENT = App.Placement(App.Vector(-1.43, -76.38, 30.15), App.Rotation(App.Vector(1, 0, 0), 90))
# Two shapes of the owner's that the owner asked to have put right (2026-12-28, SPEC 5.15). Only tower B (the container
# "Corner Bed Mount C") has the bed-cable outlet: its bed mount gets the cut-out back, from the first backup, and the
# corner covers of the two other towers lose the outlet (the cover body's step before its last pocket). Each is done
# once: an object that already has the right volume, or is no longer there, is left alone.
V0 = os.path.join(os.path.dirname(CAD), "archive", "cad_backups", "kossel_v0_2026-12-06.FCStd")
FIX_MOUNT = ("Bed Mount005", "Bed Mount Outlet", 19408.0, 15720.0)        # label now, body in V0, volume now, volume after
FIX_COVERS = (("Corner Cover Outlet005", "Corner Cover Outlet006"), "Corner Cover Outlet", "Fillet032", 36660.0, 36936.0)
BED_MOUNT_RE = r"^Corner Bed Mount ([ABC])$"      # the owner's containers that get the knob set (group BedMount)
UPPER_GROUPS = [("TopCorners", "Top Corners", "Frame Upper"), ("Motion", "Motion", None), ("Toolhead", "Toolhead", None)]


VIEW = {}          # object name -> (rgb 0..255, transparency %), for the view data
# Approved printed parts (enclosure_geom.APPROVED_STLS) take the printer's main or accent colour. Both are read
# from the owner's own parts in kossel.FCStd, so a colour change there (kossel_colors.FCMacro) survives a merge.
# The other merged parts keep the colour they have in the file (the owner recolours them in FreeCAD); only a part
# that is new to the file gets its generator colour. Labels are matched with a trailing copy number.
COLOUR_REF = {"main": ("Bottom Side Cover", (0x72, 0x79, 0x80)), "accent": ("Bed Mount", (0xad, 0x27, 0x23))}


def _old_colours(old_zip):
    """{name: (rgb, transparency %)} of the merged (KV_) parts as the file has them now."""
    xml = old_zip.read("GuiDocument.xml").decode("utf-8")
    out = {}
    for m in _VP_RE.finditer(xml):
        if m.group(1).startswith(PREFIX):
            f = re.search(r'<Property name="ShapeAppearance"[^>]*>\s*<[^>]*file="([^"]+)"', m.group(0))
            d = old_zip.read(f.group(1)) if f else b""
            if len(d) == 40:
                c, tr = struct.unpack("<I", d[8:12])[0], struct.unpack("<f", d[24:28])[0]
                out[m.group(1)] = (((c >> 24) & 255, (c >> 16) & 255, (c >> 8) & 255), int(round(tr * 100)))
    return out


def _file_colour(old_zip, doc, label, default):
    """Diffuse colour of the owner's object with that label, from the file's view data."""
    xml = old_zip.read("GuiDocument.xml").decode("utf-8")
    for o in doc.Objects:
        if o.Name.startswith(PREFIX) or not re.match(r"^%s\d*$" % re.escape(label), o.Label) \
                or o.TypeId not in ("Part::Feature", "PartDesign::Body"):
            continue
        m = re.search(r'<ViewProvider name="%s".*?</ViewProvider>' % re.escape(o.Name), xml, re.S)
        f = m and re.search(r'<Property name="ShapeAppearance"[^>]*>\s*<[^>]*file="([^"]+)"', m.group(0))
        if f:
            d = old_zip.read(f.group(1))
            if len(d) >= 12:
                c = struct.unpack("<I", d[8:12])[0]
                return (c >> 24) & 255, (c >> 16) & 255, (c >> 8) & 255
    return default


def _colour(o):
    v = getattr(o, "ViewColor", "")
    if not v:
        return (158, 158, 158), 0
    hexcol, tr = v.split(",")
    return tuple(int(hexcol[i:i + 2], 16) for i in (1, 3, 5)), int(tr)


def Part_global(o):
    s = o.Shape.copy()
    s.Placement = o.getGlobalPlacement()
    return s


def _part(doc, parent, label, visible=True):
    p = doc.addObject("App::Part", PREFIX + label.replace(" ", "_"))
    p.Label = label
    p.Visibility = visible
    if parent is not None:
        parent.addObject(p)
    return p


def _copy(doc, parent, src, visible=None, suffix=""):
    o = doc.addObject("Part::Feature", PREFIX + src.Name + suffix)
    o.Label = src.Label[4:] if src.Label.startswith("ref_") else src.Label
    o.Shape = src.Shape.copy()
    parent.addObject(o)
    o.Visibility = src.Visibility if visible is None else visible
    VIEW[o.Name] = _colour(src)
    return o


# ---------------------------------------------------------------- view data (GuiDocument.xml)

_VP_RE = re.compile(r'[ \t]*<ViewProvider name="([^"]+)".*?</ViewProvider>\n', re.S)
_FEATURE_REF = "KV_lid_hub"      # any Part::Feature entry this script's first (GUI) version wrote: used as the pattern


def _rgba(rgb):
    return (rgb[0] << 24) | (rgb[1] << 16) | (rgb[2] << 8) | 255


def _material(rgb, tr):
    """ShapeAppearance file, version 3: one material (ambient, diffuse, specular, emissive, shininess, transparency)."""
    return struct.pack("<I4I2f12x", 1, 0x555555FF, _rgba(rgb), 0x888888FF, 0x000000FF, 0.9, tr / 100.0)


def _set_bool(entry, prop, value):
    return re.sub(r'(<Property name="%s"[^>]*>\s*<Bool value=")[a-z]+' % prop, r"\g<1>" + ("true" if value else "false"), entry)


def merge_view(old_zip, objects, log, owners=None):
    """objects: [(name, TypeId, visible)] of the merged document, in order. owners: names of the objects that were in
    the file and stayed (an origin made here can get the name of one that was just removed: its old entry is not
    the owner's). Returns (xml, {file: bytes})."""
    owners = owners if owners is not None else {n for n, _, _ in objects if not n.startswith(PREFIX)}
    xml = old_zip.read("GuiDocument.xml").decode("utf-8")
    entries = {m.group(1): m.group(0) for m in _VP_RE.finditer(xml)}
    start = xml.index("<ViewProvider name=")
    start = xml.rfind("\n", 0, start) + 1
    end = xml.index("</ViewProviderData>")
    end = xml.rfind("\n", 0, end) + 1
    by_type = {}
    for name, tid, _ in objects:
        if name in entries and name in owners:
            by_type.setdefault(tid, entries[name])
    feature = entries.get(_FEATURE_REF) or by_type.get("Part::Feature")
    files, out, made = {}, [], 0
    for name, tid, visible in objects:
        if name in entries and name in owners:
            e = entries[name]                                   # the owner's object: kept as it is
        else:
            tpl = feature if tid == "Part::Feature" else by_type.get(tid) or entries.get(PREFIX + "Lid")
            if tpl is None:
                print("no view pattern for", name, tid, file=log)
                continue
            e = re.sub(r'<ViewProvider name="[^"]+"', '<ViewProvider name="%s"' % name, tpl, count=1)
            e = re.sub(r'treeRank="-?\d+"', 'treeRank="-1"', e, count=1)
            e = _set_bool(e, "Visibility", visible)
            rgb, tr = VIEW.get(name, ((158, 158, 158), 0))
            line = tuple(c // 2 for c in rgb)
            for f in sorted(set(re.findall(r'file="([^"]+)"', e))):
                nf = "%s_%s" % (re.sub(r"\d+$", "", f), name)
                if f.startswith("ShapeAppearance"):
                    files[nf] = _material(rgb, tr)
                elif f.startswith("LineColorArray"):
                    files[nf] = struct.pack("<II", 1, _rgba(line))
                else:
                    files[nf] = old_zip.read(f)
                e = e.replace('file="%s"' % f, 'file="%s"' % nf)
            if tid == "Part::Feature":
                e = re.sub(r'(<Property name="LineColor"[^>]*>\s*<PropertyColor value=")\d+', r"\g<1>%d" % _rgba(line), e)
                e = re.sub(r'(<Property name="LineMaterial"[^>]*>\s*<PropertyMaterial ambientColor="\d+" diffuseColor=")\d+',
                           r"\g<1>%d" % _rgba(line), e)
                e = re.sub(r'(<Property name="Transparency"[^>]*>\s*<Integer value=")\d+', r"\g<1>%d" % tr, e)
            made += 1
        out.append(e)
        for f in re.findall(r'file="([^"]+)"', e):
            if f not in files:
                files[f] = old_zip.read(f)
    xml = xml[:start] + "".join(out) + xml[end:]
    xml = re.sub(r'<ViewProviderData Count="\d+">', '<ViewProviderData Count="%d">' % len(out), xml, count=1)
    print("view data: %d entries (%d written new, %d of the old file dropped), %d colour files" % (
        len(out), made, len(entries) - (len(out) - made), len(files)), file=log)
    return xml, files


def _freecad_has_it_open():
    for pid in os.listdir("/proc"):
        if pid.isdigit():
            try:
                cmd = open("/proc/%s/cmdline" % pid, "rb").read().replace(b"\0", b" ").decode("utf-8", "replace")
            except OSError:
                continue
            if "kossel.FCStd" in cmd and "freecadcmd" not in cmd and "FreeCAD" in cmd:
                return True
    return False


def main(log):
    out = os.environ.get("KOSSEL_OUT")
    if not out and _freecad_has_it_open():
        raise RuntimeError("kossel.FCStd is open in FreeCAD: close it first (or set KOSSEL_OUT for a dry run)")
    stamp = hashlib.md5(open(KOSSEL, "rb").read()).hexdigest()
    old_zip = zipfile.ZipFile(KOSSEL)
    print("opening", KOSSEL, file=log)
    doc = App.openDocument(KOSSEL, True)
    src = App.openDocument(ENCLOSURE, True)
    cage_d = App.openDocument(CAGE_D, True)
    sources = [o for o in src.Objects if not o.Name.startswith(OLD_CAGE)] + list(cage_d.Objects)
    upper = App.openDocument(UPPER, True)
    hardware = App.openDocument(HARDWARE, True)
    before = len(doc.Objects)
    touched = {o.Name for o in doc.Objects if "Touched" in o.State and not o.Name.startswith(PREFIX)
               and not any(p.Name.startswith(PREFIX) for p in o.InListRecursive)}
    print("opened: %d objects" % before, file=log)

    old = [o.Name for o in doc.Objects if o.Name.startswith(PREFIX)]
    for n in old:
        if doc.getObject(n) is not None:
            doc.removeObject(n)
    for label in OWNER_REMOVE:
        for o in [x for x in doc.Objects if x.Label == label and not x.Name.startswith(PREFIX)]:
            tree = {o.Name} | {x.Name for x in o.OutListRecursive}
            outside = [x.Name for n in tree if n != o.Name for x in doc.getObject(n).InList if x.Name not in tree]
            # a SubShapeBinder that copied a face keeps its shape when its source goes (the owner's board mount)
            outside = [n for n in outside if doc.getObject(n).TypeId != "PartDesign::SubShapeBinder"]
            if outside:
                raise RuntimeError("%s: its members are used elsewhere (%s), not removed" % (label, outside[:3]))
            for n in tree:
                if doc.getObject(n) is not None:
                    doc.removeObject(n)
            old += sorted(tree)
            print("removed on the owner's request: %s (%d objects)" % (label, len(tree)), file=log)
    kept = len(doc.Objects)
    owners = {o.Name for o in doc.Objects}

    used = set()
    frame = _part(doc, None, "Frame Upper")
    for o in src.Objects:
        if o.TypeId == "Part::Feature" and o.Name.startswith(FRAME):
            _copy(doc, frame, o)
            used.add(o.Name)

    parts = {"Frame Upper": frame}
    for gname, label, parent in UPPER_GROUPS:
        p = _part(doc, parts.get(parent), label)
        parts[label] = p
        for o in upper.getObject(gname).Group:
            if o.TypeId == "Part::Feature":
                _copy(doc, p, o)
        print("  %-20s %d parts" % (label, len(p.Group)), file=log)

    sys.path.insert(0, HERE)
    from enclosure_geom import approved_prefixes, ACCENT_STLS
    approved = approved_prefixes()
    palette = {k: _file_colour(old_zip, doc, lab, dflt) for k, (lab, dflt) in COLOUR_REF.items()}
    print("colours: main #%02x%02x%02x, accent #%02x%02x%02x" % (palette["main"] + palette["accent"]), file=log)
    n_col = {"main": 0, "accent": 0}
    forced = set()
    enc = _part(doc, None, "Enclosure")
    for label, prefixes, visible in ENCLOSURE_FAMILIES:
        fam = _part(doc, enc, label, visible)
        for o in sources:
            if o.TypeId == "Part::Feature" and o.Name.startswith(prefixes) and o.Name not in used:
                c = _copy(doc, fam, o, visible)
                used.add(o.Name)
                if o.Document is cage_d and not o.Name.startswith("elec_"):
                    VIEW[c.Name] = (palette["main"], 0)        # base colour, unless the owner recolours it later
                    if any(o.Name == re.sub(r"_x\d+\.stl$", "", n) for n in ACCENT_STLS):
                        VIEW[c.Name] = (palette["accent"], 0)  # accent parts of the test-print table (SPEC 6a)
                        forced.add(c.Name)
                        n_col["accent"] += 1
                for pre, accent in approved.items():
                    if o.Name.startswith(pre):
                        key = "accent" if accent else "main"
                        VIEW[c.Name] = (palette[key], 0)
                        forced.add(c.Name)
                        n_col[key] += 1
        print("  %-20s %d parts" % (label, len(fam.Group)), file=log)

    print("  approved parts coloured: %(main)d main, %(accent)d accent" % n_col, file=log)
    hw = _part(doc, None, "Hardware")
    n_hw = n_skip = 0
    for g in hardware.Objects:
        if g.TypeId == "App::DocumentObjectGroup":
            sub = _part(doc, hw, g.Label)
            sub.Label = g.Label
            n_sub = 0
            for o in g.Group:
                _copy(doc, sub, o)
                n_hw += 1
                n_sub += 1
            if n_sub:
                sub.Label = re.sub(r"\(x\d+\)$", "(x%d)" % n_sub, g.Label)
            else:
                doc.removeObject(sub.Name)
    print("  %-20s %d parts in %d items" % ("Hardware", n_hw, len([x for x in hw.Group if x.TypeId == "App::Part"])), file=log)

    mounts = [o for o in doc.Objects if o.TypeId == "App::Part" and re.match(BED_MOUNT_RE, o.Label) and not o.Name.startswith(PREFIX)]
    for m in mounts:
        for o in upper.getObject("BedMount").Group:
            _copy(doc, m, o, suffix="_" + re.match(BED_MOUNT_RE, m.Label).group(1))
    print("  bed knob sets in: %s" % [m.Label for m in mounts], file=log)
    if len(mounts) != 3:
        raise RuntimeError("expected 3 'Corner Bed Mount' containers, found %d" % len(mounts))

    def _one(label, tid):
        m = [o for o in doc.Objects if o.Label == label and o.TypeId == tid and not o.Name.startswith(PREFIX)]
        return m[0] if len(m) == 1 else None
    mount = _one(FIX_MOUNT[0], "Part::Feature")
    if mount is not None and abs(mount.Shape.Volume - FIX_MOUNT[2]) < 5 and os.path.exists(V0):
        v0 = App.openDocument(V0, True)
        src = [o for o in v0.Objects if o.Label == FIX_MOUNT[1] and o.TypeId == "PartDesign::Body"]
        if len(src) == 1 and abs(src[0].Shape.Volume - FIX_MOUNT[3]) < 5:
            new = src[0].Shape.copy()
            new.Placement = src[0].getGlobalPlacement()
            inside = new.common(Part_global(mount)).Volume
            if abs(inside - FIX_MOUNT[3]) > 5:
                raise RuntimeError("bed mount: the backup's shape does not sit where %s is" % FIX_MOUNT[0])
            parent = mount.getGlobalPlacement().multiply(mount.Placement.inverse())
            new.Placement = parent.inverse().multiply(new.Placement)        # same place, geometry untouched
            mount.Shape = new
            mount.Label = "Bed Mount Outlet"
            print("  owner's fix: %s now has the cut-out (%.0f mm3)" % (FIX_MOUNT[0], mount.Shape.Volume), file=log)
        App.closeDocument(v0.Name)
    body = _one(FIX_COVERS[1], "PartDesign::Body")
    step = [x for x in body.Group if x.Label == FIX_COVERS[2]] if body is not None else []
    for label in FIX_COVERS[0]:
        cover = _one(label, "Part::Feature")
        if cover is None or not step or abs(cover.Shape.Volume - FIX_COVERS[3]) > 5 or abs(step[0].Shape.Volume - FIX_COVERS[4]) > 5:
            continue
        pl = cover.Placement
        cover.Shape = step[0].Shape.copy()
        cover.Placement = pl
        cover.Label = label.replace("Corner Cover Outlet", "Corner Cover")
        print("  owner's fix: %s is now the cover without the outlet (%.0f mm3)" % (cover.Label, cover.Shape.Volume), file=log)

    fan_parent = [o for o in doc.Objects if o.TypeId == "App::Part" and o.Label == FAN_PARENT and not o.Name.startswith(PREFIX)]
    if len(fan_parent) != 1 or not os.path.exists(FAN_STEP):
        raise RuntimeError("6020 fan: container '%s' found %d times, or %s is missing" % (FAN_PARENT, len(fan_parent), FAN_STEP))
    import Part
    solids = sorted(Part.read(FAN_STEP).Solids, key=lambda x: -x.Volume)
    local = fan_parent[0].getGlobalPlacement().inverse().multiply(FAN_PLACEMENT)
    for solid, name, rgb in zip(solids, ("housing", "impeller"), ((38, 50, 56), (55, 71, 79))):
        o = doc.addObject("Part::Feature", PREFIX + "fan_6020_" + name)
        o.Label = "6020 fan " + name
        o.Shape = solid.copy()
        o.Placement = local
        fan_parent[0].addObject(o)
        VIEW[o.Name] = (rgb, 0)
    print("  6020 fan (%d solids) in: %s" % (len(solids), fan_parent[0].Label), file=log)

    kept_col = 0
    for name, col in _old_colours(old_zip).items():
        if name in VIEW and name not in forced and VIEW[name] != col:
            VIEW[name] = col
            kept_col += 1
    print("  colours kept from the file (changed by the owner): %d" % kept_col, file=log)

    left = [o.Name for o in sources if o.TypeId == "Part::Feature" and o.Name not in used]
    print("not copied:", left, file=log)
    for o in doc.Objects:                 # no recompute: the owner's objects stay exactly as saved
        if "Touched" in o.State and o.Name not in touched:
            o.purgeTouched()              # new parts and their origins
    added = len(doc.Objects) - kept
    print("removed %d old, kept %d (of %d), added %d" % (len(old), kept, before, added), file=log)
    tmp = os.path.join(CAD, "build", "kossel_merge_tmp.FCStd")
    # origins of the containers made here: hidden, as FreeCAD makes them (a headless one comes out visible)
    for o in doc.Objects:
        if o.TypeId == "App::Origin" and any(p.Name.startswith(PREFIX) for p in o.InList):
            o.Visibility = False
    objects = [(o.Name, o.TypeId, bool(getattr(o, "Visibility", True))) for o in doc.Objects]
    if doc.License == "All rights reserved":            # FreeCAD's default, never chosen: say what README says
        doc.License = "Mixed: the project's own parts MIT, third-party models under their own licences; the file as a whole is for non-commercial use (see README)"
        doc.LicenseURL = "https://github.com/kyuucr/Kossel-Canopy#licence-and-credits"
    doc.saveAs(tmp)
    xml, files = merge_view(old_zip, objects, log, owners)
    final = tmp + ".zip"
    with zipfile.ZipFile(tmp) as zin, zipfile.ZipFile(final, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename == "Document.xml":             # saveAs named the document after the temporary file
                zout.writestr(item, zin.read(item.filename).replace(b'<String value="kossel_merge_tmp"/>', b'<String value="kossel"/>', 1))
            elif item.filename != "GuiDocument.xml":
                zout.writestr(item, zin.read(item.filename))
        zout.writestr("GuiDocument.xml", xml)
        for f, data in files.items():
            zout.writestr(f, data)
        for extra in ("thumbnails/Thumbnail.png",):
            if extra in old_zip.namelist() and extra not in zin.namelist():
                zout.writestr(extra, old_zip.read(extra))
    old_zip.close()
    os.remove(tmp)
    if out:
        shutil.move(final, out)
    else:
        if hashlib.md5(open(KOSSEL, "rb").read()).hexdigest() != stamp:
            raise RuntimeError("kossel.FCStd changed while merging: nothing written, result left at " + final)
        bdir = os.path.join(os.path.dirname(CAD), "archive", "cad_backups")
        os.makedirs(bdir, exist_ok=True)
        backup = os.path.join(bdir, "kossel_before_merge_%s.FCStd" % time.strftime("%Y-%m-%d_%H%M%S"))
        shutil.copy2(KOSSEL, backup)
        print("backup", backup, file=log)
        os.replace(final, KOSSEL)
    print("saved", out or KOSSEL, file=log)


if not os.environ.get("ASSEMBLE_NO_MAIN"):
    with open(LOG, "w", buffering=1) as _log:
        try:
            main(_log)
            print("done OK", file=_log)
        except Exception:
            traceback.print_exc(file=_log)
            print("done FAILED", file=_log)
