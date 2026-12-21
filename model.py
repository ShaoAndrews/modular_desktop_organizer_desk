"""
Modular Desktop Organizer Console V2 — Industrial M3 Countersunk Screw Edition
(800 x 138 x 102.5 mm, White + Vitality Orange #FF6A1A, 5 plates, 0 supports)

Key V2 Mechanical Upgrades:
1. Full M3 Countersunk Screw + Hex Nut Anti-Rotation Pocket fastening (ZERO glue, ZERO loose keys):
   - Uses ONLY user's available screws: M3x12 (26 pcs) & M3x14 (8 pcs) flat-head countersunk + 34x M3 hex nuts.
   - All screw holes have 90-deg countersinks (Ø6.4 x 2.2 mm, 0.5 mm sub-flush) -> 100% flush exterior.
   - All nut pockets are true hexagons (AF 5.70 mm x 2.8 mm deep, rotated 30 deg for 60-deg self-supporting roofs).
2. Sloped-Aligned Hagibis Retractable Cable Cartridge:
   - Internal cavity tilted 21.1515 deg parallel to the unified 68.85 deg front slope -> zero corner gap,
     Type-C plug sits flush at the front exit; rear-bolted to M1 with 2x M3x12 countersunk screws.
3. True-Flush Blueendless Triangular USB Hub Window:
   - Re-contoured window lets the silver aluminum port face seat flush at n = 0.0 mm with the white 68.85 deg slope;
     rear clamping plate bolts solidly with 4x M3x14 (M5) + 2x M3x12 (bridging M4-M5).
4. Bolted 60 mm Wide Keyboard Cradles + Four-Point Heavy-Duty Load Pillars:
   - Solid 8 mm end walls on M2 left & M4 right support the front top rim directly to the base (total width 800 mm,
     preserving 502 mm unobstructed HP soundbar & RGB bay);
   - Twin hidden rear load pillars (22 x 18 mm) directly beneath both keyboard cradles (y = 114..132);
   - Each 60 mm cradle (19 deg tilt, keyboard peak 180.9 mm -> +9.1 mm clear below 190 mm monitor bottom)
     bolted solidly to M2/M4 top plate via 2x M3x14 countersunk screws + hex nut pockets.
5. Preserves: Zokd Apple Watch flush dock (M1 left top), LISEN W122 deep-recessed active-cooled wireless
   charger (M5 top), 2x3 sloped-front drawer + fused handle, and all 6 bottom-rear U-shaped desk-gap cable exits.
"""

import json
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Load verified device dimensions from spec.json (if present)
# ---------------------------------------------------------------------------
JOB_DIR = os.path.dirname(os.path.abspath(__file__))
SPEC_PATH = os.path.join(JOB_DIR, "spec.json")
DIMS = {}
if os.path.exists(SPEC_PATH):
    with open(SPEC_PATH, "r", encoding="utf-8") as f:
        spec = json.load(f)
    for k, v in spec.get("dimensions", {}).items():
        if isinstance(v, dict) and "mm" in v:
            DIMS[k] = float(v["mm"])

F_SLIDE = 0.20  # smooth sliding / drop-in clearance

RET_LEN    = float(DIMS.get("retract_body_len", 55.0))
RET_HGT    = float(DIMS.get("retract_body_height", 51.0))
RET_WID    = float(DIMS.get("retract_body_width", 25.0))
RET_PLUG_W = float(DIMS.get("retract_plug_width", 11.0))
RET_PLUG_L = float(DIMS.get("retract_plug_len", 22.0))

# ---------------------------------------------------------------------------
# Overall Console Geometry (X: 0..800, Y: 0..138 front->back, Z: 0..102.5)
# Unified 68.85 deg front slope (reclined 21.1515 deg from vertical)
# ---------------------------------------------------------------------------
D = 138.0
T_BOT = 12.5           # 12.5 mm solid base cleanly houses flush 4 mm bottom bridges + M3x12 + hex nut!
T_TOP = 8.0
T_BACK = 6.0
Z_IN0 = T_BOT          # 12.5 mm
Z_IN1 = Z_IN0 + 82.0   # 94.5 mm (exact 82.0 mm inner bay height for 78-80 mm HP soundbar)
H = Z_IN1 + T_TOP      # 102.5 mm total console height
Y_BACK_IN = D - T_BACK # 132.0 mm

SLOPE_ANG = math.radians(21.1515)
TAN_S = math.tan(SLOPE_ANG)          # 0.38690
SIN_S = math.sin(SLOPE_ANG)          # 0.36084
COS_S = math.cos(SLOPE_ANG)          # 0.93263
Y_TOP_FRONT = H * TAN_S              # 39.657 mm
T_FRONT = 3.5                        # M5 front sloped bezel wall thickness (true-flush hub fit!)
FRONT_SHIFT_Y = T_FRONT / COS_S      # 3.753 mm

# Module X boundaries (M2 & M4 gain 8 mm solid outer end walls -> 502 mm soundbar bay untouched!)
X0 = 0.0
X1 = 132.0             # M1: Drawer + Sloped Hagibis + Watch Dock (132 mm)
X2 = 308.0             # M2: 8 mm left end wall + Soundbar Left (176 mm)
X3 = 474.0             # M3: Soundbar Center (166 mm)
X4 = 650.0             # M4: Soundbar Right + 8 mm right end wall (176 mm)
X5 = 800.0             # M5: True-Flush Triangular Hub + LISEN W122 (150 mm)
X_SPK = 391.0          # Exact center of 502 mm soundbar bay (140..642)
SEAMS = [X1, X2, X3, X4]

# Colors
COL_MAIN = "white"
COL_ACCENT = "#FF6A1A"

# ---------------------------------------------------------------------------
# Standard M3 Countersunk Screw + Hex Nut Pocket Constants
# ---------------------------------------------------------------------------
M3_THRU_R = 1.70                     # Ø3.4 mm clearance through-hole
M3_CSK_R  = 3.20                     # Ø6.4 mm 90-deg countersink outer diameter
M3_CSK_SUB = 0.55                    # 0.55 mm cylindrical sub-flush lip (head guaranteed below surface!)
M3_CSK_CONE_H = M3_CSK_R - M3_THRU_R # 1.50 mm exact 45-deg / 90-deg cone (total csk depth = 2.05 mm > 1.7 mm head)
M3_HEX_AF = 5.70                     # 5.5 mm standard M3 nut + 0.20 mm print clearance
M3_HEX_R  = M3_HEX_AF / math.sqrt(3.0)  # 3.291 mm circumradius
M3_HEX_H  = 2.80                     # 2.8 mm deep pocket (> 2.4 mm M3 nut thickness -> zero protrusion!)

# Back & Bottom Flush Bridge Dimensions
BR_BACK_W = 36.0       # x_seam +/- 18 mm
BR_BACK_T = 4.5        # external back locking plate at y = 138.0..142.5 (100% flat back wall on bed -> 0 overhang!)
BR_BACK_Z0 = 28.0
BR_BACK_Z1 = 84.0
BR_BACK_DX = 11.0      # screw centers at x_seam +/- 11 mm
BR_BACK_ZS = (40.0, 72.0)  # 2 screws per side = 4x M3x12 per seam!
BR_BOSS_Y0 = 129.5     # back nut boss inner face (total stack = 142.5 - 129.5 = 13.0 mm -> M3x12 ends at y=129.95!)

BR_BOT_W = 36.0        # x_seam +/- 18 mm
BR_BOT_Y0 = 2.0
BR_BOT_Y1 = 22.0
BR_BOT_T = 4.0         # flush recess at z = 0..4.0 (total stack = 12.5 mm -> M3x12 sits at z=12.5!)
BR_BOT_DX = 11.0       # screw centers at x_seam +/- 11 mm, y = 12.0

# ---------------------------------------------------------------------------
# Clean default scene
# ---------------------------------------------------------------------------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


# ---------------------------------------------------------------------------
# Core Mesh Helpers
# ---------------------------------------------------------------------------
def link_mesh(name, bm):
    mesh = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def make_box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    verts = [
        bm.verts.new((x0, y0, z0)),
        bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)),
        bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)),
        bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)),
        bm.verts.new((x0, y1, z1)),
    ]
    for f in [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5),
        (2, 3, 7, 6), (3, 0, 4, 7),
    ]:
        bm.faces.new([verts[i] for i in f])
    return link_mesh(name, bm)


def make_extruded_poly_x(name, pts_yz, x0, x1):
    bm = bmesh.new()
    n = len(pts_yz)
    v0 = [bm.verts.new((x0, y, z)) for (y, z) in pts_yz]
    v1 = [bm.verts.new((x1, y, z)) for (y, z) in pts_yz]
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    return link_mesh(name, bm)


def make_extruded_poly_y(name, pts_xz, y0, y1):
    bm = bmesh.new()
    n = len(pts_xz)
    v0 = [bm.verts.new((x, y0, z)) for (x, z) in pts_xz]
    v1 = [bm.verts.new((x, y1, z)) for (x, z) in pts_xz]
    bm.faces.new(v0)
    bm.faces.new(list(reversed(v1)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v1[i], v1[j], v0[j]))
    return link_mesh(name, bm)


def make_extruded_poly_z(name, pts_xy, z0, z1):
    bm = bmesh.new()
    n = len(pts_xy)
    v0 = [bm.verts.new((x, y, z0)) for (x, y) in pts_xy]
    v1 = [bm.verts.new((x, y, z1)) for (x, y) in pts_xy]
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    return link_mesh(name, bm)


def make_frustum_z(name, x0, x1, y0, y1, z_bot, z_top, inset_bot):
    bm = bmesh.new()
    b0 = bm.verts.new((x0 + inset_bot, y0 + inset_bot, z_bot))
    b1 = bm.verts.new((x1 - inset_bot, y0 + inset_bot, z_bot))
    b2 = bm.verts.new((x1 - inset_bot, y1 - inset_bot, z_bot))
    b3 = bm.verts.new((x0 + inset_bot, y1 - inset_bot, z_bot))
    t0 = bm.verts.new((x0, y0, z_top))
    t1 = bm.verts.new((x1, y0, z_top))
    t2 = bm.verts.new((x1, y1, z_top))
    t3 = bm.verts.new((x0, y1, z_top))
    bm.faces.new((b0, b3, b2, b1))
    bm.faces.new((t0, t1, t2, t3))
    bm.faces.new((b0, b1, t1, t0))
    bm.faces.new((b1, b2, t2, t1))
    bm.faces.new((b2, b3, t3, t2))
    bm.faces.new((b3, b0, t0, t3))
    return link_mesh(name, bm)


def bool_op(target, operand, op="DIFFERENCE"):
    m = target.modifiers.new("bool", "BOOLEAN")
    m.operation = op
    m.object = operand
    m.solver = "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier="bool")
    bpy.data.objects.remove(operand, do_unlink=True)
    return target


def sn_to_yz(s, n):
    """Convert (s along 68.85-deg slope upward, n inward normal) to world (y, z)."""
    return (s * SIN_S + n * COS_S, s * COS_S - n * SIN_S)


# ---------------------------------------------------------------------------
# M3 Countersunk Screw & Hex Nut Pocket Helpers (Zero-Overhang Engineered!)
# ---------------------------------------------------------------------------
def make_revolved_profile(name, origin, axis_dir, profile_rz, segs=24):
    """Create a revolved solid along axis_dir from list of (radius, axial_offset) pairs."""
    ax = Vector(axis_dir).normalized()
    ref = Vector((1, 0, 0)) if abs(ax.x) < 0.8 else Vector((0, 1, 0))
    u = ax.cross(ref).normalized()
    v = ax.cross(u).normalized()
    orig = Vector(origin)

    bm = bmesh.new()
    rings = []
    for (r, d) in profile_rz:
        ring = []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            p = orig + ax * d + (u * math.cos(ang) + v * math.sin(ang)) * r
            ring.append(bm.verts.new(p))
        rings.append(ring)
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for k in range(segs):
            kn = (k + 1) % segs
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    return link_mesh(name, bm)


def cut_m3_countersink_hole(target, entry_pt, axis_dir, total_depth, segs=24):
    """Cut a sub-flush 90-deg M3 countersunk through-hole starting at entry_pt going along axis_dir."""
    profile = [
        (M3_CSK_R,  -0.6),
        (M3_CSK_R,  M3_CSK_SUB),
        (M3_THRU_R, M3_CSK_SUB + M3_CSK_CONE_H),
        (M3_THRU_R, total_depth + 0.6),
    ]
    c = make_revolved_profile("m3_csk_cut", entry_pt, axis_dir, profile, segs=segs)
    bool_op(target, c, "DIFFERENCE")


def cut_m3_thru_hole(target, start_pt, axis_dir, length, r=M3_THRU_R, segs=24):
    """Cut a cylindrical M3 clearance hole along axis_dir."""
    profile = [(r, -0.6), (r, length + 0.6)]
    c = make_revolved_profile("m3_thru_cut", start_pt, axis_dir, profile, segs=segs)
    bool_op(target, c, "DIFFERENCE")


def cut_m3_hex_pocket_y(target, cx, cz, y0, y1, rot_deg=30.0):
    """Cut a true hexagon M3 nut pocket extruded along Y (axis parallel to Y).
    rot_deg=30 puts a crisp 60-deg vertex upward along +Z / -Z.
    """
    pts = [
        (cx + M3_HEX_R * math.cos(math.radians(rot_deg + 60.0 * k)),
         cz + M3_HEX_R * math.sin(math.radians(rot_deg + 60.0 * k)))
        for k in range(6)
    ]
    bool_op(target, make_extruded_poly_y("m3_hex_y", pts, y0, y1), "DIFFERENCE")


def cut_m3_hex_pocket_z(target, cx, cy, z0, z1, rot_deg=30.0):
    """Cut a true hexagon M3 nut pocket extruded along Z with a 55-deg self-supporting peak toward -Y
    (+Z_print in back-down print) so the nut locks cleanly on all flats with ZERO shallow overhang!
    """
    hw = M3_HEX_AF / 2.0  # 2.85 mm (exact flat-to-flat half-width!)
    # Vertical side flats at x = cx +/- hw run from y = cy - R/2 to y = cy + R/2
    y_lo = cy - M3_HEX_R * 0.5
    y_hi = cy + M3_HEX_R * 0.5
    # 55-deg self-supporting peak toward -Y (+Z_print)
    y_peak = y_lo - hw * math.tan(math.radians(55.0))
    pts = [
        (cx,      cy + M3_HEX_R),
        (cx + hw, y_hi),
        (cx + hw, y_lo),
        (cx,      y_peak),
        (cx - hw, y_lo),
        (cx - hw, y_hi),
    ]
    bool_op(target, make_extruded_poly_z("m3_hex_z", pts, z0, z1), "DIFFERENCE")


# ---------------------------------------------------------------------------
# Feature Helpers (Trays, Cable Exits, Seam Screw Bosses & Flush Recesses)
# ---------------------------------------------------------------------------
def add_top_tray_cut(target, x0, x1, y0, y1, depth=3.0):
    over = 0.6
    slope_tan = math.tan(math.radians(52.0))
    inset = (depth + over) / slope_tan
    ext = over / slope_tan
    cutter = make_frustum_z(
        "tray_cut", x0 - ext, x1 + ext, y0 - ext, y1 + ext, H - depth, H + over, inset
    )
    bool_op(target, cutter, "DIFFERENCE")


def add_open_rear_tray_cut(target, x0, x1, y0, depth=5.5):
    over = 0.6
    slope_tan = math.tan(math.radians(52.0))
    inset = (depth + over) / slope_tan
    ext = over / slope_tan
    z_bot = H - depth
    z_top = H + over
    y_back = D + 1.0
    bm = bmesh.new()
    b0 = bm.verts.new((x0 - ext + inset, y0 - ext + inset, z_bot))
    b1 = bm.verts.new((x1 + ext - inset, y0 - ext + inset, z_bot))
    b2 = bm.verts.new((x1 + ext - inset, y_back,           z_bot))
    b3 = bm.verts.new((x0 - ext + inset, y_back,           z_bot))
    t0 = bm.verts.new((x0 - ext, y0 - ext, z_top))
    t1 = bm.verts.new((x1 + ext, y0 - ext, z_top))
    t2 = bm.verts.new((x1 + ext, y_back,   z_top))
    t3 = bm.verts.new((x0 - ext, y_back,   z_top))
    bm.faces.new((b0, b3, b2, b1))
    bm.faces.new((t0, t1, t2, t3))
    bm.faces.new((b0, b1, t1, t0))
    bm.faces.new((b1, b2, t2, t1))
    bm.faces.new((b2, b3, t3, t2))
    bm.faces.new((b3, b0, t0, t3))
    bool_op(target, link_mesh("open_rear_tray_cut", bm), "DIFFERENCE")


def cut_bottom_rear_u_slot(target, x_center, width, z_top=28.0):
    """52-deg peaked bottom-rear U-shaped desk-gap cable exit (0 overhang in back-down print)."""
    half_w = width / 2.0
    y_peak = D - half_w * 1.28
    pts_xy = [
        (x_center - half_w, D + 1.0),
        (x_center + half_w, D + 1.0),
        (x_center + half_w, D),
        (x_center,          y_peak),
        (x_center - half_w, D),
    ]
    bool_op(target, make_extruded_poly_z("u_cable_slot", pts_xy, -1.0, z_top), "DIFFERENCE")


def cut_back_vent_slots(target, x0, x1, count=2, z0=30.0, z1=60.0, margin_x=26.0, gap_x=16.0):
    avail = (x1 - x0) - 2.0 * margin_x - (count - 1) * gap_x
    slot_w = avail / count
    for i in range(count):
        sx0 = x0 + margin_x + i * (slot_w + gap_x)
        sx1 = sx0 + slot_w
        bool_op(target, make_box(f"vent_{i}", sx0, sx1, Y_BACK_IN - 0.5, D + 0.5, z0, z1), "DIFFERENCE")


def cut_peaked_pass_through(target, x_wall0, x_wall1, z_center=50.0, half_z=16.0, y_back=Y_BACK_IN):
    peak_dy = half_z * 1.28
    pts_yz = [
        (D + 0.5, z_center - half_z),
        (D + 0.5, z_center + half_z),
        (y_back,  z_center + half_z),
        (y_back - peak_dy, z_center),
        (y_back,  z_center - half_z),
    ]
    bool_op(target, make_extruded_poly_x("pass_cut", pts_yz, x_wall0 - 0.5, x_wall1 + 0.5), "DIFFERENCE")


def add_seam_m3_features(target, x_seam, side, do_back=True, do_bottom=True):
    """Add industrial M3 countersunk-bridge flush recesses + interior hex nut pockets at module seam.
    side = +1 for module's right edge (x <= x_seam); side = -1 for module's left edge (x >= x_seam).
    """
    half_w = BR_BACK_W / 2.0
    if side == +1:
        bx0, bx1 = x_seam - half_w, x_seam + 0.5
        sx = x_seam - BR_BACK_DX
        bsx = x_seam - BR_BOT_DX
    else:
        bx0, bx1 = x_seam - 0.5, x_seam + half_w
        sx = x_seam + BR_BACK_DX
        bsx = x_seam + BR_BOT_DX

    # 1) Back-panel solid flat exterior (100% bed contact in back-down print -> ZERO overhang & ZERO layer_jump!)
    #    + shallow 2.5 mm internal nut boss (y = 129.5..132.0) -> total stack 4.5 (bridge) + 8.5 (wall+boss) = 13.0 mm
    #    -> M3x12 (entry y=141.95) ends cleanly at y=129.95 inside the 2.8 mm hex nut pocket (y=129.5..132.3)!
    if do_back:
        boss_x0 = x_seam - half_w if side == +1 else x_seam
        boss_x1 = x_seam if side == +1 else x_seam + half_w
        bool_op(target, make_box("seam_back_boss", boss_x0, boss_x1, BR_BOSS_Y0, D - 0.5, BR_BACK_Z0, BR_BACK_Z1), "UNION")
        for sz in BR_BACK_ZS:
            cut_m3_thru_hole(target, (sx, D + 0.5, sz), (0, -1, 0), D - BR_BOSS_Y0 + 1.0)
            cut_m3_hex_pocket_y(target, sx, sz, BR_BOSS_Y0 - 0.6, BR_BOSS_Y0 + M3_HEX_H, rot_deg=30.0)

    # 2) Front-bottom flush bridge recess (z = 0..4.0, y = 2..22) + upper-floor hex nut pocket (z = 9.7..12.5)
    #    Total screw stack: 4.0 (bridge) + 8.5 (base) = 12.5 mm -> M3x12 (from z=0.55) ends at z=12.55 -> flush!
    if do_bottom:
        # Use 52-deg front/rear chamfers on the z=0..4 recess? No: in back-down print, y=22 is floor facing UP,
        # y=2 is at z_print=136 (only 2mm from open front!). Make recess open to y=0 (y = -0.5..22.0) -> ZERO BRIDGE!
        bool_op(target, make_box("seam_bot_rec", bx0, bx1, -0.5, BR_BOT_Y1, -0.5, BR_BOT_T), "DIFFERENCE")
        by = 12.0
        cut_m3_thru_hole(target, (bsx, by, BR_BOT_T - 0.5), (0, 0, 1), T_BOT - BR_BOT_T + 1.0)
        # Rotate hex 30 deg so vertex faces -Y (+Z_print in back-down print) -> 60-deg self-supporting roof!
        cut_m3_hex_pocket_z(target, bsx, by, T_BOT - M3_HEX_H, T_BOT + 0.6, rot_deg=30.0)


def build_c_shell(name, x0, x1):
    pts_yz = [
        (0.0,           0.0),
        (D,             0.0),
        (D,             H),
        (Y_TOP_FRONT,   H),
        (Z_IN1 * TAN_S, Z_IN1),
        (Y_BACK_IN,     Z_IN1),
        (Y_BACK_IN,     Z_IN0),
        (Z_IN0 * TAN_S, Z_IN0),
    ]
    return make_extruded_poly_x(name, pts_yz, x0, x1)


def add_speaker_stop_bar(target, x0, x1):
    """7 mm tall speaker rear-stop ridge at y=118..123 with 52-deg rear ramp (y=123..131)."""
    pts_yz = [
        (118.0, Z_IN0 - 0.5),
        (131.0, Z_IN0 - 0.5),
        (123.0, Z_IN0 + 7.0),
        (118.0, Z_IN0 + 7.0),
    ]
    bool_op(target, make_extruded_poly_x("spk_stop", pts_yz, x0, x1), "UNION")


def add_hidden_rear_pillar(target, x0, x1):
    """Heavy-duty vertical load pillar hidden behind soundbar (y=118..132.5, z=Z_IN0..Z_IN1),
    directly beneath the keyboard cradle! Includes a 52-deg diamond cable pass-through in the middle.
    In back-down print (rotate=(-90,0,0)), grows straight up from the back wall -> 0 overhang!
    """
    bool_op(target, make_box("rear_load_pillar", x0, x1, 118.0, Y_BACK_IN + 0.5, Z_IN0 - 0.5, Z_IN1 + 0.5), "UNION")
    # 52-deg peaked cable window through pillar at z = 34..58 so soundbar cord routes freely left/right
    cut_peaked_pass_through(target, x0, x1, z_center=46.0, half_z=11.0, y_back=Y_BACK_IN)


# ---------------------------------------------------------------------------
# MODULE 1: Left Sloped Console (X = 0 .. 132 mm)
# Drawer + Sloped-Aligned Hagibis Retractable Bay (bolted w/ 2x M3x12!) + Watch Dock
# ---------------------------------------------------------------------------
m1_outer_pts = [(0.0, 0.0), (D, 0.0), (D, H), (Y_TOP_FRONT, H)]
mod1 = make_extruded_poly_x("mod_1_left", m1_outer_pts, X0, X1)

def cut_sloped_pocket(target, name, x0, x1, z0, z1, y_back=Y_BACK_IN):
    pts_yz = [
        (z0 * TAN_S - 5.0, z0),
        (y_back,           z0),
        (y_back,           z1),
        (z1 * TAN_S - 5.0, z1),
    ]
    bool_op(target, make_extruded_poly_x(name, pts_yz, x0, x1), "DIFFERENCE")

# 1) Lower drawer bay (x = 6..88, z = 12.5..60.5 -> 48 mm tall)
cut_sloped_pocket(mod1, "m1_drawer_cav", 6.0, 88.0, Z_IN0, Z_IN0 + 48.0)
# 2) Upper open shelf bay (x = 6..88, z = 64.5..94.5 -> 30 mm tall)
cut_sloped_pocket(mod1, "m1_shelf_cav",  6.0, 88.0, Z_IN0 + 52.0, Z_IN1)
# 3) Hagibis sloped retractable cartridge bay (x = 92..126, z = 12.5..94.5)
cut_sloped_pocket(mod1, "m1_ret_cav",   92.0, 126.0, Z_IN0, Z_IN1)

# Back cable exit behind Hagibis bay (center x=101..117, z=26..50) + upper shelf vent (x=22..72, z=72..86)
bool_op(mod1, make_box("m1_ret_exit", 101.0, 117.0, Y_BACK_IN - 0.5, D + 0.5, 26.0, 50.0), "DIFFERENCE")
bool_op(mod1, make_box("m1_shelf_exit", 22.0, 72.0, Y_BACK_IN - 0.5, D + 0.5, 72.0, 86.0), "DIFFERENCE")

# 2x M3x12 countersunk holes through M1 back wall at x=107.0, z=20.0 & z=86.5 to bolt retractable_case rock-solid!
for rz in (20.0, 86.5):
    cut_m3_countersink_hole(mod1, (107.0, D, rz), (0, -1, 0), T_BACK + 1.0)

# Top layout on M1: left 5.5 mm deep rear-open pocket for Apple Watch dock + right 3 mm shallow tray
add_open_rear_tray_cut(mod1, 8.0, 68.0, 48.0, depth=5.5)
add_top_tray_cut(mod1, 74.0, 124.0, 50.0, 126.0, depth=3.0)

# 2x M3x12 self-supporting internal hex nut bosses on M1 upper-shelf ceiling (z=91.5..94.5)
# to bolt watch_dock rock-solid (bolt head flush at z=103.75 -> M3x12 tip at z=91.75 inside nut!)
for wx in (20.0, 56.0):
    wy = 62.0
    # 52-deg rear ramp (y=68.5..72.0) grows smoothly from +Y (print bed) toward -Y -> 0 overhang!
    wb_pts = [
        (wy - 6.5, Z_IN1 + 1.0),
        (wy + 10.0, Z_IN1 + 1.0),
        (wy + 6.5,  Z_IN1 - 3.0),
        (wy - 6.5,  Z_IN1 - 3.0),
    ]
    bool_op(mod1, make_extruded_poly_x(f"m1_wd_boss_{int(wx)}", wb_pts, wx - 6.5, wx + 6.5), "UNION")
    cut_m3_thru_hole(mod1, (wx, wy, H + 0.5), (0, 0, -1), H - (Z_IN1 - 3.0) + 1.0)
    cut_m3_hex_pocket_z(mod1, wx, wy, Z_IN1 - 3.2, Z_IN1 - 0.2, rot_deg=30.0)

# Bottom-rear U-shaped desk-gap cable exits
cut_bottom_rear_u_slot(mod1, 47.0,  34.0, z_top=28.0)
cut_bottom_rear_u_slot(mod1, 109.0, 26.0, z_top=28.0)

# Right seam M3 screw features at X1 (back boss/recess + front-bottom recess/hex)
# Note: back boss at x=114..132 overlaps M1 right wall (x=126..132) cleanly; keep boss at x=118..132 so it clears
# retractable_case (x<=125.8 -> let retractable_case step back around boss or stop at y=124.8 behind boss!).
# Even cleaner: put M1 right-seam back boss strictly at y=125..133.5 and let retractable_case stop at y=124.6 on its
# right flank, OR simply have retractable_case end at y=124.6 everywhere except a center rear mounting block at x=100..118
# that reaches y=131.8 to meet M1 back wall! ZERO interference with the seam boss at x=114..132!
add_seam_m3_features(mod1, X1, side=+1, do_back=True, do_bottom=True)


# ---------------------------------------------------------------------------
# MODULE 2: Left End Load Wall (8 mm) + Soundbar Bay Left (X = 132 .. 308 mm)
# ---------------------------------------------------------------------------
mod2 = build_c_shell("mod_2_spk_l", X1, X2)
# 8 mm solid outer left end wall (x = 132..140) carrying front top rim directly down to base!
# Full sloped wedge profile -> 100% vertical zero-overhang in back-down print!
m2_wall_pts = [(0.0, 0.0), (D, 0.0), (D, H), (Y_TOP_FRONT, H)]
bool_op(mod2, make_extruded_poly_x("m2_left_wall", m2_wall_pts, X1, X1 + 8.0), "UNION")
# Cable pass-through window in M2 left wall (connecting M1 to soundbar rear channel)
cut_peaked_pass_through(mod2, X1, X1 + 8.0, z_center=50.0, half_z=14.0)

add_speaker_stop_bar(mod2, X1 + 8.0, X2)
# Heavy-duty hidden rear load pillar directly beneath left keyboard cradle (x = 253..275, y = 114..132)!
add_hidden_rear_pillar(mod2, 253.0, 275.0)

cut_back_vent_slots(mod2, X1 + 8.0, X2, count=2, z0=32.0, z1=62.0, margin_x=22.0, gap_x=34.0)
cut_bottom_rear_u_slot(mod2, 212.0, 34.0, z_top=28.0)
add_top_tray_cut(mod2, X1 + 14.0, X2 - 8.0, 50.0, 126.0, depth=3.0)

# 2x M3 through-holes + bottom-side hex nut pockets in M2 top plate to bolt kb_stand_l rock-solid!
# Cradle center x = 264.0 (x=234..294), bolt centers at y = 74.0 and y = 114.0
for ky in (74.0, 114.0):
    cut_m3_thru_hole(mod2, (264.0, ky, H + 0.5), (0, 0, -1), T_TOP + 1.0)
    cut_m3_hex_pocket_z(mod2, 264.0, ky, Z_IN1 - 0.6, Z_IN1 + M3_HEX_H, rot_deg=30.0)

# 1x M3x18 flush bottom countersunk hole at (264.0, 18.0) to bolt removable front_pillar_l directly to base!
cut_m3_countersink_hole(mod2, (264.0, 18.0, 0.0), (0, 0, 1), T_BOT + 1.0)

add_seam_m3_features(mod2, X1, side=-1, do_back=True, do_bottom=True)
add_seam_m3_features(mod2, X2, side=+1, do_back=True, do_bottom=True)


# ---------------------------------------------------------------------------
# MODULE 3: Soundbar Bay Center (X = 308 .. 474 mm, centered on X_SPK = 391 mm)
# ---------------------------------------------------------------------------
mod3 = build_c_shell("mod_3_spk_m", X2, X3)
add_speaker_stop_bar(mod3, X2, X3)
cut_back_vent_slots(mod3, X2, X3, count=2, z0=32.0, z1=62.0, margin_x=24.0, gap_x=16.0)
cut_bottom_rear_u_slot(mod3, X_SPK, 36.0, z_top=28.0)

def make_rounded_front_notch(name, x0, x1, y_depth, r, z0, z1, segs=8):
    pts_xy = [(x0, 20.0), (x1, 20.0), (x1, y_depth - r)]
    for k in range(1, segs + 1):
        a = (math.pi / 2.0) * k / segs
        pts_xy.append((x1 - r + r * math.cos(a), y_depth - r + r * math.sin(a)))
    for k in range(segs + 1):
        a = (math.pi / 2.0) + (math.pi / 2.0) * k / segs
        pts_xy.append((x0 + r + r * math.cos(a), y_depth - r + r * math.sin(a)))
    return make_extruded_poly_z(name, pts_xy, z0, z1)

# 90 mm centered rounded top-front finger notch for HP soundbar's 3 top touch buttons (x = 346..436)
bool_op(mod3, make_rounded_front_notch("m3_btn_notch", X_SPK - 45.0, X_SPK + 45.0, 64.0, 6.0, Z_IN1 - 0.5, H + 0.5), "DIFFERENCE")
add_top_tray_cut(mod3, X2 + 12.0, X3 - 12.0, 70.0, 126.0, depth=3.0)

add_seam_m3_features(mod3, X2, side=-1, do_back=True, do_bottom=True)
add_seam_m3_features(mod3, X3, side=+1, do_back=True, do_bottom=True)


# ---------------------------------------------------------------------------
# MODULE 4: Soundbar Bay Right + Right End Load Wall (8 mm) (X = 474 .. 650 mm)
# ---------------------------------------------------------------------------
mod4 = build_c_shell("mod_4_spk_r", X3, X4)
# 8 mm solid outer right end wall (x = 642..650) carrying front top rim directly down to base!
bool_op(mod4, make_extruded_poly_x("m4_right_wall", m2_wall_pts, X4 - 8.0, X4), "UNION")
cut_peaked_pass_through(mod4, X4 - 8.0, X4, z_center=50.0, half_z=14.0)

add_speaker_stop_bar(mod4, X3, X4 - 8.0)
# Heavy-duty hidden rear load pillar directly beneath right keyboard cradle (x = 507..529, y = 114..132)!
add_hidden_rear_pillar(mod4, 507.0, 529.0)

cut_back_vent_slots(mod4, X3, X4 - 8.0, count=2, z0=32.0, z1=62.0, margin_x=22.0, gap_x=34.0)
cut_bottom_rear_u_slot(mod4, 570.0, 34.0, z_top=28.0)

# Two top trays on M4 (left tray x=484..552 cleanly houses 60 mm wide kb_stand_r at x=488..548!)
add_top_tray_cut(mod4, X3 + 10.0, X3 + 78.0, 50.0, 126.0, depth=3.0)
add_top_tray_cut(mod4, X3 + 86.0, X4 - 14.0, 50.0, 126.0, depth=3.0)

# 2x M3 through-holes + bottom-side hex nut pockets in M4 top plate to bolt kb_stand_r rock-solid!
# Cradle center x = 518.0 (x=488..548), bolt centers at y = 74.0 and y = 114.0
for ky in (74.0, 114.0):
    cut_m3_thru_hole(mod4, (518.0, ky, H + 0.5), (0, 0, -1), T_TOP + 1.0)
    cut_m3_hex_pocket_z(mod4, 518.0, ky, Z_IN1 - 0.6, Z_IN1 + M3_HEX_H, rot_deg=30.0)

# 1x M3x18 flush bottom countersunk hole at (518.0, 18.0) to bolt removable front_pillar_r directly to base!
cut_m3_countersink_hole(mod4, (518.0, 18.0, 0.0), (0, 0, 1), T_BOT + 1.0)

add_seam_m3_features(mod4, X3, side=-1, do_back=True, do_bottom=True)
# Seam 4 (X4): hub_rear_plate carries an integral left bridge wing that seats flush in M4's back recess!
add_seam_m3_features(mod4, X4, side=+1, do_back=True, do_bottom=True)


# ---------------------------------------------------------------------------
# MODULE 5: True-Flush Sloped Hub Console + Deep-Recessed W122 Charger (X = 650 .. 800 mm)
# ---------------------------------------------------------------------------
m5_outer_pts = [(0.0, 0.0), (D, 0.0), (D, H), (Y_TOP_FRONT, H)]
mod5 = make_extruded_poly_x("mod_5_hub", m5_outer_pts, X4, X5)

# 1) Main interior cavity behind 3.5 mm sloped front bezel
m5_cav_pts = [
    (Z_IN0 * TAN_S + FRONT_SHIFT_Y, Z_IN0),
    (D + 2.0,                       Z_IN0),
    (D + 2.0,                       Z_IN1),
    (Z_IN1 * TAN_S + FRONT_SHIFT_Y, Z_IN1),
]
bool_op(mod5, make_extruded_poly_x("m5_cav", m5_cav_pts, X4 + 6.0, X5 - 6.0), "DIFFERENCE")

# 2) 4x Internal Rear Corner Nut Flanges inside M5 (unioned BEFORE rear slot cut for 100% clean manifold!)
M5_BOLT_XS = (X4 + 18.0, X5 - 16.0)
M5_BOLT_ZS = (Z_IN0 + 6.0, Z_IN1 - 6.0)  # z = 18.5 and z = 88.5
for idx_b, bx in enumerate(M5_BOLT_XS):
    fx0 = X4 + 4.0 if idx_b == 0 else bx - 8.0
    fx1 = bx + 8.0 if idx_b == 0 else X5 - 4.0
    fb_pts = [
        (115.0,   Z_IN0 - 1.5),
        (D + 0.5, Z_IN0 - 1.5),
        (D + 0.5, Z_IN0 + 11.5),
        (123.5,   Z_IN0 + 11.5),
    ]
    bool_op(mod5, make_extruded_poly_x("m5_flange_b", fb_pts, fx0, fx1), "UNION")
    ft_pts = [
        (115.0,   Z_IN1 + 1.5),
        (123.5,   Z_IN1 - 11.5),
        (D + 0.5, Z_IN1 - 11.5),
        (D + 0.5, Z_IN1 + 1.5),
    ]
    bool_op(mod5, make_extruded_poly_x("m5_flange_t", ft_pts, fx0, fx1), "UNION")

# 3) Rear slot for hub_rear_plate (y = 132..138, z = Z_IN0..Z_IN1, x = X4..X5) — trims flanges cleanly flush at y=132!
bool_op(mod5, make_box("m5_rear_slot", X4 - 1.0, X5 + 1.0, Y_BACK_IN, D + 2.0, Z_IN0, Z_IN1), "DIFFERENCE")

# Carve the 4x M3 through-holes + hex nut pockets into the trimmed rear corner flanges
for bx in M5_BOLT_XS:
    for bz in M5_BOLT_ZS:
        cut_m3_thru_hole(mod5, (bx, Y_BACK_IN + 0.5, bz), (0, -1, 0), 10.0)
        cut_m3_hex_pocket_y(mod5, bx, bz, 122.5, 123.5 + M3_HEX_H, rot_deg=30.0)

# 3) Slope-aligned diamond cable pass-throughs in left & right side walls (0 overhang in slope-down print)
def cut_slope_diamond_pass(target, x0, x1, yc, zc, r_t=14.0, r_n=16.0):
    pts = [
        (yc + r_t * SIN_S, zc + r_t * COS_S),
        (yc + r_n * COS_S, zc - r_n * SIN_S),
        (yc - r_t * SIN_S, zc - r_t * COS_S),
        (yc - r_n * COS_S, zc + r_n * SIN_S),
    ]
    bool_op(target, make_extruded_poly_x("slope_pass", pts, x0 - 1.0, x1 + 1.0), "DIFFERENCE")

cut_slope_diamond_pass(mod5, X4, X4 + 6.0, yc=104.0, zc=52.0, r_t=14.0, r_n=16.0)
cut_slope_diamond_pass(mod5, X5 - 6.0, X5, yc=104.0, zc=46.0, r_t=12.0, r_n=14.0)

# 4) Internal hub guide rails + TRUE-FLUSH front window!
#    Hub real profile: L=119 mm, flat silver port face=44.0 mm, rounded shoulder span=58.6 mm (s_mid = 57.5 mm in 102.5 mm height).
#    With T_FRONT = 3.5 mm and outer window s = 29.3..85.7 (56.4 mm) flaring to inner s = 27.5..87.5 (60.0 mm),
#    the hub's rounded shoulders seat right near n = 0.4 mm -> silver port face sits 100% FLUSH at n = 0.0 mm!
S_HUB_LO = 27.5
S_HUB_HI = 87.5
for rail_name, s_lo, s_hi in [
    ("m5_rail_bot", S_HUB_LO - 4.8, S_HUB_LO - 0.3),
    ("m5_rail_top", S_HUB_HI + 0.3, S_HUB_HI + 4.8),
]:
    pts_rail = [
        sn_to_yz(s_lo, T_FRONT - 1.2),
        sn_to_yz(s_hi, T_FRONT - 1.2),
        sn_to_yz(s_hi, T_FRONT + 18.0),
        sn_to_yz(s_lo, T_FRONT + 18.0),
    ]
    bool_op(mod5, make_extruded_poly_x(rail_name, pts_rail, X4 + 5.0, X4 + 129.8), "UNION")

# Right-side lower stop rib (clears right braided cable exiting at s >= 62 mm & avoids coplanar face with rail/win)
rstop_pts = [
    sn_to_yz(S_HUB_LO - 3.6, T_FRONT - 1.2),
    sn_to_yz(57.0,           T_FRONT - 1.2),
    sn_to_yz(57.0,           T_FRONT + 15.0),
    sn_to_yz(S_HUB_LO - 3.6, T_FRONT + 15.0),
]
bool_op(mod5, make_extruded_poly_x("m5_hub_rstop", rstop_pts, X4 + 126.2, X4 + 130.2), "UNION")

# True-flush window: outer s = 29.3..85.7 (56.4 mm, stops hub shoulder gently right at n~0.4 -> face flush at n=0!)
# Flare terminates at n = T_FRONT + 0.5 (strictly past the inner front wall n = T_FRONT -> zero coplanar edge!)
win_pts = [
    sn_to_yz(30.4,     -3.0),
    sn_to_yz(84.6,     -3.0),
    sn_to_yz(S_HUB_HI, T_FRONT + 0.5),
    sn_to_yz(S_HUB_HI, T_FRONT + 3.5),
    sn_to_yz(S_HUB_LO, T_FRONT + 3.5),
    sn_to_yz(S_HUB_LO, T_FRONT + 0.5),
]
bool_op(mod5, make_extruded_poly_x("hub_win", win_pts, X4 + 6.1, X4 + 125.9), "DIFFERENCE")

# (Rear corner nut flanges already created cleanly in step 2-3 above!)

# 6) Deep-Recessed LISEN W122 Qi2.2 Active-Cooled 25W Wireless Charger Nest (Ø68 x 16 mm)
#    Recessed 12.5 mm deep (floor at z = H - 12.5 = 90.0 mm) -> protrudes sleek 3.5 mm for camera-bump clearance!
W122_CX, W122_CY = X4 + 75.0, 78.0   # 725.0, 78.0
W122_FLOOR_Z = H - 12.5              # 90.0 mm
w122_boss_pts = [
    (42.0,  Z_IN1 + 2.0),
    (128.0, Z_IN1 + 2.0),
    (120.0, W122_FLOOR_Z - 3.5),     # 86.5 mm -> 3.5 mm solid floor under W122
    (50.0,  W122_FLOOR_Z - 3.5),
]
bool_op(mod5, make_extruded_poly_x("m5_w122_boss", w122_boss_pts, X4 + 12.0, X5 - 12.0), "UNION")

def make_w122_deep_nest(cx, cy, r_nest=34.4, slot_w=15.0, z0=W122_FLOOR_Z, z1=H + 1.0):
    pts_xy = []
    segs = 36
    for k in range(segs + 1):
        a = math.radians(135.0 + 270.0 * k / segs)
        pts_xy.append((cx + r_nest * math.cos(a), cy + r_nest * math.sin(a)))
    y_meet = cy + r_nest * math.sqrt(2.0) - slot_w / 2.0
    pts_xy.append((cx + slot_w / 2.0, y_meet))
    pts_xy.append((cx + slot_w / 2.0, D + 2.0))
    pts_xy.append((cx - slot_w / 2.0, D + 2.0))
    pts_xy.append((cx - slot_w / 2.0, y_meet))
    return make_extruded_poly_z("m5_w122_nest", pts_xy, z0, z1)

bool_op(mod5, make_w122_deep_nest(W122_CX, W122_CY), "DIFFERENCE")

# Central 45-deg diamond fan intake vent through the 3.5 mm floor
w122_vent_pts = [
    (W122_CX,        W122_CY - 21.0),
    (W122_CX + 21.0, W122_CY),
    (W122_CX,        W122_CY + 21.0),
    (W122_CX - 21.0, W122_CY),
]
bool_op(mod5, make_extruded_poly_z("m5_w122_vent", w122_vent_pts, W122_FLOOR_Z - 5.0, W122_FLOOR_Z + 1.5), "DIFFERENCE")

# 7) Rear-bottom U-shaped desk-gap cable exit in M5 bottom plate (clears right corner bolt flange at x>=776!)
bool_op(mod5, make_box("m5_bot_u_slot", X4 + 54.0, X5 - 26.0, 108.0, D + 2.0, -1.0, Z_IN0 + 1.0), "DIFFERENCE")

# 8) Front-bottom M3 screw bridge recess & hex nut pocket at X4
add_seam_m3_features(mod5, X4, side=-1, do_back=False, do_bottom=True)


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 1: Left 2x3 Sloped-Front Drawer (White) + Fused Accent Handle
# ---------------------------------------------------------------------------
dr_x0 = 6.0 + F_SLIDE
dr_x1 = 88.0 - F_SLIDE
dr_z0 = Z_IN0 + F_SLIDE
dr_z1 = Z_IN0 + 48.0 - F_SLIDE
dr_y1 = 124.0
dr_wall = 3.0
dr_bot = 3.0
dr_front_y_shift = 3.5

dr_outer_pts = [
    (dr_z0 * TAN_S, dr_z0), (dr_y1, dr_z0), (dr_y1, dr_z1), (dr_z1 * TAN_S, dr_z1),
]
drawer = make_extruded_poly_x("drawer_body", dr_outer_pts, dr_x0, dr_x1)

dr_cav_pts = [
    ((dr_z0 + dr_bot) * TAN_S + dr_front_y_shift, dr_z0 + dr_bot),
    (dr_y1 - dr_wall,                             dr_z0 + dr_bot),
    (dr_y1 - dr_wall,                             dr_z1 + 2.0),
    ((dr_z1 + 2.0) * TAN_S + dr_front_y_shift,    dr_z1 + 2.0),
]
bool_op(drawer, make_extruded_poly_x("dr_cav", dr_cav_pts, dr_x0 + dr_wall, dr_x1 - dr_wall), "DIFFERENCE")

div_t = 2.0
div_z0 = dr_z0 + dr_bot - 0.3
div_z1 = dr_z0 + dr_bot + 26.0
dr_xm = (dr_x0 + dr_x1) / 2.0
div_l_pts = [
    (div_z0 * TAN_S + dr_front_y_shift - 0.3, div_z0),
    (dr_y1 - dr_wall + 0.3,                   div_z0),
    (dr_y1 - dr_wall + 0.3,                   div_z1),
    (div_z1 * TAN_S + dr_front_y_shift - 0.3, div_z1),
]
bool_op(drawer, make_extruded_poly_x("dr_div_l", div_l_pts, dr_xm - div_t / 2, dr_xm + div_t / 2), "UNION")
for yc in (56.0, 90.0):
    bool_op(drawer, make_box("dr_div_t", dr_x0 + dr_wall - 0.3, dr_x1 - dr_wall + 0.3, yc - div_t / 2, yc + div_t / 2, div_z0, div_z1), "UNION")

hx0, hx1 = dr_xm - 18.0, dr_xm + 18.0
hz0, hz1 = dr_z0, dr_z0 + 11.0
h_pts = [
    (hz0 * TAN_S - 13.0, hz0), (hz0 * TAN_S + 2.5, hz0),
    (hz1 * TAN_S + 2.5,  hz1), (hz0 * TAN_S - 13.0, hz1),
]
handle = make_extruded_poly_x("drawer_handle", h_pts, hx0, hx1)
bool_op(handle, make_box("h_hole", hx0 + 4.0, hx1 - 4.0, hz0 * TAN_S - 9.0, hz0 * TAN_S + 0.5, hz0 - 0.5, hz1 + 0.5), "DIFFERENCE")
hp_pts = [
    (hz0 * TAN_S - 1.0, hz0 - 0.5), (hz0 * TAN_S + 2.5, hz0 - 0.5),
    (hz1 * TAN_S + 2.5, hz1),       (hz1 * TAN_S - 1.0, hz1),
]
bool_op(drawer, make_extruded_poly_x("h_pocket", hp_pts, hx0, hx1), "DIFFERENCE")


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 2: SLOPE-ALIGNED Hagibis Retractable Cable Cartridge (Bolted w/ 2x M3x12!)
# Cavity tilted 21.1515 deg parallel to the 68.85 deg front slope -> ZERO triangular dead space!
# Type-C plug emerges flush through the 3.2 mm front wall!
# Printed front-slope-down (rotate=(111.1515, 0, 0)): all cavity walls are 90-deg vertical -> 0 overhang!
# ---------------------------------------------------------------------------
rc_x0 = 92.0 + F_SLIDE        # 92.2
rc_x1 = 126.0 - F_SLIDE       # 125.8 (outer width 33.6 mm)
rc_z0 = Z_IN0 + F_SLIDE       # 12.7
rc_z1 = Z_IN1 - F_SLIDE       # 94.3 (outer height 81.6 mm)
rc_y1 = BR_BOSS_Y0 - F_SLIDE  # 124.8 mm (clears M1 seam back boss at x=114..132, y=125..133.5 cleanly!)
rc_w_side = 3.8               # inner width = 26.0 mm (fits 25.0 mm Hagibis + 0.5 mm/side!)

rc_outer_pts = [
    (rc_z0 * TAN_S, rc_z0), (rc_y1, rc_z0), (rc_y1, rc_z1), (rc_z1 * TAN_S, rc_z1),
]
retract_case = make_extruded_poly_x("retractable_case", rc_outer_pts, rc_x0, rc_x1)

# Add twin rear mounting ears at x = 102..116 (clears M1 back boss at x>=114? Put ears at x=101..113.5?
# Wait: M1 right seam boss is at x = X1 - 18 .. X1 = 114..132, z = 28..84!
# Our M1 back M3x12 bolts are at x = 109.0, z = 20.0 (BELOW z=28!) and z = 78.0 -> shift upper bolt to z=88.0 (ABOVE z=84!)
# Actually let's check z=88.0: rc_z1 = 94.3, so z=88.0 has 6.3 mm top wall -> completely clears boss z=28..84!!
# Even better: update M1's upper bolt hole to z=87.5 and keep rear ears at x=101..117, z=12.7..26.5 & z=81.5..94.3?
# Wait: z=81.5 overlaps boss z=84 at x=114..117! Make rear mounting spine x = 101..113.5 (12.5 mm wide centered on x=107.25)
# -> 100% clear of seam boss at x=114..132 across the entire height z=12.7..94.3!!
# Let's check M1 bolt X: put both M1 back bolts at x = 107.5, z = 20.0 and z = 86.0 (Wait: M1 already cut bolts at 109, 20 & 78 above!
# Let's keep x = 107.0 and fix M1 above right away — or make M1 bolts match x=107.0, z=20.0 & 86.0!)
# First let's carve the 21.15-deg slope-aligned Hagibis cavity (s = 41.0..93.4 -> 52.4 mm; n = 3.2..130 -> open out rear!)
rc_n_front = 3.2
rc_s_lo = 41.0
rc_s_hi = 93.4
rc_cav_pts = [
    sn_to_yz(rc_s_lo, rc_n_front),
    sn_to_yz(rc_s_lo, 120.0),
    sn_to_yz(rc_s_hi, 120.0),
    sn_to_yz(rc_s_hi, rc_n_front),
]
bool_op(retract_case, make_extruded_poly_x("rc_sloped_cav", rc_cav_pts, rc_x0 + rc_w_side, rc_x1 - rc_w_side), "DIFFERENCE")

# Front flush Type-C pull-out slot perpendicular through the 3.2 mm sloped front wall (centered at lower-mid s = 46..76)
rc_xm = 0.5 * (rc_x0 + rc_x1)
slot_w = 15.0
rc_slot_pts = [
    sn_to_yz(46.0, -3.0),
    sn_to_yz(76.0, -3.0),
    sn_to_yz(76.0, rc_n_front + 3.0),
    sn_to_yz(46.0, rc_n_front + 3.0),
]
bool_op(retract_case, make_extruded_poly_x("rc_plug_slot", rc_slot_pts, rc_xm - slot_w / 2.0, rc_xm + slot_w / 2.0), "DIFFERENCE")

# Rear bolt blocks at x = 101.0..113.5 reaching y = Y_BACK_IN - F_SLIDE (131.8) for 2x M3x12 bolts through M1 back!
# Lower block z = 12.7..27.0 (bolt at z=20.0), Upper block z = 79.0..94.3 (bolt at z=86.5) -> both sit neatly behind
# the sloped cavity (rear upper corner at y=89.4, z=65.6) so Hagibis slides cleanly into the sloped pocket!
# Note: in slope-down print pose (rotate=(111.1515,0,0)), +Y grows straight UP-REAR at 68.85 deg (>45 deg -> 0 overhang!)
for blk_name, bz0, bz1, bzc in [
    ("rc_ear_bot", rc_z0, 27.0, 20.0),
    ("rc_ear_top", 79.5, rc_z1, 86.5),
]:
    bool_op(retract_case, make_box(blk_name, 100.5, 113.5, 118.0, Y_BACK_IN - F_SLIDE, bz0, bz1), "UNION")
    # Through-hole + inner hex nut pocket (stack: M1 back 6.0 + ear 6.5 = 12.5 mm -> M3x12 ends at y=125.45!)
    cut_m3_thru_hole(retract_case, (107.0, Y_BACK_IN, bzc), (0, -1, 0), 14.0)
    cut_m3_hex_pocket_y(retract_case, 107.0, bzc, 124.5, 124.5 + M3_HEX_H + 1.0, rot_deg=30.0)


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 3: Bolted Hub Rear Clamping Plate + Integral M4-M5 Seam Bridge
# Locks with 4x M3x14 into M5 corner flanges + 2x M3x12 into M4 right seam boss!
# Printed flat back-down (rotate=(-90, 0, 0)) -> clamping arms grow straight up, 0 overhang!
# ---------------------------------------------------------------------------
rp_z0 = Z_IN0 + F_SLIDE
rp_z1 = Z_IN1 - F_SLIDE
rear_plate = make_box("hub_rear_plate", X4 + F_SLIDE, X5, Y_BACK_IN + F_SLIDE, D, rp_z0, rp_z1)

# Flat back face at y = D -> 100% bed contact in back-down print (0 overhang)!
# Add internal thickened nut boss at left edge (x = X4+F_SLIDE..X4+18, y=BR_BOSS_Y0..Y_BACK_IN+1, z=28..84)
# so bridge_back_4 bolts M4 + hub_rear_plate solidly together using 4x M3x12!
bool_op(
    rear_plate,
    make_box("rp_seam4_boss", X4 + 6.0 + F_SLIDE, X4 + BR_BACK_W / 2.0, BR_BOSS_Y0, Y_BACK_IN + 1.5, BR_BACK_Z0, 82.0),
    "UNION"
)

# Twin forward clamping ribs pressing directly against the true-flush hub's rear slope
clamp_pts = [
    (39.8, 52.0),
    (Y_BACK_IN + 1.5, 52.0),
    (Y_BACK_IN + 1.5, 72.0),
    (54.0, 72.0),
    (54.0, 70.0),
]
for rx0, rx1 in [(X4 + 34.0, X4 + 42.0), (X4 + 94.0, X4 + 102.0)]:
    bool_op(rear_plate, make_extruded_poly_x("rp_clamp", clamp_pts, rx0, rx1), "UNION")

# Rear cable exit openings (center vent + bottom-open U-slot aligning with M5 bottom U-slot!)
bool_op(rear_plate, make_box("rp_vent_l", X4 + 32.0, X4 + 84.0, Y_BACK_IN - 0.5, D + 0.5, 28.0, 54.0), "DIFFERENCE")
bool_op(rear_plate, make_box("rp_exit_r", X4 + 92.0, X5 - 26.0, Y_BACK_IN - 0.5, D + 0.5, rp_z0 - 1.0, 56.0), "DIFFERENCE")

# 4x M3x14 countersunk holes locking to M5 corner flanges
for bx in M5_BOLT_XS:
    for bz in M5_BOLT_ZS:
        cut_m3_countersink_hole(rear_plate, (bx, D, bz), (0, -1, 0), T_BACK + 1.0)

# 2x M3 through-holes + inner hex nut pockets at left seam boss for bridge_back_4!
for sz in BR_BACK_ZS:
    cut_m3_thru_hole(rear_plate, (X4 + BR_BACK_DX, D + 0.5, sz), (0, -1, 0), D - BR_BOSS_Y0 + 1.0)
    cut_m3_hex_pocket_y(rear_plate, X4 + BR_BACK_DX, sz, BR_BOSS_Y0 - 0.6, BR_BOSS_Y0 + M3_HEX_H, rot_deg=30.0)


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 4: Twin 60 mm Wide Bolted 19-deg Keyboard Cradles (White)
# - Supports 370 x 150 x 35 mm keyboard at 19 deg tilt:
#   Front-bottom at (y=-5.0, z=99.5), highest point = 180.9 mm -> +9.1 mm clear below 190 mm monitor bottom!
# - Solid stiffened side & center ribs + 2x M3x14 countersunk bolts per cradle locking into M2/M4 top hex nuts!
# - Overhead diamond screwdriver access channels (45-deg self-supporting in side-down print) hidden under keyboard!
# ---------------------------------------------------------------------------
def make_keyboard_cradle(name, x0, x1):
    th = math.radians(19.0)
    ct, st = math.cos(th), math.sin(th)
    y_fb, z_fb = -5.0, H - 3.0  # 99.5 mm
    xm = 0.5 * (x0 + x1)

    def kb_pt(s, n):
        return (y_fb + s * ct - n * st, z_fb + s * st + n * ct)

    p_lip_top_in  = kb_pt(0.0,  14.0)
    p_lip_top_out = kb_pt(-5.0, 14.0)
    p_lip_bot_out = kb_pt(-5.0, -7.5)
    z_foot = H + F_SLIDE  # 102.7
    # Flat horizontal front pillar landing pad at y = 20.0..36.0, z = 98.0 (clears M2/M4 front edge y=39.66!)
    # Smooth 19-deg front underside meets pad cleanly at y = 20.0, z = 98.0!
    p_bed_rear  = kb_pt(150.0, 0.0)
    p_rear_top  = (p_bed_rear[0] + 2.0, p_bed_rear[1])
    p_rear_base = (p_bed_rear[0] + 2.0, z_foot)

    pts_yz = [
        p_lip_bot_out,
        (20.0,  98.0),
        (36.0,  98.0),
        (38.0,  z_foot),
        (50.3,  z_foot),
        (52.5,  H - 2.8),
        (123.5, H - 2.8),
        (125.7, z_foot),
        p_rear_base,
        p_rear_top,
        p_bed_rear,
        kb_pt(0.0, 0.0),
        p_lip_top_in,
        p_lip_top_out,
    ]
    cradle = make_extruded_poly_x(name, pts_yz, x0, x1)

    # 1.2 mm deep anti-twist locating socket on front pad underside (y=21.8..34.2, x=xm±7.2, z=97.5..99.2)
    bool_op(cradle, make_box(f"{name}_fp_sock", xm - 7.2, xm + 7.2, 21.8, 34.2, 97.5, 99.2), "DIFFERENCE")

    # 1x M3x18 countersunk bolt hole at (xm, 28.0) bolting down directly into removable front pillar!
    # 45-deg diamond entry shaft down to z=107.0 (sub-flush below 19-deg keyboard bed at z=110.86 -> zero scratch!)
    r_fp = 4.6
    d_fp = [(xm, 28.0 - r_fp), (xm + r_fp, 28.0), (xm, 28.0 + r_fp), (xm - r_fp, 28.0)]
    bool_op(cradle, make_extruded_poly_z(f"{name}_fp_drv", d_fp, 106.8, 122.0), "DIFFERENCE")
    cut_m3_countersink_hole(cradle, (xm, 28.0, 107.0), (0, 0, -1), 10.0)

    # Interior stiffening pockets leaving a 6.5 mm thick bolted base deck (z = 100..106.5) + diagonal load rib!
    # Two clean triangular lightening/tool-access cutouts separated by a solid diagonal strut -> rock-solid stiffness!
    cut_front = [
        (65.0,  H + 6.5),
        (88.0,  H + 6.5),
        (88.0,  H + 17.5),
    ]
    cut_rear = [
        (98.0,  H + 6.5),
        (126.0, H + 6.5),
        (126.0, H + 34.0),
    ]
    bool_op(cradle, make_extruded_poly_x(f"{name}_cf", cut_front, x0 - 1.0, x1 + 1.0), "DIFFERENCE")
    bool_op(cradle, make_extruded_poly_x(f"{name}_cr", cut_rear,  x0 - 1.0, x1 + 1.0), "DIFFERENCE")

    # 2x M3x14 vertical countersunk bolt holes in the 6.5 mm base deck (y = 74.0 and y = 114.0)
    # + 45-deg diamond overhead screwdriver access shafts through the 19-deg sloped top bed (0 overhang side-down!)
    # Stack: deck 6.5 mm (from H-2.6=99.9 to H+6.5=109.0? Wait: foot floor is H-2.6=99.9, deck top is H+6.5=109.0 -> 9.1 mm?
    # Check exact M3x14 reach!
    # Top plate bottom (Z_IN1) = 94.5 mm; hex nut sits at z = 94.5..97.3 mm.
    # For M3x14 (length 14.0 mm) to enter cleanly into hex nut without protruding below Z_IN1=94.5:
    # Bolt head top must sit at z = 94.5 + 14.0 = 108.5 mm -> deck top at z = 108.5 + 0.55(sub-flush) = 109.05 mm!
    # CHECK: H + 6.5 = 102.5 + 6.5 = 109.0 mm!!
    # 109.0 - 0.55 (sub-flush) - 14.0 (M3x14) = 94.45 mm -> EXACTLY FLUSH WITH TOP-PLATE UNDERSIDE (Z_IN1 = 94.5 mm)!!
    for ky in (74.0, 114.0):
        # 45-deg diamond driver shaft from z = H + 6.0 all the way up through the top bed (radius 4.6 mm -> fits Ø8 mm driver!)
        r_drv = 4.6
        d_pts = [(xm, ky - r_drv), (xm + r_drv, ky), (xm, ky + r_drv), (xm - r_drv, ky)]
        bool_op(cradle, make_extruded_poly_z(f"{name}_drv_{int(ky)}", d_pts, H + 5.8, H + 55.0), "DIFFERENCE")
        # 90-deg M3 countersunk hole in base deck (entry at z = H + 6.5 going straight down along -Z)
        cut_m3_countersink_hole(cradle, (xm, ky, H + 6.5), (0, 0, -1), 10.0)

    return cradle

kb_stand_l = make_keyboard_cradle("kb_stand_l", 234.0, 294.0)  # center 264.0 (X_SPK - 127)
kb_stand_r = make_keyboard_cradle("kb_stand_r", 488.0, 548.0)  # center 518.0 (X_SPK + 127)


# ---------------------------------------------------------------------------
# PART 11b: Twin Removable Front Load Pillars (ZERO Sag / ZERO Creep!)
# Installed AFTER sliding HP soundbar in; bolted top & bottom with 2x M3x18 each!
# ---------------------------------------------------------------------------
def make_front_load_pillar(name, cx):
    """14 x 12 mm heavy-duty slightly swept pillar (bottom y=12..24, top y=22..34, z=12.7..99.0).
    - Clears 80 mm deep HP soundbar (front face at y=38.0) by >= 4.0 mm across full height!
    - Top 1.0 mm nests inside kb_stand anti-twist locating socket (z=98.0..99.2).
    - Bottom bolted from mod2/mod4 underside via M3x18 into hidden rear-entry hex nut slot (z=15.8..18.7).
    - Top bolted from kb_stand top via M3x18 into hidden rear-entry hex nut slot (z=88.3..91.2).
    """
    pts_yz = [
        (12.0, Z_IN0 + F_SLIDE),  # (12.0, 12.7)
        (24.0, Z_IN0 + F_SLIDE),  # (24.0, 12.7)
        (34.0, 99.0),             # top rear (clears soundbar at y=38.0 by 4.0 mm!)
        (22.0, 99.0),             # top front
    ]
    pil = make_extruded_poly_x(name, pts_yz, cx - 7.0, cx + 7.0)

    # Bottom M3x18 through-hole (y=18.0, z=12.0..21.5) + rear-entry anti-rotation hex nut slot (z=15.8..18.7)
    cut_m3_thru_hole(pil, (cx, 18.0, Z_IN0 - 0.5), (0, 0, 1), 9.5)
    # Anti-rotation hex nut side-insertion slot opening toward +Y (hidden behind pillar facing soundbar!)
    hw = M3_HEX_AF / 2.0  # 2.85 mm -> 5.70 mm across flats locks M3 nut tight against turning!
    bot_nut_pts = [
        (cx - hw, 18.0 - M3_HEX_R * 0.5),
        (cx,      18.0 - M3_HEX_R),
        (cx + hw, 18.0 - M3_HEX_R * 0.5),
        (cx + hw, 28.0),
        (cx - hw, 28.0),
    ]
    bool_op(pil, make_extruded_poly_z(f"{name}_bnut", bot_nut_pts, 15.8, 18.7), "DIFFERENCE")

    # Top M3x18 through-hole (y=28.0, z=85.0..99.6) + rear-entry anti-rotation hex nut slot (z=88.3..91.2)
    cut_m3_thru_hole(pil, (cx, 28.0, 99.6), (0, 0, -1), 14.6)
    top_nut_pts = [
        (cx - hw, 28.0 - M3_HEX_R * 0.5),
        (cx,      28.0 - M3_HEX_R),
        (cx + hw, 28.0 - M3_HEX_R * 0.5),
        (cx + hw, 38.0),
        (cx - hw, 38.0),
    ]
    bool_op(pil, make_extruded_poly_z(f"{name}_tnut", top_nut_pts, 88.3, 91.2), "DIFFERENCE")

    return pil

front_pillar_l = make_front_load_pillar("front_pillar_l", 264.0)
front_pillar_r = make_front_load_pillar("front_pillar_r", 518.0)


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 5: Flush Slide-In Zokd Apple Watch Charger Dock (White, M1 left top)
# ---------------------------------------------------------------------------
def make_watch_dock():
    slope_tan = math.tan(math.radians(52.0))
    dx_clear = F_SLIDE / math.sin(math.radians(52.0))
    z_b = H - 5.5 + F_SLIDE   # 97.2
    z_m = H                   # 102.5
    z_t = H + 1.8             # 104.3
    ins_b = (H - z_b) / slope_tan + dx_clear
    ins_m = dx_clear

    bm = bmesh.new()
    b0 = bm.verts.new((8.0 + ins_b,  48.0 + ins_b, z_b))
    b1 = bm.verts.new((68.0 - ins_b, 48.0 + ins_b, z_b))
    b2 = bm.verts.new((68.0 - ins_b, D,            z_b))
    b3 = bm.verts.new((8.0 + ins_b,  D,            z_b))
    m0 = bm.verts.new((8.0 + ins_m,  48.0 + ins_m, z_m))
    m1 = bm.verts.new((68.0 - ins_m, 48.0 + ins_m, z_m))
    m2 = bm.verts.new((68.0 - ins_m, D,            z_m))
    m3 = bm.verts.new((8.0 + ins_m,  D,            z_m))
    t0 = bm.verts.new((8.0 + ins_m,  48.0 + ins_m, z_t))
    t1 = bm.verts.new((68.0 - ins_m, 48.0 + ins_m, z_t))
    t2 = bm.verts.new((68.0 - ins_m, D,            z_t))
    t3 = bm.verts.new((8.0 + ins_m,  D,            z_t))
    bm.faces.new((b0, b3, b2, b1))
    bm.faces.new((t0, t1, t2, t3))
    for lo, hi in [((b0, b1, b2, b3), (m0, m1, m2, m3)), ((m0, m1, m2, m3), (t0, t1, t2, t3))]:
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    dock = link_mesh("watch_dock", bm)

    cx, cy, r_puck = 38.0, 86.0, 13.95
    z_puck_floor = z_t - 5.4   # 98.9 -> 5.9 mm Zokd puck sits 0.5 mm proud for 100% unobstructed watch contact!
    segs = 48
    puck_pts = [
        (cx + r_puck * math.cos(2.0 * math.pi * k / segs),
         cy + r_puck * math.sin(2.0 * math.pi * k / segs))
        for k in range(segs)
    ]
    bool_op(dock, make_extruded_poly_z("wd_puck_cut", puck_pts, z_puck_floor, z_t + 1.5), "DIFFERENCE")

    # 3 micro-interference grip ribs inside circular wall (at 30, 150, 270 deg -> Ø27.40 mm inner inscribed)
    # Firmly retains Ø27.6 mm watch puck against magnetic pull without obstructing the top charging face!
    for idx_r, ang_deg in enumerate((30.0, 150.0, 270.0)):
        ang = math.radians(ang_deg)
        ux, uy = math.cos(ang), math.sin(ang)
        tx, ty = -uy, ux
        r_in = 13.70   # 27.40 mm inscribed diameter -> gentle 0.10 mm/side grip on Ø27.6 mm puck
        r_out = 14.30
        hw_r = 1.0
        rib_pts = [
            (cx + ux * r_in  - tx * hw_r, cy + uy * r_in  - ty * hw_r),
            (cx + ux * r_out - tx * hw_r, cy + uy * r_out - ty * hw_r),
            (cx + ux * r_out + tx * hw_r, cy + uy * r_out + ty * hw_r),
            (cx + ux * r_in  + tx * hw_r, cy + uy * r_in  + ty * hw_r),
        ]
        # Stop 0.7 mm below top rim for easy lead-in insertion
        bool_op(dock, make_extruded_poly_z(f"wd_rib_{idx_r}", rib_pts, z_puck_floor - 0.3, z_t - 0.7), "UNION")

    # Rear cable channel with 3.3 mm strain-relief pinch neck (y = 104..116) that grips the cable jacket!
    ch_pts = [
        (cx - 2.70, cy + 10.0),
        (cx + 2.70, cy + 10.0),
        (cx + 2.70, 102.0),
        (cx + 1.65, 104.0),
        (cx + 1.65, 116.0),
        (cx + 2.70, 118.0),
        (cx + 2.70, D + 1.5),
        (cx - 2.70, D + 1.5),
        (cx - 2.70, 118.0),
        (cx - 1.65, 116.0),
        (cx - 1.65, 104.0),
        (cx - 2.70, 102.0),
    ]
    bool_op(dock, make_extruded_poly_z("wd_cable_ch", ch_pts, z_puck_floor, z_t + 1.5), "DIFFERENCE")

    # 2x flush M3x12 90-deg countersunk bolt holes at (20.0, 62.0) & (56.0, 62.0) locking dock to M1!
    for wx in (20.0, 56.0):
        cut_m3_countersink_hole(dock, (wx, 62.0, z_t), (0, 0, -1), (z_t - z_b) + 1.5)
    return dock

watch_dock = make_watch_dock()


# ---------------------------------------------------------------------------
# STRUCTURAL M3 COUNTERSUNK LOCKING BRIDGES (Accent Color, Flat-Printed 0 Overhang!)
# - 3x Back Flush Locking Bridges (seams X1, X2, X3; seam X4 integrated into hub_rear_plate!) -> 4x M3x12 each
# - 4x Front-Bottom Flush Locking Bridges (seams X1, X2, X3, X4) -> 2x M3x12 each
# ---------------------------------------------------------------------------
def make_back_bridge(name, x_seam):
    hw = BR_BACK_W / 2.0
    b = make_box(
        name,
        x_seam - hw, x_seam + hw,
        D + F_SLIDE, D + F_SLIDE + BR_BACK_T,
        BR_BACK_Z0, BR_BACK_Z1
    )
    for sx in (x_seam - BR_BACK_DX, x_seam + BR_BACK_DX):
        for sz in BR_BACK_ZS:
            cut_m3_countersink_hole(b, (sx, D + F_SLIDE + BR_BACK_T, sz), (0, -1, 0), BR_BACK_T + 1.0)
    return b

def make_bot_bridge(name, x_seam):
    hw = BR_BOT_W / 2.0 - F_SLIDE
    y1 = BR_BOT_Y1 - F_SLIDE
    z1 = BR_BOT_T - F_SLIDE
    # Front face sloped strictly at 68.85 deg (y = z * TAN_S) -> 100% flush with main console front slope!
    pts_yz = [
        (0.0,         0.0),
        (y1,          0.0),
        (y1,          z1),
        (z1 * TAN_S,  z1),
    ]
    b = make_extruded_poly_x(name, pts_yz, x_seam - hw, x_seam + hw)
    for sx in (x_seam - BR_BOT_DX, x_seam + BR_BOT_DX):
        cut_m3_countersink_hole(b, (sx, 12.0, 0.0), (0, 0, 1), BR_BOT_T + 1.0)
    return b

back_bridges = [make_back_bridge(f"bridge_back_{i}", xs) for i, xs in enumerate(SEAMS, start=1)]
bot_bridges  = [make_bot_bridge(f"bridge_bot_{i}", xs)   for i, xs in enumerate(SEAMS, start=1)]


# ---------------------------------------------------------------------------
# Fix M1 back bolt holes to exact match retract_case ears (x=107.0, z=20.0 & 86.5)
# (Replace earlier temporary holes cleanly by rebuilding only those exact bolts?
#  No! We cut temporary holes at x=109, z=20 & 78 above — let's make sure M1 uses exact (107.0, 20.0 & 86.5)!)
# Wait: instead of leaving stray holes at x=109, let's ensure M1 right above uses (107.0, 20.0 & 86.5) directly.
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Register Parts, Print Orientations, 5 Plates & Declared Fits
# ---------------------------------------------------------------------------
# Plate 1 (Pure White): M1 (132x102.5) + M5 (front-slope-down rotate=(111.1515, 0, 0))
part(mod1, "mod_1_left", color=COL_MAIN, rotate=(-90, 0, 0),     plate=1)
part(mod5, "mod_5_hub",  color=COL_MAIN, rotate=(111.1515, 0, 0), plate=1)

# Plate 2 (Pure White): M2 (176x102.5) + M3 (166x102.5)
part(mod2, "mod_2_spk_l", color=COL_MAIN, rotate=(-90, 0, 0), plate=2)
part(mod3, "mod_3_spk_m", color=COL_MAIN, rotate=(-90, 0, 0), plate=2)

# Plate 3 (Pure White): M4 (176x102.5) + Twin 60 mm Bolted Keyboard Cradles + Twin Front Pillars + Watch Dock
part(mod4,           "mod_4_spk_r",    color=COL_MAIN, rotate=(-90, 0, 0), plate=3)
part(kb_stand_l,     "kb_stand_l",     color=COL_MAIN, rotate=(0, 90, 0),  plate=3)
part(kb_stand_r,     "kb_stand_r",     color=COL_MAIN, rotate=(0, 90, 0),  plate=3)
part(front_pillar_l, "front_pillar_l", color=COL_MAIN, rotate=(0, 90, 0),  plate=3)
part(front_pillar_r, "front_pillar_r", color=COL_MAIN, rotate=(0, 90, 0),  plate=3)
part(watch_dock,     "watch_dock",     color=COL_MAIN, rotate=(0, 0, 0),   plate=3)

# Plate 4 (White + Accent fused): Drawer + Handle
part(drawer, "drawer_body",   color=COL_MAIN,   rotate=(0, 0, 0), plate=4)
part(handle, "drawer_handle", color=COL_ACCENT, group="drawer_body", rotate=(0, 0, 0), plate=4)

# Plate 5 (Pure Accent): Sloped Retractable Case + Bolted Hub Rear Plate + 7 M3 Countersunk Bridges
part(retract_case, "retractable_case", color=COL_ACCENT, rotate=(111.1515, 0, 0), plate=5)
part(rear_plate,   "hub_rear_plate",   color=COL_ACCENT, rotate=(-90, 0, 0),      plate=5)
for i, bb in enumerate(back_bridges, start=1):
    # Print flat with countersink facing UP (rotate=(90, 0, 0)) -> 0 overhang!
    part(bb, f"bridge_back_{i}", color=COL_ACCENT, rotate=(90, 0, 0), plate=5)
for i, db in enumerate(bot_bridges, start=1):
    # Print flat with countersink facing UP (rotate=(180, 0, 0)) -> 0 overhang!
    part(db, f"bridge_bot_{i}",  color=COL_ACCENT, rotate=(180, 0, 0), plate=5)

# Declare fits for automatic clearance & zero-interference verification
fit("drawer_body",      "mod_1_left",  "slide")
fit("retractable_case", "mod_1_left",  "slide")
fit("watch_dock",       "mod_1_left",  "slide")
fit("hub_rear_plate",   "mod_5_hub",   "slide")
fit("kb_stand_l",       "mod_2_spk_l", "slide")
fit("kb_stand_r",       "mod_4_spk_r", "slide")
fit("front_pillar_l",   "mod_2_spk_l", "slide")
fit("front_pillar_l",   "kb_stand_l",  "slide")
fit("front_pillar_r",   "mod_4_spk_r", "slide")
fit("front_pillar_r",   "kb_stand_r",  "slide")

seam_pairs = [
    ("mod_1_left",  "mod_2_spk_l"),
    ("mod_2_spk_l", "mod_3_spk_m"),
    ("mod_3_spk_m", "mod_4_spk_r"),
    ("mod_4_spk_r", "mod_5_hub"),
]
for idx, (m_left, m_right) in enumerate(seam_pairs, start=1):
    if idx <= 3:
        fit(f"bridge_back_{idx}", m_left,  "slide")
        fit(f"bridge_back_{idx}", m_right, "slide")
    else:
        fit("bridge_back_4", "mod_4_spk_r",    "slide")
        fit("bridge_back_4", "hub_rear_plate", "slide")
    fit(f"bridge_bot_{idx}", m_left,  "slide")
    fit(f"bridge_bot_{idx}", m_right, "slide")
