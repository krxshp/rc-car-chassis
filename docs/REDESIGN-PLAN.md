# Bottom-Chassis Redesign Plan (v4)

## 1. Legacy CAD Audit & Measured Hardpoints

Inspection of the historical Inventor assemblies (`mainassembly.iam`, `mainassemblyv2.iam`, `mainassemlyv3.iam`, `final/body.ipt`), STEP exports (`gear-testing/seconditerationframe.stp`, `swingarmv1.stp`, `topsteeringv1.stp`), and printable STLs (`firstiteration.stl`, `seconditeration.stl`, `thirditeration.stl`, `VERSION 2 MOTOR/`) established the exact baseline chassis geometry:

| Feature | Legacy Measurement | Notes |
|---|---|---|
| Overall footprint | `158.10 × 70.00 mm` | Consistent across v1, v2, v3, and `seconditerationframe.stp` |
| Front shell/bumper mount holes | `X = 4.30 mm`, `Y = ±16.60 mm` (`33.20 mm` pitch) | 2× M3 clearance (`Ø3.0 mm`) with counterbore |
| Rear shell/bumper mount holes | `X = 154.90 mm`, `Y = ±13.50 mm` (`27.00 mm` pitch) | 2× M3 clearance (`Ø3.0 mm`) with counterbore |
| Front steering kingpin pivots | `X = 24.60 mm`, `Y = ±25.00 mm` (`50.00 mm` pitch) | `Ø4.0 mm` bore; matches `swingarmv1.stp` (`50.00 mm` span) |
| Top steering plate mounts | `X = 24.60 mm`, `Y = ±13.00 mm` | Matches `topsteeringv1.stp` |
| Rear drive axle | `X = 133.60 mm`, `Ø2.90 mm` bore | Designed for `Ø3.0 mm` steel axle shaft |
| Wheelbase | `109.00 mm` (`133.60 − 24.60 mm`) | Preserved identically in v4 |
| Pinion (`Spur Gear11.stl`) | `OD 13.07 mm`, face width `6.00 mm` | Mounted on motor shaft |
| Driven gear (`Spur Gear21.stl`) | `OD 24.80 mm`, face width `11.00 mm`, bore `2.90 mm` | Mounted on rear axle (`~18.0 mm` center distance to motor) |
| Primary drive motor | 370 brushed DC (`Ø24.4 × 30.8 mm`, `17 mm` M3 pitch) | Replaced earlier 1404 brushless (`9×9 mm` M2 pattern) |
| Steering servo | Tower Pro MG90S / SG90 micro servo | `22.8 × 12.2 × 28.5 mm` |
| Power & electronics | Cylindrical `battery.ipt` (18650 cell) + rectangular `converter.ipt` | Added in August 2026 (`mainassemlyv3.iam`) |

## 2. What Didn't Fit in the Legacy Layout (`final/body.ipt` / `mainassemlyv3.iam`)

1. **Vertical Stack-Up Under the Shell Roof & Hood:**
   - The 18650 cell sat *above* the flat deck inside a full-perimeter printed tube, adding ~24 mm of height across the middle of the car.
   - The DC-DC converter was perched on an **elevated cantilevered shelf** directly between the battery tube and the 370 motor, pushing electronics height into the sloped roofline of the Scaniverse body shell.
   - The MG90S steering servo stood **upright vertically** directly behind the front axle where the shell hood is lowest.
   - The 370 motor sat high in a closed shroud on top of the deck.
2. **Poor Floor Utilization & High Center of Gravity:**
   - The flat plate left unused dead space underneath the electronics while stacking mass high above the axle line.
3. **Rear Axle & Gear Train Fitment Issues:**
   - The `Ø2.9 mm` raw printed rear axle holes had no bearing pockets, causing friction and alignment wear under gear load.
   - Fixed motor mounting holes left no backlash adjustment for the printed `Spur Gear11` / `Spur Gear21` mesh.
4. **Shell Attachment & Serviceability:**
   - No perimeter alignment lip or quick-release mounts for lifting the shell on/off during battery swaps and wiring work.

## 3. How the v4 Bottom-Chassis Redesign Fixes It

The redesigned chassis (`cad/redesign/build_chassis.py` → `cad/redesign/exports/bottom_chassis_v4.step` & `.stl`) is a **parametric drop-belly monocoque tub** that keeps 100% of the legacy footprint (`158.1 mm` length), wheelbase (`109.0 mm`), and front/rear shell mount holes while completely repackaging the internals:

1. **Drop-Belly Tub Architecture (`Z = −6.0 mm` floor, `−3.5 mm` interior deck):**
   - Lowers all heavy components by **~10–14 mm** relative to the legacy layout and raises torsional stiffness via continuous `12.5 mm` tall perimeter side rails (`3.0 mm` wall thickness).
   - With `Ø42 mm` reference tires (`axle Z = +6.5 mm`), the chassis achieves **`8.5 mm` ground clearance** while keeping the `Ø24.8 mm` rear spur gear completely flush above the belly floor (`Z = −5.9 mm`) so it never scrapes on the ground.
2. **Zero-Cantilever, Single-Layer Component Bays:**
   - **Front Steering & Low-Profile Servo Bay (`X = 36–51 mm`):** Narrowed `34 mm` front nose clears full front wheel steering sweep; MG90S servo mounts low in a recessed pocket (`top Z = +13.2 mm`), well below the sloped front hood.
   - **Low-Slung Open-Top 18650 Cradle (`X = 53–74 mm`):** Curved twin-rib saddle drops the cell to `Z = −3.5 mm` (`top Z = +14.9 mm`), with open side reliefs for battery terminals and 4 floor slots for a Velcro/zip-tie strap — eliminating the bulky closed tube.
   - **Flat Deck-Level Converter / ESC Bay (`X = 76–100 mm`):** Dedicated `25 × 58 mm` recessed bay at `Z = −3.5 mm` right behind the battery (`top Z = +7.7 mm` with an `11 mm` tall converter), with tie-down/vent slots and a dedicated wire-routing notch (`Y = −21 mm`) into the motor bay.
   - **370 Motor Cradle with Slotted Backlash Adjustment (`X = 103–128 mm`):** Open-top C-cradle holds the 370 motor at `X = 115.6 mm, Z = +8.5 mm` (`18.11 mm` center distance to the rear axle). The integrated `2.5 mm` faceplate includes **±1.5 mm horizontal M3 slots** (`17 mm` pitch) to dial in exact spur-gear backlash. A drop-in **`motor_adapter_1404.stl`** plate is also exported in case the 1404 brushless motor is revisited.
3. **Reinforced Rear Axle Bearing Bosses (`X = 133.6 mm`):**
   - Twin pillow-block bosses include **`Ø7.05 × 3.2 mm` press-fit pockets** for standard **MR63ZZ / 683ZZ** (`3×7×3 mm`) miniature ball bearings (or `Ø7 mm` brass bushings), plus a dedicated gear-clearance cutout in the floor.
4. **Removable Shell Mounting (Shell-On / Shell-Off Ready):**
   - Preserves the exact legacy front (`X = 4.30, Y = ±16.60 mm`) and rear (`X = 154.90, Y = ±13.50 mm`) M3 shell mount holes, AND adds **4 perimeter magnet/clip bosses** (`X = 48 mm` and `104 mm`, `Y = ±31.5 mm`, with `Ø5.2 × 2.2 mm` pockets for `5×2 mm` neodymium magnets or M2.5 body posts).

## 4. Automated Verification Results

Run via `cad/redesign/build_chassis.py` (`cad/redesign/exports/verification_report.json`):

- **Watertight STL:** `True` (`bottom_chassis_v4.stl` and `body_shell_ref.stl`)
- **Volume / Print Mass:** `48.03 cm³` (~`59.6 g` solid PLA, ~`32–38 g` at 25–30% gyroid infill)
- **Exact B-Rep Boolean Interferences:** `0.000 mm³` for all 6 packaged components (`motor_370`, `pinion_11`, `spur_21`, `battery_18650`, `converter_esc`, `servo_mg90s`) against both the redesigned chassis and the reference body shell.

## 5. Visual Verification

- [legacy_vs_redesign.png](../renders/legacy_vs_redesign.png) — Side-by-side comparison of legacy v3 vs. redesigned v4 tub
- [redesign_shell_off.png](../renders/redesign_shell_off.png) — 4-angle full packaging view with shell removed
- [redesign_shell_on.png](../renders/redesign_shell_on.png) — 4-angle opaque & translucent X-ray views with shell installed
- [packaging_clearance_section.png](../renders/packaging_clearance_section.png) — Annotated centerline clearance diagram

## 6. Recommended 3D Print Settings

- **Material:** PETG or PLA+ (PETG recommended near the 370 motor for heat resistance)
- **Orientation:** Flat on belly floor (`Z = −6.0 mm` on build plate)
- **Layer height:** `0.20 mm`, **Walls:** `3–4 perimeters`, **Infill:** `25–30% gyroid`
- **Supports:** Minimal tree supports only under the rear axle bearing bosses and motor faceplate shaft hole
