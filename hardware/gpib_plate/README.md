# GPIB plate — Wemos D1 mini on the Hydra's IEEE-488 opening

A thin printed mount for the [Hydra Web](../../firmware/README.md) board that uses the
**unused IEEE-488 (GPIB) opening** on the back of the Hydra 2620A/2625A:

- a 2.5 mm plate screwed through the two GPIB holes;
- on its back, a **tongue shaped like the GPIB slot** that fits inside it: it aligns the plate and
  gives it structure, and it is hollow — the **mini MAX3232 module stands on edge inside it**,
  within the slot;
- the **Wemos lies on the outside**, parallel to the slot, under a low cover clamped by the same
  two screws. **12 mm** in total outside the panel.

<p align="center">
  <img src="img/mounted.png" width="32%" alt="Mounted">
  <img src="img/exploded.png" width="32%" alt="Exploded: cover, Wemos, plate with the MAX3232 in the tongue">
  <img src="img/back.png" width="32%" alt="Back: the tongue that enters the GPIB slot">
</p>

Nothing is drilled and nothing changes on the instrument.

**Rotate it in 3D:** [interactive views](3D.md) · [assembly](preview/assembly.stl) · [exploded](preview/exploded.stl) — GitHub opens STL files in a 3D viewer (drag to rotate, scroll to zoom). All files are also in the [latest release](https://github.com/metallarox/fluke_hydra_monitor/releases/latest).

## Files

| File | What |
|---|---|
| `hydra_wemos_plate.FCMacro` | the parametric model: FreeCAD macro **and** CadQuery script |
| `hydra_wemos_plate.step` | plate + cover, to open in FreeCAD (or any CAD) |
| `hydra_wemos_plate.stl` | plate, in print orientation (standing on the tongue) |
| `hydra_wemos_plate_cover.stl` | cover, in print orientation (top face on the bed) |
| `print/` | 3MF ready for the slicer, fit test, inlay ([see Print](#print)) |
| `3D.md`, `preview/` | light models for the 3D viewer; `preview/make_previews.py` regenerates them |

## Before printing: measure (caliper)

Change the values at the top of the macro (marked `(*)`):

| Parameter | Default | What to measure |
|---|---|---|
| `slot_len`, `slot_w` | 36.0 × 12.0 | the GPIB slot at its narrowest (it is D-shaped: take the short side) |
| `gpib_pitch` | 47.04 | distance between the two GPIB holes (IEEE-488 standard value) |
| `panel_t` | 1.5 | panel thickness |
| `plate_w` | 32 | free space across the slot (the option bay is on one side) |
| `tongue_depth` | 16 | free depth behind the panel at the slot (the main board is below) |
| `module_l`, `module_w` | 21.5 × 13.5 | your mini MAX3232 board |
| `fit_clear` | 0.20 | tongue clearance per side: 0.15 for a tighter fit, 0.3 if it does not go in |

The pocket is 33.2 × 9.2 × 17 mm with the defaults: the module stands on its long edge, chip
facing sideways.

## Change it in FreeCAD

1. *Macro → Macros…*, select `hydra_wemos_plate.FCMacro`, **Execute**: you get *Plate* and *Cover*.
2. Edit the numbers in the `P = dict(...)` block (*Macro → Macros… → Edit*) and run it again.
3. *File → Export* each part as STL (or STEP).

From a terminal: `pip install cadquery`, then `python3 hydra_wemos_plate.FCMacro` rewrites the STEP and
STL files.

## Print

Ready-made files in [`print/`](print/):

| File | What |
|---|---|
| `hydra_wemos_fit_test.3mf` | **print this first** (≈5 min): a thin plate with the tongue and the two holes, to check the fit in the GPIB slot and the hole spacing |
| `hydra_wemos_plate_X2D.3mf` | plate + cover laid out on a 256 mm Bambu plate, with the callsign inlay as a separate part |
| `hydra_wemos_X2D_green_white.3mf` | everything in one file for Bambu Studio: filament 1 = green (plate + callsign), filament 2 = white (cover), tree supports on the plate |
| `hydra_wemos_cover_inlay_text.stl` | the callsign inlay alone (fills the engraving on the cover) |

1. **Fit test.** It should slide into the slot with light friction and the holes should line up with
   the panel. Too tight → raise `fit_clear` (0.25–0.3); loose → lower it (0.15); wrong size →
   correct `slot_len` / `slot_w` / `gpib_pitch`. Then run the macro again and
   `python3 print/make_print_files.py` (from this folder) to rebuild the print files.
2. **Plate**: it stands on the end of the tongue; enable **supports, build plate only** (tree) for the
   ring of plate around the tongue.
3. **Cover**: top face on the bed, no supports. On a two-colour printer, when Bambu Studio asks,
   load the 3MF *as a single object with multiple parts* and give the inlay part the second colour:
   the callsign comes out inlaid in the first layers.

Settings: PLA is fine on the back of the Hydra (PETG/ASA if it lives in a warm rack), 0.2 mm layers,
3 walls, 25–30 % infill.

## Parts

| Qty | Part |
|---|---|
| 2 | M3 × 10 countersunk screws + 2 M3 nuts (behind the panel) |
| 1 | Wemos D1 mini / D1 mini Pro, mini MAX3232 module, thin wires |

## Assembly

<p align="center"><img src="img/assembly.gif" width="70%" alt="Assembly, cutaway: MAX3232 into the tongue pocket, Wemos on its pads, cover"></p>

1. Solder the wires: Wemos **3V3, GND, D8 → TX-in, D7 ← RX-out** of the MAX3232; on the RS-232 side
   **TX, RX, GND** to a DB9 female for the Hydra's RS-232 port (or, from inside the instrument,
   through the hole at the end of the tongue).
2. Slide the MAX3232 into the pocket from the front, wires up.
3. Push the tongue into the GPIB slot.
4. Lay the Wemos on its four pads inside the frame (ESP-12 up, antenna towards the DB9), wires
   through the gaps in the frame.
5. Put the cover on and fit the two screws through cover, plate and panel, with the nuts behind
   the panel. The cover presses the Wemos corners down.
6. Power: the 5V/GND wires leave through the notch at the DB9 end. To use the micro-USB socket
   instead, set `usb_opening=True` and raise `wemos_lift` to about 5 mm so the plug clears the plate.

If the Hydra does not answer, open **http://hydra.local/debug**; if TX and RX are crossed, swap the
D7/D8 wires.
