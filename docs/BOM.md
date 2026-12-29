# Bill of materials

What this build uses on top of a stock Anycubic Kossel Linear Plus. Printed parts are listed from the files in `STLs/`;
hardware counts come from the CAD (`CAD/scripts/hardware.py`, SPEC §5.15); electronics and wiring are as installed
(SPEC §3, [wiring.md](wiring.md)). This lists what one machine was built with: check it against your own printer before buying.

## Printed parts

ABS, 0.4 mm nozzle, 0.2 mm layers, no supports. `[a]_` in a file name means it is printed in the accent colour; `_xN` is the
quantity. Print one of each first and check the fit (SPEC §6a).

### Bottom panels and bed mounts (`STLs/Bottom_Panel/`)

| File | Quantity | Colour |
|---|---|---|
| `[a]_bed_mount_with_outlet.stl` | 1 | accent |
| `[a]_bed_mount_x2.stl` | 2 | accent |
| `corner_panel_with_outlet.stl` | 1 | main |
| `corner_panel_x2.stl` | 2 | main |
| `middle_panel_x3.stl` | 3 | main |
| `panel_holder_x6.stl` | 6 | main |

### Bottom skirt and power-supply brackets (`STLs/Bottom_Skirt/`)

| File | Quantity | Colour |
|---|---|---|
| `[a]_corner_skirt_with_ps_notch.stl` | 1 | accent |
| `[a]_corner_skirt_x2.stl` | 2 | accent |
| `[a]_middle_skirt_front.stl` | 1 | accent |
| `[a]_middle_skirt_rear_left.stl` | 1 | accent |
| `[a]_middle_skirt_rear_right.stl` | 1 | accent |
| `ps_front_bracket_x2.stl` | 2 | main |
| `ps_rear_left_spacer.stl` | 1 | main |
| `ps_rear_right_spacer.stl` | 1 | main |

### Board mounts in the bottom bay (`STLs/Bottom_Bay/`)

| File | Quantity | Colour |
|---|---|---|
| `board_mount_front.stl` | 1 | main |
| `board_mount_rear_left.stl` | 1 | main |
| `board_mount_rear_right.stl` | 1 | main |

### Effector and toolhead (`STLs/Effector/`)

| File | Quantity | Colour |
|---|---|---|
| `adaptor_simple_x1.stl` | 1 | main |
| `[a]_dragon_effector.stl` | 1 | accent |
| `[a]_eddy_mount.stl` | 1 | accent |
| `[a]_eddy_mount_alt_pcb_cutout.stl` (alternative to `[a]_eddy_mount.stl`: print one of the two) | 1 | accent |
| `toolboard_back_mount_x1.stl` (alternative to `toolboard_front_mount_x1.stl`: print one of the two) | 1 | main |
| `toolboard_front_mount_x1.stl` | 1 | main |

### Enclosure: sockets, floor ledge, lid, door, clamps (`STLs/Enclosure/`)

| File | Quantity | Colour |
|---|---|---|
| `[a]_clamp_strip_x10.stl` | 10 | accent |
| `door_bottom_base_x5.stl` | 5 | main |
| `[a]_door_bottom_cover_x5.stl` | 5 | accent |
| `door_edge_base_x8.stl` | 8 | main |
| `[a]_door_edge_cover_x8.stl` | 8 | accent |
| `door_jamb_clip_x8.stl` | 8 | main |
| `floor_ledge_a_x2.stl` | 2 | main |
| `floor_ledge_b_x2.stl` | 2 | main |
| `front_floor_ledge_a_x1.stl` | 1 | main |
| `front_floor_ledge_b_x1.stl` | 1 | main |
| `[a]_hub_seal_ring_x1.stl` | 1 | accent |
| `[a]_hub_seal_tpu_x1.stl` (TPU) | 1 | accent |
| `[a]_ledge_bracket_x3.stl` | 3 | accent |
| `lid_hub_guide_x1.stl` | 1 | main |
| `lid_sector_a_x3.stl` | 3 | main |
| `lid_sector_b_x3.stl` | 3 | main |
| `pillar_clamp_x6.stl` | 6 | main |
| `pillar_socket_bottom_x3.stl` | 3 | main |
| `pillar_socket_top_x3.stl` | 3 | main |
| `pipe_extension_x1.stl` (only if a pole is too short) | 1 | main |

### Cage on the lid (`STLs/Top_Cage/`)

| File | Quantity | Colour |
|---|---|---|
| `cable_clip_x4.stl` | 4 | main |
| `cage_corner_back_x1.stl` | 1 | main |
| `cage_corner_x2.stl` | 2 | main |
| `cage_deck_a_x2.stl` | 2 | main |
| `cage_deck_b_x2.stl` | 2 | main |
| `cage_deck_front_a_x1.stl` | 1 | main |
| `cage_deck_front_b_x1.stl` | 1 | main |
| `[a]_cage_front_x1.stl` | 1 | accent |
| `cage_side_x2.stl` | 2 | main |
| `pi_tray_x1.stl` | 1 | main |
| `[a]_spool_mount_x1.stl` | 1 | accent |
| `spool_mount_thread_test_x1.stl` (optional test print) | 1 | main |
| `tft_fit_test_x1.stl` (optional test print) | 1 | main |
| `tray_blank_x2.stl` | 2 | main |

57 files, 131 pieces if every file is printed.

### Printed parts by other authors (not in this repository)

Used on this machine and printed from their authors' files; get them from the links.

| Part | Qty | Source |
|---|---|---|
| Carriage with flag for the optical endstops | 3 | [Thingiverse 1618812](https://www.thingiverse.com/thing:1618812) (Mystereon), CC BY |
| Optical endstop PCB mount | 3 | [Optical endstop mounts, Anycubic Kossel Plus](https://www.printables.com/model/168425-optical-endstop-mounts-anycubic-kossel-plus) (CODE MONKEY ZERO), CC BY |
| Bed-levelling knob, M3 | 3 | [Simple tiny M3 bed levelling knob](https://www.printables.com/model/773097-simple-tiny-m3-bed-levelling-knob) (dzxxx2331s), CC BY-NC-SA |

## Screws, nuts, inserts, magnets

Totals for the parts above, counted from the CAD. "Elsewhere" is hardware that is not on this project's enclosure and cage parts (top corners,
carriages, endstops, the toolboard and the bed knobs), listed for completeness; a stock printer already has most of it. Buy a few spares of each.

| Item | Printed parts | Elsewhere | Total |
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

Heat-set inserts are M3 × 5 × 4 (Ø4.4 hole). The four M2.5 screws of the Pi stack are not counted. Per-part breakdown: SPEC §5.15 and §5.4–5.9.

### Bottom section

For the skirt, the panels and their holders, the bed mounts and the board mounts in the bay (SPEC §5.15). The corner
blocks' own screws belong to the stock printer and are not listed.

| Item | Qty | Where |
|---|---|---|
| M4x8 button head screw | 20 | board mounts and panel holders into the extrusions (18); power-supply brackets (2) |
| M4x10 button head screw | 17 | skirt into the extrusions |
| M4x25 button head screw | 2 | power supply to the rear skirt sides, through the spacers |
| M4 drop-in T-nut | 35 | one per M4x8 and M4x10 into an extrusion |
| M3x8 button head screw | 36 | bed onto the bed mounts (6), side panels onto their holders (6), side and corner panels into the extrusion slots (24) |
| M3 drop-in T-nut | 24 | under the side and corner panels |
| M3x20 socket head screw | 2 | power-supply front brackets into the skirt corners |
| M3x25 socket head screw | 4 | 6020 fan onto the front board mount |
| M3x5x4 heat-set insert | 23 | bed mounts (6), panel holders (6), board mounts (9), skirt corners (2) |
| M5x7.1x5.8 heat-set insert | 3 | skirt corners, for the feet |
| M5x16 button head screw | 3 | rubber feet |
| Rubber foot, Ø48 × 18, M5 hole | 3 | under the skirt corners |
| M3x25 countersunk screw | 3 | bed levelling: up through the corner panel, a silicone spacer and the bed mount into the knob's nut |
| Silicone bed spacer | 3 | on the levelling screws, between the corner panel and the bed mount; as on this machine, size not recorded |
| 60 × 60 × 20 mm fan, 24 V | 1 | always-on fan of the bottom bay, on the front board mount; kept from before the conversion |

The M4x25, M3x20, M3x25 countersunk and two of the M4x8 are as the owner placed them in the CAD; the rest is counted by `hardware.py`.

## Enclosure materials

| Item | Quantity | Notes |
|---|---|---|
| 3D-printer enclosure tent | 1 | Donor for the fabric and the poles: its front panel becomes the door (about 430 × 640 mm), its side and back band the two other walls (on this machine the door is plain fabric and the Velcro window ended up in a side wall) (about 800 mm plus overlaps), and three of its upright poles the pillars. SPEC §5.3. This build reused a **Creality Ender printer enclosure** of the older design, listed with an inner size of 17.5 × 22.2 × 26.9 in (about 445 × 564 × 683 mm). Creality has replaced it with a design that has a larger window; its small size is listed as 480 × 600 × 720 mm, slightly larger, so it should give enough fabric and pole length, but it has not been tried here. Any tent with three poles of Ø16.2–16.3 mm at least 616 mm long and that much fabric will do |
| Tent poles, Ø16.2–16.3 mm | 3 | From the tent, cut to 616 mm. A 555 mm pole works with `pipe_extension_x1` |
| Magnets, Ø8 × 2 mm | 32 | Door catches and floor-ledge lip (also in the table above) |
| TPU filament | a few grams | For `[a]_hub_seal_tpu_x1` |

## Electronics added

| Item | Quantity | Notes |
|---|---|---|
| Raspberry Pi 4 Model B | 1 | Klipper host, in the cage |
| Mellow FLY-G2T | 1 | HAT on the Pi: RS-232 link to the toolboard, display socket, fan |
| Mellow FLY-TFT V2 | 1 | Touch screen in the cage hood, on the G2T's wider ribbon |
| Mellow FLY SHT36 Max V3 | 1 | Toolboard, in RS-232 mode |
| Mellow FLY Eddy coil board | 1 | Probe, on the SHT36's onboard LDC1612 |
| IMX219 CSI camera | 1 | On the Pi, inside the enclosure |
| 100k NTC thermistor | 2 | Chamber and bottom-bay temperature, on the TriGorilla's free thermistor inputs. Optional; this is how this machine is set up |

Kept from the printer as it was: the 2020 frame with its original top and bottom corner pieces and 680 mm towers, the three tower motors, the GT2 belts and pulleys, the linear rails, and the TriGorilla board.

**Not stock either**, fitted before this conversion, and the bottom section and the top of the towers are built round them:

| Item | Qty | Notes |
|---|---|---|
| Mean Well LRS-350-24 power supply (24 V, 350 W) | 1 | Replaces the stock 12 V 350 W supply; it is slimmer, and the skirt's power-supply notch, brackets and spacers are made for it. The whole machine runs on 24 V |
| Optical endstop module | 3 | Replace the stock mechanical switches. Generic clones sold as "RepRap optical endstop / limit switch": a slotted optical sensor on a small PCB with a 3-pin plug. Not the RepRap OptoEndstop 2.1 board, which looks different. They sit on the printed mounts listed under the printed parts, and the carriages' flags trigger them |

**Bed.** Not the stock one, and the bed mounts, the lid and the print area here are sized for it:

| Item | Qty | Notes |
|---|---|---|
| Round aluminium heated bed, Ø265 mm, 24 V | 1 | An upgrade fitted by the previous owner, who does not remember the model. Aluminium plate with a PCB heater underneath and three ears for the mounting screws; measured 5.1 Ω, about 113 W at 24 V. It matches the generic "MK3 aluminium round delta heatbed, Ø265 mm, 3 mm, 12/24 V" sold by several suppliers (listed at about 4 Ω and 120 W on 24 V), but that has not been confirmed, and the owner recalls an Anycubic logo on the heater's silk screen, which would make it an Anycubic part. SPEC §3 |
| Magnetic base and PEI spring-steel sheet with a handling tab, Ø265 mm | 1 set | Bought as [this listing](https://www.aliexpress.us/item/3256812110111957.html), in the Ø265 mm size with base (IdeaFormer, double-sided PET / PEI); many similar listings exist. The base is stuck on the bed. The listing gives 80 °C as the bed's limit; this machine runs it at 100–110 °C for ABS, at the builder's own risk. The enclosure leaves room for the sheet's tab at the front |

**Toolhead.** The effector (`[a]_dragon_effector.stl`) takes a hotend with a **V6-style heatsink mount** (four screw points);
this build uses a clone TZ V6 hotend. The other bought toolhead parts (extruder, motor, fans) are not listed here; the models
they come from are credited in SPEC §8a.

## Wiring

| Item | Quantity | Notes |
|---|---|---|
| 24 V → 5 V buck converter, 3 A or more | 1 | Powers the Pi; the G2T does not |
| WAGO 221 splitters | 2 | One in the bottom bay, one in the cage |
| Inline fuse holder with a fuse of about 7.5 A | 1 | In the + wire to the cage |
| 18 AWG two-core wire | length to suit | 24 V from the bottom bay up the back pole |
| USB A–B cable, 2 m, right-angle B plug | 1 | Pi to TriGorilla, down the back pole |
| PTFE tube | as needed | Filament path from the spool on the cage to the toolhead; depends on your setup |

Placement and connections are in [wiring.md](wiring.md).
