"""Multi-angle 3D & section renderer for RC Car Bottom-Chassis Redesign (v4).

Generates:
  - renders/legacy_vs_redesign.png
  - renders/redesign_shell_off.png
  - renders/redesign_shell_on.png
  - renders/packaging_clearance_section.png
"""

from pathlib import Path
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Patch, Rectangle, Circle

REPO = Path(__file__).resolve().parents[2]
EXPORTS = REPO / "cad" / "redesign" / "exports"
COMP_DIR = EXPORTS / "mock_components"
LEGACY_STL = REPO / "cad" / "legacy" / "thirditeration" / "thirditeration.stl"
RENDERS = REPO / "renders"
RENDERS.mkdir(parents=True, exist_ok=True)


def decimate_if_needed(mesh: trimesh.Trimesh, max_faces: int = 3500) -> trimesh.Trimesh:
    """Keep matplotlib 3D rendering fast and crisp."""
    if len(mesh.faces) <= max_faces:
        return mesh
    # Uniform stride sampling if simplify is unavailable
    try:
        return mesh.simplify_quadric_decimation(face_count=max_faces)
    except Exception:
        return mesh


def add_mesh(ax, mesh: trimesh.Trimesh, color, alpha=1.0, edge_alpha=0.06, light_dir=None):
    """Add a flat-shaded trimesh to a matplotlib 3D axis."""
    if light_dir is None:
        light_dir = np.array([0.4, -0.5, 0.77])
    light_dir = light_dir / np.linalg.norm(light_dir)

    tris = mesh.triangles
    normals = mesh.face_normals
    shade = np.clip(np.dot(normals, light_dir), -1.0, 1.0)
    intensity = 0.48 + 0.52 * (0.5 * shade + 0.5)

    base = np.array(matplotlib.colors.to_rgb(color))
    face_colors = np.zeros((len(tris), 4))
    face_colors[:, :3] = np.clip(base[None, :] * intensity[:, None], 0.0, 1.0)
    face_colors[:, 3] = alpha

    ec = (0.08, 0.1, 0.14, edge_alpha) if edge_alpha > 0 else "none"
    coll = Poly3DCollection(tris, facecolors=face_colors, edgecolors=ec, linewidths=0.25)
    ax.add_collection3d(coll)


def style_3d_ax(ax, elev, azim, title, xlim=(-10, 168), ylim=(-50, 50), zlim=(-20, 45)):
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_zlim(*zlim)
    ax.set_box_aspect([xlim[1] - xlim[0], ylim[1] - ylim[0], zlim[1] - zlim[0]])
    ax.set_title(title, color="#f1f5f9", fontsize=11, fontweight="bold", pad=8)
    ax.set_facecolor("#111827")
    ax.xaxis.pane.fill = False
    ax.yaxis.pane.fill = False
    ax.zaxis.pane.fill = False
    ax.xaxis.pane.set_edgecolor("#1f2937")
    ax.yaxis.pane.set_edgecolor("#1f2937")
    ax.zaxis.pane.set_edgecolor("#1f2937")
    ax.tick_params(colors="#94a3b8", labelsize=7)
    ax.set_xlabel("X (mm)", color="#94a3b8", fontsize=8, labelpad=2)
    ax.set_ylabel("Y (mm)", color="#94a3b8", fontsize=8, labelpad=2)
    ax.set_zlabel("Z (mm)", color="#94a3b8", fontsize=8, labelpad=2)


def load_all():
    chassis = decimate_if_needed(trimesh.load(str(EXPORTS / "bottom_chassis_v4.stl"), force="mesh"), 4000)
    shell = decimate_if_needed(trimesh.load(str(EXPORTS / "body_shell_ref.stl"), force="mesh"), 3500)
    legacy = decimate_if_needed(trimesh.load(str(LEGACY_STL), force="mesh"), 3500)
    # Center legacy chassis Y around 0 (legacy was Y=[-15, 55] -> shift -20)
    legacy = legacy.copy()
    legacy.apply_translation([0.0, -20.0, 0.0])

    comps = {}
    for name in ("motor_370", "pinion_11", "spur_21", "rear_axle", "battery_18650", "converter_esc", "servo_mg90s", "wheels"):
        comps[name] = decimate_if_needed(trimesh.load(str(COMP_DIR / f"{name}.stl"), force="mesh"), 1200)
    return chassis, shell, legacy, comps


COMP_COLORS = {
    "chassis": "#64748b",
    "shell": "#f97316",
    "motor_370": "#ef4444",
    "pinion_11": "#eab308",
    "spur_21": "#f59e0b",
    "rear_axle": "#cbd5e1",
    "battery_18650": "#22c55e",
    "converter_esc": "#3b82f6",
    "servo_mg90s": "#a855f7",
    "wheels": "#334155",
}


def render_legacy_vs_redesign(legacy, chassis):
    fig = plt.figure(figsize=(14, 9), facecolor="#0b1120")
    fig.suptitle("RC Car Bottom Chassis: Legacy (v3 STL) vs. Redesigned Drop-Belly Tub (v4)",
                 color="#f8fafc", fontsize=14, fontweight="bold", y=0.97)

    views = [
        (221, legacy, "#94a3b8", 28, -55, "Legacy v3 — Isometric View\n(158.1 x 70.0 x 32.0 mm)"),
        (222, chassis, "#38bdf8", 28, -55, "Redesign v4 — Isometric View\n(158.1 x 72.0 x 26.0 mm, Drop-Belly Tub)"),
        (223, legacy, "#94a3b8", 88, -90, "Legacy v3 — Top Plan View"),
        (224, chassis, "#38bdf8", 88, -90, "Redesign v4 — Top Plan View\n(Dedicated Servo / 18650 / Converter / 370 Bays)"),
    ]
    for pos, mesh, col, el, az, title in views:
        ax = fig.add_subplot(pos, projection="3d")
        add_mesh(ax, mesh, col, alpha=1.0, edge_alpha=0.08)
        style_3d_ax(ax, el, az, title, zlim=(-30, 26))

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = RENDERS / "legacy_vs_redesign.png"
    fig.savefig(out, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved {out}")


def add_combined_meshes(ax, mesh_color_list, alpha=1.0, edge_alpha=0.05, light_dir=None):
    """Combine multiple meshes into a single Poly3DCollection for accurate cross-mesh z-sorting."""
    if light_dir is None:
        light_dir = np.array([0.4, -0.5, 0.77])
    light_dir = light_dir / np.linalg.norm(light_dir)

    all_tris = []
    all_colors = []
    for mesh, color in mesh_color_list:
        tris = mesh.triangles
        normals = mesh.face_normals
        shade = np.clip(np.dot(normals, light_dir), -1.0, 1.0)
        intensity = 0.48 + 0.52 * (0.5 * shade + 0.5)
        base = np.array(matplotlib.colors.to_rgb(color))
        fc = np.zeros((len(tris), 4))
        fc[:, :3] = np.clip(base[None, :] * intensity[:, None], 0.0, 1.0)
        fc[:, 3] = alpha
        all_tris.append(tris)
        all_colors.append(fc)

    tris_cat = np.concatenate(all_tris, axis=0)
    cols_cat = np.concatenate(all_colors, axis=0)
    ec = (0.08, 0.1, 0.14, edge_alpha) if edge_alpha > 0 else "none"
    coll = Poly3DCollection(tris_cat, facecolors=cols_cat, edgecolors=ec, linewidths=0.22)
    ax.add_collection3d(coll)


def render_shell_off(chassis, comps):
    fig = plt.figure(figsize=(15, 10), facecolor="#0b1120")
    fig.suptitle("Redesigned Bottom Chassis (v4) — Shell OFF (Full Component Packaging)",
                 color="#f8fafc", fontsize=14, fontweight="bold", y=0.97)

    opaque_list = [(chassis, COMP_COLORS["chassis"])] + [
        (m, COMP_COLORS[name]) for name, m in comps.items() if name != "wheels"
    ]
    angles = [
        (221, 26, -52, "Isometric Front-Left (Shell OFF)"),
        (222, 26, 132, "Isometric Rear-Right — Gear Train & 370 Motor"),
        (223, 88, -90, "Top Plan View — Bay Layout & Clearances"),
        (224, 4, -90, "Side Elevation — Low CG & 8.5 mm Ground Clearance"),
    ]
    for pos, el, az, title in angles:
        ax = fig.add_subplot(pos, projection="3d")
        add_combined_meshes(ax, opaque_list, alpha=1.0, edge_alpha=0.05)
        add_mesh(ax, comps["wheels"], COMP_COLORS["wheels"], alpha=0.35, edge_alpha=0.03)
        style_3d_ax(ax, el, az, title)

    legend_items = [
        Patch(facecolor=COMP_COLORS["chassis"], label="Bottom Chassis v4"),
        Patch(facecolor=COMP_COLORS["motor_370"], label="370 Brushed Motor"),
        Patch(facecolor=COMP_COLORS["spur_21"], label="Spur Gear Train (11T/21T)"),
        Patch(facecolor=COMP_COLORS["battery_18650"], label="18650 Battery"),
        Patch(facecolor=COMP_COLORS["converter_esc"], label="Converter / ESC Bay"),
        Patch(facecolor=COMP_COLORS["servo_mg90s"], label="MG90S Steering Servo"),
        Patch(facecolor=COMP_COLORS["wheels"], label="Wheels (42 mm ref)"),
    ]
    fig.legend(handles=legend_items, loc="lower center", ncol=4, frameon=True,
               facecolor="#1e293b", edgecolor="#334155", labelcolor="#f1f5f9", fontsize=9)
    plt.tight_layout(rect=[0, 0.06, 1, 0.94])
    out = RENDERS / "redesign_shell_off.png"
    fig.savefig(out, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved {out}")


def render_shell_on(chassis, shell, comps):
    fig = plt.figure(figsize=(15, 10), facecolor="#0b1120")
    fig.suptitle("Redesigned Bottom Chassis (v4) — Shell ON (Opaque & Translucent Clearance Views)",
                 color="#f8fafc", fontsize=14, fontweight="bold", y=0.97)

    angles = [
        (221, 24, -50, "Shell ON — Opaque Isometric", 0.92),
        (222, 24, -50, "Shell ON — Translucent X-Ray Fitment", 0.24),
        (223, 3, -90, "Shell ON — Side Clearance Cutaway (Zero Interference)", 0.22),
        (224, 24, 132, "Shell ON — Rear-Right Translucent (Motor & Gear Clearance)", 0.24),
    ]
    opaque_list = [(chassis, COMP_COLORS["chassis"])] + [
        (m, COMP_COLORS[name]) for name, m in comps.items() if name != "wheels"
    ]
    for pos, el, az, title, sh_alpha in angles:
        ax = fig.add_subplot(pos, projection="3d")
        add_combined_meshes(ax, opaque_list, alpha=1.0, edge_alpha=0.04)
        add_mesh(ax, comps["wheels"], COMP_COLORS["wheels"], alpha=0.60, edge_alpha=0.03)
        add_mesh(ax, shell, COMP_COLORS["shell"], alpha=sh_alpha, edge_alpha=0.08 if sh_alpha < 0.5 else 0.05)
        style_3d_ax(ax, el, az, title)

    legend_items = [
        Patch(facecolor=COMP_COLORS["shell"], label="Body Shell Envelope (Toggle On/Off)"),
        Patch(facecolor=COMP_COLORS["chassis"], label="Bottom Chassis v4"),
        Patch(facecolor=COMP_COLORS["motor_370"], label="370 Motor"),
        Patch(facecolor=COMP_COLORS["battery_18650"], label="18650 Battery"),
        Patch(facecolor=COMP_COLORS["converter_esc"], label="Converter / ESC"),
        Patch(facecolor=COMP_COLORS["servo_mg90s"], label="MG90S Servo"),
    ]
    fig.legend(handles=legend_items, loc="lower center", ncol=6, frameon=True,
               facecolor="#1e293b", edgecolor="#334155", labelcolor="#f1f5f9", fontsize=9)
    plt.tight_layout(rect=[0, 0.05, 1, 0.94])
    out = RENDERS / "redesign_shell_on.png"
    fig.savefig(out, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved {out}")


def render_clearance_section():
    """Annotated 2D side-elevation centerline packaging diagram."""
    fig, ax = plt.subplots(figsize=(14, 5.8), facecolor="#0b1120")
    ax.set_facecolor("#111827")

    # Ground line
    ax.axhline(-14.5, color="#475569", linestyle="--", linewidth=1.2, label="Ground (Z = -14.5 mm)")

    # Reference body shell roof & skirt profile
    sx = [-4, 8, 36, 60, 106, 134, 158, 162, 162, -4, -4]
    sz = [10, 17, 21.5, 36.5, 37.5, 27.5, 20, 14, -5, -5, 10]
    ax.plot(sx, sz, color="#f97316", linewidth=2.5, label="Body Shell Outer Envelope")
    ax.fill(sx, sz, color="#f97316", alpha=0.08)

    # Inner shell roof clearance line (-2 mm wall)
    sz_in = [z - 2.0 for z in [10, 17, 21.5, 36.5, 37.5, 27.5, 20, 14]]
    ax.plot(sx[:8], sz_in, color="#fb923c", linestyle=":", linewidth=1.2, label="Shell Inner Wall (-2 mm)")

    # Chassis drop-belly floor & rails
    ax.add_patch(Rectangle((0, -6.0), 158.1, 2.5, facecolor="#64748b", edgecolor="#cbd5e1", linewidth=1, label="Drop-Belly Floor (Z=-6.0..-3.5)"))
    ax.add_patch(Rectangle((43, -3.5), 65.0, 10.0, facecolor="#475569", alpha=0.35, edgecolor="#94a3b8", linestyle="--"))

    # Wheels (dashed circles)
    for wx, lbl in [(24.6, "Front Axle\nX=24.6"), (133.6, "Rear Axle\nX=133.6")]:
        ax.add_patch(Circle((wx, 6.5), 21.0, facecolor="none", edgecolor="#94a3b8", linestyle="-.", linewidth=1.3))
        ax.plot(wx, 6.5, "o", color="#e2e8f0", markersize=5)
        ax.text(wx, -18.2, lbl, color="#cbd5e1", ha="center", va="top", fontsize=8.5)

    # Components
    # MG90S Servo (lay-down)
    ax.add_patch(Rectangle((36.9, -3.0), 12.2, 16.2, facecolor="#a855f7", alpha=0.85, edgecolor="#f3e8ff"))
    ax.text(43.0, 5.1, "MG90S\nServo\n(Low)", color="white", ha="center", va="center", fontsize=8, fontweight="bold")

    # 18650 Battery
    ax.add_patch(Circle((63.5, 5.7), 9.2, facecolor="#22c55e", alpha=0.85, edgecolor="#dcfce7"))
    ax.text(63.5, 5.7, "18650\nCell", color="white", ha="center", va="center", fontsize=8, fontweight="bold")

    # Converter / ESC (flat, deck-level)
    ax.add_patch(Rectangle((77.5, -3.3), 21.0, 11.0, facecolor="#3b82f6", alpha=0.85, edgecolor="#dbeafe"))
    ax.text(88.0, 2.2, "Converter /\nESC\n(Flat Bay)", color="white", ha="center", va="center", fontsize=8, fontweight="bold")

    # 370 Motor
    ax.add_patch(Circle((115.6, 8.5), 12.2, facecolor="#ef4444", alpha=0.85, edgecolor="#fee2e2"))
    ax.text(115.6, 8.5, "370\nMotor", color="white", ha="center", va="center", fontsize=8.5, fontweight="bold")

    # Spur Gear 21 & Pinion 11
    ax.add_patch(Circle((133.6, 6.5), 12.4, facecolor="#f59e0b", alpha=0.55, edgecolor="#fef3c7", linewidth=1.2))
    ax.add_patch(Circle((115.6, 8.5), 6.53, facecolor="#eab308", alpha=0.75, edgecolor="#fef9c3", linewidth=1.0))
    ax.text(138.0, 19.8, "Spur 21\n(OD 24.8)", color="#fcd34d", ha="center", va="bottom", fontsize=7.5)

    # Clearance callout arrows
    ax.annotate("8.5 mm Ground\nClearance", xy=(10, -6.0), xytext=(10, -13.8),
                arrowprops=dict(arrowstyle="<->", color="#38bdf8", lw=1.3),
                color="#38bdf8", fontsize=8, ha="center")
    ax.annotate("20+ mm Roof\nClearance", xy=(63.5, 34.5), xytext=(63.5, 16.0),
                arrowprops=dict(arrowstyle="<->", color="#4ade80", lw=1.3),
                color="#4ade80", fontsize=8, ha="center")
    ax.annotate("27+ mm Over\nConverter", xy=(88.0, 35.0), xytext=(88.0, 9.0),
                arrowprops=dict(arrowstyle="<->", color="#60a5fa", lw=1.3),
                color="#60a5fa", fontsize=8, ha="center")
    ax.annotate("", xy=(24.6, -24.5), xytext=(133.6, -24.5),
                arrowprops=dict(arrowstyle="<->", color="#f8fafc", lw=1.2))
    ax.text((24.6 + 133.6) / 2.0, -23.0, "Wheelbase = 109.0 mm (Preserved)",
            color="#f8fafc", fontsize=8.5, ha="center", va="bottom", fontweight="bold")

    ax.set_xlim(-12, 172)
    ax.set_ylim(-28, 44)
    ax.set_aspect("equal")
    ax.set_xlabel("Longitudinal Position X (mm)  [0 = Front Bumper, 158.1 = Rear Bumper]", color="#cbd5e1", fontsize=10)
    ax.set_ylabel("Vertical Position Z (mm)", color="#cbd5e1", fontsize=10)
    ax.set_title("Side-Elevation Centerline Packaging & Shell Clearance Verification (v4)",
                 color="#f8fafc", fontsize=13, fontweight="bold", pad=10)
    ax.tick_params(colors="#94a3b8")
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.grid(True, color="#1e293b", linewidth=0.6)
    ax.legend(loc="upper right", facecolor="#1e293b", edgecolor="#334155", labelcolor="#f1f5f9", fontsize=8.5)

    plt.tight_layout()
    out = RENDERS / "packaging_clearance_section.png"
    fig.savefig(out, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved {out}")


def main():
    chassis, shell, legacy, comps = load_all()
    render_legacy_vs_redesign(legacy, chassis)
    render_shell_off(chassis, comps)
    render_shell_on(chassis, shell, comps)
    render_clearance_section()


if __name__ == "__main__":
    main()
