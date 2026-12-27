"""Parametric dimensions (mm) for the RC car bottom-chassis redesign (v4).

Coordinate system:
  X: 0.0 (front bumper) -> 158.1 (rear bumper)
  Y: 0.0 (longitudinal centerline), +/- symmetric left/right
  Z: 0.0 (upper frame rail datum); belly floor bottom at Z = -6.0
"""

# --- Preserved Legacy Envelope & Hardpoints ---
CHASSIS_LENGTH = 158.10
CHASSIS_MAX_WIDTH = 70.00          # Matches legacy Y=[-15, 55] -> +/-35.0 mm
FRONT_MOUNT_X = 4.30               # Legacy front M3 shell/bumper holes
FRONT_MOUNT_Y = 16.60              # +/-16.60 mm (33.20 mm spacing)
REAR_MOUNT_X = 154.90              # Legacy rear M3 shell/bumper holes
REAR_MOUNT_Y = 13.50               # +/-13.50 mm (27.00 mm spacing)

FRONT_AXLE_X = 24.60               # Legacy kingpin X
FRONT_KINGPIN_Y = 25.00            # +/-25.00 mm (50.00 mm spacing, matches swingarmv1)
FRONT_KINGPIN_D = 4.05             # 4 mm kingpin clearance
TOP_STEER_MOUNT_Y = 13.00          # +/-13.00 mm (matches topsteeringv1)
REAR_AXLE_X = 133.60               # Wheelbase = 109.00 mm
WHEELBASE = REAR_AXLE_X - FRONT_AXLE_X

# --- Drop-Belly Tub Geometry ---
BELLY_Z_BOTTOM = -6.00             # Bottom of lower skid plate
FLOOR_THICK = 2.50                 # Main belly floor thickness -> interior floor at Z = -3.50
FLOOR_Z_TOP = BELLY_Z_BOTTOM + FLOOR_THICK
RAIL_WALL_THICK = 3.00             # Side perimeter wall thickness
RAIL_TOP_Z = 6.50                  # Perimeter tub wall top Z (12.5 mm tall side beam for high stiffness)
FRONT_NECK_WIDTH = 34.00           # Narrow nose between front wheel wells
REAR_NECK_WIDTH = 50.00            # Rear frame width inside rear wheels
MID_TUB_WIDTH = 68.00              # Mid-chassis outer width (inside 70 mm shell skirt)

# --- Wheels & Ground Clearance ---
WHEEL_OD = 42.00                   # Assumed wheel OD (confirm in MORNING-QUESTIONS.md)
WHEEL_WIDTH = 18.00
REAR_AXLE_Z = 6.50                 # Ground at Z = -14.5 mm -> 8.5 mm ground clearance
REAR_BEARING_OD = 7.05             # MR63ZZ / 683ZZ (3x7x3 mm) press-fit bore
REAR_AXLE_BORE = 3.20              # Clearance pass-through for 3 mm steel axle

# --- 370 Brushed Motor & Spur Gear Train ---
MOTOR_370_OD = 24.40
MOTOR_370_LEN = 30.80
MOTOR_370_CLEAR = 0.40             # Radial cradle clearance
MOTOR_370_X = 115.60               # Center-to-center with rear axle = sqrt(18^2 + 2^2) = 18.11 mm
MOTOR_370_Z = 8.50                 # Bottom of motor = 8.5 - 12.2 = -3.7 mm (flush in cradle)
MOTOR_370_Y_FACE = 10.50           # Faceplate plane (shaft extends +Y into gear bay)
MOTOR_370_MOUNT_PITCH = 17.00      # Standard 370 2x M3 bolt pitch
MOTOR_1404_BOLT_CIRCLE = 9.00      # 1404 brushless 9x9 mm M2 pattern (for adapter plate)

PINION_OD = 13.07                  # Measured Spur Gear11.stl
PINION_WIDTH = 6.00
SPUR_OD = 24.80                    # Measured Spur Gear21.stl
SPUR_WIDTH = 11.00
GEAR_BAY_Y_MIN = 11.50
GEAR_BAY_Y_MAX = 23.50

# --- 18650 Battery Cradle (Transverse Low-Slung) ---
BAT_OD = 18.40                     # 18650 cell + wrap
BAT_LEN = 65.50
BAT_CLEAR = 0.40
BAT_X = 63.50                      # Fore-aft center of battery bay (X = 53 .. 74)
BAT_Z = FLOOR_Z_TOP + BAT_OD / 2.0 # Bottom rests at Z = -3.50, top at Z = +15.30 mm

# --- Converter / ESC / Receiver Bay (Flat Deck-Level, No Cantilever) ---
ELEC_X_MIN = 75.50
ELEC_X_MAX = 100.50                # 25 mm fore-aft
ELEC_Y_HALF = 29.00                # 58 mm wide
CONV_L = 42.00                     # Reference DC-DC converter / ESC footprint
CONV_W = 21.00
CONV_H = 11.00

# --- MG90S / SG90 Front Steering Servo (Low-Profile Lay-Down) ---
SERVO_BODY_L = 22.80
SERVO_BODY_W = 12.20
SERVO_BODY_H = 22.50
SERVO_EAR_PITCH = 27.50
SERVO_X = 43.00                    # Centered right behind front wheel wells (X = 36 .. 50)
SERVO_Z = FLOOR_Z_TOP + SERVO_BODY_W / 2.0 + 0.5

# --- Perimeter Shell Clips / Magnet Bosses ---
SHELL_CLIP_XS = (48.00, 104.00)
SHELL_CLIP_Y = 31.50
MAGNET_POCKET_D = 5.20             # For 5x2 mm neodymium magnets (or M2.5 body posts)
MAGNET_POCKET_DEPTH = 2.20

# --- Reference Body Shell Envelope (for Clearance Checks & Renders) ---
SHELL_LENGTH = 166.00
SHELL_WIDTH = 74.00
SHELL_HEIGHT = 44.00               # Roof top Z ~ +38 mm above datum (-6 bottom skirt to +38 roof)
SHELL_WALL = 2.00
