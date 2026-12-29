# Kossel Canopy

![The printer in CAD](docs/kossel-canopy.png)

A **fabric enclosure conversion** for the **Anycubic Kossel Linear Plus** delta printer, running Klipper.
The walls are the fabric of an ordinary printer enclosure tent, stretched round three of its poles and
clamped between printed strips, under a printed lid with a fold-up door. Closed, the chamber is warmed by
the heated bed alone and ABS prints in it.

The conversion keeps the Kossel's 2020 frame, motors, linear rails and 680 mm towers, and adds:

- a closed bottom section (corner blocks with covers, skirts, panels, electronics bay),
- the fabric enclosure: three corner pillars, a printed lid in six sectors and a magnetic fold-up door,
- an electronics cage on the lid (Raspberry Pi, touch screen, spool mount),
- a Dragon effector with a direct-drive extruder, a toolboard on an RS-232 umbilical and an eddy-current probe,
- a tilt-adjustable heated bed,
- Klipper.

Every printed part fits a 195 × 235 mm bed. There are no acrylic or aluminium panels to cut and nothing
to sew: the fabric is cut with scissors and held by screws.

The idea of an enclosed delta came from the **Doron Velta R2**. This is its own design, not a remix.

**Status:** built and printing. All parts in `STLs/` have been test-printed and fitted on the one
machine this was designed for. Treat it as a build log of that machine, not as a kit: check the
dimensions against your own printer before printing a full set.

## Photos

<table>
  <tr>
    <td align="center" valign="top" width="33%"><img src="docs/gallery/front_door_closed.jpg" width="260" alt="Front of the printer with the door closed"><br>The door, closed: fabric held by printed strips, magnets down both edges</td>
    <td align="center" valign="top" width="33%"><img src="docs/gallery/chamber_inside.jpg" width="260" alt="Inside the chamber with the door open"><br>Inside the chamber</td>
    <td align="center" valign="top" width="33%"><img src="docs/gallery/toolhead.jpg" width="260" alt="The toolhead"><br>Toolhead: Dragon effector, extruder, toolboard, umbilical</td>
  </tr>
  <tr>
    <td align="center" valign="top" width="33%"><img src="docs/gallery/side_wall_and_cable_run.jpg" width="260" alt="Side wall and the cable run on the back pillar"><br>Side wall, cut from the tent's right side with its Velcro window; cables clipped to the back pillar</td>
    <td align="center" valign="top" width="33%"><img src="docs/gallery/touch_screen.jpg" width="260" alt="The touch screen in the cage front"><br>Touch screen in the cage front</td>
    <td align="center" valign="top" width="33%"><img src="docs/gallery/cage_deck_from_above.jpg" width="260" alt="The cage deck from above"><br>Cage deck, where the umbilical goes down through the lid</td>
  </tr>
</table>

## What is in this repository

| Path | Contents |
|---|---|
| [`docs/SPEC.md`](docs/SPEC.md) | The design document and its provenance record: requirements, measurements, every part with its reasoning and the decisions behind it, hardware list (§5.15), test-print checklist (§6a), third-party credits (§8a), open questions (§9) |
| [`docs/BOM.md`](docs/BOM.md) | Bill of materials: printed parts with quantities, screws and inserts, enclosure materials, electronics, wiring parts |
| [`docs/wiring.md`](docs/wiring.md) | Power and signal wiring |
| [`docs/CHANGELOG.md`](docs/CHANGELOG.md) | History of the design document |
| `STLs/` | The printable parts, one folder per section: `Bottom_Panel`, `Bottom_Skirt`, `Bottom_Bay`, `Effector`, `Enclosure`, `Top_Cage`. A name starting with `[a]_` is printed in the accent colour, `_xN` is the quantity |
| `CAD/scripts/` | Python scripts that generate the enclosure, cage and toolhead parts and merge them into the main FreeCAD model |
| `kossel.FCStd` ([release download](https://github.com/kyuucr/Kossel-Canopy/releases/latest)) | FreeCAD model of the whole printer: frame, motion, toolhead, enclosure and fasteners. Too large to track in git: it is attached to each release as a zip and belongs in `CAD/` |
| [`AGENTS.md`](AGENTS.md) | Working rules for AI coding agents and for running the scripts |

## Printing

- **File names:** `_xN` at the end is the quantity to print. A `[a]_` prefix marks parts meant for the
  accent colour. Left and right parts are named explicitly.
- **Material and settings used:** ABS, 0.4 mm nozzle, 0.2 mm layers. The parts are oriented for printing
  and designed without overhangs beyond 45°, so no supports are needed.
- **Heat-set inserts:** M3 × 5 × 4 (Ø4.4 holes); three M5 ones for the feet.
- **Test prints first:** `STLs/Top_Cage/tft_fit_test_x1.stl` checks the touch screen's hole pattern and
  window before you print the cage front, and `spool_mount_thread_test_x1.stl` checks that your spool holder
  screws into the spool mount's thread. SPEC §6a lists what to check on each part and in which order.
- **Hardware and things to buy:** [`docs/BOM.md`](docs/BOM.md).

## Settings on this machine

For orientation only; they belong to this printer and its calibration (details in SPEC §3).

- **Slicer bed:** Ø218 mm, printable height 250 mm, with one excluded area at the back where the probe board
  would meet a bed knob on the first layers.
- **Calibration:** delta calibration by nozzle tap, refined with Klipper's `calibrate_size` test object.
  Distances on a reprint came out within 0.1 mm over 74 mm.
- **Chamber:** no chamber heater. With the door closed and the bed at 100–110 °C, the chamber settles about
  25 °C above the room: 45 °C after a 30-minute soak at 100 °C, 54 °C at most in a longer one at 110 °C.
  ABS parts printed after such a soak came out without visible defects. The electronics sit outside the
  chamber, in the cage on the lid and in the bottom bay, which stays near room temperature.
- **Speeds tried:** 180 mm/s at 3000 mm/s² with input shaping.

## The CAD

- Download `kossel.FCStd` from the [latest release](https://github.com/kyuucr/Kossel-Canopy/releases/latest) (it is in the CAD zip), put it in `CAD/` and open it in **FreeCAD 1.1 or newer** (the files use the 1.x format; do not open them in 0.21).
  The **Fasteners workbench** is needed for the screws and nuts.
- The bottom section was modelled by hand (PartDesign bodies). The enclosure, cage and toolhead parts are
  generated by the scripts in `CAD/scripts/` and merged in as plain solids named `KV_*`.
- `CAD/scripts/kossel_colors.FCMacro` changes the main and accent colour of the printed parts.
- **The scripts cannot be rerun from this repository alone.** Some read third-party models that are not
  redistributed here (vendor STEP files, the extruder, the toolboard); see SPEC §8a for the list and where
  they come from. The parameters and checks in the scripts are still the best record of how each part was
  derived. How to run them is in [AGENTS.md](AGENTS.md).

## Licence and credits

The original work here (scripts, documents, and the parts designed for this project) is under the
**MIT licence**, see [LICENSE](LICENSE). Third-party work keeps its own licence:

- **Effector and adaptor** (`STLs/Effector/[a]_dragon_effector.stl` and `STLs/Effector/adaptor_simple_x1.stl`,
  and the same models inside `CAD/kossel.FCStd`): the effector is a remix of the
  [Dragon full-body effector](https://www.thingiverse.com/thing:4969959), and the adaptor is redrawn after that design's adaptor. The
  original allows remixes under **CC BY-NC-SA** (Attribution-NonCommercial-ShareAlike), so these two files
  are shared under that licence: credit the original author, no commercial use, same licence for further
  remixes. The other files in `STLs/Effector/` (Eddy mounts, toolboard mounts) are this project's own parts
  and fall under the MIT licence.
- **Bed-levelling knob** (in `kossel.FCStd`): the
  [simple tiny M3 bed levelling knob](https://www.printables.com/model/773097-simple-tiny-m3-bed-levelling-knob) on Printables.
- **Doron Velta:** the inspiration for this build. No Doron Velta parts or CAD are used here.
  [Doron Velta on GitHub](https://github.com/rogerlz/Doron-Velta)
- Beacon, FLY Eddy, FLY SHT36, TZ hotend, ProtoXtruder, HGX-Lite and the other vendor and community models
  belong to their authors. The full list of third-party models is in [SPEC §8a](docs/SPEC.md).
- **The CAD file as a whole is for non-commercial use.** `kossel.FCStd` contains several models that their
  authors share under CC BY-NC-SA or for personal use only (the effector, hotend, extruder, MMU hub, bed
  knob and others in that list), so the assembly cannot be used commercially, whatever the licence of the
  project's own parts in it.
