# Custom RC Car Chassis CAD

Custom 3D-printed chassis, powertrain packaging, and iterative CAD history for a modified genuine Lamborghini-licensed mini RC car (`158.1 × 70 mm` footprint, `109.0 mm` wheelbase). Upgraded from stock electronics with a **370 brushed motor**, a **larger 18650 battery**, **upgraded spur gearing**, and a **custom drop-belly bottom chassis** for higher speed, better weight distribution, and clean fitment under the stock body shell.

---

## Shell-On / Shell-Off Design

The v4 bottom chassis preserves the exact `109.0 mm` wheelbase and original front/rear M3 body mount hardpoints (`X = 4.30 mm` and `X = 154.90 mm`) from the Lamborghini body shell scan, while adding four perimeter bosses (`X = 48.0 mm` and `104.0 mm`, `Y = ±31.5 mm`) sized for `5×2 mm` neodymium magnets or M2.5 body posts. This allows the shell to be lifted on and off cleanly for battery swaps, wiring access, and gear mesh inspection without disturbing the drivetrain.

| Shell ON (Opaque & X-Ray Clearance) | Shell OFF (Internal Packaging) |
| :---: | :---: |
| ![Redesign Shell ON](renders/redesign_shell_on.png) | ![Redesign Shell OFF](renders/redesign_shell_off.png) |

---

## Iterative CAD History (June–August 2026)

All historical Autodesk Inventor parts (`.ipt`), assemblies (`.iam`), STEP exports (`.stp`), and printable meshes (`.stl`, `.3mf`) are archived in [`cad/legacy/`](cad/legacy/):

| Phase | Folder | Milestone |
| :--- | :--- | :--- |
| **June 2026** | `cad/legacy/firstiteration/` | Initial flat-plate chassis prototype (`firstiteration.stl`) and early structural brackets |
| **Early July 2026** | `cad/legacy/motors/`, `cad/legacy/gear-testing/`, `cad/legacy/shell-scan/` | `1404` brushless motor test, Scaniverse 3D body shell scan, `SG90` steering servo, `swingarmv1`, `topsteeringv1`, and initial spur gear train |
| **Mid–Late July 2026** | `cad/legacy/seconditeration/`, `cad/legacy/thirditeration/`, `cad/legacy/mainassembly-v1/`, `cad/legacy/mainassembly-v2/` | Transition to the higher-torque `370` brushed motor, `VERSION 2 MOTOR` holder & printable gears, and `seconditeration` / `thirditeration` chassis frames |
| **August 2026** | `cad/legacy/electronics/`, `cad/legacy/mainassembly-v3/`, `cad/legacy/final/` | Integration of the `18650` battery, DC-DC converter, and `final/body.ipt` full assembly |

---

## Bottom-Chassis Packaging Redesign (v4)

Inspecting the August 2026 `mainassembly-v3` and `final/body.ipt` layout revealed why the legacy flat-deck chassis struggled to fit cleanly under the low Lamborghini roofline:
- The `18650` cell sat inside a tall closed tube on top of the flat deck.
- The DC-DC converter was mounted on an elevated cantilevered shelf directly above the deck.
- The steering servo stood upright behind the front axle where the front hood slopes lowest.
- Fixed motor holes prevented spur-gear backlash tuning, and raw printed rear axle holes lacked bearing support.

The parametric CadQuery v4 redesign in [`cad/redesign/`](cad/redesign/) replaces the flat plate with a **drop-belly monocoque tub** (`158.1 × 72.0 × 26.0 mm`, `48.03 cm³` volume, `8.5 mm` ground clearance):
- **Lowered Center of Gravity:** Drops heavy components by `10–14 mm` into a `Z = −6.0 mm` belly tub with `12.5 mm` tall perimeter side rails.
- **Zero-Cantilever Single-Layer Bays:** Low-profile lay-down `MG90S` servo pocket (`X = 36–51 mm`), open-top transverse `18650` cradle with strap slots (`X = 53–74 mm`), and a flat deck-level `25 × 58 mm` converter/ESC bay (`X = 76–100 mm`) with a dedicated wire-routing notch.
- **Adjustable 370 Motor Cradle & Bearing Bosses:** Open-top C-cradle with `±1.5 mm` slotted M3 mounts for exact spur-gear backlash tuning, `Ø7.05 × 3.2 mm` rear axle pockets for `MR63ZZ / 683ZZ` bearings, and an optional [`motor_adapter_1404`](cad/redesign/exports/motor_adapter_1404.step) plate.
- **Verified Zero Interference:** Automated B-Rep boolean checks in [`verification_report.json`](cad/redesign/exports/verification_report.json) confirm `0.000 mm³` interference across all six packaged components against both the chassis and the reference body shell.

| Legacy v3 vs. Redesign v4 | Side-Elevation Clearance Section |
| :---: | :---: |
| ![Legacy vs Redesign](renders/legacy_vs_redesign.png) | ![Packaging Clearance Section](renders/packaging_clearance_section.png) |

---

## Component Specs

| Subsystem | Specification | Status |
| :--- | :--- | :--- |
| **Chassis (v4)** | `158.1 × 72.0 × 26.0 mm` drop-belly tub (`109.0 mm` wheelbase, `48.03 cm³`) | Verified (`STEP` / `STL`) |
| **Body Shell** | Genuine Lamborghini-licensed mini RC shell (`166 × 75 × 42.5 mm` scan envelope) | Verified |
| **Drive Motor** | `370` brushed DC (`Ø24.4 × 30.8 mm`, `17.0 mm` M3 pitch); `1404` adapter included | Final motor choice TBD |
| **Gearing** | `11T` pinion (`OD 13.07 mm`, `6.0 mm` face) / `21T` spur (`OD 24.80 mm`, `11.0 mm` face) | Exact module / ratio TBD |
| **Battery** | `18650` Li-ion cell (`Ø18.4 × 65.5 mm` nominal, transverse low-slung bay) | Holder / pack spec TBD |
| **ESC / Converter / RX** | `25 × 58 mm` recessed bay (`42 × 21 × 11 mm` reference board envelope) | Exact board models TBD |
| **Steering Servo** | `MG90S / SG90` micro servo (`22.8 × 12.2 × 22.5 mm`, low-profile mount) | Horn geometry TBD |
| **Rear Axle & Bearings** | `Ø3.0 mm` shaft with `Ø7.05 × 3.2 mm` pockets (`MR63ZZ / 683ZZ` `3×7×3 mm`) | Hardware TBD |
| **Wheels & Tires** | `Ø42.0 × 18.0 mm` reference (`8.5 mm` ground clearance) | Tire / hex spec TBD |
| **Shell Retention** | Front/rear M3 mounts + 4× `5×2 mm` perimeter magnet/post bosses | Final method TBD |

---

## Repository Layout

- [`cad/legacy/`](cad/legacy/) — Chronological Inventor, STEP, and STL archive (June–August 2026)
- [`cad/redesign/`](cad/redesign/) — Parametric CadQuery v4 scripts (`params.py`, `build_chassis.py`, `render_views.py`) and verified exports (`exports/*.step`, `exports/*.stl`, `exports/verification_report.json`)
- [`renders/`](renders/) — Multi-angle shell-on, shell-off, comparison, and clearance section renders
- [`docs/`](docs/) — Engineering redesign notes ([`REDESIGN-PLAN.md`](docs/REDESIGN-PLAN.md)) and open hardware confirmations ([`MORNING-QUESTIONS.md`](docs/MORNING-QUESTIONS.md))

---

## Regenerating CAD Exports & Renders

Requires Python 3.11+ with `cadquery`, `trimesh`, `numpy`, and `matplotlib`:

```powershell
python cad/redesign/build_chassis.py
python cad/redesign/render_views.py
```

### Recommended 3D Print Settings
- **Material:** PETG or PLA+ (PETG recommended near the 370 motor)
- **Orientation:** Flat on belly floor (`Z = −6.0 mm` on build plate)
- **Layer Height / Walls / Infill:** `0.20 mm` layers, `3–4` perimeters, `25–30%` gyroid infill, minimal tree supports under rear bearing bosses and motor faceplate hole
