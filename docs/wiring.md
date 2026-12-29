# Wiring: brain in the cage, power and motion in the bottom bay

> **As wired.** This was written as the plan on 2026-12-14; the owner wired the printer to it between
> 2026-12-18 and 2026-12-25, following it closely (including the bottom WAGO and the fan), and it works
> (confirmed 2026-12-27). Design background is in [SPEC.md](SPEC.md) §6.
> The G2T connections follow Mellow's wiring diagram (`reference/fly_g2t/wiring.webp`, SHT36 V3 in RS-232 mode).
> The alternative of keeping everything in the bottom bay was dropped: it needs a 1.6–1.8 m umbilical
> climbing a tower, and the Pi stays hard to reach.

## What gets connected

The TriGorilla only drives **3 steppers, the bed heater, the bed thermistor
and 3 optical endstops**, and reads two air thermistors (chamber and bottom bay). Everything on the effector (hotend heater and thermistor, extruder motor, fans,
Eddy probe, accelerometer) goes through the SHT36, which is fed by one XT30 (2+2) cable:
24 V + GND + 2 RS-232 lines. At the cage end the cable splits: the power pair goes to the top WAGO and
the data pair to the G2T. **The G2T has no 24 V input**; it carries data only.

The Pi 4 talks to:
- **TriGorilla over USB** (the board's CP2102 bridge, 250000 baud). Before the move, the Pi Zero 2 W used the TriGorilla's UART pins.
- **G2T**: HAT on the Pi's GPIO header (owner). Its plugs: FLY-TFT (ribbon), FAN (GND / 5 V, for a Pi
  cooling fan) and two RS-232 plugs (IN / OUT each). One RS-232 plug takes the umbilical's data pair (the Pi sees it as `/dev/ttyAMA0`; its Bluetooth is
  switched off to free that UART); the second, the rightmost plug, is spare.
- **FLY-TFT V2**: a flat ribbon cable to the G2T's FLY-TFT socket, which also powers it. The G2T supports only the TFT V2. Use the wider ribbon; the narrower one in the box is for the resistive V1 and leaves the screen dark (owner, 2026-12-22). The touch switch on the screen is set to capacitive.
- **Camera**: an IMX219 on the Pi's CSI connector, inside the enclosure.

## Layout

```mermaid
flowchart TB
  subgraph TOP["Cage on the lid (outside the chamber)"]
    WT["WAGO 221 splitter (blank tray, back corner)"]
    BUCK["24 V → 5 V buck (≥ 3 A), on the same tray"]
    PI["Raspberry Pi 4 (Pi tray, front left corner)"]
    G2T["FLY-G2T (HAT on the Pi)"]
    TFT["FLY-TFT V2 (front hood)"]
  end
  subgraph CH["Chamber"]
    EFF["Effector: SHT36 + Eddy + TZ V6 hotend + ProtoXtruder"]
    ES["3× optical endstops (tower tops)"]
  end
  subgraph BAY["Bottom bay"]
    AC["IEC inlet + switch + fuse"] --> PSU["LRS-350-24 (three output pairs, one rail)"]
    PSU -->|"pair 1"| TGB["TriGorilla 11 A input (bed)"]
    PSU -->|"pair 2"| TG["TriGorilla 5 A input"]
    PSU -->|"pair 3"| WB["WAGO splitter (bottom bay)"]
    WB --> FAN["24 V bottom fan, always on"]
    WB --> FUSE["Inline fuse ~7.5 A"]
    TG --> MOT["3× steppers"]
    TGB --> BED["Bed heater"]
    TG --- THB["Bed thermistor"]
  end
  FUSE ==>|"24 V pair, 18 AWG, up the back pipe"| WT
  WT --> BUCK
  BUCK --> PI
  PI -->|"USB A–B, 2 m, right-angle B plug, down the back pipe"| TG
  PI --- G2T
  G2T ---|"ribbon"| TFT
  WT ==>|"XT30 2+2 umbilical, power pair: 24 V + GND"| EFF
  G2T ==>|"XT30 2+2 umbilical, data pair: RS-232 IN / OUT"| EFF
  ES -->|"existing 3× 3-wire, down the towers"| TG
```

### Where the splitters and the fan are

The Pi is on its tray at the **front left corner**, the shortest way to the TFT. Where things sit inside the cage is this build's choice (owner, 2026-12-27): any tray fits any corner, so place them to suit your own cables.

| Item | Where | What it joins |
|---|---|---|
| **Bottom WAGO splitter** | Bottom bay, on the supply's third output pair | In: 24 V from the supply. Out: the always-on bottom fan and the fused 24 V pair to the cage. (The Pi Zero's 5 V buck used to hang here; it is gone.) |
| **Always-on fan** | Bottom bay, 24 V, straight on the bottom WAGO, so it runs whenever the supply is on | Unchanged from before the conversion. |
| **Inline fuse, ~7.5 A** | Bottom bay, in the + wire right after the bottom WAGO | Protects the 18 AWG pair up the pipe. |
| **Top WAGO 221 splitter** | Cage, tied to the blank tray (`tray_blank`) at the **back corner** with a cable tie, right where the two runs from below come in | In: the 24 V pair from below. Out: the umbilical's power pair (24 V + GND to the SHT36), and the 5 V buck. |
| **5 V buck** | Cage, on the same blank tray at the back corner | 24 V in, 5 V to the Pi 4. Needed: the G2T does not power the Pi. Non-isolated, so the Pi's ground is the supply's −V (see "Common ground"). |

## Measured and decided (owner, 2026-12-14)

Findings on the printer before the move, which the wiring is based on:

- **Supply:** Mean Well LRS-350-24. One 24 V output: its three +V / −V terminal pairs are the same rail.
- **Bed:** 5.1 Ω at the disconnected cable ends, wired on the bed PCB's 24 V input (the parallel 12 V link is
  removed). That is about 4.7 A and 113 W. No external bed MOSFET is needed. The power is low for the bed's
  size (about 0.25 W/cm²), so heating to ABS temperatures is slow in open air; the enclosure helps.
- **TriGorilla power inputs:** two pairs, marked 11 A (bed only) and 5 A (everything else). Each has its own
  pair from the supply; they are not bridged at the board.
- **TriGorilla USB:** a full-size USB-B socket. The 5 V selector (three pins, DC / USB) has its jumper on **DC**,
  so the logic runs from the board's own regulator. The socket's 5 V pin goes to the selector's USB pin
  (measured with a multimeter), which is left open. So the Pi does not back-feed the board over USB, the
  cable's 5 V pin needs no tape, and the board disappears from the Pi while the 24 V supply is off.
- **Pi link:** the Pi Zero 2 W sat on the TriGorilla's UART pins. With the Pi 4 in the cage the link is USB
  (shielded; see the cable below): differential and shielded against the stepper and heater wiring it runs past; no
  3.3 V / 5 V logic over a long wire; and the G2T sits on the Pi's GPIO header.

### Power wiring, bottom to top

| Supply pair | Before | As wired |
|---|---|---|
| 1 | TriGorilla 11 A input (bed) | unchanged |
| 2 | TriGorilla 5 A input | unchanged; carries less (hotend, extruder and part fans move to the SHT36) |
| 3 | WAGO: 5 V buck for the Pi Zero, 24 V always-on bottom fan | WAGO: bottom fan + **the 24 V pair to the cage**; the Pi Zero's buck is removed |

- **Pair to the cage:** 18 AWG, cut to the same path as the USB cable (about 0.9–1.0 m, plus slack), up the back pipe in the cable clips together with the USB cable.
  Inline fuse of about 7.5 A at the bottom end. Load about 4–5 A (toolhead 3–4 A, Pi 4 under
  1 A at 24 V); about 0.2 V drop.
- **In the cage:** a WAGO 221 on a blank tray splits the pair to the umbilical's power pair and to a 5 V buck
  for the Pi 4 (at least 3 A, set to about 5.1 V). The buck sits at the top: 5 V over a 1 m wire would sag.
- **The G2T takes no 24 V and does not power the Pi** (Mellow's diagram): the buck is needed.
- **The TFT is powered over its ribbon** from the G2T; it has no supply wire of its own.

### Umbilical at the cage end

The XT30 (2+2) cable carries four wires. Mellow's diagram splits them:

| Wires | Go to |
|---|---|
| 2 thick: 12–24 V and GND | the top WAGO (24 V and −V), not the G2T |
| 2 thin: RS-232 | one of the G2T's two RS-232 plugs, pins IN and OUT, as in Mellow's diagram |

Check the XT30's polarity with a multimeter before the first power-up.

### Common ground

Mellow's diagram warns that the G2T's GND must be connected to the SHT36's GND, or the link does not work.
The RS-232 plug has no ground pin, so the reference for the data lines is the Pi's ground on one side and
the supply's −V on the other. The two must be the same net.

- **With the Pi on a non-isolated 5 V buck from the same 24 V pair** (this layout), the buck joins its input −
  and output −, so the grounds are common and no extra wire is needed.
- **With the Pi on a separate USB adapter or an isolated converter**, add a wire from the top WAGO's −V to a
  Pi GND pin (the GND pin of the G2T's FAN plug will do).
- **Check before the first power-up:** with the power off, continuity between the supply's −V and a GND pin
  on the Pi header.

### The two runs between the bottom bay and the cage

Both go up the **back pipe**, held by the cable clips over the fabric, and enter the cage through the cable
notch in the back corner piece. They run together so the loop between them stays small.

| Run | Cable | From | To |
|---|---|---|---|
| Power | 24 V pair, 18 AWG, inline fuse ~7.5 A at the bottom | WAGO on the supply's third pair | WAGO 221 in the cage → umbilical power pair and 5 V buck |
| Data | USB 2.0 A to B, shielded, **right-angle B plug**, 2 m | TriGorilla's USB-B socket | a USB-A port on the Pi 4 |

- **Path length (estimate made before wiring, not traced in the CAD):** about 150–250 mm in the bay from the board to the pipe,
  620 mm up the pipe, 100–150 mm over the lid edge and round to the Pi: 0.9–1.0 m before slack. A 1 m cable
  would have been marginal.
- **USB cable chosen (owner, 2026-12-14):** 2 m, right-angle B (StarTech USBAB2MR or the like). USB 2.0 is
  specified to 5 m, so the length costs nothing electrically. The spare metre is stowed in the bottom bay as
  a loose loop, tied away from the stepper and bed wiring.
- **Why a right-angle B plug:** the board's USB-B socket faces the back stepper motor, 45 mm from the socket's
  face (CAD; confirmed on the printer). Measured from the plug's tip to the back of its body, a straight plug
  of 43 mm fits and one of 54.5 mm does not. A right-angle plug needs no room for the cable to bend; its body
  is typically 28–32 mm (not confirmed from a datasheet). Check which way the cable leaves before fitting.
- **Ferrites:** see the placement table below.
- **Not needed:** tape on the cable's 5 V pin (the board's selector is on DC, see above).

### Ferrite placement

Clip-on cores. None is strictly required (the USB cable is shielded); the first one is the one worth fitting.
Sizes are the core's **inner diameter**, which must take the cable's outer diameter.

| # | Where | Core size | When |
|---|---|---|---|
| 1 | USB cable, within ~5 cm of the USB-B plug at the TriGorilla (bottom bay) | 5 mm for a 4–5 mm cable (the owner's present cable is 4.4 mm); measure the new cable first | Fit this one. Not needed if the cable has a moulded ferrite at that end. |
| 2 | USB cable, within ~5 cm of the USB-A plug at the Pi (cage) | as 1 | Optional: if Klipper reports "Lost communication with MCU" or the Pi logs USB disconnects. |
| 3 | 24 V pair where it enters the cage, **both wires through the same core** | about 7 mm (two 18 AWG wires side by side) | Optional. A core round one wire alone does little. |

- A core with play is fine: hold it with a small cable tie on each side.
- One loop of the cable through the core (the hole must take the cable twice, about 9 mm for the USB cable)
  gives roughly four times the effect of a straight pass. Optional.
- None on the toolhead umbilical: it moves, and a core adds weight and a stiff point.

## Klipper configuration (as running, read from the printer 2026-12-27)

- `[mcu]`: `serial: /dev/serial/by-id/usb-Silicon_Labs_CP2102_…`, 250000 baud (TriGorilla over USB). It keeps the three towers, the bed heater and thermistor and the endstops.
- `[mcu sht36]`: `/dev/ttyAMA0`, 250000 baud (RS-232 through the G2T). Extruder with its TMC2209, hotend heater and thermistor, part fan, hotend fan and two filament switches are on it.
- `[mcu host]`: the Pi itself, for the G2T's fan (`temperature_fan host_fan` on GPIO12).
- `[probe_eddy_current fly_eddy]`: the Eddy coil on the SHT36's LDC1612 (I2C address 43), used by tap. `[screws_tilt_adjust]`, `[delta_calibrate]` (radius 85), `[lis2dw]` + `[resonance_tester]` + `[input_shaper]` on the SHT36's accelerometer.
- The display runs KlipperScreen through an `st7796` kernel module built from Mellow's FLY-TFT sources; it has to be rebuilt after a kernel update.
- `[temperature_sensor enclosure]` and `[temperature_sensor bay]`: two 100k NTC thermistors on the TriGorilla's free thermistor inputs, for the chamber and the bottom bay (fitted 2026-12-26 and 2026-12-27, SPEC §3).
