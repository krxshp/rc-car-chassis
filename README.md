# RC Car Chassis CAD

Parametric CAD, legacy Inventor version history, and bottom-chassis redesign for a compact 1:24 / 1:28-scale custom RC car (`158.1 × 70 mm` footprint, `109.0 mm` wheelbase).

## Repository Layout

- `cad/legacy/` — Chronological Inventor (`.ipt`, `.iam`), STEP (`.stp`), and printable mesh (`.stl`, `.3mf`) archive from June–August 2026:
  - `firstiteration/`, `seconditeration/`, `thirditeration/` — Early chassis iterations
  - `gear-testing/` — Spur gear, swing arm, top steering, and v2 frame STEP exports
  - `motors/` — 1404 brushless, 370 brushed, SG-90 servo, and printable v2 motor holder/gears
  - `electronics/` — Battery and DC-DC converter CAD
  - `shell-scan/` — Scaniverse 3D body shell scan
  - `mainassembly-v1/`, `mainassembly-v2/`, `mainassembly-v3/`, `final/` — Full assemblies and `body.ipt`
- `cad/redesign/` — Parametric CadQuery v4 bottom-chassis redesign:
  - `params.py` — Central dimension table
  - `build_chassis.py` — Builds `bottom_chassis_v4`, `motor_adapter_1404`, `body_shell_ref`, and runs exact B-Rep interference verification
  - `render_views.py` — Generates multi-angle comparison and shell-on / shell-off renders
  - `exports/` — Verified watertight `.step` and `.stl` files + `verification_report.json`
- `renders/` — Multi-angle engineering renders (legacy vs. redesign, shell OFF, shell ON, and side clearance section)
- `docs/` — [REDESIGN-PLAN.md](docs/REDESIGN-PLAN.md) and [MORNING-QUESTIONS.md](docs/MORNING-QUESTIONS.md)

## Regenerating the v4 Chassis & Renders

```powershell
python cad/redesign/build_chassis.py
python cad/redesign/render_views.py
```
