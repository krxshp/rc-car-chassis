"""Build script for RC Car Bottom-Chassis Redesign (v4).

Generates:
  - cad/redesign/exports/bottom_chassis_v4.step & .stl
  - cad/redesign/exports/motor_adapter_1404.step & .stl
  - cad/redesign/exports/body_shell_ref.step & .stl
  - cad/redesign/exports/components_assembly.json (bounding boxes & clearance verification)
"""

import json
import math
from pathlib import Path
import cadquery as cq
import trimesh
import numpy as np

import params as P

ROOT = Path(__file__).resolve().parent
EXPORTS = ROOT / "exports"
EXPORTS.mkdir(parents=True, exist_ok=True)


def cyl_y(cx: float, cz: float, r: float, y_start: float, y_end: float) -> cq.Workplane:
    """Create a cylinder with axis parallel to +Y spanning [y_start, y_end]."""
    length = abs(y_end - y_start)
    y0 = min(y_start, y_end)
    # Build along +Z from 0..length at (cx, -cz), then rotate -90 deg about X: (x, y, z) -> (x, z, -y)
    # Better: center at (0, 0), rotate -90 deg about X (so +Z -> +Y), then translate to (cx, y0, cz)
    return (
        cq.Workplane("XY")
        .circle(r)
        .extrude(length)
        .rotate((0, 0, 0), (1, 0, 0), -90)
        .translate((cx, y0, cz))
    )


def slot_y(cx: float, cz: float, slot_len: float, slot_w: float, y_start: float, y_end: float) -> cq.Workplane:
    """Create a horizontal X-aligned slot extruded along +Y spanning [y_start, y_end]."""
    length = abs(y_end - y_start)
    y0 = min(y_start, y_end)
    return (
        cq.Workplane("XY")
        .slot2D(slot_len, slot_w, angle=0)
        .extrude(length)
        .rotate((0, 0, 0), (1, 0, 0), -90)
        .translate((cx, y0, cz))
    )


def build_bottom_chassis() -> cq.Workplane:
    """Construct the drop-belly parametric bottom chassis."""
    # 1. Outer chassis planform polygon (symmetric in Y, X from 0 to 158.1)
    # Narrowed at front (X=10..38) and rear (X=114..148) for wheel sweep clearance
    half_profile = [
        (0.0, 21.0),
        (10.0, 21.0),
        (14.0, P.FRONT_NECK_WIDTH / 2.0),
        (36.0, P.FRONT_NECK_WIDTH / 2.0),
        (43.0, P.MID_TUB_WIDTH / 2.0),
        (108.0, P.MID_TUB_WIDTH / 2.0),
        (114.0, P.REAR_NECK_WIDTH / 2.0),
        (148.0, P.REAR_NECK_WIDTH / 2.0),
        (151.0, 21.0),
        (P.CHASSIS_LENGTH, 21.0),
    ]
    full_pts = half_profile + [(x, -y) for x, y in reversed(half_profile)]

    # Base tub solid from BELLY_Z_BOTTOM to RAIL_TOP_Z
    tub_height = P.RAIL_TOP_Z - P.BELLY_Z_BOTTOM
    tub = (
        cq.Workplane("XY")
        .workplane(offset=P.BELLY_Z_BOTTOM)
        .polyline(full_pts)
        .close()
        .extrude(tub_height)
    )

    # 2. Hollow out the interior bays down to FLOOR_Z_TOP (-3.5 mm)
    # Mid-chassis cavity (servo + battery + electronics bay: X = 35 .. 101)
    mid_cavity = (
        cq.Workplane("XY")
        .workplane(offset=P.FLOOR_Z_TOP)
        .moveTo(35.0, P.MID_TUB_WIDTH / 2.0 - P.RAIL_WALL_THICK)
        .lineTo(101.0, P.MID_TUB_WIDTH / 2.0 - P.RAIL_WALL_THICK)
        .lineTo(101.0, -(P.MID_TUB_WIDTH / 2.0 - P.RAIL_WALL_THICK))
        .lineTo(35.0, -(P.MID_TUB_WIDTH / 2.0 - P.RAIL_WALL_THICK))
        .close()
        .extrude(tub_height + 5.0)
    )
    tub = tub.cut(mid_cavity)

    # Front nose recess (keeps front deck at Z = 0.0 for steering linkage clearance)
    front_recess = (
        cq.Workplane("XY")
        .workplane(offset=0.0)
        .moveTo(9.0, 25.0)
        .lineTo(38.0, 25.0)
        .lineTo(38.0, -25.0)
        .lineTo(9.0, -25.0)
        .close()
        .extrude(tub_height + 5.0)
    )
    tub = tub.cut(front_recess)

    # Rear motor & axle bay cavity (X = 103.5 .. 148.0, leaving rear bumper wall)
    rear_cavity = (
        cq.Workplane("XY")
        .workplane(offset=P.FLOOR_Z_TOP)
        .moveTo(103.5, P.REAR_NECK_WIDTH / 2.0 - P.RAIL_WALL_THICK)
        .lineTo(148.0, P.REAR_NECK_WIDTH / 2.0 - P.RAIL_WALL_THICK)
        .lineTo(148.0, -(P.REAR_NECK_WIDTH / 2.0 - P.RAIL_WALL_THICK))
        .lineTo(103.5, -(P.REAR_NECK_WIDTH / 2.0 - P.RAIL_WALL_THICK))
        .close()
        .extrude(tub_height + 5.0)
    )
    tub = tub.cut(rear_cavity)

    # 3. Front kingpin steering ears (X = 24.60, Y = +/-25.00 mm, matching legacy)
    for sign in (-1, 1):
        ear = (
            cq.Workplane("XY")
            .workplane(offset=P.BELLY_Z_BOTTOM)
            .center(P.FRONT_AXLE_X, sign * P.FRONT_KINGPIN_Y)
            .circle(5.5)
            .extrude(6.0)  # Up to Z = 0.0
        )
        bridge = (
            cq.Workplane("XY")
            .workplane(offset=P.BELLY_Z_BOTTOM)
            .center(P.FRONT_AXLE_X, sign * (P.FRONT_KINGPIN_Y - 5.0))
            .rect(11.0, 12.0)
            .extrude(6.0)
        )
        tub = tub.union(ear).union(bridge)

    # 4. Internal bulkheads & cradles
    # 4a. Battery cradle ribs (X = 53.0 and X = 74.0, with semicircular 18650 saddle)
    bat_r = P.BAT_OD / 2.0 + P.BAT_CLEAR
    for bx in (P.BAT_X - 10.5, P.BAT_X + 10.5):
        rib = (
            cq.Workplane("XY")
            .workplane(offset=P.FLOOR_Z_TOP)
            .center(bx, 0.0)
            .rect(2.4, P.MID_TUB_WIDTH - 2 * P.RAIL_WALL_THICK)
            .extrude(11.5)  # Low open-top cradle wall up to Z = +8.0 mm
        )
        tub = tub.union(rib)

    # Open side reliefs in outer tub walls at battery bay so 65.5 mm 18650 terminals clear cleanly
    bat_side_relief = (
        cq.Workplane("XY")
        .workplane(offset=P.FLOOR_Z_TOP + 1.5)
        .center(P.BAT_X, 0.0)
        .rect(P.BAT_OD + 1.5, P.MID_TUB_WIDTH + 6.0)
        .extrude(14.0)
    )
    tub = tub.cut(bat_side_relief)

    # Curved 18650 cradle saddles inside the battery bay (2 support ribs at Y = +/-22 mm)
    for sy in (-22.0, 22.0):
        saddle = (
            cq.Workplane("XY")
            .workplane(offset=P.FLOOR_Z_TOP)
            .center(P.BAT_X, sy)
            .rect(20.0, 4.0)
            .extrude(9.0)
        )
        tub = tub.union(saddle)
    # Cut cylindrical 18650 seat through saddles
    tub = tub.cut(cyl_y(P.BAT_X, P.BAT_Z, bat_r, -36.0, 36.0))

    # 4b. Low-profile MG90S / SG90 lay-down servo cradle (X = 36 .. 51 mm)
    for sy in (-P.SERVO_EAR_PITCH / 2.0, P.SERVO_EAR_PITCH / 2.0):
        post = (
            cq.Workplane("XY")
            .workplane(offset=P.FLOOR_Z_TOP)
            .center(P.SERVO_X, sy)
            .rect(9.0, 6.0)
            .extrude(11.0)
        )
        tub = tub.union(post)
    # Cut center pocket for servo body
    servo_pocket = (
        cq.Workplane("XY")
        .workplane(offset=P.FLOOR_Z_TOP)
        .center(P.SERVO_X, 0.0)
        .rect(13.5, P.SERVO_BODY_L + 0.8)
        .extrude(14.0)
    )
    tub = tub.cut(servo_pocket)

    # 4c. 370 Motor mounting bulkhead & lower cradle
    # Vertical motor faceplate at Y = MOTOR_370_Y_FACE (+10.5 mm), spanning Y = +10.5..+13.0 (2.5 mm thick)
    # Motor body sits from Y = -20.3 to +10.5 mm; shaft & pinion sit in Y = +13.0..+23.0 mm
    motor_plate = (
        cq.Workplane("XY")
        .workplane(offset=P.FLOOR_Z_TOP)
        .center(P.MOTOR_370_X, P.MOTOR_370_Y_FACE + 1.25)
        .rect(25.0, 2.5)
        .extrude(23.5)
    )
    # Rear motor tail support cradle at Y = -18.5 mm
    motor_tail = (
        cq.Workplane("XY")
        .workplane(offset=P.FLOOR_Z_TOP)
        .center(P.MOTOR_370_X, -18.5)
        .rect(26.0, 4.0)
        .extrude(14.0)
    )
    tub = tub.union(motor_plate).union(motor_tail)

    # Cut 370 cylindrical cradle into tail support & floor up to faceplate inner surface (Y = +10.5 mm)
    tub = tub.cut(cyl_y(P.MOTOR_370_X, P.MOTOR_370_Z, P.MOTOR_370_OD / 2.0 + P.MOTOR_370_CLEAR, -23.0, P.MOTOR_370_Y_FACE))

    # Cut motor boss & shaft clearance through faceplate (D = 9.0 mm)
    tub = tub.cut(cyl_y(P.MOTOR_370_X, P.MOTOR_370_Z, 4.5, P.MOTOR_370_Y_FACE - 2.0, P.MOTOR_370_Y_FACE + 6.0))

    # Cut 2x slotted M3 mounting holes in motor faceplate (17 mm pitch, +/-1.5 mm X backlash adjustment)
    for dz in (-P.MOTOR_370_MOUNT_PITCH / 2.0, P.MOTOR_370_MOUNT_PITCH / 2.0):
        tub = tub.cut(slot_y(P.MOTOR_370_X, P.MOTOR_370_Z + dz, 6.2, 3.2, P.MOTOR_370_Y_FACE - 2.0, P.MOTOR_370_Y_FACE + 6.0))

    # 4d. Rear Axle Pillow-Block Bearing Bosses (X = 133.60, Y = +/-22.5 mm, outside gear bay Y=13..24? Wait: gear at Y=13.5..24.5 -> shift bearing boss to Y = +/-23.5, gear bay Y = 13.5..20.5)
    for sign in (-1, 1):
        yc = sign * 23.0
        boss = cyl_y(P.REAR_AXLE_X, P.REAR_AXLE_Z, 6.8, yc - 2.5, yc + 2.5)
        stem = (
            cq.Workplane("XY")
            .workplane(offset=P.BELLY_Z_BOTTOM)
            .center(P.REAR_AXLE_X, yc)
            .rect(13.6, 5.0)
            .extrude(P.REAR_AXLE_Z - P.BELLY_Z_BOTTOM)
        )
        tub = tub.union(boss).union(stem)

    # Rear axle through-bore (D = 3.2 mm) + outer bearing pockets (D = 7.05 mm, 3.2 mm deep)
    tub = tub.cut(cyl_y(P.REAR_AXLE_X, P.REAR_AXLE_Z, P.REAR_AXLE_BORE / 2.0, -30.0, 30.0))
    tub = tub.cut(cyl_y(P.REAR_AXLE_X, P.REAR_AXLE_Z, P.REAR_BEARING_OD / 2.0, -26.0, -22.8))
    tub = tub.cut(cyl_y(P.REAR_AXLE_X, P.REAR_AXLE_Z, P.REAR_BEARING_OD / 2.0, 22.8, 26.0))

    # Gear clearance cutout in floor & side wall directly around Spur Gear21 & Pinion11
    tub = tub.cut(cyl_y(P.REAR_AXLE_X, P.REAR_AXLE_Z, P.SPUR_OD / 2.0 + 1.2, 13.2, 20.5))
    tub = tub.cut(cyl_y(P.MOTOR_370_X, P.MOTOR_370_Z, P.PINION_OD / 2.0 + 1.2, 13.2, 20.5))

    # 5. Perimeter Shell-Attachment Magnet/Clip Bosses (4x along side skirts)
    for cx in P.SHELL_CLIP_XS:
        for sign in (-1, 1):
            clip_boss = (
                cq.Workplane("XY")
                .workplane(offset=P.BELLY_Z_BOTTOM)
                .center(cx, sign * P.SHELL_CLIP_Y)
                .circle(4.5)
                .extrude(tub_height + 2.0)  # Extends to Z = +8.5 mm
            )
            tub = tub.union(clip_boss)
            mag_pocket = (
                cq.Workplane("XY")
                .workplane(offset=P.RAIL_TOP_Z + 2.0 - P.MAGNET_POCKET_DEPTH)
                .center(cx, sign * P.SHELL_CLIP_Y)
                .circle(P.MAGNET_POCKET_D / 2.0)
                .extrude(P.MAGNET_POCKET_DEPTH + 1.0)
            )
            tub = tub.cut(mag_pocket)

    # 6. Drill All Mounting, Steering, Strap, and Wire-Routing Holes
    # 6a. Preserved legacy front & rear M3 shell/bumper holes
    hole_pts = [
        (P.FRONT_MOUNT_X, P.FRONT_MOUNT_Y, 3.2),
        (P.FRONT_MOUNT_X, -P.FRONT_MOUNT_Y, 3.2),
        (P.REAR_MOUNT_X, P.REAR_MOUNT_Y, 3.2),
        (P.REAR_MOUNT_X, -P.REAR_MOUNT_Y, 3.2),
        # Front kingpin pivots (D = 4.05 mm)
        (P.FRONT_AXLE_X, P.FRONT_KINGPIN_Y, P.FRONT_KINGPIN_D),
        (P.FRONT_AXLE_X, -P.FRONT_KINGPIN_Y, P.FRONT_KINGPIN_D),
        # Top steering plate M3 mounts
        (P.FRONT_AXLE_X, P.TOP_STEER_MOUNT_Y, 3.2),
        (P.FRONT_AXLE_X, -P.TOP_STEER_MOUNT_Y, 3.2),
        # MG90S servo ear M2 pilot holes
        (P.SERVO_X, P.SERVO_EAR_PITCH / 2.0, 2.0),
        (P.SERVO_X, -P.SERVO_EAR_PITCH / 2.0, 2.0),
    ]
    for hx, hy, hd in hole_pts:
        h = (
            cq.Workplane("XY")
            .workplane(offset=P.BELLY_Z_BOTTOM - 1.0)
            .center(hx, hy)
            .circle(hd / 2.0)
            .extrude(30.0)
        )
        tub = tub.cut(h)

    # 6b. Battery strap slots & converter tie-down / ventilation slots
    strap_slots = [
        (P.BAT_X - 7.0, -14.0, 3.0, 7.0),
        (P.BAT_X + 7.0, -14.0, 3.0, 7.0),
        (P.BAT_X - 7.0, 14.0, 3.0, 7.0),
        (P.BAT_X + 7.0, 14.0, 3.0, 7.0),
        # Converter bay tie-down & cooling slots
        (83.0, -18.0, 8.0, 3.0),
        (83.0, 18.0, 8.0, 3.0),
        (93.0, -18.0, 8.0, 3.0),
        (93.0, 18.0, 8.0, 3.0),
        (88.0, 0.0, 12.0, 8.0),
    ]
    for sx, sy, sl, sw in strap_slots:
        s = (
            cq.Workplane("XY")
            .workplane(offset=P.BELLY_Z_BOTTOM - 1.0)
            .center(sx, sy)
            .rect(sl, sw)
            .extrude(6.0)
        )
        tub = tub.cut(s)

    # 6c. Wire-routing notch through the electronics/motor bulkhead (X = 101..104) at Y = -21 mm
    wire_notch = (
        cq.Workplane("XY")
        .workplane(offset=P.FLOOR_Z_TOP + 1.0)
        .center(102.2, -21.0)
        .rect(6.0, 8.0)
        .extrude(12.0)
    )
    tub = tub.cut(wire_notch)

    return tub


def build_1404_adapter() -> cq.Workplane:
    """Drop-in adapter plate allowing the 1404 brushless motor to bolt onto the 370 mount."""
    plate = (
        cq.Workplane("XY")
        .circle(13.0)
        .extrude(2.5)
    )
    # 2x M3 holes at 17 mm pitch (bolts to chassis 370 faceplate)
    for x in (-P.MOTOR_370_MOUNT_PITCH / 2.0, P.MOTOR_370_MOUNT_PITCH / 2.0):
        plate = plate.cut(cq.Workplane("XY").center(x, 0).circle(1.6).extrude(4.0))
    # 4x M2 holes on 9 mm bolt circle (1404 brushless pattern)
    r = P.MOTOR_1404_BOLT_CIRCLE / 2.0
    for ang in (45, 135, 225, 315):
        rad = math.radians(ang)
        plate = plate.cut(
            cq.Workplane("XY").center(r * math.cos(rad), r * math.sin(rad)).circle(1.1).extrude(4.0)
        )
    # Center shaft boss clearance (D = 5.0 mm)
    plate = plate.cut(cq.Workplane("XY").circle(2.5).extrude(4.0))
    return plate


def build_reference_shell() -> cq.Workplane:
    """Parametric coupe body shell envelope matching the Scaniverse silhouette & wheelbases."""
    # Lofted coupe outer profile along X from -4 mm to 162 mm
    # Sections: (x, half_width, z_bottom, z_roof)
    sections = [
        (-4.0, 26.0, -5.0, 10.0),
        (8.0, 36.0, -5.0, 17.0),
        (36.0, 37.5, -5.0, 21.5),
        (60.0, 37.5, -5.0, 36.5),
        (106.0, 37.5, -5.0, 37.5),
        (134.0, 37.0, -5.0, 27.5),
        (158.0, 35.0, -5.0, 20.0),
        (162.0, 28.0, -5.0, 14.0),
    ]

    def make_wire(wp, hw, zb, zt):
        # Coupe cross-section: vertical lower skirt, tapered greenhouse
        w_top = hw * 0.62
        z_belt = zb + (zt - zb) * 0.48
        pts = [
            (-hw, zb),
            (-hw, z_belt),
            (-w_top, zt),
            (w_top, zt),
            (hw, z_belt),
            (hw, zb),
        ]
        return wp.polyline(pts).close()

    def loft_sections(sec_list):
        wp = cq.Workplane("YZ")
        prev_x = 0.0
        for idx, (x, hw, zb, zt) in enumerate(sec_list):
            if idx == 0:
                wp = wp.workplane(offset=x)
            else:
                wp = wp.workplane(offset=x - prev_x)
            prev_x = x
            wp = make_wire(wp, hw, zb, zt)
        return wp.loft(ruled=True)

    outer = loft_sections(sections)

    t = P.SHELL_WALL
    inner_secs = []
    for idx, (x, hw, zb, zt) in enumerate(sections):
        xi = x + t if idx == 0 else (x - t if idx == len(sections) - 1 else x)
        inner_secs.append((xi, max(5.0, hw - t), zb - 2.0, max(zb + 4.0, zt - t)))
    inner = loft_sections(inner_secs)

    shell = outer.cut(inner)

    # Cut 4 wheel arches centered at FRONT_AXLE_X and REAR_AXLE_X
    arch_r = P.WHEEL_OD / 2.0 + 3.0  # 24 mm radius wheel arch
    for ax in (P.FRONT_AXLE_X, P.REAR_AXLE_X):
        shell = shell.cut(cyl_y(ax, P.REAR_AXLE_Z - 1.0, arch_r, 22.0, 42.0))
        shell = shell.cut(cyl_y(ax, P.REAR_AXLE_Z - 1.0, arch_r, -42.0, -22.0))

    return shell


def build_mock_components():
    """Create accurate bounding/mockup solids for packaging & clearance verification."""
    comps = {}

    # 370 Motor (body Y = -20.3 .. +10.5, shaft Y = +10.5 .. +20.0)
    motor_body = cyl_y(P.MOTOR_370_X, P.MOTOR_370_Z, P.MOTOR_370_OD / 2.0, P.MOTOR_370_Y_FACE - P.MOTOR_370_LEN, P.MOTOR_370_Y_FACE)
    motor_shaft = cyl_y(P.MOTOR_370_X, P.MOTOR_370_Z, 1.0, P.MOTOR_370_Y_FACE, P.MOTOR_370_Y_FACE + 9.5)
    comps["motor_370"] = motor_body.union(motor_shaft)

    # Spur Gear 11 (pinion on motor shaft, Y = +13.5 .. +19.5)
    comps["pinion_11"] = cyl_y(P.MOTOR_370_X, P.MOTOR_370_Z, P.PINION_OD / 2.0, 13.5, 13.5 + P.PINION_WIDTH)

    # Spur Gear 21 (driven gear on rear axle, Y = +13.5 .. +20.0; 6.5 mm gear face fits cleanly inside bearing boss)
    comps["spur_21"] = cyl_y(P.REAR_AXLE_X, P.REAR_AXLE_Z, P.SPUR_OD / 2.0, 13.5, 20.0)

    # Rear Axle
    comps["rear_axle"] = cyl_y(P.REAR_AXLE_X, P.REAR_AXLE_Z, 1.5, -34.0, 34.0)

    # 18650 Battery
    comps["battery_18650"] = cyl_y(P.BAT_X, P.BAT_Z, P.BAT_OD / 2.0, -P.BAT_LEN / 2.0, P.BAT_LEN / 2.0)

    # DC-DC Converter / ESC block
    comps["converter_esc"] = (
        cq.Workplane("XY")
        .workplane(offset=P.FLOOR_Z_TOP + 0.2)
        .center((P.ELEC_X_MIN + P.ELEC_X_MAX) / 2.0, 0.0)
        .rect(P.CONV_W, P.CONV_L)
        .extrude(P.CONV_H)
    )

    # MG90S Servo (lay-down)
    comps["servo_mg90s"] = (
        cq.Workplane("XY")
        .workplane(offset=P.FLOOR_Z_TOP + 0.5)
        .center(P.SERVO_X, 0.0)
        .rect(P.SERVO_BODY_W, P.SERVO_BODY_L)
        .extrude(P.SERVO_BODY_W + 4.0)
    )

    # 4 Wheels
    wheel_solids = None
    for ax in (P.FRONT_AXLE_X, P.REAR_AXLE_X):
        for (y0, y1) in ((-37.0, -26.0), (26.0, 37.0)):
            w = cyl_y(ax, P.REAR_AXLE_Z, P.WHEEL_OD / 2.0, y0, y1)
            wheel_solids = w if wheel_solids is None else wheel_solids.union(w)
    comps["wheels"] = wheel_solids

    return comps


def main():
    print("Building redesigned bottom chassis v4...")
    chassis = build_bottom_chassis()
    cq.exporters.export(chassis, str(EXPORTS / "bottom_chassis_v4.step"))
    cq.exporters.export(chassis, str(EXPORTS / "bottom_chassis_v4.stl"), tolerance=0.05)

    print("Building 1404 motor adapter plate...")
    adapter = build_1404_adapter()
    cq.exporters.export(adapter, str(EXPORTS / "motor_adapter_1404.step"))
    cq.exporters.export(adapter, str(EXPORTS / "motor_adapter_1404.stl"), tolerance=0.05)

    print("Building parametric reference body shell...")
    shell = build_reference_shell()
    cq.exporters.export(shell, str(EXPORTS / "body_shell_ref.step"))
    cq.exporters.export(shell, str(EXPORTS / "body_shell_ref.stl"), tolerance=0.08)

    print("Building mock packaging components & running verification...")
    comps = build_mock_components()
    comp_dir = EXPORTS / "mock_components"
    comp_dir.mkdir(exist_ok=True)
    report = {"chassis": {}, "shell": {}, "components": {}, "interferences": {}}

    # Verify chassis mesh
    cmesh = trimesh.load(str(EXPORTS / "bottom_chassis_v4.stl"), force="mesh")
    vol_cm3 = float(cmesh.volume) / 1000.0
    report["chassis"] = {
        "extents_mm": [round(float(x), 2) for x in cmesh.extents],
        "bounds_min": [round(float(x), 2) for x in cmesh.bounds[0]],
        "bounds_max": [round(float(x), 2) for x in cmesh.bounds[1]],
        "watertight": bool(cmesh.is_watertight),
        "volume_cm3": round(vol_cm3, 2),
        "est_pla_mass_g": round(vol_cm3 * 1.24, 1),
    }

    smesh = trimesh.load(str(EXPORTS / "body_shell_ref.stl"), force="mesh")
    report["shell"] = {
        "extents_mm": [round(float(x), 2) for x in smesh.extents],
        "bounds_min": [round(float(x), 2) for x in smesh.bounds[0]],
        "bounds_max": [round(float(x), 2) for x in smesh.bounds[1]],
        "watertight": bool(smesh.is_watertight),
    }

    # Export mock components & check exact boolean intersection volume with chassis and shell
    for name, solid in comps.items():
        stl_p = comp_dir / f"{name}.stl"
        cq.exporters.export(solid, str(stl_p), tolerance=0.1)
        bb = solid.val().BoundingBox()
        report["components"][name] = {
            "x": [round(bb.xmin, 2), round(bb.xmax, 2)],
            "y": [round(bb.ymin, 2), round(bb.ymax, 2)],
            "z": [round(bb.zmin, 2), round(bb.zmax, 2)],
        }
        # Exact B-Rep intersection check against chassis and shell
        if name not in ("wheels", "rear_axle"):
            inter_c = chassis.intersect(solid).val().Volume()
            inter_s = shell.intersect(solid).val().Volume()
            report["interferences"][name] = {
                "with_chassis_mm3": round(float(inter_c), 3),
                "with_shell_mm3": round(float(inter_s), 3),
            }

    (EXPORTS / "verification_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
