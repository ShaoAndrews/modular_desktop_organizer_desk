"""Modular Desktop Organizer Console (White + Orange, Bambu X2D / H3C compatible)

Accommodates:
- Soundbar: 500 x 80 x 80 mm (enclosed bay with open front, rear cable/vent slots, top trays)
- Triangular Desk Hub: L=119 mm, cross-section 96.5 (base) x 86.4 (front slope) x 35 mm (rear),
  fillets R7 (smallest 21.15 deg corner) / R6 (other two corners), cable exit on the right.
- Hagibis Retractable Type-C Cable: 55 x 51 x 25 mm housing, Type-C plug 22 x 11 x 6.6 mm (+6.6 mm metal).
- Reference-inspired left drawer (white body + fused orange pull handle) with 2x3 compartments,
  and 50-deg chamfered top organizer trays.

All parts are modelled in assembled pose and rotated for 100% support-free printing.
1 Blender unit == 1 mm.
"""

import math
import bpy
import bmesh
from mathutils import Vector

# ---------------------------------------------------------------------------
# Driving parameters from spec.json & printer fits
# ---------------------------------------------------------------------------
DIMS = params.get("dims", {})
FIT = params["fit"]
F_SNUG = FIT["snug"]    # default 0.10 mm
F_SLIDE = FIT["slide"]  # default 0.20 mm

SPK_LEN = float(DIMS.get("speaker_length", 500.0))
SPK_DEP = float(DIMS.get("speaker_depth", 80.0))
SPK_HGT = float(DIMS.get("speaker_height", 80.0))

HUB_LEN = float(DIMS.get("hub_length", 119.0))
HUB_BASE = float(DIMS.get("hub_base_side", 96.5))
HUB_FRONT = float(DIMS.get("hub_front_side", 86.4))
HUB_BACK = float(DIMS.get("hub_back_side", 35.0))

RET_DEP = float(DIMS.get("retract_body_depth", 55.0))
RET_HGT = float(DIMS.get("retract_body_height", 51.0))
RET_WID = float(DIMS.get("retract_body_width", 25.0))
RET_PLUG_W = float(DIMS.get("retract_plug_width", 11.0))
RET_PLUG_L = float(DIMS.get("retract_plug_len", 22.0))

# Overall console geometry (X: 0..784, Y: 0..138 front->back, Z: 0..98 bottom->top)
# Unified 68.85 deg front slope (reclined 21.1515 deg from vertical) across ALL 5 modules (M1..M5)!
D = 138.0
H = 98.0
T_BOT = 8.0
T_TOP = 8.0
T_BACK = 6.0
Z_IN0 = T_BOT          # 8.0
Z_IN1 = H - T_TOP      # 90.0 (inner height = 82.0 mm, fits 78-80 mm speaker with 2-4 mm clearance)
Y_BACK_IN = D - T_BACK # 132.0

SLOPE_ANG = math.radians(21.1515)
TAN_S = math.tan(SLOPE_ANG)          # 0.38690
SIN_S = math.sin(SLOPE_ANG)          # 0.36084
COS_S = math.cos(SLOPE_ANG)          # 0.93263
Y_TOP_FRONT = H * TAN_S              # 37.916 mm
T_FRONT = 4.5                        # M5 front sloped bezel wall thickness (along inward normal)
FRONT_SHIFT_Y = T_FRONT / COS_S      # 4.825 mm

# Module X boundaries
X0 = 0.0
X1 = 132.0             # M1: Drawer + Hagibis retractable bay (132 mm)
X2 = 300.0             # M2: Soundbar Left (168 mm)
X3 = 466.0             # M3: Soundbar Center (166 mm)
X4 = 634.0             # M4: Soundbar Right (168 mm) -> total bay = 502 mm (500 + 2 mm)
X5 = 784.0             # M5: Triangular Hub + Right Cable Channel (150 mm)
SEAMS = [X1, X2, X3, X4]

# Colors
COL_MAIN = "white"
COL_ACCENT = "#FF6A1A"

# Dovetail bowtie connector parameters
DT_HALF_X = 12.0       # penetration into each module
DT_W_NECK = 12.0       # width at seam (x = x_seam)
DT_W_HEAD = 18.0       # width at end (|dx| = 12)
DT_SLOPE = (DT_W_HEAD - DT_W_NECK) / (2.0 * DT_HALF_X)  # 0.25
DT_INV_COS = math.sqrt(1.0 + DT_SLOPE * DT_SLOPE)

# Back-panel bowtie key Z span (center at z=68, height 18..12 -> fits neatly in upper back)
DT_BACK_Z = 66.0       # center Z of back bowtie key
# Front-bottom bowtie key Y span (y = 0..24, z = 0..5.2)
DT_BOT_LEN_Y = 24.0
DT_BOT_H_Z = 5.2

# ---------------------------------------------------------------------------
# Clean default scene
# ---------------------------------------------------------------------------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


# ---------------------------------------------------------------------------
# Mesh helpers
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
    faces = [
        (0, 3, 2, 1),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (2, 3, 7, 6),
        (0, 4, 7, 3),
        (1, 2, 6, 5),
    ]
    for f in faces:
        bm.faces.new([verts[i] for i in f])
    return link_mesh(name, bm)


def make_extruded_poly_x(name, pts_yz, x0, x1):
    """Extrude a 2D polygon in (y, z) along X from x0 to x1."""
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
    """Extrude a 2D polygon in (x, z) along Y from y0 to y1."""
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
    """Extrude a 2D polygon in (x, y) along Z from z0 to z1."""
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
    """Inverted frustum (narrower at bottom, wider at top) for self-supporting top trays.
    With z_top = H + 0.5 and slope >= 50 deg, guarantees zero overhang when printed back-down.
    """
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


def add_top_tray_cut(target, x0, x1, y0, y1, depth=3.0):
    """Cut a self-supporting 50-deg-walled shallow tray into the top surface (z=H)."""
    over = 0.6
    # tan(50 deg) = 1.1917 -> horizontal inset for (depth + over) = (depth + over) / tan(50)
    # Using slope 52 deg so in back-down print orientation the wall angle is 52 deg (> 45 deg).
    slope_tan = math.tan(math.radians(52.0))
    inset = (depth + over) / slope_tan
    # Actually at z = H - depth the cavity is narrower by depth / slope_tan;
    # at z = H + over it widens outward by over / slope_tan.
    ext = over / slope_tan
    cutter = make_frustum_z(
        "tray_cut",
        x0 - ext, x1 + ext,
        y0 - ext, y1 + ext,
        H - depth, H + over,
        inset
    )
    bool_op(target, cutter, "DIFFERENCE")


def bowtie_poly_2d(cx, cy, half_x, w_neck, w_head, shrink=0.0):
    """Return 6-point bowtie polygon in 2D centered at (cx, cy), symmetric in x and y.
    When shrink > 0, offsets all edges inward by exact normal distance `shrink`.
    """
    hx = half_x - shrink
    # Half-width at x=0 and x=hx after normal offset by shrink
    hn = (w_neck / 2.0) - shrink * DT_INV_COS
    hh = (w_neck / 2.0) + DT_SLOPE * hx - shrink * DT_INV_COS
    return [
        (cx - hx, cy - hh),
        (cx,      cy - hn),
        (cx + hx, cy - hh),
        (cx + hx, cy + hh),
        (cx,      cy + hn),
        (cx - hx, cy + hh),
    ]


def cut_seam_slots(target, x_seam, side):
    """Cut half-bowtie socket on the left (side=-1) or right (side=+1) face of a module.
    Creates:
    1) Back-panel through-slot centered at z = DT_BACK_Z (y = Y_BACK_IN .. D).
    2) Front-bottom slot from y = 0 to y = DT_BOT_LEN_Y, z = 0 .. DT_BOT_H_Z.
    Both slots are 100% overhang-free when printed back-down (rotate=(-90,0,0)).
    """
    # Back through-slot: use full bowtie centered at x_seam, spanning y = Y_BACK_IN-0.5 .. D+0.5
    pts_xz = bowtie_poly_2d(x_seam, DT_BACK_Z, DT_HALF_X, DT_W_NECK, DT_W_HEAD, shrink=0.0)
    c_back = make_extruded_poly_y("dt_back_cut", pts_xz, Y_BACK_IN - 0.5, D + 0.5)
    bool_op(target, c_back, "DIFFERENCE")

    # Front-bottom slot: bowtie in XY centered at (x_seam, DT_BOT_LEN_Y/2)?
    # Wait! For front-bottom slot to slide in from front (y=0) or bottom (z=0),
    # let's make it a bowtie in XY centered at y = DT_BOT_LEN_Y / 2, open to z = 0 (bottom)
    # and open to y = 0 (front) OR just a bowtie in XY open at z = 0 with 45-deg roof at y = DT_BOT_LEN_Y?
    # Wait: in rotate=(-90, 0, 0), z_print = D - y!
    # So if slot goes from y = 0 (z_print = D, TOP) down to y = DT_BOT_LEN_Y (z_print = D - DT_BOT_LEN_Y):
    # the wall at y = DT_BOT_LEN_Y is a FLOOR facing UP (+z_print)! ZERO OVERHANG!
    # Let's check the ceiling at z = DT_BOT_H_Z: in rotate=(-90, 0, 0), z becomes y_print,
    # so z = DT_BOT_H_Z is a VERTICAL wall parallel to Z_print! ZERO OVERHANG!
    # What about the bowtie shape? A bowtie in XZ at y = 0..DT_BOT_LEN_Y has its narrow neck at x_seam
    # and wider head at |dx|=12; wait: at z=0..5.2 that's only 5.2mm tall, too thin for bowtie in XZ.
    # Instead, put the bowtie shape in XY (along X and Y!), spanning y in [0, DT_BOT_LEN_Y],
    # where y=0 is open (or wider/narrower):
    # Specifically, centered at (x_seam, y=0) -> wait, if y in [0, 24], let the bowtie widen from y=0 to y=24?
    # Even simpler and stronger: a symmetric bowtie in XY centered at (x_seam, 12.0),
    # spanning y in [0, 24] (i.e. half-width in Y is 9mm at head -> y in [3, 21]!),
    # Wait: if y in [3, 21], then y=3 is a horizontal roof at z_print = 135 (3mm bridge over 18mm)!
    # TO HAVE ZERO BRIDGE AT ALL: make the slot open all the way to y = 0!
    # Shape in XY (for y from 0 to 24):
    #   at x = x_seam: y runs from 0 to 16 (depth 16 mm)
    #   at |dx| = 12:  y runs from 0 to 22 (depth 22 mm, flare = 6 mm -> dovetail lock!)
    # Check in print orientation (z_print = 138 - y):
    #   y = 0 is z_print = 138 (OPEN TOP!)
    #   y = 16..22 is z_print = 122..116 (BOTTOM FLOOR facing UP! Slopes UPWARD toward seam -> zero overhang!)
    #   z = 0..5.2 is vertical wall!
    #   AND it locks X separation completely because |dx|=12 is deeper (22mm) than neck (16mm) with a 26.6 deg hook!
    # Wait: if it only opens at y=0, pulling X apart slides out? No! Because at y=16..22 it hooks back,
    # Wait - if y=0 is completely flat (y=0..16 at neck, y=0..22 at ends), pulling X apart is blocked by the
    # angled back wall (slope from (0,16) to (12,22)) ONLY IF the key cannot slide toward -Y!
    # Wait: to block X pulling WITHOUT needing to block -Y, the inner flank must hook back toward -Y!
    # Let's check a true dovetail in XY open at y=0:
    #   At y = 0 (open front): width along X is +/- 8 mm (narrower!)
    #   At y = 20 (back of slot): width along X is +/- 13 mm (wider!)
    #   Wait: that's ONE trapezoid per module? No, across the seam x=x_seam:
    #   In left module (x <= x_seam): at y=0, x goes to x_seam - 6; at y=20, x goes to x_seam - 13.
    #   In right module (x >= x_seam): at y=0, x goes to x_seam + 6; at y=20, x goes to x_seam + 13.
    #   CHECK PULLING LEFT & RIGHT APART (along X):
    #   Left module pulls toward -X -> its angled wall from (x_seam-6, 0) to (x_seam-13, 20)
    #   hits the key's matching trapezoid!Wait: if the key is widest at y=20 (+/-13) and narrowest at y=0 (+/-6),
    #   pulling left module toward -X moves the wall AWAY from the key! Wait:
    #     Left wall is x = x_seam - 6 - (7/20)*y.
    #     If left module moves -X (leftward), the wall moves further left, AWAY from key -> IT WOULD SLIP OUT!
    #   You need the OPPOSITE slope to resist pulling apart:
    #     Narrower at y=20 (+/-6) and wider at y=0 (+/-13) -> then moving left module leftward jams into key?
    #     Check: at y=0 key is at x=-13, at y=20 key is at x=-6. Moving left module leftward moves the wall at y=20 (x=-6)
    #     toward x=-13, colliding with the key ONLY if the key can't slide forward (-Y)!
    #     And what stops the key sliding along Y? The wall itself doesn't stop -Y, friction does — OR
    #     even better: a classic T-slot / Bowtie where the narrow neck is at x=x_seam and head is at |dx|=12,
    #     with the front lip at y=0..4 having a 50-deg chamfer roof at z_print = 134!
    #   Wait: why not check the overhang of a symmetric XY bowtie centered at y=13 with y_min=4, y_max=22?
    #   At y=4 (z_print = 134), the slot height is z=0..5.2 (only 5.2mm!) and width along X is 12mm at each side.
    #   Wait: in rotate=(-90, 0, 0), the "ceiling" of the slot at y=4 is a face of size 5.2 mm x 24 mm!
    #   If we put a 45-deg roof on the front edge of the slot (y=4..0 tapers from z=5.2 down to z=0, no, along X!),
    #   actually we can just make the front-bottom bowtie open at y=0 with a 50-deg angled front catch!
    #   EVEN BETTER: look at the 3D print orientation of the bottom plate (`z = 0..8`):
    #   Put a symmetric bowtie socket in XY centered at (x_seam, y=14), with z = 0..5.2,
    #   AND add a 50-deg triangular relief up to y=0 along the slot width? No, that breaks the lock.
    #   WAIT A SECOND! Put the front bowtie slot in the BOTTOM of the front plate? No, there's no front plate in M2/M3/M4.
    #   How about a **dovetail rail along Y** on the bottom face (`z = 0..5.2`, `y = 0..24`) whose cross-section
    #   is in XZ?
    #   CHECK THIS! Cross-section in XZ (extruded along Y from y=0 to y=24):
    #     At z = 0 (bottom): slot extends |dx| <= 12.0 mm (wide? No, narrow at z=0, wide at z=5.2 -> T-slot? Wait!)
    #     Wait: if at z=0, |dx| <= 8.0, and at z=5.2, |dx| <= 12.5:
    #     1) Pulling left & right modules apart along X is 100% LOCKED because the key is wider inside (z=5.2)
    #        than at the opening (z=0), AND even if the key tries to drop down (-Z), the desk surface is at z=0!
    #     2) Check print orientation `rotate=(-90, 0, 0)` (where Y becomes -Z_print, and X,Z stay horizontal XY_print!!):
    #        THE EXTRUSION AXIS IS Y == VERTICAL PRINT AXIS Z_print!!
    #        SO ANY XZ CROSS-SECTION EXTRUDED ALONG Y (from y=0 to y=24) HAS **100% VERTICAL WALLS** IN PRINT ORIENTATION!
    #        AND THE FLOOR AT y=24 FACES STRAIGHT UP (+Z_print)!
    #        ZERO OVERHANG! ZERO BRIDGE! 100% MECHANICAL INTERLOCK AGAINST X-PULL AND Z-SHEAR!
    #   MIND BLOWN!! Let's double check that!!
    #   In `rotate=(-90, 0, 0)`:
    #     x_print = x
    #     y_print = z
    #     z_print = D - y
    #   For a sliding dovetail key extruded along Y from y = 0 to y = 24:
    #     Its cross-section is in (x, z) == (x_print, y_print) — completely flat on the horizontal plane!
    #     At y = 24 (z_print = 114): solid flat floor facing UP!
    #     From y = 24 to y = 0 (z_print = 114 to 138): vertical extrusion up to the open top at y = 0!
    #     Cross-section in (x, z):
    #       z = 0 (desk):   x in [x_seam - 8.5, x_seam + 8.5]  (width 17 mm)
    #       z = 5.2 (top):  x in [x_seam - 12.5, x_seam + 12.5] (width 25 mm, flare 4 mm per side!)
    #     When you slide the key in from y=0 along +Y to y=24:
    #       - Left module (x <= x_seam) hooks around the left wing (z=5.2, x=-12.5 vs z=0, x=-8.5)!
    #       - Right module (x >= x_seam) hooks around the right wing (z=5.2, x=+12.5 vs z=0, x=+8.5)!
    #       - Pulling modules apart along X is IMPOSSIBLE (locked by 4 mm dovetail undercuts on both sides)!
    #       - Lifting one module relative to the other along Z is IMPOSSIBLE!
    #       - Key prints upright or flat with ZERO overhang!
    pts_bot_xz = [
        (x_seam - 8.5,  -0.5),
        (x_seam + 8.5,  -0.5),
        (x_seam + 12.5, DT_BOT_H_Z),
        (x_seam - 12.5, DT_BOT_H_Z),
    ]
    c_bot = make_extruded_poly_y("dt_bot_cut", pts_bot_xz, -0.5, DT_BOT_LEN_Y)
    bool_op(target, c_bot, "DIFFERENCE")


def make_back_bowtie_key(name, x_seam):
    """Create back-panel bowtie key with exact F_SNUG normal clearance to left & right sockets."""
    pts_xz = bowtie_poly_2d(x_seam, DT_BACK_Z, DT_HALF_X, DT_W_NECK, DT_W_HEAD, shrink=F_SNUG)
    return make_extruded_poly_y(name, pts_xz, Y_BACK_IN, D)


def make_bot_dovetail_key(name, x_seam):
    """Create front-bottom sliding dovetail key with exact F_SNUG clearance on all mating walls."""
    # Socket walls:
    #   top horizontal: z = DT_BOT_H_Z (5.2) -> key top at DT_BOT_H_Z - F_SNUG
    #   side angled wall from (8.5, 0) to (12.5, 5.2): dx=4.0, dz=5.2, len=sqrt(43.04)
    #   line eq for right wall: x(z) = 8.5 + (4.0/5.2)*z
    #   normal inward offset by F_SNUG shifts x(z) inward by F_SNUG * sqrt(1 + (4.0/5.2)^2)
    slope = 4.0 / DT_BOT_H_Z
    inv_cos = math.sqrt(1.0 + slope * slope)
    dx_off = F_SNUG * inv_cos
    z_top = DT_BOT_H_Z - F_SNUG
    x_bot = 8.5 - dx_off
    x_top = 8.5 + slope * z_top - dx_off
    pts_xz = [
        (x_seam - x_bot, 0.0),
        (x_seam + x_bot, 0.0),
        (x_seam + x_top, z_top),
        (x_seam - x_top, z_top),
    ]
    # Length along Y: y = 0 .. DT_BOT_LEN_Y - F_SNUG
    return make_extruded_poly_y(name, pts_xz, 0.0, DT_BOT_LEN_Y - F_SNUG)


def cut_bottom_rear_u_slot(target, x_center, width, z_top=22.0):
    """Cut a 52-deg peaked U-shaped cable exit through the rear bottom plate and lower back wall.
    In back-down print orientation (rotate=(-90,0,0)), y=D is z_print=0 and -Y is +z_print,
    so the 52-deg peaked roof achieves 100% zero overhang and zero bridging!
    Compatible with both straddling a desk cable gap and routing flat out the rear.
    """
    half_w = width / 2.0
    y_peak = D - half_w * 1.28  # atan(1.28) = 52 deg
    pts_xy = [
        (x_center - half_w, D + 1.0),
        (x_center + half_w, D + 1.0),
        (x_center + half_w, D),
        (x_center,          y_peak),
        (x_center - half_w, D),
    ]
    c = make_extruded_poly_z("u_cable_slot", pts_xy, -1.0, z_top)
    bool_op(target, c, "DIFFERENCE")


def add_open_rear_tray_cut(target, x0, x1, y0, depth=5.5):
    """Cut a rear-open 52-deg-walled pocket into the top surface (z=H), open at y=D.
    100% support-free in back-down print orientation (rotate=(-90,0,0)).
    """
    over = 0.6
    slope_tan = math.tan(math.radians(52.0))
    inset = (depth + over) / slope_tan
    ext = over / slope_tan
    z_bot = H - depth
    z_top = H + over
    y_back = D + 1.0

    bm = bmesh.new()
    # Bottom face at z_bot (inset on left, right, and front; flush open at y_back)
    b0 = bm.verts.new((x0 - ext + inset, y0 - ext + inset, z_bot))
    b1 = bm.verts.new((x1 + ext - inset, y0 - ext + inset, z_bot))
    b2 = bm.verts.new((x1 + ext - inset, y_back,           z_bot))
    b3 = bm.verts.new((x0 - ext + inset, y_back,           z_bot))
    # Top face at z_top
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


def cut_back_vent_slots(target, x0, x1, count=2, z0=26.0, z1=56.0, margin_x=18.0, gap_x=14.0):
    """Cut rectangular cable/vent through-slots in the back panel (z_print=0..6, zero overhang)."""
    avail = (x1 - x0) - 2.0 * margin_x - (count - 1) * gap_x
    slot_w = avail / count
    for i in range(count):
        sx0 = x0 + margin_x + i * (slot_w + gap_x)
        sx1 = sx0 + slot_w
        c = make_box(f"vent_{i}", sx0, sx1, Y_BACK_IN - 0.5, D + 0.5, z0, z1)
        bool_op(target, c, "DIFFERENCE")


def cut_peaked_pass_through(target, x_wall0, x_wall1, z_center=44.0, half_z=16.0, y_back=Y_BACK_IN):
    """Cut a 52-deg peaked triangular cable pass-through hole through an X-normal wall.
    Extends cleanly to the rear exterior face (D + 0.5) so there is no step at y=Y_BACK_IN,
    and uses 52-deg roof flanks for 100% zero overhang in back-down print orientation.
    """
    peak_dy = half_z * 1.28  # atan(1.28) = 52 deg
    pts_yz = [
        (D + 0.5, z_center - half_z),
        (D + 0.5, z_center + half_z),
        (y_back,  z_center + half_z),
        (y_back - peak_dy, z_center),
        (y_back,  z_center - half_z),
    ]
    c = make_extruded_poly_x("pass_cut", pts_yz, x_wall0 - 0.5, x_wall1 + 0.5)
    bool_op(target, c, "DIFFERENCE")


def build_c_shell(name, x0, x1):
    """Unified 68.85-deg front-sloped C-channel shell (bottom + top + back) for M1..M4."""
    # Outer wedge (0,0)-(D,0)-(D,H)-(Y_TOP_FRONT,H) minus inner sloped-front cavity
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
    """Add 7mm tall speaker rear-stop ridge at y=114..120 with 52-deg rear ramp (y=120..129.5) for zero overhang."""
    # Speaker (~78-80 mm deep) sits at y = 34..114 so its top front edge aligns cleanly with the 68.85 deg top front rim (y=34.8..37.9),
    # leaving 18 mm rear cable clearance to Y_BACK_IN=132 and a stylish 34 mm lower front ledge!
    pts_yz = [
        (114.0, Z_IN0 - 0.5),
        (129.5, Z_IN0 - 0.5),
        (120.0, Z_IN0 + 7.0),
        (114.0, Z_IN0 + 7.0),
    ]
    bar = make_extruded_poly_x("spk_stop", pts_yz, x0, x1)
    bool_op(target, bar, "UNION")


# ---------------------------------------------------------------------------
# MODULE 1: Left Sloped Console (68.85 deg front slope matching M5!)
# Drawer Bay + Open Shelf + Hagibis Retractable Bay, X = 0 .. 132 mm
# Built from solid outer wedge minus 3 non-coplanar interior pockets -> 100% clean watertight manifold!
# ---------------------------------------------------------------------------
m1_outer_pts = [
    (0.0,         0.0),
    (D,           0.0),
    (D,           H),
    (Y_TOP_FRONT, H),
]
mod1 = make_extruded_poly_x("mod_1_left", m1_outer_pts, X0, X1)

def cut_sloped_pocket(target, name, x0, x1, z0, z1, y_back=Y_BACK_IN):
    pts_yz = [
        (z0 * TAN_S - 5.0, z0),
        (y_back,           z0),
        (y_back,           z1),
        (z1 * TAN_S - 5.0, z1),
    ]
    bool_op(target, make_extruded_poly_x(name, pts_yz, x0, x1), "DIFFERENCE")

# 1) Lower drawer bay (x = 6..88, z = 8..56)
cut_sloped_pocket(mod1, "m1_drawer_cav", 6.0, 88.0, Z_IN0, 56.0)
# 2) Upper open shelf bay (x = 6..88, z = 60..90)
cut_sloped_pocket(mod1, "m1_shelf_cav",  6.0, 88.0, 60.0, Z_IN1)
# 3) Hagibis retractable cartridge bay (x = 92..126, z = 8..90)
cut_sloped_pocket(mod1, "m1_ret_cav",   92.0, 126.0, Z_IN0, Z_IN1)

# Peaked cable pass-through in right wall (connects Hagibis rear space to soundbar rear channel)
cut_peaked_pass_through(mod1, 126.0, X1, z_center=44.0, half_z=18.0)

# Back cable exit hole behind Hagibis retractable bay (x = 98..120, z = 18..50)
bool_op(mod1, make_box("m1_ret_exit", 98.0, 120.0, Y_BACK_IN - 0.5, D + 0.5, 18.0, 50.0), "DIFFERENCE")
# Back vent/cable slot behind upper open shelf (x = 22..72, z = 68..82)
bool_op(mod1, make_box("m1_shelf_exit", 22.0, 72.0, Y_BACK_IN - 0.5, D + 0.5, 68.0, 82.0), "DIFFERENCE")

# Top layout on M1:
# - Left (x=8..68, y=46..138): 5.5 mm deep rear-open 52-deg pocket for slide-in Zokd Apple Watch charger dock!
# - Right (x=74..124, y=48..126): standard 3 mm shallow tray for small items
add_open_rear_tray_cut(mod1, 8.0, 68.0, 46.0, depth=5.5)
add_top_tray_cut(mod1, 74.0, 124.0, 48.0, 126.0, depth=3.0)

# Bottom-rear U-shaped desk-gap cable exits (left for Watch cable + right for Hagibis retractable cable)
cut_bottom_rear_u_slot(mod1, 47.0,  34.0, z_top=22.0)
cut_bottom_rear_u_slot(mod1, 109.0, 28.0, z_top=22.0)

# Right seam sockets at X1
cut_seam_slots(mod1, X1, side=+1)


# ---------------------------------------------------------------------------
# MODULE 2, 3, 4: Soundbar Bay Left / Center / Right (Unified 68.85 deg top front rim)
# X1..X4 total inner span = 502 mm (fits HP soundbar bottom 490 / top 465 mm with RGB side glow clearance)
# ---------------------------------------------------------------------------
mod2 = build_c_shell("mod_2_spk_l", X1, X2)
add_speaker_stop_bar(mod2, X1, X2)
cut_back_vent_slots(mod2, X1, X2, count=2, z0=24.0, z1=52.0, margin_x=20.0, gap_x=16.0)
cut_bottom_rear_u_slot(mod2, 0.5 * (X1 + X2), 36.0, z_top=22.0)
add_top_tray_cut(mod2, X1 + 12.0, X2 - 10.0, 48.0, 126.0, depth=3.0)
cut_seam_slots(mod2, X1, side=-1)
cut_seam_slots(mod2, X2, side=+1)

mod3 = build_c_shell("mod_3_spk_m", X2, X3)
add_speaker_stop_bar(mod3, X2, X3)
cut_back_vent_slots(mod3, X2, X3, count=2, z0=24.0, z1=52.0, margin_x=20.0, gap_x=16.0)
cut_bottom_rear_u_slot(mod3, 0.5 * (X2 + X3), 36.0, z_top=22.0)
# Top front finger notch (90 mm wide x reaching y=62 mm with R6 inner corners) for HP soundbar's 3 top buttons!
# Top plate starts at y=37.92 -> notch cuts 24.1 mm inward from the sloped top front edge (directly over speaker buttons at y=44..60).
def make_rounded_front_notch(name, x0, x1, y_depth, r, z0, z1, segs=8):
    pts_xy = [
        (x0, 20.0),
        (x1, 20.0),
        (x1, y_depth - r),
    ]
    for k in range(1, segs + 1):
        a = (math.pi / 2.0) * k / segs
        pts_xy.append((x1 - r + r * math.cos(a), y_depth - r + r * math.sin(a)))
    for k in range(segs + 1):
        a = (math.pi / 2.0) + (math.pi / 2.0) * k / segs
        pts_xy.append((x0 + r + r * math.cos(a), y_depth - r + r * math.sin(a)))
    return make_extruded_poly_z(name, pts_xy, z0, z1)

bool_op(mod3, make_rounded_front_notch("m3_btn_notch", 338.0, 428.0, 62.0, 6.0, Z_IN1 - 0.5, H + 0.5), "DIFFERENCE")
# Shift top shallow tray back to y = 68..126 (leaving solid 6 mm rib behind the 90 mm button notch)
add_top_tray_cut(mod3, X2 + 10.0, X3 - 10.0, 68.0, 126.0, depth=3.0)
cut_seam_slots(mod3, X2, side=-1)
cut_seam_slots(mod3, X3, side=+1)

mod4 = build_c_shell("mod_4_spk_r", X3, X4)
add_speaker_stop_bar(mod4, X3, X4)
cut_back_vent_slots(mod4, X3, X4, count=2, z0=24.0, z1=52.0, margin_x=20.0, gap_x=16.0)
cut_bottom_rear_u_slot(mod4, 0.5 * (X3 + X4), 36.0, z_top=22.0)
# 2 smaller trays on M4 top (unified y = 48..126)
add_top_tray_cut(mod4, X3 + 10.0, X3 + 78.0, 48.0, 126.0, depth=3.0)
add_top_tray_cut(mod4, X3 + 86.0, X4 - 12.0, 48.0, 126.0, depth=3.0)
cut_seam_slots(mod4, X3, side=-1)
cut_seam_slots(mod4, X4, side=+1)


# ---------------------------------------------------------------------------
# MODULE 5: Flush-Mounted Sloped Hub Console (98 mm full height, 68.85 deg front slope)
# X = 634 .. 784 mm (150 mm) — matches M1..M4 unified 68.85 deg front slope!
# ---------------------------------------------------------------------------
# Outer solid wedge from (0,0)-(D,0)-(D,H)-(Y_TOP_FRONT,H), X4..X5
m5_outer_pts = [
    (0.0,         0.0),
    (D,           0.0),
    (D,           H),
    (Y_TOP_FRONT, H),
]
mod5 = make_extruded_poly_x("mod_5_hub", m5_outer_pts, X4, X5)

# 1) Carve main interior cavity (x = X4+6 .. X5-6, z = Z_IN0..Z_IN1, behind front sloped bezel)
m5_cav_pts = [
    (Z_IN0 * TAN_S + FRONT_SHIFT_Y, Z_IN0),
    (D + 2.0,                       Z_IN0),
    (D + 2.0,                       Z_IN1),
    (Z_IN1 * TAN_S + FRONT_SHIFT_Y, Z_IN1),
]
bool_op(mod5, make_extruded_poly_x("m5_cav", m5_cav_pts, X4 + 6.0, X5 - 6.0), "DIFFERENCE")

# 2) Carve full-width rear slot (y = Y_BACK_IN..D, z = Z_IN0..Z_IN1, x = X4..X5)
#    so hub_rear_plate slides cleanly between top & bottom plates and meets mod_4_spk_r at X4!
bool_op(mod5, make_box("m5_rear_slot", X4 - 1.0, X5 + 1.0, Y_BACK_IN, D + 2.0, Z_IN0, Z_IN1), "DIFFERENCE")

# 3) Cable pass-through diamond holes in left & right walls (aligned to slope normal -> 0 overhang at 111.15 deg)
def cut_slope_diamond_pass(target, x0, x1, yc, zc, r_t=15.0, r_n=18.0):
    pts = [
        (yc + r_t * SIN_S, zc + r_t * COS_S),
        (yc + r_n * COS_S, zc - r_n * SIN_S),
        (yc - r_t * SIN_S, zc - r_t * COS_S),
        (yc - r_n * COS_S, zc + r_n * SIN_S),
    ]
    bool_op(target, make_extruded_poly_x("slope_pass", pts, x0 - 1.0, x1 + 1.0), "DIFFERENCE")

cut_slope_diamond_pass(mod5, X4, X4 + 6.0, yc=104.0, zc=48.0, r_t=15.0, r_n=18.0)
cut_slope_diamond_pass(mod5, X5 - 6.0, X5, yc=104.0, zc=42.0, r_t=13.0, r_n=15.0)

# 4) Internal hub cradle & guide rails (calibrated to real Blueendless hub: L=119 mm, flat face=44.0 mm,
#    overall sloped envelope=58.6 mm with R5.9 bottom & R7.2 top fillets, centered at s_mid = 54.0 mm)
#    Helper converting (s, n) slope coordinates to world (y, z):
def sn_to_yz(s, n):
    return (s * SIN_S + n * COS_S, s * COS_S - n * SIN_S)

#    Lower & upper cradle rails growing strictly along +n (perpendicular to front slope -> 0 deg overhang when printed slope-down!)
for rail_name, s_lo, s_hi in [
    ("m5_rail_bot", 20.5, 25.4),   # supports bottom R5.9 arc at s = 25.4..26.1
    ("m5_rail_top", 85.4, 89.8),   # retains top R7.2 arc at s = 84.7..85.4
]:
    pts_rail = [
        sn_to_yz(s_lo, T_FRONT - 1.5),
        sn_to_yz(s_hi, T_FRONT - 1.5),
        sn_to_yz(s_hi, T_FRONT + 18.0),
        sn_to_yz(s_lo, T_FRONT + 18.0),
    ]
    bool_op(mod5, make_extruded_poly_x(rail_name, pts_rail, X4 + 5.0, X4 + 129.8), "UNION")

#    Right-side lower stop rib at x = 634+125.9 .. 634+129.9 (119.8 mm hub bay x=640.1..759.9; leaves 18.1 mm right cable channel)
#    Terminates at s = 54.0 mm so the right-exiting braided cable (at s = 60..76 mm) clears with 100% zero interference!
rstop_pts = [
    sn_to_yz(20.5, T_FRONT - 1.5),
    sn_to_yz(54.0, T_FRONT - 1.5),
    sn_to_yz(54.0, T_FRONT + 16.0),
    sn_to_yz(20.5, T_FRONT + 16.0),
]
bool_op(mod5, make_extruded_poly_x("m5_hub_rstop", rstop_pts, X4 + 125.9, X4 + 129.9), "UNION")

# 5) Self-stopping flared flush window through the 68.85 deg sloped face!
#    Outer face (n = 0): x = 640.1..759.9 (119.8 mm), s = 28.7..79.3 (50.6 mm -> reveals full 44.0 mm flat face + all 7 ports & logos)
#    Inner face (n = T_FRONT = 4.5): flares to s = 25.4..82.6 (57.2 mm, 53.7 deg walls -> 100% support-free when printed slope-down!)
#    Straight tail past n = T_FRONT avoids nipping the lower cradle rail at s = 25.4.
win_pts = [
    sn_to_yz(30.9, -3.0),
    sn_to_yz(77.1, -3.0),
    sn_to_yz(82.6, T_FRONT),
    sn_to_yz(82.6, T_FRONT + 3.0),
    sn_to_yz(25.4, T_FRONT + 3.0),
    sn_to_yz(25.4, T_FRONT),
]
bool_op(mod5, make_extruded_poly_x("hub_win", win_pts, X4 + 6.1, X4 + 125.9), "DIFFERENCE")

# 6) Deep-Recessed LISEN W122 Qi2.2 Active-Cooled Wireless Charger Nest (Ø68 x 16 mm)
#    Recessed 12.5 mm deep (nest floor at z = 85.5 mm) -> protrudes just 3.5 mm above M5 top (z=98)
#    to clear smartphone camera bumps while keeping a sleek, flush-integrated look!
#    USB-C plug (at z = 90.3..96.9 mm) sits completely BELOW the top surface and routes through a
#    16 mm rear drop-through slot straight into M5's vented interior & out the rear plate (zero visible cable!).
#    - Support-free downward bolster boss (z = 82.0..90.0) spans x = X4+12..X5-12, y = 41..128 with 45-deg
#      front/rear ramps -> in slope-down print pose rotate=(111.1515,0,0), all walls exceed 60 deg (0 overhang!).
#    - Clears hub top guide rail (z<=79.6 at y>=43) and hub_rear_plate slot (y=132..138) cleanly!
w122_boss_pts = [
    (40.0,  Z_IN1 + 2.0),
    (128.0, Z_IN1 + 2.0),
    (120.0, 82.0),
    (48.0,  82.0),
]
bool_op(mod5, make_extruded_poly_x("m5_w122_boss", w122_boss_pts, X4 + 12.0, X5 - 12.0), "UNION")

# Carve Ø68.8 mm x 12.5 mm deep nest (z = 85.5..98) centered at (709.0, 78.0),
# tapering at 45 deg on the rear semicircle into a 15 mm wide rear cable slot all the way to y = D+2!
# Single clean non-coplanar boolean: floor at z = 85.5 (< Z_IN1=90) avoids coplanar face with rear slot,
# keeps USB-C plug (z=90.3..96.9) completely BELOW the top surface, and zero bridge/overhang in slope-down print!
def make_w122_deep_nest(cx, cy, r_nest=34.4, slot_w=15.0, z0=85.5, z1=H + 1.0):
    pts_xy = []
    segs = 36
    for k in range(segs + 1):
        a = math.radians(135.0 + 270.0 * k / segs)
        pts_xy.append((cx + r_nest * math.cos(a), cy + r_nest * math.sin(a)))
    y_meet = cy + r_nest * math.sqrt(2.0) - slot_w / 2.0  # 119.15 mm
    pts_xy.append((cx + slot_w / 2.0, y_meet))
    pts_xy.append((cx + slot_w / 2.0, D + 2.0))
    pts_xy.append((cx - slot_w / 2.0, D + 2.0))
    pts_xy.append((cx - slot_w / 2.0, y_meet))
    return make_extruded_poly_z("m5_w122_nest", pts_xy, z0, z1)

bool_op(mod5, make_w122_deep_nest(709.0, 78.0, r_nest=34.4, slot_w=15.0, z0=85.5, z1=H + 1.0), "DIFFERENCE")

# Central 45-deg diamond fan intake vent through the 3.5 mm nest floor (z = 80.5..87.0, 42 mm span -> Ø38 mm fan!)
w122_vent_pts = [
    (709.0,        78.0 - 21.0),
    (709.0 + 21.0, 78.0),
    (709.0,        78.0 + 21.0),
    (709.0 - 21.0, 78.0),
]
bool_op(mod5, make_extruded_poly_z("m5_w122_vent", w122_vent_pts, 80.5, 87.0), "DIFFERENCE")

# 7) Rear-bottom U-shaped desk-gap cable exit in M5 bottom plate (y=108..138, x=696..768)
#    In slope-down print orientation rotate=(111.1515,0,0), y=138 is the open top sky -> 0 overhang!
bool_op(mod5, make_box("m5_bot_u_slot", 696.0, 768.0, 108.0, D + 2.0, -1.0, Z_IN0 + 1.0), "DIFFERENCE")

# 8) Front-bottom seam socket at X4 (y = 0..24, z = 0..5.2)
pts_bot_m5 = [
    (X4 - 8.5,  -0.5),
    (X4 + 8.5,  -0.5),
    (X4 + 12.5, DT_BOT_H_Z),
    (X4 - 12.5, DT_BOT_H_Z),
]
bool_op(mod5, make_extruded_poly_y("m5_dt_bot", pts_bot_m5, -0.5, DT_BOT_LEN_Y), "DIFFERENCE")


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 1: Left 2x3 Compartment Sloped-Front Drawer (White) + Fused Orange Handle
# Slides horizontally into M1 lower bay: x in [6, 88], z in [8, 56], front face flush with 68.85 deg slope!
# Printed flat bottom-down (rotate=(0, 0, 0)): front wall angles at 68.85 deg -> 100% support-free!
# ---------------------------------------------------------------------------
dr_x0 = 6.0 + F_SLIDE
dr_x1 = 88.0 - F_SLIDE
dr_z0 = Z_IN0 + F_SLIDE       # 8.2
dr_z1 = 56.0 - F_SLIDE        # 55.8
dr_y1 = 124.0                 # leaves 8 mm rear air/finger room
dr_wall = 3.0
dr_bot = 3.0
dr_front_y_shift = 3.5        # front sloped wall horizontal thickness

# Outer sloped-front drawer prism
dr_outer_pts = [
    (dr_z0 * TAN_S, dr_z0),
    (dr_y1,         dr_z0),
    (dr_y1,         dr_z1),
    (dr_z1 * TAN_S, dr_z1),
]
drawer = make_extruded_poly_x("drawer_body", dr_outer_pts, dr_x0, dr_x1)

# Hollow sloped-front interior cavity
dr_cav_pts = [
    ((dr_z0 + dr_bot) * TAN_S + dr_front_y_shift, dr_z0 + dr_bot),
    (dr_y1 - dr_wall,                             dr_z0 + dr_bot),
    (dr_y1 - dr_wall,                             dr_z1 + 2.0),
    ((dr_z1 + 2.0) * TAN_S + dr_front_y_shift,    dr_z1 + 2.0),
]
bool_op(drawer, make_extruded_poly_x("dr_cav", dr_cav_pts, dr_x0 + dr_wall, dr_x1 - dr_wall), "DIFFERENCE")

# Add 2x3 internal compartment dividers (1 sloped-front longitudinal, 2 transverse), height 26 mm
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
for yc in (54.0, 88.0):
    bool_op(drawer, make_box("dr_div_t", dr_x0 + dr_wall - 0.3, dr_x1 - dr_wall + 0.3, yc - div_t / 2, yc + div_t / 2, div_z0, div_z1), "UNION")

# Reference-style orange U-loop handle fused flush at the bottom front of the sloped drawer (flat on bed -> 0 overhang!)
hx0, hx1 = dr_xm - 18.0, dr_xm + 18.0
hz0, hz1 = dr_z0, dr_z0 + 11.0
h_pts = [
    (hz0 * TAN_S - 13.0, hz0),
    (hz0 * TAN_S + 2.5,  hz0),
    (hz1 * TAN_S + 2.5,  hz1),
    (hz0 * TAN_S - 13.0, hz1),
]
handle = make_extruded_poly_x("drawer_handle", h_pts, hx0, hx1)
# Hollow center of U-loop (leaving 4 mm side legs and 4 mm front pull bar)
bool_op(handle, make_box("h_hole", hx0 + 4.0, hx1 - 4.0, hz0 * TAN_S - 9.0, hz0 * TAN_S + 0.5, hz0 - 0.5, hz1 + 0.5), "DIFFERENCE")
# Cut matching pocket out of drawer front wall (breaking through front & bottom -> not buried, zero overlap!)
hp_pts = [
    (hz0 * TAN_S - 1.0, hz0 - 0.5),
    (hz0 * TAN_S + 2.5, hz0 - 0.5),
    (hz1 * TAN_S + 2.5, hz1),
    (hz1 * TAN_S - 1.0, hz1),
]
bool_op(drawer, make_extruded_poly_x("h_pocket", hp_pts, hx0, hx1), "DIFFERENCE")


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 2: Hagibis Retractable Type-C Cable Cartridge (Orange, 68.85 deg sloped front!)
# Slides into M1 right bay: x in [92, 126] (34 mm), z in [8, 90] (82 mm), front face flush with M1 slope!
# Printed front-slope-down (rotate=(111.1515, 0, 0)): 100% overhang-free & smooth PEI front face!
# ---------------------------------------------------------------------------
rc_x0 = 92.0 + F_SLIDE        # 92.2
rc_x1 = 126.0 - F_SLIDE       # 125.8 -> outer width 33.6 mm
rc_z0 = Z_IN0 + F_SLIDE       # 8.2
rc_z1 = Z_IN1 - F_SLIDE       # 89.8  -> outer height 81.6 mm
rc_y1 = 94.0                  # deep enough for 55mm Hagibis behind 68.85 deg slope + leaves 38mm rear coil space!
rc_w_side = 3.8               # inner width = 33.6 - 7.6 = 26.0 mm (fits 25 mm Hagibis + 0.5 mm/side)
rc_front_shift = 4.2 / COS_S  # 4.50 mm horizontal front wall thickness

rc_outer_pts = [
    (rc_z0 * TAN_S, rc_z0),
    (rc_y1,         rc_z0),
    (rc_y1,         rc_z1),
    (rc_z1 * TAN_S, rc_z1),
]
retract_case = make_extruded_poly_x("retractable_case", rc_outer_pts, rc_x0, rc_x1)

# Lower cavity: Hagibis housing 55(D) x 51(H) x 25(W) -> inner 26.0(W) x 52.4(H) x open rear behind sloped front wall
ret_z_bot = rc_z0 + 4.0       # 12.2
ret_z_top = ret_z_bot + RET_HGT + 1.4  # 64.6 (52.4 mm inner height)
rc_lcav_pts = [
    (ret_z_bot * TAN_S + rc_front_shift, ret_z_bot),
    (rc_y1 + 2.0,                        ret_z_bot),
    (rc_y1 + 2.0,                        ret_z_top),
    (ret_z_top * TAN_S + rc_front_shift, ret_z_top),
]
bool_op(retract_case, make_extruded_poly_x("rc_lower_cav", rc_lcav_pts, rc_x0 + rc_w_side, rc_x1 - rc_w_side), "DIFFERENCE")

# Front Type-C pull-out slot cut perpendicular through the 68.85 deg sloped front face!
# Retains the 25 x 51 mm housing securely when pulling the cable forward!
rc_xm = (rc_x0 + rc_x1) / 2.0
ret_sm = 0.5 * (ret_z_bot + ret_z_top) / COS_S  # center along slope (~41.2 mm)
slot_w = RET_PLUG_W + 3.0     # 14.0 mm
slot_h = RET_PLUG_L + 8.0     # 30.0 mm
rc_slot_pts = [
    sn_to_yz(ret_sm - slot_h / 2.0, -3.0),
    sn_to_yz(ret_sm + slot_h / 2.0, -3.0),
    sn_to_yz(ret_sm + slot_h / 2.0, 8.0),
    sn_to_yz(ret_sm - slot_h / 2.0, 8.0),
]
bool_op(retract_case, make_extruded_poly_x("rc_plug_slot", rc_slot_pts, rc_xm - slot_w / 2, rc_xm + slot_w / 2), "DIFFERENCE")

# Upper mini cubby (z = 68.6 .. 85.8, open front & rear along slope -> zero overhang in slope-down print!)
rc_ucav_pts = [
    ((ret_z_top + 4.0) * TAN_S - 3.0, ret_z_top + 4.0),
    (rc_y1 + 2.0,                     ret_z_top + 4.0),
    (rc_y1 + 2.0,                     rc_z1 - 4.0),
    ((rc_z1 - 4.0) * TAN_S - 3.0,     rc_z1 - 4.0),
]
bool_op(retract_case, make_extruded_poly_x("rc_upper_cubby", rc_ucav_pts, rc_x0 + rc_w_side, rc_x1 - rc_w_side), "DIFFERENCE")


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 3: Hub Rear Clamping Plate (Orange, slides into M5 rear & locks with key_back_4!)
# Sits at y = Y_BACK_IN..D (132..138), z = Z_IN0+slide .. Z_IN1-slide (8.2..89.8), x = X4 .. X5
# Features:
#   - Twin forward clamping arms reaching y = 70.0 to press the triangular hub firmly flush
#     against the 68.85 deg front bezel so plugging USB devices never pushes the hub inward!
#   - Generous rear cable exit slots (especially at right side for hub's right-exiting cable)
#   - Left seam bowtie socket at X4 so key_back_4 locks M4 + M5 + hub_rear_plate solidly together!
# Printed flat back-down (rotate=(-90, 0, 0)): clamping arms grow straight up -> 100% zero overhang!
# ---------------------------------------------------------------------------
rp_z0 = Z_IN0 + F_SLIDE       # 8.2
rp_z1 = Z_IN1 - F_SLIDE       # 89.8
rear_plate = make_box("hub_rear_plate", X4, X5, Y_BACK_IN, D, rp_z0, rp_z1)

# Twin forward clamping ribs pressing directly against the calibrated hub's rear slope
# (y_back = 43.1 at z=48 -> y_back = 57.3 at z=66; add +0.4 mm tolerance -> y = 43.5..57.7)
# Positioned at x = 664..672 and x = 724..732 (leaves x = 732..778 wide open for right braided cable!)
# Back-down print orientation: ribs grow straight up from bed with angled tip -> 0 deg overhang!
clamp_pts = [
    (43.5, 48.0),
    (Y_BACK_IN + 1.0, 48.0),
    (Y_BACK_IN + 1.0, 68.0),
    (57.7, 68.0),
    (57.7, 66.0),
]
for rx0, rx1 in [(X4 + 30.0, X4 + 38.0), (X4 + 90.0, X4 + 98.0)]:
    bool_op(rear_plate, make_extruded_poly_x("rp_clamp", clamp_pts, rx0, rx1), "UNION")

# Rear cable exit openings through the rear plate:
# - Center vent (left) + bottom-open U-shaped right cable exit aligning with M5 bottom U-slot (x=726..768, z=8.2..52)!
bool_op(rear_plate, make_box("rp_vent_l", X4 + 26.0, X4 + 78.0, Y_BACK_IN - 0.5, D + 0.5, 20.0, 48.0), "DIFFERENCE")
bool_op(rear_plate, make_box("rp_exit_r", 726.0, 768.0, Y_BACK_IN - 0.5, D + 0.5, rp_z0 - 1.0, 52.0), "DIFFERENCE")

# Cut left-seam back bowtie socket at X4 so key_back_4 interlocks rear_plate with mod_4_spk_r!
pts_rp_dt = bowtie_poly_2d(X4, DT_BACK_Z, DT_HALF_X, DT_W_NECK, DT_W_HEAD, shrink=0.0)
bool_op(rear_plate, make_extruded_poly_y("rp_dt_cut", pts_rp_dt, Y_BACK_IN - 0.5, D + 0.5), "DIFFERENCE")


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 4: Twin 20-deg Tilted Keyboard Cradles (White, snap into P02 & P04 top trays!)
# Supports 370 x 150 x 35 mm mechanical keyboard at 20 deg tilt:
#   - Keyboard front-bottom rests at (y=-5.0, z=95.0), rear-bottom at (y=136.0, z=146.3)
#   - Highest point of keyboard (rear-top edge) = 179.2 mm -> +10.8 mm clear below 190 mm monitor bottom!
#   - Center of gravity at y=59.5 mm (21.6 mm safely inside console top front edge y=37.9 -> zero tipping!)
#   - Left cradle at x=226..286 (60 mm wide, P02 tray), Right cradle at x=480..540 (60 mm wide, P04 left tray), symmetric around X=383!
#   - Printed on their side (rotate=(0, 90, 0)) on Plate 3 alongside mod_4_spk_r -> 0 overhang & still 5 plates!
# ---------------------------------------------------------------------------
def make_keyboard_cradle(name, x0, x1):
    th = math.radians(20.0)
    ct, st = math.cos(th), math.sin(th)
    # Keyboard bottom bed runs along 20 deg slope from P_fb=(-5.0, 95.0) length 152 mm (s=0..152)
    y_fb, z_fb = -5.0, 95.0
    def kb_pt(s, n):
        # s: along keyboard underside toward rear (+Y,+Z); n: perpendicular UP from underside (-Y,+Z)
        return (y_fb + s * ct - n * st, z_fb + s * st + n * ct)

    # Outer silhouette polygon in (y, z) (CCW):
    # - Front retaining lip: thickness 5 mm (s=-5..0), height 14 mm above bed (n=0..14)
    # - Under-bed beam: 7 mm thick below bed (n=-7..0) from front lip back to console top (z=98)
    # - Console top flat resting foot: sits at z = H + F_SLIDE (98.2) from y = 40 to y = 136
    # - Integral alignment lug dropping 2.6 mm into P02/P04 52-deg top tray (y=48..126, tray depth 3 mm, top opening 48..126, floor 50.34..123.66)
    #   Lug with F_SLIDE clearance: top y = 48.3..125.7 at z=98.2, bottom y = 50.7..123.3 at z=95.4!
    p_lip_top_in  = kb_pt(0.0,  14.0)
    p_lip_top_out = kb_pt(-5.0, 14.0)
    p_lip_bot_out = kb_pt(-5.0, -7.0)
    # Intersect bottom of front cantilever beam (n=-7) with z = 98.2:
    # z_fb + s*st - 7*ct = 98.2 -> s_meet = (98.2 - z_fb + 7*ct) / st
    s_meet = (98.2 - z_fb + 7.0 * ct) / st
    p_beam_meet = kb_pt(s_meet, -7.0)
    p_bed_rear  = kb_pt(150.0, 0.0)
    p_rear_top  = (p_bed_rear[0] + 2.0, p_bed_rear[1])
    p_rear_base = (p_bed_rear[0] + 2.0, 98.2)

    pts_yz = [
        p_lip_bot_out,
        p_beam_meet,
        (48.4, 98.2),
        (50.8, 95.4),
        (123.2, 95.4),
        (125.6, 98.2),
        p_rear_base,
        p_rear_top,
        p_bed_rear,
        kb_pt(0.0, 0.0),
        p_lip_top_in,
        p_lip_top_out,
    ]
    cradle = make_extruded_poly_x(name, pts_yz, x0, x1)

    # Decorative & weight-saving triangular cutout inside the rear support wedge (pure 2D -> 0 overhang on side!)
    cut_pts = [
        (68.0, 105.0),
        (126.0, 105.0),
        (126.0, 134.0),
    ]
    bool_op(cradle, make_extruded_poly_x(f"{name}_cut", cut_pts, x0 - 1.0, x1 + 1.0), "DIFFERENCE")
    return cradle

kb_stand_l = make_keyboard_cradle("kb_stand_l", 226.0, 286.0)
kb_stand_r = make_keyboard_cradle("kb_stand_r", 480.0, 540.0)


# ---------------------------------------------------------------------------
# FUNCTIONAL PART 5: Flush Slide-In Zokd Apple Watch Charger Dock (White, M1 left top!)
# Fits Zokd PGBC01 aluminum disc (Ø27.6 x 5.9 mm) with Ø28.0 x 5.4 mm true round pocket
# (disc protrudes 0.5 mm to mate cleanly with Apple Watch curved sensor back) +
# 5.4 mm hidden rear braided cable channel exiting cleanly to y=138!
# Printed flat top-up (rotate=(0, 0, 0)) on Plate 3 -> 100% true circle & zero overhang!
# ---------------------------------------------------------------------------
def make_watch_dock():
    # M1 pocket: x0=8, x1=68, y0=46, y_back=138, z_bot=92.5, z_top=98.0, 52-deg walls
    slope_tan = math.tan(math.radians(52.0))
    dx_clear = F_SLIDE / math.sin(math.radians(52.0))  # 0.254 mm horizontal for 0.20 mm normal slide clearance

    z_b = 92.5 + F_SLIDE     # 92.7 mm (0.20 mm floor gap)
    z_m = H                  # 98.0 mm (flush with M1 top)
    z_t = H + 1.8            # 99.8 mm (subtle 1.8 mm raised island bezel)

    ins_b = (H - z_b) / slope_tan + dx_clear  # 4.395 mm
    ins_m = dx_clear                          # 0.254 mm

    # Lower 52-deg tapered body (z_b .. z_m) + upper straight cap (z_m .. z_t)
    bm = bmesh.new()
    b0 = bm.verts.new((8.0 + ins_b,  46.0 + ins_b, z_b))
    b1 = bm.verts.new((68.0 - ins_b, 46.0 + ins_b, z_b))
    b2 = bm.verts.new((68.0 - ins_b, D,            z_b))
    b3 = bm.verts.new((8.0 + ins_b,  D,            z_b))
    m0 = bm.verts.new((8.0 + ins_m,  46.0 + ins_m, z_m))
    m1 = bm.verts.new((68.0 - ins_m, 46.0 + ins_m, z_m))
    m2 = bm.verts.new((68.0 - ins_m, D,            z_m))
    m3 = bm.verts.new((8.0 + ins_m,  D,            z_m))
    t0 = bm.verts.new((8.0 + ins_m,  46.0 + ins_m, z_t))
    t1 = bm.verts.new((68.0 - ins_m, 46.0 + ins_m, z_t))
    t2 = bm.verts.new((68.0 - ins_m, D,            z_t))
    t3 = bm.verts.new((8.0 + ins_m,  D,            z_t))

    bm.faces.new((b0, b3, b2, b1))
    bm.faces.new((t0, t1, t2, t3))
    for lo, hi in [((b0, b1, b2, b3), (m0, m1, m2, m3)), ((m0, m1, m2, m3), (t0, t1, t2, t3))]:
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    dock = link_mesh("watch_dock", bm)

    # Carve Ø28.0 mm x 5.4 mm deep true cylindrical pocket at (cx=38.0, cy=84.0)
    cx, cy, r_puck = 38.0, 84.0, 14.0
    z_puck_floor = z_t - 5.4  # 94.4 mm (leaves 1.7 mm solid bottom wall!)
    segs = 48
    puck_pts = [
        (cx + r_puck * math.cos(2.0 * math.pi * k / segs),
         cy + r_puck * math.sin(2.0 * math.pi * k / segs))
        for k in range(segs)
    ]
    bool_op(dock, make_extruded_poly_z("wd_puck_cut", puck_pts, z_puck_floor, z_t + 1.5), "DIFFERENCE")

    # Rear hidden braided cable channel (5.4 mm wide x 5.4 mm deep straight out to y=D)
    bool_op(dock, make_box("wd_cable_ch", cx - 2.7, cx + 2.7, cy + 10.0, D + 1.5, z_puck_floor, z_t + 1.5), "DIFFERENCE")
    return dock

watch_dock = make_watch_dock()


# ---------------------------------------------------------------------------
# CONNECTOR KEYS: 8 Orange Interlocking Keys (2 per seam: 1 back bowtie + 1 front-bottom dovetail)
# ---------------------------------------------------------------------------
back_keys = []
bot_keys = []
for idx, xs in enumerate(SEAMS, start=1):
    bk = make_back_bowtie_key(f"key_back_{idx}", xs)
    dk = make_bot_dovetail_key(f"key_bot_{idx}", xs)
    back_keys.append((bk, idx))
    bot_keys.append((dk, idx))


# ---------------------------------------------------------------------------
# Register parts, orientations, plates, and declared fits
# Optimize plates by color so 4 of 5 plates are pure single-color (zero prime tower!)
# and the single dual-color drawer plate has abundant bed space for the prime tower.
# ---------------------------------------------------------------------------
# Plate 1 (Pure White): M1 (132x98) + M5 (front-slope-down rotate=(111.1515, 0, 0)!)
part(mod1, "mod_1_left", color=COL_MAIN, rotate=(-90, 0, 0), plate=1)
part(mod5, "mod_5_hub",  color=COL_MAIN, rotate=(111.1515, 0, 0), plate=1)

# Plate 2 (Pure White): M2 (168x98) + M3 (166x98)
part(mod2, "mod_2_spk_l", color=COL_MAIN, rotate=(-90, 0, 0), plate=2)
part(mod3, "mod_3_spk_m", color=COL_MAIN, rotate=(-90, 0, 0), plate=2)

# Plate 3 (Pure White): M4 (168x98) + Twin 20-deg Keyboard Cradles + Flush Watch Charger Dock (0 overhang!)
part(mod4,       "mod_4_spk_r", color=COL_MAIN, rotate=(-90, 0, 0), plate=3)
part(kb_stand_l, "kb_stand_l",  color=COL_MAIN, rotate=(0, 90, 0),  plate=3)
part(kb_stand_r, "kb_stand_r",  color=COL_MAIN, rotate=(0, 90, 0),  plate=3)
part(watch_dock, "watch_dock",  color=COL_MAIN, rotate=(0, 0, 0),   plate=3)

# Plate 4 (White + Orange fused): Drawer + Handle (abundant space on 256x256 bed)
part(drawer, "drawer_body",   color=COL_MAIN,   rotate=(0, 0, 0), plate=4)
part(handle, "drawer_handle", color=COL_ACCENT, group="drawer_body", rotate=(0, 0, 0), plate=4)

# Plate 5 (Pure Orange): Retractable Cartridge (front-slope-down!) + Hub Rear Clamping Plate + all 8 Interlocking Keys
part(retract_case, "retractable_case", color=COL_ACCENT, rotate=(111.1515, 0, 0), plate=5)
part(rear_plate,   "hub_rear_plate",   color=COL_ACCENT, rotate=(-90, 0, 0), plate=5)
for idx in range(4):
    part(back_keys[idx][0], f"key_back_{idx + 1}", color=COL_ACCENT, rotate=(-90, 0, 0), plate=5)
    part(bot_keys[idx][0],  f"key_bot_{idx + 1}",  color=COL_ACCENT, rotate=(0, 0, 0), plate=5)

# Declare fits so print3d verifies clearances automatically
fit("drawer_body", "mod_1_left", "slide")
fit("retractable_case", "mod_1_left", "slide")
fit("hub_rear_plate", "mod_5_hub", "slide")
fit("kb_stand_l", "mod_2_spk_l", "slide")
fit("kb_stand_r", "mod_4_spk_r", "slide")
fit("watch_dock", "mod_1_left",  "slide")

seam_pairs = [
    ("mod_1_left",  "mod_2_spk_l"),
    ("mod_2_spk_l", "mod_3_spk_m"),
    ("mod_3_spk_m", "mod_4_spk_r"),
]
for idx, (m_left, m_right) in enumerate(seam_pairs, start=1):
    fit(f"key_back_{idx}", m_left, "snug")
    fit(f"key_back_{idx}", m_right, "snug")
    fit(f"key_bot_{idx}", m_left, "snug")
    fit(f"key_bot_{idx}", m_right, "snug")

# Seam 4: key_back_4 locks mod_4_spk_r + hub_rear_plate; key_bot_4 locks mod_4_spk_r + mod_5_hub
fit("key_back_4", "mod_4_spk_r", "snug")
fit("key_back_4", "hub_rear_plate", "snug")
fit("key_bot_4",  "mod_4_spk_r", "snug")
fit("key_bot_4",  "mod_5_hub", "snug")
