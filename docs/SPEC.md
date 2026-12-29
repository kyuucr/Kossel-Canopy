# SPEC: Kossel Canopy

> **Status: v0.68 (2026-12-28). The printer is built and printing.** Every printed part in `STLs/` has been test-printed and fitted on the machine (§6a). What is still open is in §7 and §9.
>
> **What this document is.** Two things in one: the **specification** of the conversion (requirements, measurements, every part and why it is the way it is) and its **provenance** (who decided what and when, what was measured on the real machine, which approaches were tried and dropped). Dated notes such as "(owner, 2026-12-18)" are part of that record and are kept even where the design has since moved on; where a note describes an earlier state, it says so. Abandoned drafts are only summarised. Pictures in `docs/images/` show the design at the date in their caption.
>
> **Paths that are not in the repository.** Anything under `archive/` or `reference/`, and `CAD/review/`, `CAD/build/`, `CAD/effector/`, is on the owner's disk only (§8). Such a path here records where a measurement, model or backup is kept; third-party parts are linked from §8a and the BOM.
>
> **History:** see [CHANGELOG.md](CHANGELOG.md).

## 1. Goal

Convert an Anycubic Kossel Linear Plus into an enclosed delta, inspired by the
**Doron Velta R2**, without losing the features it already had. When this document was started
(2026-12-03) the bottom section, bed and effector were built and the printer was running Klipper; the
enclosure, the upper half of the printer, the electronics layout and the toolhead upgrade were designed
and built during December 2026 and are described here.

**Relation to the Doron Velta (owner, 2026-12-28).** This is its own design, not a remix. The Doron Velta gave the idea of an enclosed delta and the project its working name; no design decision here was taken from its design, and none of its parts or CAD are used or redistributed. Until this date this paragraph read "in the spirit of the Doron Velta R2" and the README "in the style of"; both were reworded to "inspired by" because the old wording suggested a remix. The Doron Velta files in `reference/` were looked at early on and are not part of the release.

**Name (owner, 2026-12-28).** The project is called **Kossel Canopy**: a canopy is a fabric cover on poles, which is what this enclosure is. Its working name until this date was "Kossel Velta", dropped because it suggested a port of the Doron Velta. The `KV_` prefix of the merged objects in `kossel.FCStd` comes from the old name and stays as an internal tag. The fabric enclosure is the point of the project; the repository description is "Fabric enclosure conversion for the Anycubic Kossel Linear Plus delta printer (Klipper)".

## 2. Requirements

### Hard requirements
| ID | Requirement |
|---|---|
| R1 | Every printed part fits **Neptune 3 (Switchwire build): 195 × 235 mm** without splitting, or fits the Kossel itself (Orca bed Ø230). Use 220 × 235 (post cut off) only as a last resort. |
| R2 | **No purchased sheet panels that need cutting, and no sewing.** That covers cutting by hand and shop cutting. Walls are printed or fabric. Small PC scraps left from the Switchwire build may be used for small parts (windows, covers). |
| R3 | Keep the **3-point bed mount**: 3 screws, knobs and silicone standoffs, used with `SCREWS_TILT_ADJUST`. |
| R4 | Keep the **optical top endstops** and the flagged carriages (`archive/STLs/Extras/Opticalcarriagexyz.stl` ×3, `Anycubic_Optical_PCBMount.stl`). |
| R5 | Keep the printed bottom section unless a change is clearly worth reprinting. |
| R6 | The enclosure must clear the bed (larger than the frame triangle) **and keep the PEI handling tab**. |
| R7 | Walls must clear the effector wherever it prints (OrcaSlicer Ø230). `print_radius` 142 exists only for screw probing toward the towers; it must not hit anything there. (As written at the start; `print_radius` is 109 since 2026-12-26, §3.) |
| R8 | **Spool outside** the enclosure. *(Soft)* Leave mount points wherever possible for add-ons outside the enclosure: webcam, extra spool holder, a [Pico MMU](https://github.com/lhndo/LH-Stinger/wiki/Pico-MMU). |
| R9 | Release files follow Voron conventions (§8). |

### Goals
| ID | Goal |
|---|---|
| G1 | Chamber **as warm as possible without a chamber heater**. The expectation was ~30–40 °C; **measured: about 25 °C above the starting temperature** with the bed at 110 °C, which was 54 °C from a 28 °C start and 47 °C from 23 °C (2026-12-27, §5.12). |
| G2 | Electronics easy to service without making the printer top-heavy. **Decided:** Pi 4, G2T and TFT in the cage on the lid; PSU and TriGorilla stay in the bottom bay (§6). |
| G3 | 200 mm/s and 3000 mm/s² printing, input shaping from the SHT36 accelerometer, corner-speed tuning. (Input shaping set 2026-12-25, §3.) |
| G4 | Toolhead: FLY SHT36 + FLY Eddy. Raspberry Pi 4 + FLY-G2T, linked over XT30 (2+2) using RS-232. FLY-TFT V2 replaces the RepRapDiscount Smart Controller. |

### Fixed decisions
- **Towers stay 680 mm.** Klipper limits can be adjusted later.
- The FLY-TFT goes wherever gives the least wiring, i.e. next to the Pi (§6).

## 3. As-built state

### Printed and running
- Whole bottom section from `CAD/kossel.FCStd`: corners, bed mounts and knobs, covers, electronics bay, skirt, IEC inlet. The front LCD and its enclosure came off when the FLY-TFT moved to the cage.
- Bed stack: **non-stock** 24 V DC aluminium bed with three wings carrying six screw points (two per wing). The previous owner upgraded it from the stock Ø230 bed; the model is unknown (see `reference/original kossel.jpg`). Owner, 2026-12-28: Ø265 mm aluminium plate with a PCB heater underneath and three ears for the mounting points; it came with a sticker with the Anycubic logo on top (in the photo the sticker is smaller than the plate, so probably the stock bed's sticker moved over). Web search the same day: the closest match is the generic "MK3 aluminium round delta heatbed, Ø265 mm, 3 mm, 12/24 V" (Shenzhen Lankeda among its sellers; one listing says "with the ears", 4 Ω and about 120 W on the 24 V pads, against the 5.1 Ω and 113 W measured here at the cable ends). Not confirmed: no listing found shows the ears' two-hole pattern, and none has an Anycubic sticker. The owner added the magnetic base and the PEI sheet, both Ø265, bought as https://www.aliexpress.us/item/3256812110111957.html in the 265 mm size (owner, 2026-12-28; many similar listings exist). From the listing's text, pasted by the owner: IdeaFormer double-sided spring-steel sheet, PET on one side and PEI on the other, round, sold in Ø220/240/265/270/309 for Rostock, Delta, Kossel and Flsun printers, with or without the magnetic base. The listing says not to heat the bed above 80 °C; this machine runs it at 100–110 °C for ABS, so the magnet's hold stays on the watch list (§7, heat-soak follow-ups). Owner, 2026-12-28: the limit was missed when buying; the sheet still holds after the soak tests and the ABS prints, but a loss over long use cannot be ruled out. A wider search the same day for the bed's model, on the owner's hunch that it was an Anycubic or community upgrade sold with its mount (stock Kossel beds are Ø217.5–240 and held by clips; the Anycubic Predator's bed has three wings like this one but is Ø380), found nothing that matches: still unknown. The owner then asked the previous owner (2026-12-28), who confirmed the bed was an upgrade but does not remember its model name. Closed as unknown unless the heater's silk screen is seen when the bed next comes off. Also the owner, same day: recalls an Anycubic logo in the heater PCB's silk screen, which would point to an Anycubic part and not the generic one; not checked, because the underside is covered by the foam and aluminium-sheet lining the owner added. The only photo from before the conversion is `reference/original kossel.jpg`: it shows two screw holes in each ear and cork under the plate. Measured 5.1 Ω at the cable ends on its 24 V input (owner, 2026-12-14): about 4.7 A, 113 W. Magnetic sheet 2.0 mm thick and IdeaFormer PEI sheet 1.0 mm thick, both Ø265 (measured by the owner, 2026-12-28; the print surface is 3.0 mm above the aluminium bed, global z 81.13 in the CAD. Until that day the CAD had 0.2 and 0.4 mm, and the enclosure scripts still carry the old bed top, `bed_top_z` 78.7, in `enclosure_geom.py`: their clearances above the bed are 2.4 mm generous, none of them tight. The CAD's `PEI Sheet Cut`, a version of the sheet with the tab cut back to clear a smaller enclosure, was removed by the owner: the enclosure clears the full tab). The sheet (earlier written here as "Flsun V400 size", which was wrong: that printer's sheet is the Ø309 one in the same listing). The `bed ref` image plane traces its tab.
- Effector: Dragon full-body effector (it takes a V6-style heatsink mount with four screw points), a clone TZ V6 hotend (owner, 2026-12-28; earlier written here as "TZ V2", the name of the model in the CAD), ProtoXtruder v2 (direct drive), FlowSupport duct, FLY Eddy coil board on its printed mount, rotated 180° from the effector model (coil towards the nozzle; offsets in §5.2).
- Optical endstops and carriages (`archive/STLs/Extras/Extras.3mf`). The endstops are an upgrade from the stock mechanical switches: generic clones bought on AliExpress as "RepRap optical endstop / limit", not the RepRap OptoEndstop 2.1 board, which looks different (owner, 2026-12-28). The carriage is `Opticalcarriagexyz.stl` (48 × 40 × 13, endstop flag built in) on the MGN12H block.
- Linear rails: MGN12 × 475 with MGN12H blocks (owner, 2026-12-06). The rail's top end is 45 mm below the top of the top frame, so it runs z 160–635.

- **Enclosure (assembled 2026-12-18):** pillar sockets and pipes, floor ledge, lid, fabric walls with clamp strips, folding fabric door (§5.4–5.9).
- **Cage on the lid (assembled 2026-12-21):** cage D with the FLY-TFT in its hood, Pi tray, lid-hub guide with TPU seal, spool mount (§5.7).
- **Toolhead (2026-12-24/25):** simplified adaptor; FLY SHT36 Max V3 toolboard, now on the back mount (the front mount was fitted first; both are approved, §5.14).
- **Rail stoppers removed (owner, 2026-12-26):** the stopper on the last screw hole at the bottom of each rail was hit during wide probing moves. Without it the carriage stops on the rail's mounting block, 18 mm lower.

### Electronics as installed (2026-12-18 to 2026-12-25)

| Item | As installed |
|---|---|
| Host | **Raspberry Pi 4 Model B** (8 GB) in the cage, Debian 13, Klipper v0.14.0. It replaced the Pi Zero 2 W on 2026-12-18; the old configuration was restored from a backup |
| Main board | TriGorilla in the bottom bay, now on **USB** (its CP2102 bridge) at 250000 baud: towers, bed heater, endstops |
| Toolboard | **FLY SHT36 Max V3** on the toolhead, linked by **RS-232** through the FLY-G2T HAT on the Pi (`/dev/ttyAMA0` @ 250000; the Pi's Bluetooth is off to free that UART). It drives the extruder (TMC2209, 0.6 A), the hotend heater and thermistor, the part and hotend fans, and two filament switches (extruder and toolhead) |
| Probe | **Eddy current**: the FLY Eddy coil on the SHT36 Max's onboard LDC1612 (I2C address 43, 40 MHz). Used by **tap** (nozzle contact, threshold 25000), which is the trusted method here; scanned meshes were off by up to 0.12 mm from the floating effector's tilt (2026-12-26) |
| Accelerometer | LIS2DW on the SHT36 (`axes_map: z, y, -x`) |
| Display | **FLY-TFT V2** in the cage hood, on the G2T's ribbon, running KlipperScreen (capacitive touch) |
| Fan | The G2T's onboard 5 V fan as `temperature_fan host_fan` on the Pi's GPIO12 |
| Camera | IMX219 CSI camera on the Pi (Crowsnest), inside the enclosure |
| Removed | RepRapDiscount Smart Controller and its front enclosure; the Pi Zero 2 W |
| Chamber sensor | 100k NTC, the original Kossel hotend thermistor on its long cable (swapped in 2026-12-27; the heat soak of §5.12 was measured with the Neptune 3 thermistor that is now in the bay), on the TriGorilla's first thermistor input, free since the hotend moved to the toolboard (`P_DDEX_SENSOR`, PK5), as `[temperature_sensor enclosure]`, `Generic 3950` (owner, 2026-12-26). The cable comes up the back tower (C); the sensor stands about 40 mm into the chamber, pointing away from the bed centre so it stays clear of the effector arms (owner, 2026-12-27) |
| Bay sensor | 100k NTC from the owner's Neptune 3 (97 kΩ measured), in the air near the TriGorilla in the bottom bay, as `[temperature_sensor bay]`, `Generic 3950`, on the A15 socket (the pinout table's T1). The fourth socket (silk T3, A12) has no pull-up on this board and cannot read a thermistor (found 2026-12-27) |
| Board temperatures | Pi 4: `temperature_sensor Raspberry Pi` (also drives the cage fan). SHT36: `temperature_sensor SHT36`, the RP2040's internal sensor (added 2026-12-27). The TriGorilla has no temperature sensor of its own; the bay sensor sits next to it |
| Not fitted | The Pico MMU (R8) |

Mainsail is served from another machine on the owner's network, not from the Pi. Wiring is in [wiring.md](wiring.md).

### Klipper values now (read-only from Moonraker, 2026-12-27)

| Setting | Value |
|---|---|
| Arm length | A 266.13, B 265.45, C 269.76: effective values from the enhanced calibration of 2026-12-27 (note below). The arms themselves are 267 |
| Delta radius | 142.07 (enhanced calibration, 2026-12-27; 142.09 from the tap calibration of 2026-12-26) |
| `print_radius` | **109** (since the rail stoppers came off, 2026-12-26; before: 142.24, so the bed screws could be probed) |
| Tower angles | A 210.61°, B 330.09°, C 90.00° |
| position_endstop | A 291.91, B 293.87, C 290.98 |
| Limits | max_velocity 500, max_accel 4200, square_corner_velocity 5 |
| Input shaper | EI on both axes: X 47.8 Hz, Y 59.6 Hz (measured with the board on the back mount, 2026-12-25; raw data in `archive/resonance_data/`) |
| `delta_calibrate` | radius 85, by tap |
| Bed levelling | `screws_tilt_adjust` on the three bed screws (CCW-M3), probed without contact |
| Bed mesh | none in use: `PRINT_START` taps the bed centre for Z. A `bed_mesh` section (radius 80) exists for tests |
| Z reference | Three nozzle taps at the bed centre in `PRINT_START`, after the bed is hot and after any soak, applied with `SET_KINEMATIC_POSITION`. Needed: the tapped height moves by about 0.3 mm between conditions (§5.12) |
| Heat soak | `HEATSOAK BED=<°C> DURATION=<s> [INTERVAL=<s>]`: toolhead at the centre at Z 10, part fan 100 % once the bed is at temperature, progress with bed and enclosure temperature on the console; the bed stays on afterwards. In a print: `PRINT_START BED=… SOAK=<s>`. For ABS: `SOAK=900` (§5.12) |
| Extruder | rotation_distance 53.617, pressure advance 0.02, firmware retraction 0.4 mm |
| Bed heater | max 115 °C, 113 W (§6); holds 110 °C at about 90 % power in the closed enclosure (§5.12). `verify_heater` `check_gain_time` 180 s, for the slow last degrees |

**Delta calibration cold against a hot bed (owner's runs, 2026-12-27; read from the console history).** Both by `DELTA_CALIBRATE METHOD=tap SAMPLES=3 SAMPLES_RESULT=median SAMPLES_TOLERANCE=0.05 SAMPLES_TOLERANCE_RETRIES=5`, eight minutes apart, after the printer had been on its side and the bed knobs readjusted. One pair of runs, so an indication only.

| | Bed cold (10:30) | Bed at 65 °C (10:38) | Hot − cold |
|---|---|---|---|
| Delta radius | 142.032 | 142.079 | +0.047 |
| Endstop A / B / C | 291.720 / 293.587 / 291.696 | 291.629 / 293.541 / 291.634 | −0.092 / −0.046 / −0.062 |
| Angle A / B | 210.442° / 330.451° | 210.373° / 330.472° | −0.069° / +0.021° |

- *(Corrected 2026-12-27, later the same day.)* `DELTA_CALIBRATE` only proposes values; they take effect after `SAVE_CONFIG` and the restart (checked in Klipper's `delta_calibrate.py`, and seen on the printer: a centre tap after an unsaved calibration read the same as before it). So both runs were tapped with the values of 2026-12-26 active. Hot minus cold at the seven points: +0.065 (centre), +0.079, +0.116, +0.082, +0.059, +0.047, +0.074 mm. The warm bed is met about 0.075 mm higher everywhere, and its shape changes by −0.02 to +0.05 mm relative to the centre. The first version of this note read the hot taps as if the cold result were active and gave a tilt of 0.13 mm, which was wrong.
- The difference between a cold and a 65 °C calibration is therefore small (endstops −0.09 / −0.05 / −0.06, delta radius +0.05); calibrating with the bed at printing temperature is tidy but not essential. Klipper's guide does not ask for it.
- Against the calibration of 2026-12-26 the hot run differs by −0.009 in delta radius and under 0.07° in the angles: the frame geometry did not move. The endstop differences (up to 0.14) follow from the knob adjustment.
- The hot result was the basis for the enhanced calibration below.

**Enhanced delta calibration (owner, 2026-12-27; saved).** Klipper's `calibrate_size.stl` (Ø140, pillars 65 apart), printed unscaled and unrotated in PLA at 40 mm/s on the 65 °C bed straight after the hot calibration above, measured by the owner with calipers on the PEI sheet, entered with `DELTA_ANALYZE` and solved with `CALIBRATE=extended`.

| Measured (mm), counterclockwise from A | Values |
|---|---|
| Centre to A, far C, B, far A, C, far B | 74.10, 74.40, 74.00, 73.93, 73.92, 73.72 |
| A–far C, far C–B, B–far A, far A–C, C–far B, far B–A | 73.87, 74.15, 74.10, 73.84, 73.94, 74.29 |
| Centre pillar width along A, B, C | 8.92, 9.01, 8.91 |
| Outer pillar widths A, far C, B, far A, C, far B | 8.86, 9.08, 8.89, 9.15, 9.01, 9.05 |

| | Before (hot tap calibration) | Saved |
|---|---|---|
| Arm length A / B / C | 267 / 267 / 267 | 266.378 / 265.778 / 270.051 |
| Delta radius | 142.079 | 142.237 |
| Angle A / B | 210.373° / 330.472° | 210.599° / 330.075° |
| Endstop A / B / C | 291.629 / 293.541 / 291.634 | 291.964 / 293.874 / 291.015 |

- **Fit, recomputed from the stored motor positions:** error of the twelve distances 0.22 mm RMS (worst 0.49) before, 0.06 mm RMS (worst 0.14) with the saved values. The seven tap heights were matched within 0.003 mm before and are matched within −0.05 to +0.04 mm now: Klipper trades some first-layer flatness at r 80 for the XY accuracy.
- **The arm lengths are effective values.** The arms do not differ by 4 mm; the fit puts every per-tower error (a leaning tower, joint offsets) into that tower's arm length.
- The mean distance was 65.04 before, so the overall scale was already within 0.06 %; the correction is in the shape (individual distances were 64.69 to 65.49).
- **Verified by a second print (owner, 2026-12-27):** the same object printed again with the saved values measures 73.9 to 74.1 mm over the pillars (first print: 73.72 to 74.40); pillar widths 8.88 to 9.05 mm. The spread fell from 0.68 to 0.2 mm, which is about ±0.15 % on 65 mm.
- **First layer of that print (owner):** slightly more gaps (nozzle higher or bed lower) in a band around C, from a third of the way towards far A to two thirds of the way towards far B, and similarly on the far C side; small compared with the rest. Not explained by the geometry (that calibration matched the tapped heights at C and far C). The suspicion that the bed went on moving after the calibration (made about eight minutes after it reached 65 °C) was tested the same day and **not confirmed**: after a 20-minute soak with the door open, the seven tapped heights were a uniform 0.02 mm higher and otherwise within ±0.013 mm of the eight-minute ones. The cause of the gaps is open; they were small.
- **Refreshed after that soak and saved (owner, 2026-12-27):** tap `DELTA_CALIBRATE` with the distance data kept: arms 266.125 / 265.451 / 269.762, delta radius 142.068, angles 210.606° / 330.090°, endstops 291.911 / 293.868 / 290.980. The distances fit as before (0.063 mm RMS); arms and radius shrank together, which only re-centres the heights. Left over at the tap points: about +0.03 mm at C and far C, −0.05 mm at B and far B. These are the values in the table.
- **Seen on a full-width first layer (owner, 2026-12-27):** a single-layer disc Ø190 in PLA came out even except for two patches on the B to far B line (towards tower B, and opposite it), where the lines lay as separate threads with gaps: the nozzle is too far from the bed there, as the leftover above predicts. A blemish near tower A is put down to a dirtied sheet. Left as it is: parts up to about 120 mm across stay in the even area. Remedies if wanted: about −0.03 mm of Z offset, or a tap bed mesh.

**Calibration after an ABS heat soak (owner's run, 2026-12-27; not saved).** `HEATSOAK BED=100 DURATION=1800` with the door closed (enclosure 45.4 °C at the end, nozzle off at about 60 °C), then the same tap `DELTA_CALIBRATE`. Heights are where the nozzle met the bed, with the saved (65 °C, door open) values active.

| Point | 65 °C, door open | 100 °C soak | Soak, relative to its centre |
|---|---|---|---|
| Centre | +0.012 | −0.264 | 0 |
| C | +0.032 | −0.194 | +0.070 |
| far B | −0.045 | −0.215 | +0.049 |
| A | +0.011 | −0.193 | +0.071 |
| far C | +0.027 | −0.229 | +0.035 |
| B | −0.051 | −0.337 | −0.073 |
| far A | +0.014 | −0.260 | +0.004 |

- **Height:** the bed is met about 0.25 mm lower everywhere (0.28 at the centre), as in the earlier soaks (§5.12). `PRINT_START` removes this with its centre tap.
- **Tilt:** what the centre tap leaves is a slope of about 0.08 mm per 100 mm, low towards B and high towards A and C: ±0.07 mm at the tap circle, against ±0.05 with the bed at 65 °C and in a different pattern.
- **Proposed values (not saved):** arms 266.863 / 265.696 / 270.322, delta radius 142.369, angles 210.666° / 330.149°, endstops 292.052 / 294.291 / 291.220. With them the seven heights fit within −0.05 to +0.03 mm again.
- So one saved calibration does not serve both materials equally for wide parts. An unsaved `DELTA_CALIBRATE` cannot correct this for one print, because its result is not applied until it is saved. A calibration step tried in `PRINT_START` on this assumption (2026-12-27) did nothing and was taken out again. What Klipper offers for a per-print correction is a bed mesh (by tap); not set up. The XY scale in a hot chamber is not known: the distance data are from the PLA print.

The studies in §5 were made with the values at the start (below) and with a printing radius of 115 (OrcaSlicer bed Ø230). With `print_radius` 109 Klipper now refuses moves beyond r 109, so every clearance in §5 has 6 mm more margin than stated. The slicer bed is Ø218 with a printable height of 250 mm and one exclusion area at the back (owner, 2026-12-27).

**Print area on the first layers (2026-12-27; `CAD/scripts/print_area_study.py`).** Nozzle positions, from the CAD and the Klipper values above; not measured on the printer except where noted. **Rerun 2026-12-28 with the measured bed stack:** the owner measured the magnetic sheet at 2.0 mm and the PEI sheet at 1.0 mm (the CAD had 0.2 and 0.4, corrected by the owner the same day), so the print surface is 2.4 mm higher than in the first run. The obstacles do not move, so every height limit below comes 2.4 mm lower and the limits at bed level are a little wider; the figures of the first run are given in brackets. The shape of the notch in X and Y, and with it the slicer's exclusion area, is unchanged.

![Print area on the first layers](images/print-area-first-layers.png)

- **Back notch (tower C), below Z 3.4 (first run: 5.8):** the Eddy board's connector tab meets the back bed knob. Nozzle limit Y 90 within X ±12, Y 98 for X ±12 to ±27, none beyond X ±27 (CAD figures plus 3 mm for the ribbon cable; the owner saw the connector getting close at Y 90, 2026-12-25). Above the knob the next obstacle is tower C's belt at Y 116.
- **Mid-sides, opposite each tower:** the opposite carriage reaches its rail's mounting block at r 111.8 at bed level (113.2 at Z 5, 114.8 at Z 10, no limit inside r 115 from Z 11; first run: 111.0, 112.5, 114, Z 13). `print_radius` 109 keeps every move inside this.
- **OrcaSlicer (owner):** bed Ø218, printable height 250; bed exclude area `-32x105.3,-32x100,-24x93,-16x93,-16x90,-9x85,9x85,16x90,16x93,24x93,32x100,32x105.3,16x108.9,0x110,-16x108.9`: the notch plus 5 mm, with chamfers outside the rounded corners and the top following the rim at r 110. It takes about 11 cm² of the 373 cm² circle. OrcaSlicer accepts the concave shape and flags objects in it (owner, 2026-12-27). First tried as a rectangle, `-30x120,-30x80,30x80,30x120` (about 16.5 cm²).
- **Not checked:** the fan duct against the two front knobs (CAD estimates put it between r 108 and r 117 at very low Z; screw probing at r 102 passed).

### Klipper values at the start (read-only from Moonraker, 2026-12-03)

A snapshot from before the electronics change.

| Setting | Value |
|---|---|
| Host | Raspberry Pi Zero 2 W, Klipper v0.13.0-734 |
| MCU | TriGorilla over `/dev/ttyAMA0` @ 250000 |
| Arm length | 267.0 mm |
| Delta radius / print_radius | 142.24 / 142.24 (print_radius kept large so the bed screws are reachable) |
| Slicer limit | OrcaSlicer bed **Ø230** |
| Tower angles | A 210.64°, B 330.31°, C 90.00° |
| position_endstop | ≈ 292 mm |
| Limits | max_velocity 500, max_accel 4500, square_corner_velocity 5 |
| Probing | none yet: `bed_screws` + `delta_calibrate` (manual) |

### Bought for the conversion
FLY SHT36 Max V3, FLY Eddy coil board, FLY-G2T with the FLY-TFT V2, Raspberry Pi 4, an IMX219 camera: all installed. Printed-part hardware (screws, inserts, T-nuts, magnets) is counted in §5.15.

## 4. Geometry reference (measured from `CAD/kossel.FCStd`)

![Top view section, z 0–80](images/top-view-z0-80.png)

| Item | Value |
|---|---|
| Frame triangle | 2020 × 300 horizontals; front extrusion outer face at **y = −121.4** |
| Towers | 2020 × 680 mm, tops at z 680 |
| Height, floor to tower top | **≈ 722 mm** (measured; corners and endstops add nothing) |
| Footprint | ≈ 375 × 398 mm (incl. skirt corners) |
| Bed centre | (−1.4, 2.5) |
| Bed plate | 287 × 270 mm; overhangs the frame at the three **mid-sides** |
| PEI | Ø265 round part; tab 113 mm wide reaching **y = −140.8** (19 mm past the extrusion) |
| Effector | up to 44.6 mm from nozzle to outer edge (FLY Eddy side) |

## 5. Enclosure: v2 "arc sides on corner pillars" (built; test-print record in §6a)

![v2 skeleton views](images/enclosure-v2-views.png)

*The concept skeleton as approved on 2026-12-03. Left to right: 3D view, front view, top view. Orange = printed concept parts, purple = pipe pillars,
black = fabric, red = fabric door, teal = cage, blue = zones, green = effector keep-out while printing. The hexagonal cage shown here was later replaced by cage D (§5.7); the printer as built is the picture in the README.*

### 5.1 Owner decisions in v2
- The chamber **floor is the top of the bottom panels (z 63)**. The bottom bay stays outside the chamber; rework of the bottom parts is allowed.
- **Pipe pillars at the printer corners**, attached to the towers.
- Effector keep-out comes from the **OrcaSlicer bed limit (Ø230)**. Klipper `print_radius` 142 is only there so `SCREWS_TILT_ADJUST` can reach the screws. (Design basis; the value is 109 since 2026-12-26, §3.)
- **Printed lid** sections, with a **cage** on top for the Pi 4, G2T and buck, the FLY-TFT on its front and a spool mount. (First drawn as a DV-style hexagonal box; built as the lower cage D, §5.7.)
- **Dropped: v1**, a 7-sided fabric wrap from the lid down to the table (2026-12-03). It enclosed 101 L and the electronics bay with it; v2 heats 68 L and leaves the bay outside.

### 5.2 Clearance basis (measured)
| Item | Value |
|---|---|
| Bed screws (silicone spacers) | 3 × at **r 145.5**, at the tower directions (90° / 210° / 330°) |
| Effector edge from the nozzle | up to **44.6 mm** (FLY Eddy side); Eddy coil offset **(0, +28.6)** in printer coordinates as fitted: the Eddy side of the effector faces tower C (back), so the effector model's −Y is the printer's +Y. Board rotated 180° on its mount; coil face 2.1 mm above the nozzle tip. In the effector model's own frame the coil is drawn at (0, −36.7); −32.6 is the board's mounting-hole line, not the coil |
| Printing keep-out | r 115 + 44.6 = **159.6 mm** |
| Jog/probe keep-out | r 142 + 44.6 = 186.6 mm. Probing happens toward the towers, where the outline is at r 223. At the mid-sides a manual jog past r ~117 touches the fabric (soft contact, §5.11). Keep `bed_mesh` radius ≤ 115. |

### 5.3 Concept
| Item | Detail |
|---|---|
| Floor | Existing bottom panels (z 60–63) **plus 6 new printed floor-ledge pieces** filling out to the arcs (each 193 × 34 mm) |
| Pillars | **3 tent pipes** (Ø16.3), one beside each tower at r 223, **cut to 616 mm** (z 63 → 679, 1 mm under the lid). Printed sockets at both ends clamp to the tower (§5.4). |
| Sides | 3 fabric **arcs**, each ~400 mm along the pillar centres, bowing out to the mid-side wall line (fabric inner face at r 164.6). The arc shape is held by the floor ledge at the bottom and the top skirt at the top. |
| Door | The **whole front arc** (408 mm along the fabric line), cut from the tent's front panel with its window (the plan; as built, 2026-12-28, the Velcro window is in a side wall, which reuses the tent's right side, and the door is plain fabric). Magnet catches on the two front pillars, a bottom bar that hooks over the floor-ledge lip, and it folds up in half to open (§5.8). |
| Back and side walls | Cut from the tent's side + back band (needs ~800 mm + overlaps of 1,560 mm) |
| Top skirt | Printed as part of each lid sector: a 2.4 × 30 mm wall under the lid edge, the same profile as the floor-ledge lip (§5.6) |
| Lid | **Printed, 6 sectors** (each 210 × 135 mm) + a Ø150 hub plate with the guide for the umbilical / PTFE bundle; rests on the top frame, corners and towers at z 680 (§5.6) |
| Cage | **Cage D** (§5.7): a 42 mm tall wall and open deck on the lid's outline, in sectors like the lid, bolted to the top frame through the lid. Pi 4 + G2T on a tray inside, **FLY-TFT V2** (3.5", board 98 × 56) upright in a hood at the front, a **spool mount** on a tower corner outside the lid edge. |

| Check (from the generator) | Result |
|---|---|
| Outline perimeter (pillar centres) | 1,200 mm (3 × 400) |
| Fabric height | 617 mm, z 63–680 (from 720 available) |
| Fabric ↔ printing keep-out | 5 mm (= `wall_margin`, adjustable) |
| Fabric ↔ PEI sheet incl. the front tab | **17.5 mm** (the front arc bulges to y ≈ −162, past the tab at −140.8) |
| Fabric ↔ bottom parts above the floor | 35.3 mm |
| Fabric ↔ towers / top frame | 17.6 / 13.8 mm |
| Pillar ↔ tower | 10 mm (socket bridges the gap) |
| Every printed piece | fits **195 × 235** (Neptune) |
| Footprint | 411 × 404 mm |
| Height | lid top z 684; cage deck z 726, TFT hood z 758 = **~800 mm above the table**. A 200 mm spool on the spool mount hangs beside the lid, z 607–807 |
| Chamber air | **≈ 68 L** (smaller than v1's 101 L, so it should get warmer) |

**Tent use:** the front panel becomes the door (the plan; as built the door is plain fabric and the Velcro window is in a side wall, see the table above); the side + back band becomes the two other arcs; 3 upright pipes become the pillars (offcuts ~100 mm each).
The tent's top panel, horizontal pipes and 3-way corners are no longer needed (spares, e.g. a pipe spool arm or camera mast).
**No sewing:** cut along seams; clamp raw edges with printed, screwed strips (floor ledge, top skirt) and clamps (pillars); seal edges with tape or glue.

**Watch-outs:**
- Spool (1.2 kg full) at about 0.9 m: first planned on top of the cage, built as a mount on a tower corner, bolted to the cage wall (§5.7).
- The fabric arc only keeps its shape at the top and bottom. If it sags inward at mid-height, add a printed mid-height rib (hoop) per side.
- The front LCD and its enclosure are gone (the TFT is on the cage). The bottom section below the floor is unchanged except for the ledge mounting.

### 5.4 Pillar sockets (built)

![pillar socket views](images/pillar-socket-views.png)

Generator `CAD/scripts/pillar_socket.py` → `CAD/build/enclosure_pillar_socket.FCStd` (parts at tower C with the tower,
bottom corner and pipe for context), STLs in `STLs/Enclosure/`, views in `docs/images/pillar-socket-views.png`.
`enclosure_skeleton.py` places these real parts at all three corners.

| | Bottom socket ×3 | Top socket ×3 |
|---|---|---|
| Where | Seated on the top of the printed bottom corner (z 60.15), z 60–110 | z 619.8–659.8: seated 0.2 mm under the top corner (z 660–680, `archive/kossel_enclosure_wip/Angle_Small.step`) |
| Holds the pipe | Blind cup, 22 mm deep, Ø16.7 bore; pipe end at the floor (z 63); Ø5 hole in the cup floor to push the pipe out | Open guide ring, full 40 mm height (flush with the collar at both ends), Ø16.9 bore (slides); lead-in chamfers |
| Fixing | 4× M4×10 button head + M4 drop-in T-nut, two per side, into the tower's **side** slots | same |
| Floor ledge | 2 ears (z 60.15–63.15), tabs off the cheeks in front of the tower, each with a Ø8 × 2.5 locating boss and an M3×5×4 heat-set insert: one per ledge plate | – |
| Size / mass | 48 × 49 × 50 mm, ~19 g | 30 × 49 × 40 mm, ~17 g |
| Print | Standing, no supports | same (before 2026-12-04 the ring sat mid-height and its underside overhung; owner) |

- The collar wraps the tower's outer face and nearly all of both sides: the cheeks stop 0.5 mm short of the inner face. The rail, carriage, endstop and belt sit inward of the inner face, so they stay clear. The outer slot stays free.
- **Cheek length (owner, 2026-12-04):** the cheeks used to stop 4 mm behind the tower centre, which left only 1.75 mm of plastic behind each M4 hole, likely to crack along a layer line if overtightened. They now leave 7.25 mm. The lid and floor-ledge cut-outs round the sockets follow automatically.
- The side screws stay reachable with the pipe fitted. To remove a pipe: take off the lid sector above it, lift the pipe 22 mm out of the cup and tilt it out.
- Checked at every corner: no overlap with the towers, the bottom corners, the skirt corners or the top corner. The bottom socket sits flush on the bottom corner. The top socket clears the top corner by 0.2 mm.
- The top socket stays clear of the optical endstop (owner: on top of the rail, on the inner side, ~32 mm below the top) and of the belt idler. Both are on the inner side, inward of the inner face, and the cheeks stop 0.5 mm short of it. Checked at the top (owner, 2026-12-05): the endstop's JST plug touched the cheek (fixed below); the idler mounts sit inside the corner.
- **Top cheeks 3 mm (owner, 2026-12-05):** the endstop's JST plug pressed against the 5 mm top cheek, so the top socket's cheeks are now 3 mm (bottom stays 5 mm, it carries the ledge ears). The top socket only guides the pipe sideways, so 3 mm × 40 mm of ABS is plenty; use a washer under the M4 button heads and don't overtighten. The lid's cut-out round the top socket follows automatically.
- **Completed top corner (reference model, 2026-12-05):** `CAD/scripts/top_corner.py` adds what `Angle_Small.step` lacks, from your description, and writes `CAD/build/top_corner_complete.FCStd`, `CAD/review/top_corner_complete.step` + `top_corner_hardware.step` (in the STEP's own frame, ready to drop into `kossel.FCStd`) and sections in `CAD/review/corner_sections/`. Reference only, nothing printed. Local frame: tower centre, −y towards the effector, corner z 660–680.
  - **Belt-tension screw:** head on the inner slot edge at (0, −10, 680), shank 25° off vertical towards −y, right through the corner, capped by a nut underneath (owner). Its head (Ø8 × 3, tilted) reaches z 684.4, above the 4 mm lid, so **the lid has a Ø10 through hole** over each tower's inner face (centre y −9.4, on the joint between two sectors). Bonus: the screw can be reached from above with the lid on.
  - **Mount screw:** radial hole through the outer wall at (0, 15, 670) into the tower's outer slot (the STEP's 4 × 4 square made round, Ø4.4). Head 2.2 mm from the pipe.
  - **Idler:** M3 screw along y from the outer bar (y −42.7) into the inner boss; bosses 4.3 mm (y −40 → −35.7) and 12 mm (y −15 → −27, 4 mm 45° root chamfer) leave an 8.7 mm gap for a GT2 idler for a 6 mm belt. **Bosses Ø8** (the injection-moulded original is Ø7.5; 8 is stronger if it is ever reprinted).
  - Screw sizes confirmed (M4 tension, M3 idler, M4 mount). Idler screw M3 × 20 (tip y −22.7; your first numbers were a rough draft, the real screw is shorter). Tension screw M4 × 25 in a Ø4.4 clearance hole (the nut does the pulling), head in a shallow recess square to the screw: the nut (8.1 across corners) sits in a Ø10 spot face, on a flat seat square to the screw at y −17.6, z 663.7 (you confirmed the position), on extra material under the inner boss. At the top, the inner wall is thickened towards −y round the screw head, flush with the top. **Estimated** (you didn't want to strip the printer): the seat pad (Ø10) and the wall boss (10 wide × 3 deep × 6 tall, 45° underside). Measure them when the printer is apart (§7).
- The pipe is cut to **616 mm** (z 63–679). The lid sits 1 mm above its top and stops it lifting.
- **Short pipe (owner, 2026-12-06):** one pole is used uncut at 555 mm (top at z 618, 1.8 mm below the top socket's ring). `CAD/scripts/pipe_extension.py` → `STLs/Enclosure/pipe_extension_x1.stl`: a Ø16.3 × 61 plug whose shoulder sits on the pipe's end and which runs through the ring to 1 mm under the lid, with a Ø13.8 × 12 spigot into the pipe (owner: pipe ends are curled in, opening 14.3 ± 0.3, bore 15.4). Not locked: ring, pipe and lid hold it. Sockets, lid and fabric unchanged. **Printed and passed (owner, 2026-12-11).** **Optional part:** only needed if a pole is shorter than the cut length; other builders can skip it. Not in the enclosure CAD.
- The cup and ring stand 3.7 mm proud of the pipe. The fabric goes over them in the bottom 22 mm and at the top socket.

### 5.5 Floor ledge (built)

![floor ledge views](images/floor-ledge-views.png)

Generator `CAD/scripts/floor_ledge.py` → `CAD/build/enclosure_floor_ledge.FCStd` (all parts in place with the bottom section),
STLs in `STLs/Enclosure/`, views in `docs/images/floor-ledge-views.png` (top view and two cross-sections).

| Part | Qty | What it is |
|---|---|---|
| `floor_ledge_a_x2`, `floor_ledge_b_x2`, `front_floor_ledge_a_x1`, `front_floor_ledge_b_x1` | 2 + 2 plain, 1 + 1 front (b = mirror of a; the front pair has the lip magnet pockets, §5.8) | Curved plate, 3 mm thick, z 63.15–66.15, 193 × 34 mm. Each runs from a tower to a mid-side. **Inner edge overlaps the bottom covers' rim by 6 mm.** The outer edge has a 2.4 × 12 mm upstand lip on the fabric line (lip top z 78.15, under the bed top 78.7). ~17 g each. |
| `[a]_ledge_bracket_x3` | 3 | One per mid-side. A tab on the outer slot of the top bottom-extrusion (1× M4×10 + drop-in T-nut at z 50) and an arm under the cover. A pad lifts to the ledge underside with 2 M3×5×4 heat-set inserts, one per plate meeting there. 40 × 36 mm, ~8 g. |

- **Fixing:** each plate has two screws, M3×8 button head + standard M3 washer. At the tower end the plate's underside has a Ø8.4 × 2.7 recess that sits over the socket ear's boss and locates it. Above the recess a 2 mm skin (the plate plus a Ø12 × 1.7 pad on top) has the M3 hole, and the screw clamps the plate down onto the ear. At the mid-side end the screw goes into the bracket.
- **Ear fix (2026-12-05, owner):** the ears used to sit beside the pipe cup, 2.7 mm *outside* the fabric line, past the ledge's edge, so the ledge only touched the edge of the boss and nothing clamped it. A washer couldn't have spanned the old through hole either. The ears now come off the collar's cheeks in front of the tower, with at least 6.5 mm of ledge all round the screw. The recess roof prints as a two-layer stepped bridge.
- **Fasteners for the whole ledge:**
  - 12× M3×8 button head + 12× M3 washer
  - 6 + 6 M3×5×4 inserts (sockets + brackets)
  - 3× M4×10 + T-nut
- **Fabric:** it hangs outside the lip, down to the plate, and is clamped to the lip's outer face by a screwed **clamp strip** (z 72.5, §5.9), with M3 inserts in bosses on the lip's inside. At the door, the door's bottom bar hooks over the lip, which acts as a threshold (§5.8).
- **Checks:**
  - No overlap with any part of the bottom section, the towers or the sockets.
  - Every piece fits 195 × 235.
  - Top-view coverage: the only openings left between the chamber and the bay are the existing belt/rail openings on the inner side of each tower, about 120 mm² each, sealable later with foam or a brush strip.
- **No gap, no foam:** all six bottom covers are 3 mm (top z 63.15), so the ledge rests on them all round (checked 2026-12-07 against `kossel.FCStd` and the released STLs; the earlier foam-tape note came from out-of-date 2 mm copies in the old CAD). Foam would only be needed over a cover that is still an old 2 mm print. Optional: plug the belt/rail openings next to each tower (bullet above).
- **Front:** the front bracket replaces the **Front LCD Plate**, which comes off with the LCD (TFT on the cage, §6). The LCD enclosure is not in the way.

### 5.6 Lid and top skirt (built)

![lid views](images/lid-views.png)

Generator `CAD/scripts/lid.py` → `CAD/build/enclosure_lid.FCStd` (parts in place with the top frame, corners, top sockets and pipes),
STLs in `STLs/Enclosure/`, views in `docs/images/lid-views.png` (top view, one sector from below, a corner, and two sections; drawn 2026-12-03 with the first plain hub ring).

The top skirt is **part of each lid sector**, not a separate ring: printed together they make an L-section edge beam, which stiffens the lid, and there are no extra joints or screws.

| Part | Qty | What it is |
|---|---|---|
| `lid_sector_a_x3`, `lid_sector_b_x3` | 3 + 3 (b = mirror of a) | 4 mm plate, z 680–684, from a tower to a mid-side (split like the floor ledge). Under it: the **top skirt** (2.4 mm wall, 30 mm deep, z 650–680; outer face = the fabric's inner face, like the ledge lip), **joint ribs** (3 × 12 mm) on both radial edges and a boss for the hub screw. The plate overhangs the fabric by 4 mm as a drip edge over the clamp strips. Inside the skirt: 4 M3 insert bosses per sector for the strips (8 per arc, 24 in the lid). 210 × 135 × 34 mm, ~78 g. Prints top face down, no supports. |
| `lid_hub_guide_x1` | 1 | Hub plate Ø150, 3 mm, on top of the six sector tips, with the guide for the sliding bundle: Ø20 throat flaring to Ø34 underneath, and a TPU petal seal under a clamp ring (§5.7, §5.16). It replaced the first draft, a plain ring with a Ø50 hole (`lid_hub_x1`, never printed). |

- **Fixing to the printer:** 2× M4×10 countersunk (DIN 7991) per sector, through the plate into drop-in T-nuts in the **top slot** of the top-frame extrusion under it. The holes are 20 and 80 mm either side of each extrusion's middle, at least 17 mm from the top corners. The heads sit flush, so the cage can stand anywhere on the lid.
- **Sectors to each other:** neighbouring ribs bolt together, 2× M3×12 + nyloc per joint, so the six sectors and the hub form one stiff ring. The easiest way is to assemble the lid on a table, then lift it on.
- **Hub:** 6× M3×8 **flat head** into M3×5×4 heat-set inserts in the sector bosses (flat head because a tray lies 1 mm above the plate).
- **Fabric clamp:** M3 insert bosses on the skirt's inside at z 665 (4 per half arc, 45° top face so they print upside down without support). A screwed clamp strip holds the fabric against the skirt's outer face (§5.9).
- **Fasteners for the lid:**
  - 12× M4×10 countersunk + 12 drop-in T-nuts
  - 12× M3×12 + 12 M3 nyloc
  - 6× M3×8 + 6 M3×5×4 inserts
- **Checks:**
  - No overlap with the top frame, top corners, towers, top sockets or pipes.
  - The underside rests on the top frame, the corners and the tower tops (all at z 680).
  - 0.5 mm clear of the top sockets; 1 mm above the pipe tops.
  - Every piece fits 195 × 235.
  - The ribs stop 0.5 mm either side of the top extrusions and 8 mm before the top corners. They reach down to z 668; the carriage flag stops at the endstop at about z 633–641 (§7).
  - Near each tower the skirt stops 0.5 mm from the top socket, the pipe and the top corner. The fabric goes around the pipe there; the clamp strip stops 26 mm from the pipe.
- **Pipe removal:** unbolt the two sectors over the pipe from their neighbours, lift them, then lift the pipe out of the bottom cup.
- **Cage interface:** the lid has 6 plain M4 holes over the top-frame slots (r 131.5, every 60°). They were made for the posts of the first hexagonal cage; cage D's lugs use the same holes, so the cage is bolted to the frame through the lid (§5.7).
- **Model note:** the copied top-frame rows were 0.15 mm high in the model (the `Bottom` part sits at z +0.147). They are now placed flush with the tower tops.

### 5.7 Cage and spool mount (built: cage D)

![cage D views](images/cage-d-views.png)

*Cage D as parts (2026-12-19).*

**What was built** is cage D: a low wall and an open deck on the lid's outline, with the TFT in a hood at the front and the spool on a mount at a tower corner. The parts are in the table under "Cage D as parts" below. The rest of this section is how it got there, in order.

- **First design, dropped (2026-12-03 to 2026-12-08):** a DV-style hexagonal box on the lid, circumradius 141 and 90 mm tall: six corner posts screwed through the lid into the top frame, six flat panels (TFT, Pi, two mount panels, two vents), a three-piece top plate and a roller spool holder on top. It was fully designed (`CAD/scripts/cage.py`) but never printed. The owner dropped it because it looked like a separate box on the lid, put the spool about 1.05 m above the table, and had no open centre for the sliding umbilical (§5.16). What survives of it: the six M4 holes in the lid over the top-frame slots, which cage D uses.
- **Owner's requirements for the redesign (2026-12-08):**
  - The cage should look like part of the lid, not a separate box on it.
  - Spool: either a Filamentalist on top (the cage only needs its mounting points), or a holder on the side, on a part like the top socket that carries on outwards.
  - That side part could also carry the cables between the top and bottom electronics (24 V pair + USB). (As built: they leave by the notch in the back corner and run down the back pipe in printed clips.)
  - **Owner (2026-12-08):** the MMU's spools stand on Filamentalist units on a rack shelf beside the printer, near its top. The printer itself carries **one** spool, feeding a bypass lane. Spool arm and cable channel at the back, but the design should allow another side. Draft designs to be shown as pictures.
  - **From the umbilical study (§5.16):** the cage centre must be an open chimney over the lid hub, with an exit in the cage top for the sliding bundle.
  - **Filamentalist (owner, 2026-12-08; `reference/filamentalist_v3/`):** standalone centre mount preferred. Measured on the model: mount base 122.5 × 80 mm, held by 4 M3 screws on a 70.3 × 66 mm rectangle (counterbored from above); the whole unit is 199 mm long (idler to tensioner) × 80 wide; drive-roller axis 48 mm above the base; a 200 mm spool tops out about 270 mm above the base.
  - **Concept drafts (2026-12-08):** `CAD/scripts/cage_concepts.py` → `docs/images/cage-concepts.png` (below). A: second storey on the lid outline, Filamentalist along the front. B: tapered hex with fins to the towers, Filamentalist across the back. C: as A but lower, with the spool on an arm behind the back tower. All have the chimney and a cable channel down the back pillar. Shapes only.

    ![cage concepts A to C](images/cage-concepts.png)
  - **Draft D (owner prefers C, 2026-12-08; `docs/images/cage-concept-d.png`):** C at the lowest height, with the TFT upright (perpendicular to the lid) in a hood that stands up through the deck.
    - **Height 45 mm (estimate, superseded: 42 mm, see "Cage D as parts"):** set by the Pi 4 + G2T lying flat on the lid: standoffs 5 + Pi with its HAT about 30 + room for plugs and cable bends + a 4 mm deck. The G2T is not here yet, so confirm on the real stack; without the HAT clearance it could not go much below 40.
    - **TFT hood:** the 106 × 64 bezel stands on a 4 mm sill, so it rises 29 mm above the deck; the hood is 122 wide and 24 deep, with a 45° back.
    - **Spool arm mounting:** the printed lid already has six plain M4 holes over the top-frame slots (r 131.5 at 0°, 60°, … 300°, made for the old cage posts; `lid.py` `cage_post_r`). Two of them flank every tower, 131.5 apart and 81 mm inboard of the tower. The arm is a wishbone foot on those two holes (M4 + T-nut in the top frame), reaching over the tower to a post and axle outside the pipe. Same part on any of the three corners. The cage uses the same six holes, so arm and cage share the screws there. No new holes in the lid.
    - The wishbone arm was not built: the spool mount on the cage wall replaced it (below).

    ![cage concept D](images/cage-concept-d.png)
  - **D chosen (owner, 2026-12-08). How the cage is held:** the wall and deck are sectors like the lid. Lugs inside the wall's foot sit on the lid's six free M4 holes (r 131.5; M4 + T-nut in the top frame), so the cage is bolted to the frame through the lid. Sectors join each other with ribs and M3 bolts, the deck screws down into M3 inserts in the wall. Nothing screws into the lid plastic.
  - **Spool mount on the cage wall (owner's idea, 2026-12-08; replaces the wishbone arm):** `CAD/scripts/spool_mount.py` → `STLs/Top_Cage/[a]_spool_mount_x1.stl` (approved 2026-12-19). A 44 × 45 × 56 mm block that stands on the lid at a tower corner, its back against the cage's corner flat (r 186), its front 7 mm past the lid edge (r 242). The owner's Elegoo Neptune 2 style holder (`reference/filament_roller/`) screws into a threaded socket in the front; its Ø32 collar seats on the block. Axle 23 mm above the lid top, so a 200 mm spool hangs z 607–807, all of it outside the lid edge. Same block at any of the three corners.
    - **Thread (measured on the holder model):** external, right-hand, one start, pitch 1.5, major Ø29.84, minor Ø28.14, 11.75 long. Socket: minor Ø28.6, groove Ø30.3, 13.5 deep. Checked against the holder's mesh: 0.22 mm smallest gap, 0.62 mm holding depth.
    - **Print:** standing on its back face, thread axis up, no supports, ~42 g. The thread's flanks are steeper than the 45° rule, over 0.85 mm, as on the holder itself. **Print `spool_mount_thread_test_x1.stl` first** (a 10 mm ring with the same thread; in `STLs/Top_Cage/` as a test print since 2026-12-28, owner) and try the holder in it.
    - **Load:** a 1.2 kg spool about 50 mm outside the block's footprint tips it with roughly 0.6 N·m, i.e. about 11 N lifting its inner end. Two of the four M3 screws from inside the cage into the block's inserts hold that many times over.
    - **Screws:** four M3×10 from inside the cage through the corner piece's flat into the block's inserts (26 × 22 mm pattern: ±14 at 9 mm, ±11 at 27 mm above the lid). A notch in the back bottom edge clears the belt-tension screw head.
  - **Cage D as parts (designed 2026-12-09, approved 2026-12-19, `cage_front` 2026-12-21):** `CAD/scripts/cage_d.py` → `CAD/build/enclosure_cage_d.FCStd`, STLs in `STLs/Top_Cage/` (the lid hub guide and its seal in `STLs/Enclosure/`), pictures `docs/images/cage-d-views.png` (top of this section) and `docs/images/cage-d-trays.png`. No overlaps between the parts or with the lid; all fit the 195 × 235 bed.
    - **Height 42 mm** (38 mm wall + 4 mm deck). The Pi 4 + G2T stack is 23.0 mm in Mellow's model (`reference/fly_g2t/Fly_G2T.step`, Pi included; owner read the same in Orca). Lying on the tray its top is 29.9 mm above the lid, 2.1 mm under the deck's joint ribs and 8 mm under the deck plate. Plugs leave sideways: 35 mm of plug space at the USB end stays 6.6 mm from the wall.
    - **Parts:**

      | STL | Print | What |
      |---|---|---|
      | `cage_corner_back_x1`, `cage_corner_x2` | standing | Wall round a tower corner. Two lugs on the lid's free M4 holes, each with a gusset fanning out along the corner wall (31 mm of wall instead of 9: the joint runs along the lug's middle, so only half of it meets its own wall; a 4 mm 45° chamfer joins the gusset to the wall; owner, 2026-12-12), two deck bosses, a joint tab each end, vents, four holes for the spool mount. Only the back one has the cable notch; the two front ones have vents there instead and are symmetric (owner, 2026-12-09). The wall turns over the notch, so the back piece's STL carries a break-away support there: a 0.8 mm strip under the notch's roof, one layer (0.2) below it and 0.4 from its sides; snap it out after printing. A Ø13 × 2 pocket under the corner flat clears the belt-tension screw head, which stands 0.4 mm above the lid (§5.4). |
      | `cage_side_x2` | standing | Wall on the two rear mid-side flats (165 mm). |
      | `[a]_cage_front_x1` | on its front face | Front flat with the TFT hood: 122 wide, 26 deep, 32 mm above the deck; its two top corners cut 8 mm at 45° (sharp corners on the bed lifted in ABS, owner 2026-12-19; the board keeps 4.5 mm); 11 hexagonal holes (15 across flats, 3.5 webs, two staggered rows like the blank tray's) in the slanted back, to reach the two top inserts and screws: the first row lies at the screws' height, the screws 3.4 mm off a hole's middle because the board is off centre (owner 2026-12-19); 76.5 × 52 window set 3.4 mm to the left of the board's centre seen from the front (the dark area in Mellow's size photo is 75.8 × 52 and sits off centre, away from the flex tails), four 4.5 mm standoffs (height measured on the real TFT, owner 2026-12-19) with M3 inserts (2 mm of the front face left), on 92.5 × 50.5 (measured on the real board: 89.3 / 47.3 between the edges of the Ø3.2 holes; Mellow's STEP and two published bezels say 92.33 × 50.42, which came out too short on the long side, owner 2026-12-19). |
      | `cage_deck_a_x2`, `cage_deck_b_x2`, `cage_deck_front_a_x1`, `cage_deck_front_b_x1` | top face down | Deck in six sectors, joint ribs underneath, Ø60 hole in the middle for the umbilical, its top edge chamfered 3 mm at 45° (Ø66 at the top) so bare filament slides over it. **Open deck (owner, 2026-12-11):** 64 hexagonal holes (19.5 across flats, 3.6 webs; none astride a joint, so the joint ribs print without support) and **35 mounting points** for later add-ons: solid cells with an M3 insert from above, on a 40 mm triangular grid centred on the hub (one row on each sector's midline; r 69–144). 27–31 g per sector, about a quarter less than closed. The six mounting points on the joints are split between two sectors. **Joint screws (owner, approved 2026-12-19 after printing the alternative):** two M3×12 + nyloc per joint at r 52 and r 120 (r 107.6 on the side joints, r 96.6 on the front joint), at least 17 mm from the mounting inserts on the joints (r 69.3 and 138.6); before, they sat beside those inserts. The cage is outside the chamber (the lid and the hub seal close it), so it need not be closed; an open deck also cools the electronics, but lets dust and dropped screws in. |
      | `lid_hub_guide_x1` | top face down | Replaces the lid hub: Ø20 throat, 10 mm long, flaring to Ø34 underneath. Bundle (owner, 2026-12-11): the 4-tube PTFE clip, a rounded 11.2 mm square, plus the Ø5.5 XT30 cable beside it fit in a Ø18.6 circle. Its six M3 holes are countersunk: **flat-head M3** there, because a tray lies 1 mm above the plate. |
      | `[a]_hub_seal_tpu_x1` | flat, TPU | 0.8 mm disc, eight petals 5 mm long round a Ø12 hole: they bend up to 3.3 mm on the bundle. Closes the gaps round the bundle, not airtight. |
      | `[a]_hub_seal_ring_x1` | flat | Clamps the seal, three M3×8 into inserts in the hub. |
      | `pi_tray_x1` | flat | Plate 154 × 67 × 2.5 on a corner's two lugs, a rib along each long edge (the inner one has a 61 mm gap along the Pi's USB-C, micro-HDMI and audio sockets, 1 to 62 mm from the SD end: the USB-C plug hit the rib, owner 2026-12-18; 26 and 48 mm of rib remain either side), 18 mm hexagonal holes, four standoffs on 58 × 49 with Ø2.05 tap-drill holes, chamfered at the top: M2.5 screws cut their own thread, no inserts (owner, 2026-12-13; the mount is not structural). 6.9 mm of plastic round the M4 holes. |
      | `tray_blank_x2` | flat | The same plate without standoffs, for the other corners: step-down module, WAGO 221s etc. tied on through the holes (owner, 2026-12-09). |
      | `cable_clip_x4` | flat | Clip for the back pipe (over the fabric) with a hook for the 24 V pair and the USB cable. In the CAD since 2026-12-28 (owner's request): four on the back pipe, opening towards the chamber, hook outside, at z 149.5, 286.5, 437.5 and 574.5 (heights assumed, the same as the door's clips; 11.5 mm from the tower). |

    - **Screws:** 6 × M4 into T-nuts through the lugs (M4×12 without a tray). Wall joints 6 × M3×12 + nyloc. Deck: 10 × M3×8 into wall inserts, 12 × M3×12 + nyloc through the ribs. TFT 4 × M3×6. Hub seal 3 × M3×8. Hub plate 6 × M3 flat head. M4×16 at every lug that carries a tray.
    - **In `kossel.FCStd` (merged 2026-12-09, backup in `archive/cad_backups/`):** `assemble_kossel.py` now takes the cage from `enclosure_cage_d.FCStd` and leaves out the old hex cage, roller spool holder, lid hub, their two zones and their 108 hardware items. New: `Cage and Spool` (18 parts incl. spool mount), `Lid` gets `lid_hub_guide`, and `Electronics` with the vendor models as three single objects: `Raspberry Pi 4` and `FLY-G2T` (Mellow's G2T model, on the tray) and `FLY-TFT` (Mellow's PCB model plus a block for the display, which the model lacks: 84.52 × 55.5 × 3.8, centred on the PCB, from Mellow's size photo `reference/fly_tft/tft11.webp`). All cage parts are in the base colour (owner). The file grows from 45 to about 60 MB. Cage D's screws are in `hardware.py` since 2026-12-21 (§5.15).
    - **Trays at the front corners:** any tray fits any corner. At a front corner its inner end lies under the back of the TFT board with 1.5 mm to spare, so keep that end empty. The Pi fits at the front left corner (210°: stack 32 mm from the TFT's space, plugs point to the back). At the front right (330°) its USB plugs would point into the TFT: not there.
    - **TFT fit test:** `STLs/Top_Cage/tft_fit_test_x1.stl` (released as a test print, 2026-12-26), a 106 × 64 × 3 plate with the same window and four standoffs (4.5 mm; here with Ø2.5 tap-drill holes and a 0.5 mm chamfer to save inserts, the real part has inserts), outer face on the bed, ~9 g. Checks the hole pattern, the window against the visible screen, and the 4.5 mm standoff height against the display's thickness. The flex side does not matter: the picture can be rotated in software (owner).
    - **After the fit test (owner, 2026-12-19: "the framing is exactly on point"):** the window is now centred on the hood, so the board sits 3.4 mm off centre: 12.4 and 5.6 mm from the hood's side walls, no overlap. The window's outer edge has a 2.5 mm 45° chamfer all round for the viewing angle (81.5 × 57 at the face, 0.5 mm land at the screen): the most a 3 mm wall allows without an overhang past 45°. 1.8 mm of plastic between the chamfer and the nearest insert hole.
    - **Access holes in the hood (owner, 2026-12-19):**

      ![hexagonal access holes in the hood's back](images/cage-front-access-draft.png)

    - **Checked on the printer (2026-12-19 to 2026-12-21, §6a rows 7–16):** the TFT with its connector and ribbon fits the hood; the front deck sectors sit firm without screws at the front wall; the cable clip holds on the back pipe. **Still to watch:** the petal seal's drag on the sliding bundle in long use. The cable route down the back pipe is clips only, no printed channel.
  - **Lid-hub seal (owner, 2026-12-08; `reference/TPU grommet example.webp`):** yes, the chamber is to be closed there. A TPU grommet with slit petals suits the sliding bundle: the petals close round the tubes and cable and bend as they slide. Built as `lid_hub_guide` + `hub_seal_tpu` + `hub_seal_ring` (table above).

### 5.8 Door fixing (built)

![door views](images/door-views.png)

Generator `CAD/scripts/door.py` → `CAD/build/enclosure_door.FCStd` (parts in place, door closed, with the pipes, sockets, floor ledge and lid),
STLs in `STLs/Enclosure/`, views in `docs/images/door-views.png` (front view, plan sections at a pillar, bottom-bar section, and a side section closed and folded; drawn 2026-12-04, when the bottom bar was still two halves).

The door's **top edge** is clamped at the lid skirt like the other walls (clamp strips, §5.9). The other three edges are clamped between printed strips by M3 screws through holes punched in the fabric (a hot nail or soldering iron): **no sewing**.

| Part | Qty | What it is |
|---|---|---|
| `door_jamb_clip_x8` | 4 per front pipe | C-clip, 20 mm tall, that snaps onto the pipe from outside (Ø16.6 bore: the pipe measures 16.2–16.3, plus your 0.15 mm-per-side snug fit; 14.5 mm opening). A tab along the door line holds an 8 × 2 magnet; the tab face is 6 mm inside the fabric line. ~4 g. Prints standing. |
| `door_edge_base_x8`, `[a]_door_edge_cover_x8` | 4 + 4 per door edge | The door's vertical edges, 4 segments each, 135 × 18 mm. Fabric clamped between base (6 mm) and cover (3 mm) with a ridge-and-groove grip (0.3 mm gap for the 0.3 mm fabric), 2× M3×8 **flat head** per segment, countersunk Ø6.5 in the cover so the heads are flush (owner, 2026-12-18: button heads kept the folded covers and their magnets apart). The **base magnet** meets the clip magnet, so the door closes itself and the fabric stays on the fabric line. The **cover magnet** holds the door when folded. Symmetric, so the same parts serve both edges. ~13 g + 6 g. Print flat, magnet face down. |
| `door_bottom_base_x5`, `[a]_door_bottom_cover_x5` | 5 + 5 | Curved bottom bar in five equal pieces, 70.7 mm along the fabric line, 0.4 mm apart, all identical (owner, 2026-12-18; before: two 178 mm halves, see the folded-door note below). Each base hooks over the floor-ledge lip: its own weight seats it and it can't swing out; the lip gives the arc its shape. Fabric clamped like the edges, 2× M3×8 per piece, at the same ten places as before, so the fabric holes stay. Each base has one magnet pocket in the middle of its inner face, between the two screws (see the lip magnets below). ~6 g + 2 g. The base prints flange down, the cover standing. Printed, fitted and approved 2026-12-26 (owner: five pieces made the bar noticeably more flexible); the two-half STLs are retired. |

- **Print details (2026-12-04):**
  - The jamb clip's magnet pocket, which is sideways when printed, has a 45° teardrop roof.
  - Each edge-base nut pocket has two 0.2 mm stepped-bridge layers (a slot, then a square), so its roof around the screw hole prints cleanly.
  - The bottom bar has no groove any more: the lip bead was removed with the switch to clamp strips (§5.9).

- **To open:** lift the bottom bar from the middle and fold the lower half up outside the upper half. The edge segments land cover to cover (1 on 4, 2 on 3) and their magnets hold the fold. The fold is at z 362, so the front is open from the floor to ~280 mm above the bed: enough for the bed and the PEI sheet. **To close:** unfold, hook the bottom bar over the lip, press the edges onto the clips.
- **Folded door (owner, 2026-12-18):** folding turns the bottom bar inside out, so its curve (R 445) bows the wrong way against the upper half. With two 178 mm halves that was about 18 mm of mismatch each: the bar pushed segment 1 off segment 4 and only 2 on 3 mated. The mismatch goes with the length squared, so the bar is now five 71 mm pieces: 2.8 mm each.
- **Lip magnets (owner, 2026-12-18):** so the bottom bar snaps onto the floor-ledge lip, the front lip has four 8 × 2 magnets facing the bar, at 71.1 and 142.2 mm either side of the door's middle, z 71: the middles of bar pieces 1, 2, 4 and 5 (piece 3 sits over the ledge joint; its pocket stays empty). The lip is 2.4 mm thick, so each pocket has a boss behind it (11 wide, 1.5 deep; 1.8 mm of wall behind the magnet). Each pair must attract; the gap between the magnets is about 0.5 mm. The two front ledge pieces are their own parts, `front_floor_ledge_a_x1` and `front_floor_ledge_b_x1`: as `floor_ledge_a` / `_b`, with the magnet pockets and without the clamp-strip insert bosses, which the door never used. Two each of the plain a / b are needed instead of three. Fitted and approved 2026-12-26.
- **Edge segments:** z 82–217, 219–354, 370–505, 507–642. The 16 mm gap at the fold leaves room for the fabric to turn 180°.
- **Slotted cover holes (owner, 2026-12-06):** the screw holes in `door_bottom_cover` are pill-shaped slots, 0.5 mm longer along the bar, like the clamp strips (§5.9). Reprinted and passed (2026-12-08).
- **Fasteners and magnets for the door:**
  - 16× M3×8 flat head (edge covers) + 10× M3×8 button head (bottom bar) + 26 M3 nuts (in hex pockets; the screw tip ends flush with the nut, 1.3 mm inside the bar)
  - 32× 8 × 2 mm disc magnets (owner has 60), glued with CA: 8 clips + 8 bases + 8 covers + 4 bottom bar + 4 ledge lip
- **Magnet polarity (plan, 2026-12-06):** at each of the four heights (z 149.5, 286.5, 437.5, 574.5) the clip, base and cover magnets sit on one line, so all three must point the same way. The fold (z 362) turns the lower half over, so the lower two heights must point the opposite way to the upper two; otherwise the folded covers repel.
  - **Mark first:** keep the magnets in one stack and mark the same face of every magnet (paint pen). Which pole that is doesn't matter.
  - **Upper two heights (segments 3 and 4, clips 3 and 4):** marked face towards the **outside** of the printer, in the clip, the base and the cover.
  - **Lower two heights (segments 1 and 2, clips 1 and 2):** marked face towards the **inside**, in all three.
  - **What you see when you drop them in** (the clip and cover pockets open outwards, the base pocket opens inwards):

    | | Clip | Edge base | Edge cover |
    |---|---|---|---|
    | Upper (3, 4) | mark visible | mark hidden | mark visible |
    | Lower (1, 2) | mark hidden | mark visible | mark hidden |

  - Left and right edges are the same. The segments are identical prints, so write U or L on each base and cover after gluing, and assemble base and cover of one segment from the same group.
  - **Check before the glue sets:** an upper base snaps onto an upper clip, and a lower cover laid face to face on an upper cover holds. If either pushes away, one magnet is the wrong way round.
- **Fabric to cut:** about 430 × 640 mm of the 0.3 mm tent fabric (408 along the fabric line + 10 mm past each pipe; lip to lid + 25 for the top clamp). Trim after fitting.
- **Checks:**
  - No overlap with the pipes, sockets, towers, floor ledge, lid or bottom section. The only intended contact is the clip's 0.05 mm grip on the pipe.
  - Edge bars: 1.3 mm from the top and bottom sockets, 8 mm below the lid skirt, 12 mm from the towers. The clips are 7 mm from the towers.
  - Bottom bar: 0.2 mm over the lip top and 0.3 mm off its face. It ends 26 mm short of each pipe, clear of the floor-ledge screw and washer on the socket ear (2.9 mm). Its top is at z 80.35 (1.65 above the bed top) and it stays 2.6 mm outside the printing keep-out, radially.
  - Every piece fits 195 × 235.
- **To verify on the real parts:**
  - The pipes are steel (owner: a magnet sticks). The clip magnet also pulls toward the pipe, which helps keep the clip from turning.
  - The jamb clip's snap fit passed its test print (§6a).
  - When folded, the lower half sits ~10 mm further out, so the fold magnets meet up to ~5 mm off-centre sideways. They should still hold. If they don't, stack a second 8 × 2 magnet (the spares allow it).

### 5.9 Fabric clamp strips (built)

![clamp strip views](images/clip-strip-views.png)

Generator `CAD/scripts/clip_strip.py` → `CAD/build/enclosure_clip_strips.FCStd` (parts in place with the lid, floor ledge, door and pipes),
STLs in `STLs/Enclosure/`, views in `docs/images/clip-strip-views.png`. Shared numbers in `enclosure_geom.CLAMP`.

**How it works:** the fabric lies on the outer face of the lid skirt (z 665) and of the floor-ledge lip (z 72.5). A curved printed strip goes over it and is screwed through holes in the fabric into heat-set inserts. The inserts sit in bosses on the inside of the skirt and lip, so every screw goes in from outside. Two V ridges on the strip's inner face pinch the fabric. Punch the fabric holes with a hot nail or soldering iron, as for the door.

| Part | Qty | What it is |
|---|---|---|
| `[a]_clamp_strip_x10` | 6 top + 4 bottom | Curved strip, 178 mm along the fabric line, 10 × 3 mm section, ~4.7 g. It runs from the middle of an arc to 26 mm short of the pipe, with 4 M3 holes at 15 / 65 / 115 / 165 mm from the arc middle. One part fits every place: 6 on the skirt (both side arcs and the door's top edge), 4 on the lip (side arcs; the door has its bottom bar). **Prints standing, as installed**: no overhangs. |
| `pillar_clamp_x6` | 3 per front pipe | C-clamp, 25 mm tall, between the door's jamb clips (z 218, 362, 506). The side wall's end wraps round the pipe; the clamp snaps on over it from the door side. The fabric's end then carries on under the door's edge bars, which pinch it at each jamb clip. ~2.4 g. |

- **Why screws (owner, 2026-12-04):** the snap-on bead clips failed the fit test: none would go on. Their lips had to bend 0.35 mm over about 3 mm, which is 7–13 % strain, while ABS takes 2–3 %. Screwed strips need no fit tuning, clamp the whole edge instead of points, and remove the bead, its support fin and the door bar's groove.
- **Fasteners:** 40 × M3×8 button head + 40 × M3×5×4 heat-set inserts (24 in the lid, 16 in the ledge). The front ledge pieces have no bosses (the door has its bottom bar, §5.8).
- **Insert holes (all parts):** Ø4.4 × 5.5 deep, the size on your own bottom parts and the Ruthex pack (min. depth 5, min. wall 1.3). Boss walls are at least 1.8 mm, except the cage's TFT standoffs at 1.4. The clamp bosses' holes are sideways in print, so they have a teardrop top.
- **Clamp stack:** the strip's flat face stands 0.6 mm off the wall and the ridge tips 0.2 mm, which squeezes the 0.3 mm fabric to 0.2 along two lines. An M3×8 from the head face runs 4.4 mm into the insert hole, through the whole 4 mm insert.
- **Fitting:** pull the fabric taut, mark the holes through the strip, punch them, then screw the strip on, middle screws first.
- **Checks:**
  - No overlap with the lid, floor ledge, sockets, door parts or bottom section. Every strip hole lines up with an insert hole (all 40 checked).
  - No boss is trimmed by the socket or corner clearances.
  - Top strips sit at z 660–670, under the lid plate, 14.4 mm from the top sockets.
  - Bottom strips sit at z 67.5–77.5, 4.4 mm from the bottom sockets.
  - Pillar clamps: 0.45 mm round the pipe (fabric + clearance), 7.1 mm from the door's edge bars and from the towers.
  - Every piece fits 195 × 235.
- **Coverage:** the two strips on each arc clamp 356 of its 408 mm. The last 26 mm at each pipe is unclamped, but the fabric is held a short way off on both sides.
- **Print check (all enclosure parts):** each part was sliced in its print orientation every 0.2 mm, checking for floating regions and for overhangs past 45°. None have floating regions. What remains is short bridges: the roofs of small sideways M3 holes, nut-pocket roofs (stepped), and blind magnet pockets that open onto the bed.
- **Floor-ledge check note:** the front ledge bracket overlaps the **Front LCD Plate** in the printer model. That is expected: the plate came off with the LCD (§5.5).
- **Slotted holes (owner's test print, 2026-12-06):** with the fabric in between, the round holes didn't line up exactly with the inserts. The strip holes are now pill-shaped slots, 3.4 wide and 0.5 mm longer along the strip (`CLAMP["hole_slot"]`). Reprinted and passed (2026-12-07).

### 5.10 Finishing pass (2026-12-05; applied to all enclosure parts)

All printed parts are rounded by one shared routine (`finish()` in `enclosure_geom.py`), applied in each part's **print orientation**, so no rounding can create an overhang:
- **Vertical corners** (edges standing straight up on the bed) get up to R2, less where a face is narrow.
- **Top edges** (where the last layer meets a wall) get R0.8.
- **Left sharp:**
  - bottom edges: Orca's elephant-foot compensation handles those;
  - holes and round features under R6.5, including insert bosses, screw holes and the washer pads;
  - joint faces between pieces (ledge and lid sectors, cage top, the halves of the door bar and the clamp strips);
  - faces that mate with another part (door edge base/cover, jamb clip tab);
  - the bores of the jamb clip and pillar clamp, so the snap openings you test-printed don't change.
- **Not rounded:** ledge brackets (hidden).
- **Checks:** every part regenerates valid, with the same interference and clearance results as before. The layer check flags exactly the same regions with and without rounding (they're the known hole and bridge tops). `NO_FINISH=1` builds everything unrounded.

![finishing pass, before and after](images/finishing-before-after.png)

### 5.11 Reach study (rerun 2026-12-06)

`CAD/scripts/reach_study.py` moves the effector, arms and carriages over the whole reachable space and measures their distance to every printed part and the fabric. Raw data: `CAD/review/reach_study.json`.
- **Model:**
  - Kinematics: the Klipper values at the start in §3 (arm 267, delta radius 142.24, endstop 292).
  - Effector: every visible solid in `effector setup.FCStd`, spun through all rotations, so its orientation doesn't matter. It is 52.5 mm tall and reaches r 45.5.
  - Toolhead (rerun 2026-12-06): the real parts in their real orientation, motor to the left: adaptor, extruder, MMU hub, motor, back toolboard mount with the SHT36 and its plug. 52.5–170 above the tip; reaches x −31.8…+16.4, y −26.3…+28.9 from the nozzle axis. For each height, the footprint of everything at or below it is moved over the reach disk.
  - Arms: Ø5 rods, pairs 53.5 apart, joints 25.0 from the nozzle axis and 23.5 above the tip (§5.14).
  - Carriages: a block sized from `Opticalcarriagexyz.stl` with its rod ends and the MGN12H block: 62 wide, from 6.5 mm in front of the joints back to 3 mm off the tower face, 42 below the joints and 13 above (flag tip, z 633 on the endstop).
- **Printing (nozzle within r 115): clear at every height.**
  - Closest: 2.6 mm from the probe (it hangs to 0.1 mm above the nozzle in the model) to the door bar's flange, with the nozzle on the bed.
  - From the effector body up: 4–5 mm to the fabric (the designed 5 mm margin).
- **Jogging or probing to r 142: contact at the mid-sides** (up to 24 mm too far). Toward the towers there's room (outline at r 223).
  - Keep `bed_mesh` within r 115.
  - Keep the outer `delta_calibrate` and `screws_tilt_adjust` points (with the probe offset) inside r ~117 at the mid-sides; toward the towers they can go further.
  - Avoid manual jogs past r ~117 at the mid-sides.
  - Some r 142 spots opposite a tower are out of arm reach anyway.
- **Toolhead (new): 12.9 mm from the fabric while printing**, nothing else within reach. At full jog reach (r 142) it touches the fabric, like the effector below it, so the same limits apply.
- **Arms:** ≥ 6.2 mm from everything (the fabric, at full jog reach r 142). Was 5.5 with the earlier joint values.
- **Carriages:** ≥ 3.3 mm (the bottom sockets' cheeks, then the top sockets 3.4 and the floor ledge 3.7, all at extreme jog reach); 25 mm from the lid on the endstop. Lowest carriage bottom: z 132 while printing, z 70 at full jog reach. The sockets never come forward of the tower's inner face, and the carriage rides in front of it, so the real gap is larger than this block model shows.
- **Height:** nozzle max z 370.7 (292 above the bed) at the centre, 251–292 above the bed at r 115–142. The toolhead's top reaches z 541 at most, 139 mm under the lid.
- The top-corner check is done (§5.4). The effector results are unchanged by the rerun (2.6 mm while printing).

### 5.12 Temperature expectation (honest)

Your Switchwire with PC panels and a DC bed doesn't reach 35 °C, so expect **~30–40 °C**. v2 heats only ~68 L,
which helps. Ways to push it up without a heater: seal the door and pass-throughs, keep the silver lining facing in, seal the lid joints,
heat-soak before printing. Measure with a chamber thermistor on the TriGorilla's spare input (fitted 2026-12-26; measurements below).

**Measured (2026-12-27): about 54 °C.** The expectation above was too low. One run from cold: `HEATSOAK BED=110 DURATION=7200`, door closed, toolhead at the bed centre at Z 10 with the part fan at 100 % and the nozzle at 150 °C. Logged every 30 s; data, plot script and plot in `archive/heatsoak_data/`.

![Heat soak with the bed at 110 °C](images/heat-soak-bed110.png)

| Measure | Value |
|---|---|
| Bed from 34 °C to 110 °C | about 20 min at full power (109 °C after 17 min, when the soak clock started; the last degree took a few minutes more. From the log, checked 2026-12-28) |
| Bed while holding, fan on | 109.95–110.05 °C |
| Heater power to hold 110 °C | about 90 %, 87 % in the second hour (113 W bed, §6) |
| Enclosure sensor, start → levelled off | 28 °C → about 54 °C |
| Eddy coil thermistor on the toolhead, at the end | 61 °C |

| Enclosure temperature | From cold | As `HEATSOAK` / `SOAK` duration (the clock starts when the bed is within a degree of 110 °C, about 17 min in) |
|---|---|---|
| 45 °C | 16 min | 0 |
| 50 °C | 24 min | about 7 min |
| 52 °C | 33 min | about 16 min |
| 53 °C | 43 min | about 26 min |
| 54 °C (ceiling) | 60 min or more | about 45 min |

- **Soak for ABS: `SOAK=900`** (15 min): about 52 °C in the first run, within 2 °C of its ceiling, about 35 min from cold. From a cooler start the figure is lower by the same amount (second run, below).
- The sensor reads air; the aluminium frame lags behind it.
- **The tapped bed height moves with heat**, which is why `PRINT_START` taps (§3): centre tap −0.04 mm cold, +0.11 mm with the bed at 60 °C for a few minutes, −0.23 mm after two hours at 110 °C. Likely cause (not separated by measurement): the bed rises first, then the towers grow as the frame soaks and lift the nozzle. The nozzle was cold for the first tap and about 140 °C for the last.
- Not measured: other bed temperatures, a soak with the fan off, whether the bed thermistor type (`Generic 3950`, assumed for this non-stock bed) reads true at 110 °C.

**Second run, 30 minutes (2026-12-27, same day): the chamber follows the starting temperature.** `HEATSOAK BED=110 DURATION=1800` from a 22.7 °C start (room 21.7 °C), after the thermistor swap of §3; log in `archive/heatsoak_data/soak_bed110_20261227b.csv`. The bed reached 110 °C in 22.6 min and held it at about 90 % again.

| Run | Start | Enclosure 46 min after heaters on | Rise |
|---|---|---|---|
| First (two hours) | 28.3 °C | 52.8 °C | +24.5 °C |
| Second (30 min) | 22.7 °C | 46–47 °C | about +24 °C |

- So the result is a **rise of about 24 °C at 46 minutes and about 26 °C when levelled off** (first run), not a fixed 54 °C. The times in the table above are for the first run's 28 °C start.
- Not an exact comparison: the chamber thermistor differs between the runs, and why the first run started at 28 °C is not recorded (a warmer room, or a chamber still warm from earlier tests).
- The swapped thermistor responds faster: 46.0–47.4 °C over the last minutes of the second run.

### 5.13 Electronics heat
With the floor at z 63, the **bottom bay is outside the chamber**, which resolves the v1 concern. The Pi 4, G2T and buck sit in the
ventilated cage above the lid, also outside. Add a Klipper `temperature_sensor` for the chamber anyway. (Fitted 2026-12-26, §3.)

**Measured during the heat soak (2026-12-27, §5.12):**
- **Pi 4 (cage, outside the chamber):** 44.8–51.1 °C over the first run (minimum and maximum only); 44.8–50.1 °C in the second, its fan cycling around the 48 °C target.
- **SHT36 (on the effector, inside the chamber):** second run: 39.7 → **68.0 °C** after 47 min with the chamber at 46–47 °C, still rising by about 1.5 °C per 10 min. It sits about 21 °C above the chamber air, as it does idle (44.8 °C at 24.7 °C). In a longer soak or a warmer room it would pass 70 °C: an estimate. The RP2040's internal sensor is not calibrated, so treat it as a trend. The board's rated limit has not been looked up.
- **Eddy coil thermistor (toolhead, 10 mm above the bed):** 61 °C (first run), 59 °C (second).
- **Bottom bay, near the TriGorilla (outside the chamber):** second run: 23.6 → 26.4 °C, levelled off. The always-on fan keeps the bay near room temperature under a 110 °C bed. No sensor on the PSU.

### 5.14 Toolhead (study calibrated 2026-12-05; adaptor and both toolboard mounts built)
`CAD/scripts/toolhead.py` (read-only study, results in `CAD/review/toolhead_study.json`).
- **Stack (owner; assembly corrected 2026-12-05):** Dragon full-body effector (top 52.5 above the tip) → Dragon "direct Sherpa Mini adaptor" (9.4 mm, **large flat face up**; its Ø5 filament hole on the nozzle axis; motor left or right only) → ProtoXtruder 2.0 with `front_ecas04_fix` (flat underside on the adaptor at 61.9; filament path on the nozzle axis) and the **4-line Pico MMU hub** on top (so **4 PTFE tubes + the XT30 cable** go down from the lid hub) → LDO-36STH20-1004AHG(XH) on the extruder's back, pointing left.
- **Motor seat (owner's placement, `CAD/review/motor_check.FCStd`):** the motor's Ø16 boss sits in the **largest hole** of the back part, extruder-STEP (0.2, 19.0); its ear holes (43.84 apart) land on the holes at (16.2, 33.9) and (−15.9, 4.1); connector up-left ~45°. So the motor axis is almost on the filament line front-to-back and 80.9 above the tip. (My earlier seat at (−9.9, 28.4) is a bearing seat, and the "6.4 mm shift" I fitted to compensate was wrong: removed.)
- **Arm geometry:** rods Ø5; effector joint holes 25.0 from the nozzle axis and 23.5 above the tip (effector model; **owner confirmed the height 2026-12-06**: ball centre 33.6 above the bed at Z10); ball pair spacing **53.5 ± 0.5** (owner, 2026-12-06; earlier 52). Owner's earlier offset measurement was 26.8 ± 0.2, so both offsets are reported. The toolboard comparison uses (25.0, 23.5, 53.5). `reach_study.py` uses the same values since the 2026-12-06 rerun (§5.11).
- **Check against the printer (motor left; gaps to the rod surface, ±0.2):** measured **7.8** at nozzle (−80, 0), **4.9** at (−100, 0), **6.9** at (−17.4, −98.5). Model with the full motor (the end cover was missing from the CAD and the analysis until 2026-12-06: solid 2 of the STEP, wrongly taken for the cable) and joints (25.0, 23.5, 53.5): **7.3 / 4.2 / 9.3** (with offset 26.8: 8.8 / 5.8 / 10.4). Same rod and height on the motor as the owner saw at the front-left point, which is still 2.4 mm optimistic, cause not found. Motor underside measured 63.7 above the tip, model 62.4. **Treat model gaps under ~3 mm as unproven.**
- **Arms limit the toolhead, not the enclosure.** Near a tower, that tower's arms stand almost upright beside the toolhead.
- **Motor direction** (corrected model; min gap to the rods over the print disk r ≤ 115, first contact radius): left 180° **+3.9**, r 140 · right 0° +3.9, r 140 · back 90° +0.8, r 120 · front 270° +1.0, r 125. **Keep the motor left (no change).** The earlier tables (motor right; contact at r 100) came from the wrong motor seat and are superseded.
- **SHT36 on the motor's back does not fit:** it puts the board 64 mm from the nozzle, into the arms even at the centre, and 5–15 mm past the fabric line at the print edge.
- **Edge-on between one arm pair doesn't work either.** I first assumed a pair's rods always stay 52 mm apart in the board's plane. They don't: when the effector moves sideways relative to a tower, both rods tilt across, so they cross that space higher up. The study showed contact in all three slots, plus the tower rail and the fabric.
- **Free space map** (every rod, every nozzle position within r 115): no rod comes closer to the nozzle axis than **34.5 mm up to 100 mm above the tip**. The clear radius grows to about 37 at 115, 39 at 140 and 42 at 180. The whole toolhead must fit inside that; the motor (r ≈ 33) already almost fills it.
- **Superseded: SHT36 above the MMU hub.** That put the toolhead's top 203 above the tip (z 574). The top is now the XT30 plug: 170 above the tip with the back mount (z 541), 188 with the front mount (z 559). `keepout_top_z` in `enclosure_geom.py` is 559 since 2026-12-08, so it covers both mounts.
- **SHT36 V3** (`reference/sht36_v3/`): PCB 51.3 × 45, parts −4.0…+8.6 (12.6 thick), mount holes 43.84 apart (the round-motor pattern).
- **SHT36 placement (2026-12-06):** real SHT36 V3 model, 51.3 side horizontal, XT30 tab on top with the plug pointing up (owner; `reference/sht36_v3/pin.webp`), plug + cable start estimated 12 × 6.5 × 22. Gaps below are to the rods while printing (r ≤ 115) with the full motor and joints (25.0, 23.5, 53.5); in brackets with joint offset 26.8. Both mounts are in `kossel.FCStd` (the front one hidden) and both were printed, fitted and approved; a builder prints **one**.
  - **Back mount (was option 4; the default in the CAD and the reach study)** — `CAD/scripts/toolboard_mount_back.py` → `STLs/Effector/toolboard_back_mount_x1.stl` (**revised 2026-12-24, see the sub-item; approved 2026-12-25**). Board upright right above the motor, front (RP2040, connectors) facing −x like the motor's end cover: centre y +2.5, x −23.2…−10.7, z 102.2–148.0 (3.4 above the motor), XT30 plug top 170. The mount is **stepped**, because a flat plate on the ear face would leave only +1.0 to the rods: ring plate (4 mm) on the motor's ear face round the Ø36 body → bar over the motor → carrier behind the board, 0.7 in front of the hub, with a hexagonal window and two bosses (M3×5×4 inserts, 3.4 standoff). The motor's ears are threaded M3 (owner confirmed), so its two ear screws come from the extruder side, must be about 7 mm longer and take an **M3 nut each** on the plate's outer face. The first version had a 9 × 5.5 slot for the motor connector (removed in the revision below). No strain relief (owner ties the XT30 cable to a PTFE tube). Prints standing on its left edge, 6.0 g, nothing beyond 45° except one 2.6 × 0.1 mm bridge line. **Gap: +4.9 (the board; the mount itself +5.1), first contact r 130, (+6.6).** Not modelled: the motor's cable plug under the board (estimate clears it by 5).
    - **Revised 2026-12-24 (owner's first print):** the mount hit the extruder's **reduction gear**, which was not in the model. The gear is an HGX-Lite 2.0 part (`reference/protoxtruder2.0/hgx-lite-2.0.STEP`: tip Ø23, 3 thick, on a Ø9.5 pinion with a Ø3 shaft in two MR63ZZ). Its bearing seats in the ProtoXtruder's back part put its axis 9.9 left of the filament and 37.8 above the adaptor, the gear 3.5–6.5 in front of the extruder's back face: its tip reaches z 101.8, 1.8 above the floor of the bar and the carrier (35.9 mm³ of overlap). Now a relief of gear + 1.0 (radial and towards the motor) is cut from under the bar and the carrier: 2.8 deep, 15.7 wide at the floor; 2.1 of bar and 2.7 of the carrier's bottom rail are left above it, 2.8 of bar towards the motor. **The connector slot in the ring plate is gone**: the mount goes on from above, not from the side (owner). 6.1 g, still nothing beyond 45°. The gear is in `kossel.FCStd` as `KV_extruder_gear` (plain cylinders, no teeth). Gaps to the rods are unchanged (nothing was added).
  - **Front mount (was option 2; owner: OK, 2026-12-06)** — `CAD/scripts/toolboard_mount_front.py` → `STLs/Effector/toolboard_front_mount_x1.stl` (with its 2 spacers; **approved 2026-12-24**). Board in front of the hub's column, above the switch box, front (RP2040) facing +x, XT30 up; PCB back at x 9.5 (rear parts 0.9 from the column), centre y +0.6, z 120.0–165.8, plug top 188. Saddle round the column (back wall + side walls, 0.3 clear) standing on the seat plane of the hub's own M3 screw at (4.6, −9.8, z 103.6); a tongue drops into that screw's cup and the screw (7 mm longer) clamps it; a lip in front of the column's front-right corner under the board takes pushes on the connectors, so the mount goes on **from above with the 4 PTFE tubes unplugged**; two 5.2 mm wings with M3×5×4 inserts; **two loose printed spacers** (Ø5.8 × 3.4) instead of bosses (bosses would need support: the board's rear pins sit right under one hole, and the tongue only prints this way up). Prints as it stands, 18.8 × 50.8 × 39.0, 6.2 g with spacers, nothing beyond 45°. Board screws M3×10. **Gap to the rods at r ≤ 115: +7.7** (board corner; mount itself 10.9), first contact r 135 (+9.4 / r 140 with joint offset 26.8); back mount: +4.9, r 130. By radius: 100 13.6, 110 9.8, 115 7.7, 120 5.7, 125 3.6. Static: board to hub 1.9, rear parts to wings 0.78, plug in the cup 0.25–0.3. To check: one screw + saddle is less rigid than the back mount's two; the hub's cup shape comes from the model.
    - **Lowered 2.5 mm (owner, 2026-12-11):** board now z 117.5–163.3, plug top 185.3 (z 556), mount 36.5 tall, 5.7 g with spacers. The 120.0 was not needed for the rods: a box model of the board loses 0.1 mm at r 115 (so about +7.6). The board is 2.8 mm above the hub's front part; the lip under it is 1.9 mm tall (was 4.4). Not lower: the lip would vanish. The other numbers in this item are for the old height. `toolboard_mounts_r2.FCStd` and `kossel.FCStd` updated; `keepout_top_z` stays 559.
  - **Dropped:** option 1 (in front of the switch box; the motor alone has +1.9, contact r 130) and option 3 (low at the front, under the switch box: +0.9 as placed and at best +1.0 anywhere in a 6 090-placement search, `CAD/review/toolboard_opt3_search.csv`; the 51 mm board sits between two towers' rods there).
  - **Fillets:** both mounts have 1 mm cosmetic fillets from `CAD/scripts/fillet_util.py`, which only rounds edges that stay within 45° in the print pose and leaves the bed face, holes, bosses and mating faces sharp.
  - **Files:** current model and numbers in `CAD/review/toolboard_mounts_r2.FCStd/.json`. Older study files there (`toolboard_options.*`, `toolboard_opt4_mount*`, `toolboard_mounts.FCStd/.json`) are superseded.
- **Simplified adaptor (`CAD/scripts/adaptor.py` → `STLs/Effector/adaptor_simple_x1.stl`; approved 2026-12-24):** the original is an inverted pyramid whose decorative upper flare reaches x 22.9; the new one is a 24 × 25.5 centre block with two 8 × 5 arms, same 9.4 height, Ø5 filament hole, the 4 effector screws and 2 M3×5×4 inserts 43.6 apart for the extruder. 24.0 × 50.6 × 9.4, 4.7 cm³. **Revised 2026-12-22 (owner: the first draft with straight walls did not go on with the fans fitted):** the centre block now stays 0.2 mm inside the original's three sloped faces (42.8° from vertical, measured on its STL) over the whole height, since the fans stand beside them; the two arms pass over the faces. **Fan check:** three 30 × 30 × 10 boxes on the effector's fan seats (30 × 30 faces, 33.2° from vertical, top edge at the effector's top). The first draft cut into all three (66–146 mm³). Now: 0.91 and 1.07 mm to the two −y fans (the original: 0.87 and 0.86). The +y arm overlaps the +y box by 11 mm³, up to 1.1 mm at the fan's outer top edge, exactly as the original's own arm does. Redone with a real fan model (`reference/fan_3010/30mmfanv2.step`, Printables 120187: 30 × 30 × 10, R3 corners) on the seats: the same picture, 1.0 mm to the two −y fans (the original 0.8), and the +y arm of both the new part and the original 1.2 mm into the +y fan's outer top edge (11.7 mm³). The owner confirmed it on the printer (2026-12-22): the original's ear did touch the fan, and a channel was cut into it by hand, about 7.4 mm from the ear's tip and 1.2 mm deep. The new part has that channel built in: the fans' shape plus 0.5 mm is cut out of the +y arm's underside, 6.9–10.8 mm from its tip, 1.8 deep, leaving 3.2 mm of arm and the insert's full 1.3 mm wall. With it: 0.4 mm to the +y fan (real model), 1.0 mm to the other two. The effector screws are flat-head M3×14 (what the owner uses on the original: flush and holding; 4.6 mm into the effector) in 90° countersinks (Ø6.5) with Ø3.4 through holes; the original's Ø5 counterbores were too small for a socket head. Wall round the holes: they sit 1.0–1.5 mm from a sloped face at the effector, so each hole is open to the side for its first 0.3–0.8 mm (the original's Ø3 holes: 0.1–0.5 mm), has 1 mm of wall from 1.3–1.8 mm up and 3.7 mm or more at mid height; the screws only press the part onto the effector, so this does not weaken the joint. The −y arm is a full one like the +y arm (the original's is tapered): both inserts have a 1.3 mm wall all round and a 5 mm hole (owner, 2026-12-22); it clears the fans as above. A 5.5 mm arm would leave 0.5 mm, 6 mm only 0.1. Picture: `docs/images/adaptor-taper-draft.png`, below (the original weighs 7.0 g: the gain is clearance, about 1 g of weight). Prints top face down, no overhangs. Dropped: the two Ø3 holes on the original's motor-side tab.

  ![simplified adaptor against the original and the fans](images/adaptor-taper-draft.png)
- **Ball joints:** stock Anycubic "fisheye" rod ends on M3 screws into the effector bosses (photo `reference/effector arm ball joint closeup.jpeg`); likely the SI3T/K / PHS3 size (M3 bore, ball 6 wide, eye Ø12 × 4.5): owner to confirm with calipers.
- **Both mounts supported (owner, 2026-12-08):** the back mount is the default in the CAD, and everything that depends on the toolhead (lid-hub guide, clearances, `keepout_top_z`) is designed for both.

### 5.15 Hardware in the CAD (2026-12-06)

**Fasteners-workbench shapes and the bottom section (2026-12-28).** On the owner's request `hardware.py` now draws its screws, nuts, washers, inserts and T-nuts with FreeCAD's Fasteners workbench (ISO 7380-1, ISO 10642, ISO 4762, ISO 4032, DIN 985, ISO 7089, ISO 4014, GN 505, the workbench's heat-set insert), at the same places as before; without the workbench it falls back to plain shapes. The screws that `upper_assembly.py` draws itself (top corners, carriages, endstops) were still plain shapes at v0.60 (superseded, see the end of this paragraph). It also adds hardware to the owner's bottom section, which had fasteners in the corners only: it reads the owner's parts under `Bottom` in `kossel.FCStd` and fills holes that hold nothing yet, as items named "Bottom: …". After the owner's review of the first draft the same day (which hole takes what, which are fillets, hex holes or a slot, and that the old LCD parts are off the machine), the rules and counts are (in the BOM since v0.63): **All scripts since v0.64 (owner, 2026-12-28: the request was for every plain screw, not only `hardware.py`'s):** the helpers moved to `CAD/scripts/fasteners.py`, and `top_corner.py` and `upper_assembly.py` use them for the top corners (belt-tension screw as M4x25 socket head, head type assumed, with its M4 nut; M3x20 socket head idler screw; M4x10 mount screw), the carriages (M3x12), the endstop mounts (M4x8, M3x6), the bed knobs' nuts, and the toolboard study's ear nuts and board screws (M3x6 button head, drawn whole where the study had only the head). Positions and counts did not change. Left plain: the two tips of the motor's own ear screws (`back_ear_screw_end`), which belong to the motor.

| Where | Hardware |
|---|---|
| Ø4.5 hole with a Ø8 counterbore and an extrusion behind it (skirts, board mounts, cover holders) | 35 × M4 button head (18 × M4x8, 17 × M4x10) + 35 M4 T-nuts |
| Ø4.4 holes of the bed mounts (6), cover holders (6) and board mounts (9), and the two skirt-corner holes under the owner's power-supply bracket screws | 23 × M3x5x4 heat-set insert. The twin of each skirt-corner hole stays empty: it is there so that both corners are one part (owner) |
| Bed, over the bed mounts' inserts | 6 × M3x8 button head (owner) |
| Side covers over the cover holders' inserts | 6 × M3x8 button head |
| Side and corner covers, Ø3.4 hole with only an extrusion slot behind it | 24 × M3x8 button head + 24 M3 T-nuts (assumed from the holes; confirmed by the owner, 2026-12-28) |
| 6020 fan onto `Board Mount Front`'s inserts | 4 × M3x25 socket head (owner: M3 socket head, length as needed) |
| Skirt corners, Ø6.3 hole | 3 × M5x7.1x5.8 heat-set insert (owner) |
| Rubber feet into those | 3 × M5x16 button head, head in the foot's counterbore (owner: M5 button head, length as needed) |

No free hole is left unexplained. The four M2.5x18 standoffs in `Board Rear Left` held the Raspberry Pi Zero of an earlier build: the owner hid them (2026-12-28) and they are not in the BOM. The origins of the containers the merge makes are hidden now, as FreeCAD makes them (owner, 2026-12-28).

**Bed mount and corner cover variants (found and put right 2026-12-28).** The owner noticed that all three corner covers in the CAD have the bed-cable outlet and that no bed mount has the cut-out for the heater's solder point. The backups confirm it. In the first file (`kossel_v0_2026-12-06.FCStd`, saved 2026-12-05) the corner at tower B (the container named `Corner Bed Mount C`) held the body `Bed Mount Outlet` (with the cut-out, 15 720 mm³, the shape of `[a]_bed_mount_with_outlet.stl`) and the covers of the two other corners were an older, lower model (22 mm). In the next backup (2026-12-06 17:19, before the commit "owner's edits to the bottom section") the `Bed Mount Outlet` body is gone, replaced by a plain copy (`Bed Mount005`), and the two other covers are copies of the outlet cover. The plain cover (`corner_panel_x2.stl`) never was a separate object: it is the outlet cover's body one step before its last pocket (`Fillet032`, 36 936 mm³). The released STLs were right; only the CAD showed the wrong variants. Put right the same day on the owner's request ("tower B has both cutout on the bed mount and corner cover; other tower has no outlet"), through `assemble_kossel.py`: `Bed Mount005` took the cut-out shape from the first backup and is now labelled `Bed Mount Outlet`, and the covers of the two other corners took the shape without the outlet (now `Corner Cover005` and `Corner Cover006`). Each sits exactly where the old shape was.

`CAD/scripts/hardware.py` reads the hole positions from the finished parts and places every screw, nut, washer, insert, T-nut, magnet and bearing as a solid. In `kossel.FCStd` they sit under `Hardware`, one container per item with the count in its label. "Elsewhere" = hardware that sits with its assembly (`Top Corners`, `Motion`, `Toolhead`, the bed mounts).

| Item | In `Hardware` | Elsewhere | Total |
|---|---|---|---|
| 8x2 magnet | 32 | 0 | 32 |
| GT2 idler, 6 mm belt, 3 mm bore | 0 | 3 | 3 |
| M3 nut | 26 | 5 | 31 |
| M3 nyloc nut | 30 | 0 | 30 |
| M3 washer | 12 | 0 | 12 |
| M3x10 button head screw (spool mount) | 4 | 0 | 4 |
| M3x12 button head screw | 32 | 12 | 44 |
| M3x14 countersunk screw (adaptor to effector; as used on the original, owner 2026-12-22) | 4 | 0 | 4 |
| M3x20 cap head screw (idler) | 0 | 3 | 3 |
| M3x5x4 heat-set insert | 83 | 0 | 83 |
| M3x6 button head screw (TFT on its standoffs) | 4 | 0 | 4 |
| M3x6 button head screw (toolboard, length assumed) | 0 | 2 | 2 |
| M3x6 self-tapping screw (endstop PCB, type assumed) | 0 | 6 | 6 |
| M3x8 button head screw | 75 | 0 | 75 |
| M3x8 countersunk screw (door edge covers 16, lid hub guide 6) | 22 | 0 | 22 |
| M4 drop-in T-nut | 45 | 3 | 48 |
| M4x8 button head screw (endstop mount, length assumed) | 0 | 3 | 3 |
| M4 nut | 0 | 3 | 3 |
| M4 washer | 12 | 0 | 12 |
| M4x10 button head screw | 27 | 3 | 30 |
| M4x10 countersunk screw | 12 | 0 | 12 |
| M4x16 button head screw | 6 | 0 | 6 |
| M4x25 screw, belt tension (length assumed) | 0 | 3 | 3 |

- **Check against §5.4–5.9:** the counts per part match the lists there (sockets 24 M4 + 6 inserts; ledge 12 M3×8 + 12 washers + 16 inserts in the lip + 6 in the brackets + 3 M4; lid 12 countersunk + 12 M3×12 + 30 inserts; cage D (since 2026-12-21, read from `enclosure_cage_d.FCStd`) 6 M4×16 through the trays and lugs + 10 M3×8 deck screws + 18 M3×12 with nylocs (6 wall joints, 12 deck joints) + 4 M3×10 into the spool mount + 6 flat-head M3×8 for the hub guide + 3 M3×8 for the seal ring + 4 M3×6 for the TFT, with 21 inserts (10 in the walls, 4 TFT standoffs, 3 hub guide, 4 spool mount); door 26 M3×8 (16 of them flat head) + 26 nuts + 28 magnets, plus 4 in the front ledge lip; clamp strips 40 M3×8).
- **Also counted:** 12 M4 washers under the top sockets' screws (§5.4), 6 more T-nuts for the cage lugs, 2 + 2 inserts in the adaptor and the toolboard mount, 4 M3×12 carriage screws per tower (length assumed).
- **Not in the count:** the 8 spare insert bosses on the front arc of the ledge (superseded: the front ledge pieces of 2026-12-21 have no bosses, §6a row 21), the deck's mounting points (M3 inserts, fitted as used), the four M2.5 screws of the Pi stack (they cut their own thread in the tray's posts) and whatever holds the buck converter, the spool holder that screws into the spool mount, the effector's own hardware, rod ends. Your own fasteners in the bottom section are separate (FreeCAD Fasteners objects under `Bottom`).
- **Unused holes:** the two front cage corners have the four Ø3.4 spool-mount holes of the back one (same part), with nothing in them.
- **Spool mount screws:** M3×10, as fitted (owner, 2026-12-22); the length rule alone would give M3×8.
- The full table with a per-part breakdown is written to `CAD/build/hardware_bom.txt` on each run.

### 5.16 Umbilical study (2026-12-08)

![umbilical study](images/umbilical-study.png)

`CAD/scripts/umbilical_study.py` (no CAD needed; numbers in `CAD/review/umbilical_study.json`, shapes in the picture below). The bundle (4 PTFE + the XT30 cable, taken as Ø13) is modelled as one elastic rod from the lid hub (z 684, on the lid axis) to the MMU hub's inlets (133.1 above the tip, on the nozzle axis), over the printing disk r 115 at all heights.

- **The distance changes by 306 mm:** straight line from the lid hub to the MMU hub is 180 mm with the toolhead homed (every homing goes there) and 486 mm with the nozzle on the bed at r 115.
- **A fixed-length bundle does not fit.** At 505 mm (the longest distance + 4 %), the 325 mm of slack at the top bows 217 mm sideways: 6 mm past the fabric at the mid-sides, 8 mm under the lid ribs, bend radius down to 44 mm. Raising the clamp (cage top) or letting it tilt does not help: the slack is the same.
- **A bundle that slides through the lid hub fits easily.** The length inside the chamber then runs 181–491 mm (stroke **310 mm**):

  | Guide in the lid hub | Tightest bend | To the arms | To the fabric |
  |---|---|---|---|
  | Straight, vertical | R 92 | ≥ 39 mm | ≥ 43 mm |
  | Bell mouth (bundle free to tilt) | R 142 | ≥ 39 mm | ≥ 43 mm |

- **What this means for the lid hub and the cage:**
  - The lid-hub gland is a smooth guide, not a clamp. "Bell mouth" is only a description, not a product: a printed ring in the lid hub whose hole flares out like a trumpet on the underside, with a rounded lip, so the tubes can lean in any direction without rubbing on a sharp edge.
  - Up to 310 mm of bundle comes up through the lid when the toolhead rises. The cage (90 mm tall at the time of the study, 42 mm as built) is much lower than that, so its centre must be an open chimney and the bundle leaves through the cage top; the PTFE tubes then arc to the Filamentalist shelf and move with the toolhead.
  - The XT30 cable needs the same 310 mm: tied to the tubes it leaves the cage top with them and loops back down to the G2T.
- **Limits of the model:** one rod in one vertical plane, no gravity, no friction in the guide, same result for both toolboard mounts (the bundle starts at the hub's inlets). The hub model has four inlets; the real hub also has a Ø2 centre hole for the bypass (owner, 2026-12-08: added as a negative part in OrcaSlicer), so the on-printer spool's filament is a fifth line in the bundle.

## 6. Electronics: cage on the lid

See [wiring.md](wiring.md). The Pi 4, G2T, FLY-TFT and a 5 V buck go in the cage. **The FLY-G2T is a HAT on the Pi's GPIO header** (owner), so the Pi and G2T are one stack, on the Pi tray (§5.7). The PSU, TriGorilla,
motors and bed wiring stay in the bottom bay. New runs between top and bottom: a 24 V pair and one USB, best routed along a pillar or a tower.
The umbilical drops straight through the lid hub; at the cage end its power pair goes to the top WAGO and its data pair to the G2T.

**Findings and wiring (owner, 2026-12-14; details in [wiring.md](wiring.md)):**
- **Supply:** LRS-350-24 (not stock: the printer came with a 12 V 350 W supply; the slimmer Mean Well replaced it before this conversion. Owner, 2026-12-28), one 24 V rail on three terminal pairs: TriGorilla 11 A input (bed), TriGorilla 5 A input, and a WAGO (always-on bottom fan, and from now the pair to the cage).
- **Bed:** 5.1 Ω, about 4.7 A and 113 W at 24 V: no external bed MOSFET. Low power for its size, so slow to ABS temperatures in open air. In the closed enclosure it reaches 110 °C in about 20 min and holds it at about 90 % (2026-12-27, §5.12).
- **Pi 4 to TriGorilla: USB**, shielded, a 2 m cable with a right-angle B plug (the path is 0.9–1.0 m; the socket is 45 mm from the back motor) (at the time of this note the Pi Zero 2 W used the UART pins; it was removed 2026-12-18). The board's 5 V selector is on DC and the USB socket's 5 V pin ends at the selector's open USB pin (measured), so the Pi does not back-feed the board.
- **Pair to the cage:** 18 AWG with an inline fuse of about 7.5 A at the bottom; in the cage a WAGO 221 splits it to the umbilical's power pair (24 V + GND to the SHT36) and to a 5 V buck (at least 3 A) for the Pi 4. The G2T has no 24 V input and does not power the Pi (Mellow's wiring diagram, `reference/fly_g2t/wiring.webp`): it carries only the RS-232 pair and the TFT ribbon. The buck is non-isolated, so the Pi's ground and the supply's −V are one net, as the RS-232 link requires.

### Add-on mounts (R8, soft)
- The **cage deck's 35 mounting points** (M3 inserts on a 40 mm triangular grid, §5.7) and the blank trays inside the cage are the mounting surfaces. A 16.3 mm pipe clamp for add-ons on the pillars is not designed.
- **Pico MMU** (from its wiki): 4 lanes; mounts on its own NEMA17 (≤ 40 mm); a servo selects lanes. It needs a filament-hub sensor,
  **a toolhead filament sensor**, and a **cutter (recommended)**. The listed cutters are for Sherpa Mini/Orbiter 2, **not the ProtoXtruder**.
  Drive it from an EBB42 on USB to the Pi 4 in the cage (short wiring). Its PTFE goes through the lid hub.

## 6a. Test-print record (plan decided 2026-12-05; all rows passed by 2026-12-26)

This is the order the parts were test-printed in and what was checked on each; the ticks are the owner's. It doubles as a checklist for another builder: print **one** of each first, check the fit on the printer, then the rest of the set. The rule during the build: drafts stay in `CAD/review/` (not committed); once a part has ✓ in Passed, its STL moves to `STLs/` and is committed (the list is `APPROVED_STLS` in `CAD/scripts/enclosure_geom.py`). ABS with shrink compensation, 0.4 nozzle, 0.2 layers.

| # | Part (STL) | Check on the printer | Printed | Passed | Notes |
|---|---|---|---|---|---|
| 0 | `door_jamb_clip`, `pillar_clamp`, `pillar_socket_bottom` | snap fits, clamp on the pipe, socket on the tower and bottom corner | ✓ | ✓ | earlier test prints; socket has a tiny play, the screws clamp it |
| 1 | `pillar_socket_top` | endstop JST plug clears the 3 mm cheek; seats 0.2 mm under the top corner; M4 T-nuts reachable | ✓ | ✓ | |
| 2 | `floor_ledge_a` + `floor_ledge_b` (one pair, at one tower) | rests on the front/rear covers; ear screws + washers clamp it to the bottom socket; a/b joint lines up | ✓ | ✓ | 2026-12-18: the front pair becomes `front_floor_ledge_a_x1` + `front_floor_ledge_b_x1`, with magnet pockets in the lip for the door's bottom bar and no insert bosses (row 21); the other four pieces are unchanged |
| 3 | `lid_sector_a` + `lid_sector_b` (the pair meeting at one tower) | flat on top frame, corner and tower (z 680); Ø10 hole over the belt-tension screw head; countersunk M4s over the frame's top slot; clears the top socket and pipe; rib bolts line up | ✓ | ✓ | |
| 4 | `clamp_strip` + a strip of the real fabric | grip on the fabric, inserts in the ledge lip / lid skirt | ✓ | ✓ | accent color [a] |
| 5 | `door_bottom_base_*` + `door_bottom_cover` | after #2 passes: base and cover mate with the fabric between them; the bar hooks over the floor-ledge lip (the jamb clips belong to the door edge bars, #6) | ✓ both | ✓ both | accent color [a] for `door_bottom_cover`. 2026-12-18: redesigned as five pieces (`door_bottom_base_x5`, `door_bottom_cover_x5`); the ticks are for the two-half version; the five-piece one is approved in row 20, the two-half STLs are retired. New tests: folded, segment 1 mates with segment 4; the bar snaps onto the lip magnets and still lifts off |
| 6 | rest of the sets (sockets x3, ledge x3+x3, lid x3+x3, clamp strips, door edges) | full assembly | ✓ | ✓ | |
| – | `ledge_bracket` | | ✓ | ✓ | accent color [a] |
| – | `door_edge_cover` + `door_edge_base` | | ✓ both | ✓ both | `door_edge_cover` is accent color [a]. 2026-12-18: cover holes countersunk for flat-head M3; approved by the owner 2026-12-19 |
| – | `pipe_extension_x1` | | ✓ | ✓ | optional: only for a pole that is too short (§5.4); noted there and in the BOM |

**Cage D and spool mount (§5.7; added 2026-12-11).** After the enclosure, since the cage stands on the assembled lid. Rows 7 and 8 are small test pieces and can be printed any time.

| # | Part (STL) | Check on the printer | Printed | Passed | Notes |
|---|---|---|---|---|---|
| 7 | `spool_mount_thread_test` | the Neptune 2 style holder screws in by hand, without binding or wobble | ✓ | ✓ | 10 mm ring, ~3 g; the thread is a bit binding due to seams on the thread, can be fixed by misaligning the seams (Orca: best solution is aligned seam + scarf joint, inner hole is misaligned while outer wall is still aligned + the scarf joint effect) |
| 8 | `tft_fit_test` (passed, owner 2026-12-19) | four holes match the board; the window shows the whole picture and no bezel; the screen's face sits flush on the plate (posts 4.5 mm, measured on the real TFT) | ✓ | ✓ | turn the plate 180° if one side is cut off |
| 9 | `cage_corner_back` | stands flat on the lid; both lugs on the lid's free M4 holes, T-nuts catch (M4×12); the pocket clears the belt-tension screw head; cable notch is on the side you want | ✓ | ✓ | first real cage part |
| 10 | `spool_mount` | after 7 and 9: four M3×10 from inside the corner reach its inserts; block sits on the lid against the corner flat; holder's collar seats; a full spool clears the lid edge and turns freely | ✓ | ✓ | accent color [a] |
| 11 | `cage_side` (one) | after 9: joint tab meets the corner's tab, M3×12 + nyloc goes through; the corner's lug passes under it; wall tops are level | ✓ | ✓ | |
| 12 | `lid_hub_guide` + `hub_seal_ring` + `hub_seal_tpu` (TPU) | hub on the lid's six inserts with **flat-head** M3, heads flush; ring clamps the seal (3 × M3×8). With the real bundle: it passes the Ø20 throat and slides without the petals dragging | ✓ | ✓ | part-fit checks only, bundle check waits for the toolhead (§5.14, §5.16); accent color [a] for `hub_seal_ring` + `hub_seal_tpu` |
| 13 | `pi_tray` | after 9: lies on the two lugs (M4×16), clears the hub plate; Pi + G2T on the four posts (M2.5 screws bite into the Ø2.05 holes and hold); USB and LAN plugs fit beside the wall; power, HDMI and audio plugs pass the gap in the rib | ✓ | ✓ | 2026-12-18: rib gap added along the side sockets (row 22) |
| 14 | `cage_front` (fits, approved, owner 2026-12-21) | after 8 and 11: TFT on its standoffs inside the hood, connector and ribbon have room (19 mm); joints to both front corners | ✓ | ✓ | accent color [a]. The first print (holes on 92.33 × 50.42) did not take all four screws: pitch corrected to the measured 92.5 × 50.5, and the ABS shrinkage setting had reset to 100 % (the red ABS measured 99.1 % in XY, 99.3 % in Z) |
| 15 | `cage_deck_a` + `cage_deck_b` (one pair) | after 9, 11 and 13: M3×8 into the wall's deck inserts; rib joint M3×12 + nyloc; nothing touches the Pi + G2T (2 mm under the ribs); an M3 insert seats in a mounting point | ✓ | ✓ alternative | 2026-12-19: the alternative (joint screws away from the mounting inserts) is now the default; the `_alt` STLs are the same as the plain names |
| 16 | rest of the cage (`cage_corner` ×2, second `cage_side`, the other deck sectors, `cage_deck_front_a/b`, `tray_blank`, `cable_clip`) | full cage: deck closes round the hood; front deck sectors sit firm without screws at the front wall; clip snaps on the back pipe over the fabric and holds the cables | ✓ | ✓ all | `tray_blank` and `cable_clip` as needed |

**Revisions after the first assembly (added 2026-12-21).** Parts that were approved in an earlier shape and changed after the assembly feedback of 2026-12-18. All three passed (2026-12-26): their STLs are in `STLs/Enclosure/` (`pi_tray_x1` in `STLs/Top_Cage/`) and the two-half bar STLs are retired.

| # | Part (STL) | Check on the printer | Printed | Passed | Notes |
|---|---|---|---|---|---|
| 20 | `door_bottom_base_x5` + `door_bottom_cover_x5` | five pieces along the door's bottom edge, fabric between base and cover (2 × M3×8 + nut each); the row hooks over the floor-ledge lip as before; **folded: segment 1 mates with segment 4** and the door stays folded | ✓ | ✓ | replaces the two halves of row 5 (§5.8, "Folded door"). Cover is accent color [a]. One 8 × 2 magnet in the pocket of bases 1, 2, 4 and 5 (the middle one stays empty) |
| 21 | `front_floor_ledge_a_x1` + `front_floor_ledge_b_x1` | replace the two front ledge plates (same screws and washers); an 8 × 2 magnet glued flush in each of the four lip pockets, each attracting its bar magnet; with row 20: the bar snaps onto the lip and still lifts off by hand | ✓ | ✓ | §5.8 "Lip magnets", §5.9. No clamp bosses or inserts on these two. The other four ledge plates stay as they are |
| 22 | `pi_tray` (with the rib gap) | with the Pi screwed on: the USB-C power plug, micro-HDMI and audio plugs pass the gap in the rib | ✓ | ✓ | the released STL already has the gap; row 13's ticks are for the tray without it |

**Toolhead (§5.14; added 2026-12-11).** Independent of the enclosure and the cage: can be printed any time. A builder prints **one** of rows 18 and 19 (the back mount is the default in the CAD); the lid-hub guide works with either. Both were printed and passed here.

| # | Part (STL) | Check on the printer | Printed | Passed | Notes |
|---|---|---|---|---|---|
| 17 | `adaptor_simple` | goes on with the fan shroud and fans fitted; the 4 flat-head effector screws sit flush in their countersinks and reach the effector's threads; extruder screws reach the 2 M3 inserts (43.6 apart); Ø5 filament hole on the nozzle axis, filament passes freely; extruder sits flat, motor on the left | ✓ | ✓ | optional: replaces the original adaptor for rod clearance. Approved 2026-12-24 (the version tapered like the original, flat-head screws, fan channel) |
| 18 | `toolboard_back_mount` | ring plate on the motor's ear face with the two longer ear screws + an M3 nut each; goes on from above (no connector slot any more); **the extruder's reduction gear turns freely in the relief under the bar (1 mm all round)**; the motor's plug fits under the board; SHT36 on the two bosses (M3 inserts), XT30 up; 0.7 mm to the hub. Then jog to r 115 towards each tower: rods stay about 5 mm from the board | ✓ | ✓ | approved 2026-12-25 (the version with the gear relief and no slot). Ear screws about 7 mm longer |
| 19 | `toolboard_front_mount` (with its 2 spacers) | goes on from above with the PTFE tubes unplugged; saddle round the hub's column, tongue in the screw cup, the hub's M3 screw (7 mm longer) clamps it; SHT36 on the wings with the spacers, M3×10; firm enough when plugging connectors. Then jog to r 115: rods stay about 8 mm from the board; board sits 2.8 mm above the hub's front part | ✓ | ✓ | approved 2026-12-24; one screw + saddle is less rigid, the cup's shape comes from the model |

## 7. Work done and what is left

### Done
- **Design:** skeleton v2 approved (2026-12-03); reach study (§5.11); every enclosure, cage and toolhead part designed, with the finishing pass (§5.10).
- **Printed, approved and assembled (§6a, all rows passed):** pillar sockets, floor ledge plates and brackets, lid sectors, clamp strips, pillar clamps, jamb clips, door edge bars, five-piece door bottom bar with the lip magnets; cage D with the TFT hood, Pi tray, blank trays, cable clips, hub guide and seal, spool mount; simplified adaptor and both toolboard mounts. Enclosure assembled 2026-12-18, cage 2026-12-21, toolhead 2026-12-24/25.
- **Electronics (§3, §6):** Pi 4 with the G2T and the TFT in the cage, TriGorilla on USB, SHT36 on RS-232, eddy probe, camera: installed and running (2026-12-18 to 2026-12-25), wired as in [wiring.md](wiring.md). The bed heater was measured (5.1 Ω, 113 W) and needs no external MOSFET.
- **Klipper (§3):** configuration restored on the Pi 4 (2026-12-19); SHT36 flashed and configured (2026-12-22); display and touch working (2026-12-22); resonances measured and input shaping set, which was goal G3's first step (2026-12-25); eddy probe calibrated with tap, `DELTA_CALIBRATE` by tap, bed screws levelled, `PRINT_START` taps the centre for Z (2026-12-25/26). The configuration is backed up to git from the Pi every four hours.
- **Chamber temperature (G1, §5.12):** enclosure sensor fitted (2026-12-26); `HEATSOAK` macro and `PRINT_START SOAK=`; two soaks at a 110 °C bed measured: the chamber rises about 25 °C above its start, 54 °C from 28 °C (2026-12-27). Bay sensor fitted; bay and SHT36 temperatures measured (§5.13).
- **Calibration and test prints (§3; 2026-12-27/28):** print area worked out and set in the slicer (Ø218 × 250 with a back exclusion area); enhanced delta calibration saved and verified by a second print (within 0.1 mm over 74 mm); first layer checked on a Ø190 disc; Voron cube at 180 mm/s; 240 mm tube (Z scale correct).
- **CAD and repository:** `kossel.FCStd` holds the whole printer (state below); repository laid out for release with an MIT licence (2026-12-26).

### Build notes for the enclosure
Print the approved sets. Quantities are in the STL names (`_xN`); hardware counts in §5.15. Glue the door magnets by the polarity plan (§5.8). Cut the fabric: door about 430 × 640 mm (§5.8), the two other arcs from the tent's side + back band (§5.3). If a pole is shorter than the cut length, print `pipe_extension_x1` (§5.4).

### Build notes for the umbilical (owner, 2026-12-27)
- The toolhead cable starts in the cage; the PTFE tube comes from outside. Taped together they slide through the lid hub as one bundle, so the cable needs a slack loop above the printer that follows the bundle as it rises. The cable's length limits how far that goes.
- First fault: the bundle caught at the enclosure and was squashed when the toolhead homed. Cured by more cable slack and by binding the bundle with Tesa tape in place of cable ties, which keeps it together.
- Homing at the centre is the highest the toolhead ever goes (nozzle at about Z 291), so a bundle that homes freely has enough slack for any print height.
- **Tall print (owner, 2026-12-27/28):** a Ø45 × 240 mm tube in spiral vase mode printed well and the bundle slid up as intended, but the wall shifted slightly whenever the bundle was handled and once more, untouched, at about 215 mm. The wall returned to its line afterwards, so no steps were lost: the effector is pushed aside and springs back. The toolhead is sensitive to a tug from the bundle. The tube measures 239.99 mm for 240 (Z scale correct).
- **Found by moving the toolhead over the full height by hand (owner, 2026-12-28):**
  - Whether the bundle slides depends on how stiff it is at that height. It is least stiff at about a third of the Z travel; at the lowest Z its whole length is under tension, and at the highest Z the free length is shortest.
  - Anything that binds the cable to the PTFE tube catches at the petal seal, even a single layer of paper tape. The petals themselves are slippery.
  - The snag at high Z was cured by lowering the point where the cable is taped down, which gives the cable more slack.

### Left to do
1. **Heat soak follow-ups (§5.12):** the first ABS prints are done (owner, 2026-12-28: several M3 knobs and cable clips for 2020 extrusions, no visible defects), which closes the printing tests. Left: check the bed thermistor against an independent thermometer at 110 °C; the magnetic sheet's hold after repeated 110 °C use; the SHT36's temperature in a long soak and its rated limit (§5.13). Not planned soon (owner, 2026-12-27).
2. **Speed goal (G3):** input shaping is set. First print at speed (owner, 2026-12-27): a Voron cube in PLA at 180 mm/s (outer wall 120) and 3000 mm/s² (outer wall 1500): corners sharp, ringing present but hard to see, Z 29.98 mm, X and Y 30.20 mm (0.2 mm over; cause not found, the calibration object printed at 40 mm/s is on size). One recess overhang on the Y face came out ragged on one side only (cooling direction or seam, not tested). Still open: 200 mm/s on long straight runs.
3. **CAD details left as they are (owner, 2026-12-27):** the CAD matches the printer as built for every purpose it is used for. The rod ends are not modelled accurately, by decision. The earlier "measure when convenient" items (homed carriage height, rod ends, tower radius, the top corner's seat pad and wall boss) are closed without measuring; the small model differences they would explain are noted under the state of the CAD below.
4. **Add-ons (R8), after the release:** the Pico MMU is not built; the hub on the toolhead and the lid-hub guide are ready for its four tubes. Before it: the toolhead filament switch (`toolhead_switch`) dropped out eight times during two prints on 2026-12-27 and then stayed at "no filament" while printing; the switch before the gears was steady. Wiring or actuation, not the input pin (the same board and pin worked on the owner's Neptune 3). Not looked at yet; neither switch pauses a print.
5. **Watch in use:** the bundle at the petal seal: bindings catch there and the toolhead is sensitive to the tug (build notes for the umbilical, above), left as it is for now since prints above 200 mm are rare (owner, 2026-12-28); the Pi's Wi-Fi link (lossy when measured, 2026-12-26).
6. **Release:** the attribution list is complete (§8a, owner, 2026-12-28); publish from a fresh, squashed git history with a zipped `kossel.FCStd` attached. (The bill of materials is written: [BOM.md](BOM.md), 2026-12-28.)

### State of `CAD/kossel.FCStd`
`kossel.FCStd` is the up-to-date CAD of the whole printer (owner, 2026-12-06). The v0 file is the first commit and `archive/cad_backups/kossel_v0_2026-12-06.FCStd`. `CAD/scripts/assemble_kossel.py` merges the generated parts in as plain solids (internal names `KV_*`; a rerun replaces only those, the owner's objects are untouched; it backs the file up first and refuses to run while FreeCAD has it open).

- **In the file now:** `Frame Upper` (2 towers, top rows, `Top Corners`: completed corners with idler, M3 idler screw, M4 tension screw + nut, M4 mount screw), `Motion` (rails, blocks, carriages with their 4 M3 screws, belts, arms), `Toolhead` (effector, adaptor, extruder, hub, motor, both toolboard mounts; the front mount is hidden; the SHT36 is its 19 largest solids only, the full STEP is 110 MB), `Enclosure` (all parts), `Hardware` (§5.15). A bed-levelling knob and its nut sit in each `Corner Bed Mount` container, on your M3×25 screw.
- **Pose:** nozzle on the bed centre, 50 mm up (`CAD/scripts/upper_assembly.py`, `UA["pose_z"]`). Carriage joints at z 379.1, block centre 19 mm below them.
- **Rails and carriages (owner, 2026-12-06):** MGN12 × 475, z 160–635; MGN12H block; the carriage is one copy from `Opticalcarriagexyz.stl`, flag up. Measured on the STL: block holes 20 × 20, rod-end hole 19 mm above the block centre and 6.5 mm off the block. Ball centres 53.5 apart, as on the effector. At the top of travel (nozzle z 370.7) the flag tip is at z 634, 1 mm under the rail's top end.
- **Mismatch to look at:** with the carriage on the block as drawn, an arm runs 140.68 mm horizontally; Klipper's `delta_radius` is 142.24. The 1.56 mm is within what the tower radius in the CAD (195.18, from the corner model) and the calibration can be off by, but it is worth a check when the printer is apart.
- **Still assumed:** rod ends are Ø8 balls; the belt is a plain loop from the motor pulley (z 30) to the idler (z 670), and the pulley sits 3 mm further out than the idler in the model; screw lengths marked "assumed" in §5.15.
- **Optical endstops (2026-12-06):** the switch (`reference/Optical Endstop Switch.STEP`) on its printed mount (`archive/STLs/Extras/Anycubic_Optical_PCBMount.stl`), in `Motion`. From the two models: the mount's key sits in the tower's inner slot with one M4 + T-nut, the PCB screws onto the mount (holes 19 apart), and the sensor's slot ends up on the tower's centre line, where the carriage flag runs. The rail fills that slot up to z 635, so the mount is drawn directly on the rail's end.
  - **Mismatch:** drawn like that, the optical axis is at z 640.8. With the carriage on Klipper's endstop (292) the flag tip in the CAD is at z 633.2, 7.6 mm lower. The owner checked the endstop in the CAD against the printer (2026-12-08): its position is accurate. So the 7.6 mm is in how the carriage sits (flag, block, or bed height in the CAD), and the real carriage homes about 7.6 mm higher than drawn. That only changes the carriage's gap to the lid ribs on the endstop (25 mm drawn, so about 17 mm). One measurement would close it: top of the 2020 top frame down to the top of a homed carriage.
  - The JST plug side is as on the printer (owner, 2026-12-08). **Assumed:** M4×8 and the PCB screw type.
- **Not drawn, by decision (owner, 2026-12-27):** accurate rod ends; the effector's own hardware (two M3 nuts on the arm screws sit close to the probe's no-metal zone, owner 2026-12-25).

## 8. File conventions (Voron-style)

```
README.md, AGENTS.md, LICENSE   in the root
docs/         SPEC.md (this file), CHANGELOG.md, BOM.md, wiring.md, the render of the printer; images/ = the pictures this file shows; gallery/ = photos of the machine
CAD/scripts/  generators for the enclosure and toolhead parts; hardware.py adds the fasteners; assemble_kossel.py merges all into kossel.FCStd
CAD/kossel.FCStd   main assembly of the whole printer (not tracked: released as a zipped copy)
CAD/build/    generated FreeCAD files (not tracked: rerun the scripts)
CAD/review/   draft STLs and study files waiting for approval (not tracked)
CAD/effector/ owner's effector CAD (not tracked)
STLs/<Section>/   release STLs (the slicer projects beside them are not tracked)
reference/    third-party and vendor models, DV reference, images (not tracked)
archive/      everything else that is not for release: CAD backups, superseded parts and scripts, pictures of dropped drafts, third-party prints (STLs/Extras/), measurements (not tracked)
```

- **Committed:** only release files: `README.md`, `AGENTS.md`, `LICENSE`, `docs/`, `CAD/scripts/`, approved STLs in `STLs/`. Not committed: `CAD/kossel.FCStd` (a zipped copy goes with each release), drafts in `CAD/review/`, generated files, `reference/` and `archive/`. `.gitignore` stays short: it lists only what has to stay in its folder; anything else that is not for release is moved to `archive/` or `reference/`.
- STL names: `lower_snake_case.stl`; `[a]_` prefix = accent colour; `_xN` suffix = quantity;
  left/right parts named explicitly (no "(mirror)").
- Section folders are `Title_Case`: `Bottom_Panel`, `Bottom_Skirt`, `Bottom_Bay` (the board mounts; was `Electronics`), `Effector`, `Enclosure`, `Top_Cage` (the cage on the lid with its trays, spool mount, cable clips and the TFT fit test; split from `Enclosure`). Owner's clean-up, 2026-12-28: the skirts, the effector and the Eddy mounts took the `[a]_` prefix, and the hotend spacers moved to `archive/STLs/`.
- `archive/STLs/Extras/` holds the **third-party** prints used on this machine, under their original names, for the owner's own record. They are **not redistributed**: §8a links to their sources instead (owner, 2026-12-26).
- The 2026-12-03 reorganisation is logged in `archive/housekeeping/`.

### Colours in `kossel.FCStd` (2026-12-08)

- **Main** is the colour of `Bottom Side Cover` (now `#727980`), **accent** the colour of `Bed Mount` (now `#ad2723`).
- The merge gives those two colours to the parts that passed their test print (§6a): accent for the `[a]_` parts, main for the rest.
- To try other combinations: edit `MAIN` and `ACCENT` at the top of `CAD/scripts/kossel_colors.FCMacro` and run it in FreeCAD with `kossel.FCStd` active. It recolours every object that has the present main or accent colour, the bottom section included. Save afterwards; later merges read the colours back from the file.
- Any other merged part (pillars, fabric, parts not yet passed) can be recoloured by hand in FreeCAD: a merge keeps the colour it finds in the file and only gives a generator colour to a part that is new.
- FreeCAD has no document-wide colour variable (view colours cannot be driven by expressions or a spreadsheet), hence the macro.

## 8a. Third-party models (attribution list, started 2026-12-06)

Models in `kossel.FCStd` (released as a zipped copy) or in the committed STLs that were not drawn for this project. Source and licence were completed by the owner (2026-12-28). "KV" = added by Claude's scripts, the others were already in the file.

**GrabCAD models (owner, 2026-12-28): kept as they are.** GrabCAD's terms speak of personal use; its help page "How can models be used and shared" allows non-commercial public use with credit to the creator and a link to the original model. The table gives both for each of them, and the release is non-commercial (README).

| Model | Where | Source | Licence | Status/Comments |
|---|---|---|---|---|
| Dragon full-body effector (remixed) | `Toolhead > effector` (KV); `STLs/Effector/[a]_dragon_effector.stl` | Remix of https://www.thingiverse.com/thing:4969959 (vassssko), adding screw holes to mount eddy probe and walls that separate heatsink and part cooling flow. | CC BY-NC-SA (owner) | |
| Eddy mount (two versions; the hotend spacers are no longer released, `archive/STLs/`) | `STLs/Effector/`; inside `effector` | owner's own design, made from scratch (owner, 2026-12-28) | MIT | |
| Simplified adaptor (`adaptor_simple`) | `Toolhead > KV_adaptor_simple`; `STLs/Effector/adaptor_simple_x1.stl` | redrawn for this project after the adaptor of the Dragon effector above (`CAD/scripts/adaptor.py`) | CC BY-NC-SA, as the original (owner, 2026-12-28) | |
| FlowSupport duct | inside `Toolhead > effector` (KV) | Part of Dragon effector | CC BY-NC-SA | |
| TZ V2 hotend | inside `Toolhead > effector` (KV) | https://www.printables.com/model/675928-tz-v2-hotend-bambulab-hotend-derivative-cad-with-s (cothyh) | CC BY-NC-SA | |
| FLY Eddy / Beacon-style probe | inside `Toolhead > effector` (KV) | https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/fly-sht36/sht36_v3/eddy | Vendor model | |
| ProtoXtruder v2 | `Toolhead > extruder` (KV) | https://www.printables.com/model/822947-protoxtruder-20 (nhchiu) | CC BY-NC-SA | |
| MMU hub (Pico MMU) | `Toolhead > mmu_hub` (KV) | https://www.printables.com/model/1414547-4-lines-pico-mmu-hub-for-protoxtruder-v20 (Alex Moiseev) | CC BY-NC-SA | |
| LDO 36STH20-1004AHG motor | `Toolhead > motor_LDO` (KV) | https://grabcad.com/library/ldo-36sth20-1004ahg-1 (Sten Vanhainen) | GrabCAD community model terms | |
| FLY SHT36 V3 (reduced to 19 solids) | `Toolhead > SHT36_V3_*` (KV) | Mellow / FLY vendor STEP https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/fly-sht36/sht36_v3/schematic | vendor model | |
| Optical carriage | `Motion > carriage_*` (KV), from `archive/STLs/Extras/Opticalcarriagexyz.stl` | https://www.thingiverse.com/thing:1618812 (Mystereon) | CC BY | |
| Optical endstop PCB mount | `Motion > endstop_mount_*` (KV), from `archive/STLs/Extras/Anycubic_Optical_PCBMount.stl` | https://www.printables.com/model/168425-optical-endstop-mounts-anycubic-kossel-plus (CODE MONKEY ZERO) | CC BY | |
| Optical endstop switch | `Motion > endstop_switch_*` (KV), from `reference/Optical Endstop Switch.STEP` | https://grabcad.com/library/reprap-optical-limit-sensor-endstop-switch-1 (Aleksey Zablotskiy) | GrabCAD community model terms | |
| Bed-levelling knob | `Corner Bed Mount A/B/C > bed_knob` (KV); also `archive/STLs/Extras/Bed Levelling Knob*.3mf` (not committed) | https://www.printables.com/model/773097-simple-tiny-m3-bed-levelling-knob (dzxxx2331s) | CC BY-NC-SA | |
| Top corner (`Angle_Small`) | `Frame Upper > Top Corners` (KV) | owner's recreation of the Anycubic part, completed by Claude | MIT | |
| Bottom corner (`Angle Large`) | `Bottom > Bottom Corners` | owner's recreation of the Anycubic part | MIT | |
| 2020 extrusion profile | towers, bottom and top frame | owner's remix of https://www.printables.com/model/312162-2020-2020-r-2040-3030-3060-aluminum-extrusions (geektoybox) | MIT, original CC Public Domain | |
| NEMA17 motor (`_42_40_Stepper_motor`) | `Bottom Corner A/B/C` | https://www.printables.com/model/1115956-nema-17-42-40-stepper-motor (C!rcu1t t.v) | CC BY | |
| GT2 20T pulley (`GT2 20T5B_dz2023`) | `Bottom Corner A/B/C` | https://grabcad.com/library/pulley-gt2-20t-b5-1 (Abe) | GrabCAD community model terms | |
| Mean Well LRS-350-24 | `Bottom > Electronics` | https://grabcad.com/library/mean-well-lrs-350-24-1 (Chris) | GrabCAD community model terms | |
| TriGorilla mockup | `Electronics > Board Front` | https://www.thingiverse.com/thing:3680634 (korobok) | CC BY | |
| 6020 fan | `Electronics > Board Front > 6020 fan housing / impeller` (KV), from `reference/fans/6020Fan.STEP` | https://grabcad.com/library/6020-fan-1 (Andrius Motuzas) | GrabCAD community model terms | swapped in on the owner's request, 2026-12-28, at the old model's place (the old one's source could not be found; it is removed). The owner's `Board Mount Front` keeps the copied face of the old fan it was drawn from (`Binder008`, now without a source); its screw holes are 50 apart, the new model's 50.5 |
| IEC C14 inlet with switch and fuse (Arcolectric H8600VB) | `Skirt Corner A` | https://grabcad.com/library/connector-with-switch-and-fuse-2 (Mikhail Sadilov) | GrabCAD community model terms | |
| Rubber foot | `Hardware > Rubber foot d48 x 18` (KV) | redrawn for this project from the bought foot's overall sizes (`hardware.py`, 2026-12-28): Ø48 at the floor, Ø27.5 at the top, 18 high, M5 hole with a Ø8.5 counterbore | MIT | to check against the real foot with calipers. Replaces the three `Rubber Foot` models from the Neptunewire project's CAD (https://github.com/robertsamples/Neptunewire, robertsamples; the owner's remix https://github.com/kyuucr/Neptunewire), GPL-3.0, which cannot be combined with the CC BY-NC-SA models in the same file: removed from `kossel.FCStd` on the owner's request, 2026-12-28 |
| `GrillRearMiddle` (removed) | was at the top level | same Neptunewire CAD | GPL-3.0 | unused reference model: removed from `kossel.FCStd` on the owner's request, 2026-12-28 |
| Screws, T-nuts, standoffs under `Bottom` | `Fasteners*` | generated by FreeCAD's Fasteners workbench | no attribution needed | the scripts' own fasteners are workbench shapes too since 2026-12-28 (owner's request, §5.15) |

- Not in git, so not part of a release: `archive/STLs/Extras/`, `reference/`, `CAD/effector/`. For those, the source links in this table are the attribution.
- **Licences are stated per model (owner, 2026-12-28):** a file is MIT unless it is named here or in the README with another licence. CC BY-NC-SA applies to `STLs/Effector/[a]_dragon_effector.stl` (the effector remix) and to `STLs/Effector/adaptor_simple_x1.stl` (not an edit of the original file, but traced from the original's adaptor, so treated as derived; `CAD/scripts/adaptor.py`), and to the same two models inside `kossel.FCStd`: they carry that licence and the credit, and cannot be used commercially. It does not extend to the rest of `STLs/Effector/`: the toolboard mounts were drawn for this project and the Eddy mounts were made from scratch by the owner; they only bolt onto the effector.

## 9. Open questions

1. *(Answered 2026-12-21)* Cage D is printed, approved and on the printer; the spool mount thread test passed (§6a rows 7–16).
   - *(Answered 2026-12-22)* Spool mount screws: M3×10 are fitted (§5.15).
   - *(Answered 2026-12-27)* Wiring: built as planned in [wiring.md](wiring.md), including the bottom WAGO and fan; it works. In the cage the Pi is at the front left corner, the top WAGO and the buck on the blank tray at the back corner.
2. *(Closed 2026-12-27)* Homed carriage height: the CAD draws it about 7.6 mm lower than the real one (§7); left as it is.
3. *(Closed 2026-12-27)* Delta radius: 140.68 in the CAD against 142.09 in Klipper (calibrated by tap, 2026-12-26; §7, state of the CAD); left as it is.
4. *(Closed 2026-12-27)* Rod ends: not modelled accurately, by decision.
5. *(Answered 2026-12-28)* **Sources and licences** of the third-party models (§8a): the owner completed the table.
6. *(Answered 2026-12-14)* Bed heater: 5.1 Ω, 113 W at 24 V, 4.7 A; no external bed MOSFET (§6).
7. *(Answered 2026-12-27)* Slicer bed size with `print_radius` 109: the owner set Ø210 in OrcaSlicer, then Ø218 with an exclusion area at the back (§3). Printable height 250 mm: Klipper allows the full radius up to z 250.5 (tower C after the enhanced calibration: endstop 290.98 + 229.32 − arm 269.76; it was 250.7 before), and the reach narrows above that.

Answered earlier: skeleton v2 (approved), FLY-TFT V2 size (3.5", 98 × 56), spool location (was: on top of the cage; reopened in §5.7), top socket height (right under the top corner, §5.4), toolboard mount (back by default, both supported), endstop position and plug side (accurate in the CAD).
