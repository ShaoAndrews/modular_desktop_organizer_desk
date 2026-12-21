"""Blender 5.1 headless renderer for Modular Desktop Organizer:
1) Photorealistic studio desk hero render (with soundbar, triangular hub, Hagibis cable, accessories)
2) Clean white-background assembly manual renders (Front/Rear overview, P01-P10 catalog, Steps 01-08)
   in the visual style of Hybrid_Assembly_Guide_EN.pdf (grey reference parts + coloured new parts),
   plus exact 3D->2D camera projection coordinates for arrows and part callouts.
"""

import json
import math
import os
import bpy
import bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

JOB_DIR = r"C:\Users\Windows\print3d\jobs\modular_desktop_organizer_desk"
ASM_DIR = os.path.join(JOB_DIR, "mesh", "assembly")
OUT_DIR = os.path.join(JOB_DIR, "guide_assets")
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Reset scene & configure EEVEE
# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 64
if hasattr(scene.eevee, "use_gtao"):
    scene.eevee.use_gtao = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = -0.05

# Subtle cool-neutral ambient world (SUN lights drive crisp 3D shading!)
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn.clear()
bg = wn.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.90, 0.93, 0.95, 1.0)
bg.inputs["Strength"].default_value = 0.28
wout = wn.new("ShaderNodeOutputWorld")
world.node_tree.links.new(bg.outputs["Background"], wout.inputs["Surface"])


# ---------------------------------------------------------------------------
# Materials with built-in Ambient Occlusion crease shading for crisp 3D depth
# ---------------------------------------------------------------------------
def make_mat(name, color, rough=0.42, metallic=0.0, coat=0.0, ao_strength=0.32, ao_dist=18.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = ao_dist
    ao.inputs["Color"].default_value = (*color, 1.0)

    dark_col = (color[0] * (1.0 - ao_strength), color[1] * (1.0 - ao_strength), color[2] * (1.0 - ao_strength), 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = dark_col
    mix.inputs["B"].default_value = (*color, 1.0)

    nt.links.new(ao.outputs["AO"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return m


def make_wood_mat(name):
    """Procedural warm oak desk surface with subtle grain & contact AO."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (0.0025, 0.022, 0.01)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.65
    noise.inputs["Distortion"].default_value = 1.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.34, 0.19, 0.09, 1.0)
    ramp.color_ramp.elements[1].position = 0.74
    ramp.color_ramp.elements[1].color = (0.58, 0.37, 0.20, 1.0)

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 35.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.55

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.48
    return m


def make_emissive_mat(name, color, strength=3.2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.20
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    return m


MAT_WHITE = make_mat("PLA_White", (0.86, 0.87, 0.88), rough=0.40, coat=0.06, ao_strength=0.35, ao_dist=22.0)
MAT_ORANGE = make_mat("PLA_Orange", (0.94, 0.31, 0.04), rough=0.35, coat=0.08, ao_strength=0.30, ao_dist=16.0)
MAT_GREY_REF = make_mat("Ref_Grey", (0.44, 0.47, 0.50), rough=0.50, ao_strength=0.38, ao_dist=22.0)
MAT_NEW_TEAL = make_mat("New_Teal", (0.14, 0.60, 0.57), rough=0.36, coat=0.08, ao_strength=0.32, ao_dist=20.0)
MAT_SPEAKER = make_mat("Speaker_Black", (0.045, 0.048, 0.055), rough=0.34, coat=0.08, ao_strength=0.42)
MAT_SPEAKER_GRILLE = make_mat("Speaker_Grille", (0.028, 0.030, 0.035), rough=0.72, ao_strength=0.35)
MAT_SPEAKER_CONE = make_mat("Speaker_Cone", (0.065, 0.068, 0.078), rough=0.55, ao_strength=0.25)
MAT_SPEAKER_KNOB = make_mat("Speaker_Knob", (0.09, 0.095, 0.11), rough=0.22, metallic=0.82, ao_strength=0.20)
MAT_SPEAKER_TRIM = make_mat("Speaker_Trim", (0.68, 0.70, 0.74), rough=0.22, metallic=0.88, ao_strength=0.15)
MAT_SPEAKER_LED = make_emissive_mat("Speaker_LED_Blue", (0.08, 0.38, 1.00), strength=4.2)
MAT_RGB_PURP = make_emissive_mat("RGB_Purple", (0.62, 0.12, 1.00), strength=4.0)
MAT_RGB_PINK = make_emissive_mat("RGB_Pink",   (1.00, 0.12, 0.68), strength=4.0)
MAT_RGB_YEL  = make_emissive_mat("RGB_Yellow", (1.00, 0.86, 0.08), strength=4.2)
MAT_RGB_ORG  = make_emissive_mat("RGB_Orange", (1.00, 0.36, 0.05), strength=4.2)
MAT_RGB_RED  = make_emissive_mat("RGB_Red",    (1.00, 0.06, 0.16), strength=4.2)
MAT_RGB_BLUE = make_emissive_mat("RGB_Blue",   (0.12, 0.35, 1.00), strength=4.2)
MAT_HUB_ALU  = make_mat("Hub_SilverAlu", (0.52, 0.54, 0.57), rough=0.28, metallic=0.82, ao_strength=0.22)
MAT_HUB_RIM  = make_mat("Hub_PortRim",   (0.32, 0.34, 0.37), rough=0.38, metallic=0.35, ao_strength=0.25)
MAT_HUB_PORT = make_mat("Hub_Port", (0.020, 0.022, 0.026), rough=0.50, ao_strength=0.20)
MAT_HUB_ORG  = make_mat("Hub_USBOrange", (0.88, 0.28, 0.03), rough=0.32, ao_strength=0.10)
MAT_HUB_SILK = make_mat("Hub_Silkscreen", (0.76, 0.78, 0.80), rough=0.40, ao_strength=0.05)
MAT_HUB_END  = make_mat("Hub_BlackEndcap", (0.04, 0.042, 0.046), rough=0.48, ao_strength=0.25)
MAT_CABLE = make_mat("Cable_Black", (0.045, 0.048, 0.052), rough=0.52, ao_strength=0.25)
MAT_RET_WHITE = make_mat("Retract_White", (0.91, 0.92, 0.94), rough=0.26, coat=0.18, ao_strength=0.25)
MAT_METAL = make_mat("Metal_Silver", (0.80, 0.82, 0.85), rough=0.18, metallic=0.95, ao_strength=0.10)
MAT_WOOD = make_wood_mat("Desk_Oak")
MAT_WALL = make_mat("Studio_Wall", (0.80, 0.83, 0.82), rough=0.88, ao_strength=0.20, ao_dist=60.0)
MAT_PAD = make_mat("Wireless_Pad", (0.10, 0.11, 0.13), rough=0.45, ao_strength=0.30)
MAT_W122_WHITE = make_mat("W122_White", (0.93, 0.94, 0.95), rough=0.22, coat=0.22, ao_strength=0.22)
MAT_W122_GREY  = make_mat("W122_GreyPad", (0.64, 0.66, 0.69), rough=0.42, ao_strength=0.18)
MAT_W122_RING  = make_mat("W122_WhiteRing", (0.88, 0.89, 0.91), rough=0.30, ao_strength=0.05)
MAT_W122_CABLE = make_mat("W122_BraidedCable", (0.76, 0.77, 0.79), rough=0.62, ao_strength=0.22)
MAT_PHONE = make_mat("Phone_Screen", (0.03, 0.04, 0.06), rough=0.08, coat=0.65, ao_strength=0.10)
MAT_PHONE_BODY = make_mat("Phone_Body", (0.26, 0.29, 0.34), rough=0.24, metallic=0.82, ao_strength=0.15)
MAT_DESKMAT = make_mat("Desk_Mat", (0.16, 0.18, 0.21), rough=0.78, ao_strength=0.35, ao_dist=30.0)


def assign_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


# ---------------------------------------------------------------------------
# Import all 17 real assembly STL parts
# ---------------------------------------------------------------------------
PART_NAMES = [
    "mod_1_left", "mod_2_spk_l", "mod_3_spk_m", "mod_4_spk_r", "mod_5_hub",
    "drawer_body", "drawer_handle", "retractable_case", "hub_rear_plate",
    "kb_stand_l", "kb_stand_r", "front_pillar_l", "front_pillar_r", "watch_dock",
    "bridge_back_1", "bridge_back_2", "bridge_back_3", "bridge_back_4",
    "bridge_bot_1", "bridge_bot_2", "bridge_bot_3", "bridge_bot_4",
]

ORANGE_PARTS = {
    "drawer_handle", "retractable_case", "hub_rear_plate",
    "bridge_back_1", "bridge_back_2", "bridge_back_3", "bridge_back_4",
    "bridge_bot_1", "bridge_bot_2", "bridge_bot_3", "bridge_bot_4",
}

parts = {}
base_locs = {}

for pname in PART_NAMES:
    stl_path = os.path.join(ASM_DIR, f"{pname}.stl")
    bpy.ops.wm.stl_import(filepath=stl_path)
    obj = bpy.context.active_object
    obj.name = pname
    parts[pname] = obj
    base_locs[pname] = obj.location.copy()
    assign_mat(obj, MAT_ORANGE if pname in ORANGE_PARTS else MAT_WHITE)


# ---------------------------------------------------------------------------
# Proxy geometry helpers (ALL device roots sit at world origin (0,0,0) -> zero offset bug!)
# ---------------------------------------------------------------------------
def link_bm(name, bm, mat):
    mesh = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    assign_mat(obj, mat)
    return obj


def mk_box(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0):
    bm = bmesh.new()
    vs = [
        bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1)),
    ]
    for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,4,7,3),(1,2,6,5)]:
        bm.faces.new([vs[i] for i in f])
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=3, affect="EDGES", clamp_overlap=True)
    return link_bm(name, bm, mat)


def mk_cyl_y(name, cx, y0, y1, cz, r, mat, segs=48):
    bm = bmesh.new()
    v0 = [bm.verts.new((cx + r * math.cos(2*math.pi*i/segs), y0, cz + r * math.sin(2*math.pi*i/segs))) for i in range(segs)]
    v1 = [bm.verts.new((cx + r * math.cos(2*math.pi*i/segs), y1, cz + r * math.sin(2*math.pi*i/segs))) for i in range(segs)]
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    return link_bm(name, bm, mat)


def mk_cyl_z(name, cx, cy, z0, z1, r, mat, segs=64):
    bm = bmesh.new()
    v0 = [bm.verts.new((cx + r * math.cos(2*math.pi*i/segs), cy + r * math.sin(2*math.pi*i/segs), z0)) for i in range(segs)]
    v1 = [bm.verts.new((cx + r * math.cos(2*math.pi*i/segs), cy + r * math.sin(2*math.pi*i/segs), z1)) for i in range(segs)]
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    return link_bm(name, bm, mat)


def make_origin_root(name, objs):
    root = bpy.data.objects.new(name, None)
    root.location = (0.0, 0.0, 0.0)
    bpy.context.collection.objects.link(root)
    for o in objs:
        o.parent = root
    return root


# --- Device 1: Real HP RGB Soundbar (bottom 490 mm, top 465 mm, H=78 mm, D=78 mm, centered at X=383) ---
# Seated at y = 34..112 mm so top front edge aligns cleanly with the unified 68.85 deg top rim (y=34.8..37.9)
# and its 3 top touch buttons sit right inside P03's 90mm finger notch (y=38..62)!
SPK_Y0 = 34.0
def make_trapezoid_soundbar():
    bm = bmesh.new()
    x_b0, x_b1 = 138.0, 628.0
    x_t0, x_t1 = 150.5, 615.5
    y0, y1 = SPK_Y0, SPK_Y0 + 78.0
    z0, z1 = 9.0, 87.0
    vs = [
        bm.verts.new((x_b0, y0, z0)), bm.verts.new((x_b1, y0, z0)),
        bm.verts.new((x_b1, y1, z0)), bm.verts.new((x_b0, y1, z0)),
        bm.verts.new((x_t0, y0, z1)), bm.verts.new((x_t1, y0, z1)),
        bm.verts.new((x_t1, y1, z1)), bm.verts.new((x_t0, y1, z1)),
    ]
    for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,4,7,3),(1,2,6,5)]:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=6.0, segments=4, affect="EDGES", clamp_overlap=True)
    return link_bm("dev_spk_body", bm, MAT_SPEAKER)

spk_objs = [
    make_trapezoid_soundbar(),
    # Front dark acoustic mesh grille
    mk_box("dev_spk_grille", 156.0, 610.0, SPK_Y0 - 0.7, SPK_Y0 + 1.2, 16.5, 73.5, MAT_SPEAKER_GRILLE, bevel=2.0),
    # 4 subtle circular drivers visible through the black mesh (2 left, 2 right)
    mk_cyl_y("dev_spk_drv_1", 206.0, SPK_Y0 - 1.1, SPK_Y0, 45.0, 21.0, MAT_SPEAKER_CONE),
    mk_cyl_y("dev_spk_drv_2", 290.0, SPK_Y0 - 1.1, SPK_Y0, 45.0, 21.0, MAT_SPEAKER_CONE),
    mk_cyl_y("dev_spk_drv_3", 476.0, SPK_Y0 - 1.1, SPK_Y0, 45.0, 21.0, MAT_SPEAKER_CONE),
    mk_cyl_y("dev_spk_drv_4", 560.0, SPK_Y0 - 1.1, SPK_Y0, 45.0, 21.0, MAT_SPEAKER_CONE),
    # Center large brushed-black rotary volume knob with glowing blue ring (exact photo match!)
    mk_cyl_y("dev_spk_knob_ring", 383.0, SPK_Y0 - 1.9, SPK_Y0 + 0.2, 44.5, 20.6, MAT_SPEAKER_LED),
    mk_cyl_y("dev_spk_knob_base", 383.0, SPK_Y0 - 2.6, SPK_Y0 + 0.2, 44.5, 18.8, MAT_SPEAKER_KNOB),
    mk_cyl_y("dev_spk_knob_cap",  383.0, SPK_Y0 - 7.2, SPK_Y0 - 2.2, 44.5, 17.6, MAT_SPEAKER_KNOB),
    # Top-center 3 touch icons visible right through P03's 90mm front finger notch (y = 45..53)!
    mk_box("dev_spk_btn_l", 355.0, 365.0, SPK_Y0 + 11.0, SPK_Y0 + 19.0, 86.8, 87.6, MAT_HUB_SILK, bevel=0.3),
    mk_box("dev_spk_btn_m", 378.0, 388.0, SPK_Y0 + 11.0, SPK_Y0 + 19.0, 86.8, 87.6, MAT_HUB_SILK, bevel=0.3),
    mk_box("dev_spk_btn_r", 401.0, 411.0, SPK_Y0 + 11.0, SPK_Y0 + 19.0, 86.8, 87.6, MAT_HUB_SILK, bevel=0.3),
]
# U-shaped segmented RGB rainbow light strip (left side + left top + gap for 90mm buttons + right top + right side)
rgb_segs = [
    # Left vertical edge (purple -> blue)
    (145.5, 151.0, 18.0, 48.0, MAT_RGB_BLUE),
    (147.0, 152.5, 48.0, 75.5, MAT_RGB_PURP),
    # Left top bar (purple -> pink -> yellow -> orange -> red, stopping at x=336 before button bay)
    (150.0, 188.0, 73.5, 78.2, MAT_RGB_PINK),
    (188.0, 240.0, 73.5, 78.2, MAT_RGB_YEL),
    (240.0, 290.0, 73.5, 78.2, MAT_RGB_ORG),
    (290.0, 336.0, 73.5, 78.2, MAT_RGB_RED),
    # Right top bar (starting at x=430 after button bay: magenta -> pink -> blue -> purple)
    (430.0, 484.0, 73.5, 78.2, MAT_RGB_PINK),
    (484.0, 536.0, 73.5, 78.2, MAT_RGB_PURP),
    (536.0, 586.0, 73.5, 78.2, MAT_RGB_BLUE),
    (586.0, 616.0, 73.5, 78.2, MAT_RGB_PURP),
    # Right vertical edge (purple -> magenta)
    (613.5, 619.0, 48.0, 75.5, MAT_RGB_PURP),
    (615.0, 620.5, 18.0, 48.0, MAT_RGB_PINK),
]
for idx, (rx0, rx1, rz0, rz1, rmat) in enumerate(rgb_segs):
    spk_objs.append(mk_box(f"dev_spk_rgb_{idx}", rx0, rx1, SPK_Y0 - 1.6, SPK_Y0 + 1.5, rz0, rz1, rmat, bevel=0.8))

dev_speaker_root = make_origin_root("dev_speaker_root", spk_objs)
# Shift soundbar to V2 bay coordinates (X_SPK: 383 -> 391 (+8 mm), Z_IN0: 8.0 -> 12.5 (+4.5 mm))
SPK_V2_OFF = Vector((8.0, 4.0, 4.5))
dev_speaker_root.location = SPK_V2_OFF

# --- Device 2: Real Blueendless Silver-Alu Triangular Hub (calibrated from steel-ruler photo) ---
# Exact rounded cross-section: L=119 mm, flat port face=44.0 mm (s=32..76), total sloped span=58.6 mm,
# 3 vertical Type-C ports on left + 4 vertical orange USB-A 3.2 10Gbps ports on right + right braided cable!
hub_objs = []
SLOPE_ANG = math.radians(21.1515)
SIN_S, COS_S = math.sin(SLOPE_ANG), math.cos(SLOPE_ANG)  # 0.36084, 0.93263

def sn_to_yz(s, n):
    return (s * SIN_S + n * COS_S, s * COS_S - n * SIN_S)


def make_calibrated_blueendless_hub():
    # Exact fitted fillet circles in (s, n) centered at s_mid = 54.0 mm (flush at n = 0.0!)
    ang_C = math.radians(20.60)
    ang_A = math.radians(94.63)
    ang_B = math.pi - ang_C - ang_A
    R_s, R_t, R_r = 5.9, 7.2, 4.4
    Cs = (35.50, 5.90)
    Ct = (79.50, 7.20)
    Cr = (83.80, 25.66)

    # Sample smooth outer rounded-triangle contour in (s, n) -> (y, z)
    pts_sn = []
    # Arc 1 (bottom small corner Cs, R_s): from front-face tangent (-pi/2) clockwise to rear-base tangent
    # Wait: in (s, n) plane (+s right, +n up):
    #   Front face is n = 0 (outward normal = (0, -1), angle = -pi/2)
    #   Base edge (Cs -> Cr) outward normal points at angle pi/2 + ang_C
    #   Short edge (Cr -> Ct) outward normal points at angle pi/2 - (pi - ang_A) = ang_A - pi/2 (Wait: > 0, ~4.6 deg)
    # Let's sample each arc smoothly between its two outward normal angles:
    # 1) Small arc Cs: from normal (pi/2 + ang_C) to (3*pi/2) -> wraps around -s side!
    for k in range(13):
        a = (math.pi / 2.0 + ang_C) + (math.pi - ang_C) * k / 12.0
        pts_sn.append((Cs[0] + R_s * math.cos(a), Cs[1] + R_s * math.sin(a)))
    # 2) Top arc Ct: from (-pi/2) to (ang_A - pi/2) -> wraps around +s side!
    for k in range(13):
        a = (-math.pi / 2.0) + ang_A * k / 12.0
        pts_sn.append((Ct[0] + R_t * math.cos(a), Ct[1] + R_t * math.sin(a)))
    # 3) Rear arc Cr: from (ang_A - pi/2) to (pi/2 + ang_C) -> wraps around +n side!
    for k in range(13):
        a = (ang_A - math.pi / 2.0) + (math.pi - ang_A + ang_C) * k / 12.0
        pts_sn.append((Cr[0] + R_r * math.cos(a), Cr[1] + R_r * math.sin(a)))

    pts_yz = [sn_to_yz(s, n) for (s, n) in pts_sn]
    bm = bmesh.new()
    x0, x1 = 656.5, 775.5  # exact 119.0 mm aluminum extrusion in V2 M5 (X4 = 650)
    v0 = [bm.verts.new((x0, y, z)) for (y, z) in pts_yz]
    v1 = [bm.verts.new((x1, y, z)) for (y, z) in pts_yz]
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    n_v = len(pts_yz)
    for i in range(n_v):
        j = (i + 1) % n_v
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    body = link_bm("dev_hub_body", bm, MAT_HUB_ALU)

    # Black recessed endcaps on left & right ends
    bm_e = bmesh.new()
    c_s = (Cs[0] + Ct[0] + Cr[0]) / 3.0
    c_n = (Cs[1] + Ct[1] + Cr[1]) / 3.0
    in_yz = [sn_to_yz(c_s + 0.88 * (s - c_s), c_n + 0.88 * (n - c_n)) for (s, n) in pts_sn]
    for xe0, xe1 in [(x0 - 0.3, x0 + 0.2), (x1 - 0.2, x1 + 0.3)]:
        ev0 = [bm_e.verts.new((xe0, y, z)) for (y, z) in in_yz]
        ev1 = [bm_e.verts.new((xe1, y, z)) for (y, z) in in_yz]
        bm_e.faces.new(list(reversed(ev0)))
        bm_e.faces.new(ev1)
        for i in range(n_v):
            j = (i + 1) % n_v
            bm_e.faces.new((ev0[i], ev0[j], ev1[j], ev1[i]))
    endcaps = link_bm("dev_hub_endcaps", bm_e, MAT_HUB_END)
    return [body, endcaps]


def make_sloped_quad_box(name, x0, x1, s0, s1, n0, n1, mat):
    """Box aligned to M5's 68.85 deg front slope coordinates (x, s along slope, n inward)."""
    bm = bmesh.new()
    corners = []
    for nv in (n0, n1):
        for xv in (x0, x1):
            for sv in (s0, s1):
                y = sv * SIN_S + nv * COS_S
                z = sv * COS_S - nv * SIN_S
                corners.append(bm.verts.new((xv, y, z)))
    for f in [(0,1,3,2), (4,6,7,5), (0,2,6,4), (1,5,7,3), (0,4,5,1), (2,3,7,6)]:
        bm.faces.new([corners[i] for i in f])
    return link_bm(name, bm, mat)


hub_objs.extend(make_calibrated_blueendless_hub())

# Exact Blueendless front port layout on the TRUE-FLUSH silver-alu 44.0 mm flat face (V2: X4=650, s_mid=57.5 mm):
for idx, xp in enumerate([676.0, 689.0, 702.0]):
    hub_objs.append(make_sloped_quad_box(f"hub_c_rim_{idx}", xp - 2.3, xp + 2.3, 51.7, 63.3, -0.15, 0.8, MAT_HUB_RIM))
    hub_objs.append(make_sloped_quad_box(f"hub_c_in_{idx}",  xp - 1.4, xp + 1.4, 53.1, 61.9, -0.25, 1.2, MAT_HUB_PORT))

for idx, xp in enumerate([719.5, 734.0, 748.5, 763.0]):
    hub_objs.append(make_sloped_quad_box(f"hub_a_rim_{idx}", xp - 3.6, xp + 3.6, 49.7, 65.3, -0.15, 0.8, MAT_HUB_RIM))
    hub_objs.append(make_sloped_quad_box(f"hub_a_in_{idx}",  xp - 2.7, xp + 2.7, 50.9, 64.1, -0.25, 1.2, MAT_HUB_PORT))
    hub_objs.append(make_sloped_quad_box(f"hub_a_org_{idx}", xp + 0.3, xp + 2.3, 51.7, 63.3, -0.35, 1.0, MAT_HUB_ORG))

hub_objs.append(make_sloped_quad_box("hub_silk_l", 676.0, 706.0, 44.0, 44.9, -0.12, 0.3, MAT_HUB_SILK))
hub_objs.append(make_sloped_quad_box("hub_silk_c", 709.0, 732.0, 43.7, 45.3, -0.12, 0.3, MAT_HUB_SILK))
hub_objs.append(make_sloped_quad_box("hub_silk_r", 735.0, 763.0, 44.0, 44.9, -0.12, 0.3, MAT_HUB_SILK))

# Right-exiting braided black cable from actual endcap exit (x=775.5) -> right channel -> rear U-slot!
curve_data = bpy.data.curves.new("hub_cable_curve", type="CURVE")
curve_data.dimensions = "3D"
curve_data.bevel_depth = 2.6
curve_data.bevel_resolution = 8
spline = curve_data.splines.new("POLY")
c_pts = [
    (774.5, 45.0, 62.0),
    (782.5, 48.0, 60.0),
    (786.0, 58.0, 54.0),
    (786.0, 92.0, 42.0),
    (782.0, 125.0, 38.0),
    (778.0, 152.0, 36.0),
]
spline.points.add(len(c_pts) - 1)
for i, p in enumerate(c_pts):
    spline.points[i].co = (*p, 1.0)
cable_obj = bpy.data.objects.new("dev_hub_cable", curve_data)
bpy.context.collection.objects.link(cable_obj)
assign_mat(cable_obj, MAT_CABLE)
hub_objs.append(cable_obj)
dev_hub_root = make_origin_root("dev_hub_root", hub_objs)

# --- Device 3: SLOPE-ALIGNED Hagibis Retractable Type-C Cable (21.15 deg coplanar with front slope!) ---
ret_objs = [
    make_sloped_quad_box("dev_ret_box",   96.5, 121.5, 41.5, 92.5, 3.4, 58.4, MAT_RET_WHITE),
    make_sloped_quad_box("dev_ret_plug", 103.5, 114.5, 49.0, 69.0, -4.5, 3.4, MAT_RET_WHITE),
    make_sloped_quad_box("dev_ret_metal",105.0, 113.0, 69.0, 75.2, -3.2, 2.0, MAT_METAL),
]
dev_ret_root = make_origin_root("dev_ret_root", ret_objs)

# --- Device 4: Real LISEN W122 Qi2.2 Active-Cooled 25W Wireless Charger (Ø68 x 16 mm) in V2 M5 top ---
def make_w122_charger():
    cx, cy, z0, h = 725.0, 78.0, 90.0, 16.0  # recessed 12.5 mm -> protrudes sleek 3.5 mm above V2 M5 top (z=102.5)!
    objs = [
        # Main white cylindrical body (Ø68 x 16 mm, seated 12.5 mm deep -> sleek 3.5 mm camera-bump clearance!)
        mk_cyl_z("w122_body", cx, cy, z0, z0 + h, 34.0, MAT_W122_WHITE, segs=64),
        # Outer white recessed bevel rim
        mk_cyl_z("w122_rim_ring", cx, cy, z0 + h - 0.5, z0 + h + 0.4, 31.2, MAT_W122_GREY, segs=64),
        # Inner white Qi2.2 accent ring
        mk_cyl_z("w122_dot_ring", cx, cy, z0 + h - 0.3, z0 + h + 0.55, 29.0, MAT_W122_RING, segs=64),
        # Center light-grey matte magnetic charging surface (Ø54 mm)
        mk_cyl_z("w122_pad", cx, cy, z0 + h - 0.1, z0 + h + 0.7, 27.0, MAT_W122_GREY, segs=64),
        # Rear-facing white USB-C plug shell sitting completely BELOW top surface (z=90.3..96.9 < 98.0!)
        mk_box("w122_usbc_plug", cx - 5.5, cx + 5.5, cy + 33.0, cy + 50.0, z0 + 4.8, z0 + 11.4, MAT_W122_WHITE, bevel=1.2),
    ]
    # Braided light-grey power cable exiting straight out rear channel and curving down behind console
    cd = bpy.data.curves.new("w122_cable_curve", type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = 2.1
    cd.bevel_resolution = 8
    sp = cd.splines.new("POLY")
    pts = [
        (cx, cy + 49.0, z0 + 8.1),
        (cx, 138.0,     z0 + 8.1),
        (cx, 152.0,     z0 + 4.0),
        (cx, 162.0,     65.0),
        (cx, 168.0,     20.0),
    ]
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1.0)
    co = bpy.data.objects.new("w122_cable", cd)
    bpy.context.collection.objects.link(co)
    assign_mat(co, MAT_W122_CABLE)
    objs.append(co)
    return objs

# --- Device 5: Custom Mechanical Keyboard (370 x 150 x 35 mm) resting on twin 20-deg cradles! ---
# Centered at X = 383 (x = 198..568 mm), bottom front corner at (y = -5.0, z = 95.0), tilted 20 deg!
# Highest point = 179.2 mm -> cleanly clears 190 mm monitor bottom by +10.8 mm!
def make_tilted_keyboard():
    th = math.radians(19.0)
    ct, st = math.cos(th), math.sin(th)
    y_fb, z_fb = -5.0, 99.5
    DX = 8.0  # V2 soundbar/keyboard center shifted from 383 to 391 (+8 mm)

    def mk_kb_box(name, x0, x1, s0, s1, n0, n1, mat):
        bm = bmesh.new()
        corners = []
        for nv in (n0, n1):
            for xv in (x0 + DX, x1 + DX):
                for sv in (s0, s1):
                    y = y_fb + sv * ct - nv * st
                    z = z_fb + sv * st + nv * ct
                    corners.append(bm.verts.new((xv, y, z)))
        for f in [(0,1,3,2), (4,6,7,5), (0,2,6,4), (1,5,7,3), (0,4,5,1), (2,3,7,6)]:
            bm.faces.new([corners[i] for i in f])
        return link_bm(name, bm, mat)

    MAT_KB_CASE  = make_mat("KB_Case_Dark", (0.14, 0.15, 0.17), rough=0.34, metallic=0.45, ao_strength=0.30)
    MAT_KB_WHITE = make_mat("KB_Key_Cream", (0.89, 0.89, 0.87), rough=0.42, ao_strength=0.28)
    MAT_KB_MOD   = make_mat("KB_Key_Grey",  (0.32, 0.34, 0.37), rough=0.44, ao_strength=0.30)

    objs = [
        # Main 370 x 150 x 23 mm CNC aluminum case (plus 12 mm keycaps = exact 35 mm total height!)
        mk_kb_box("kb_case", 198.0, 568.0, 0.0, 150.0, 0.0, 23.0, MAT_KB_CASE),
    ]
    # 6 tidy rows of sculpted mechanical keycaps (19 mm pitch, s = 8..142, n = 23..35 mm -> exact 35 mm total height!)
    row_s = [10.0, 32.0, 54.0, 76.0, 98.0, 122.0]
    for r_idx, sc in enumerate(row_s):
        s0, s1 = sc, sc + 16.5
        if r_idx == 5:
            # Top F-row: Orange ESC + F1-F12 + nav cluster
            objs.append(mk_kb_box("kb_esc", 206.0, 223.0, s0, s1, 23.0, 35.0, MAT_ORANGE))
            for k in range(12):
                xk = 236.0 + k * 20.5 + (k // 4) * 7.0
                m = MAT_KB_MOD if (k // 4) == 1 else MAT_KB_WHITE
                objs.append(mk_kb_box(f"kb_f_{k}", xk, xk + 16.8, s0, s1, 23.0, 34.5, m))
            for k in range(3):
                xk = 505.0 + k * 19.5
                objs.append(mk_kb_box(f"kb_navt_{k}", xk, xk + 16.5, s0, s1, 23.0, 34.5, MAT_KB_MOD))
        elif r_idx == 0:
            # Bottom row: mods + 6.25u spacebar + arrow keys
            for idx, (xa, xb, m) in enumerate([
                (206, 228, MAT_KB_MOD), (231, 253, MAT_KB_MOD), (256, 278, MAT_KB_MOD),
                (281, 398, MAT_KB_WHITE),
                (401, 423, MAT_KB_MOD), (426, 448, MAT_KB_MOD), (451, 473, MAT_KB_MOD), (476, 496, MAT_KB_MOD),
                (505, 521, MAT_ORANGE), (524, 540, MAT_ORANGE), (543, 559, MAT_ORANGE),
            ]):
                objs.append(mk_kb_box(f"kb_b_{idx}", float(xa), float(xb), s0, s1, 23.0, 34.5, m))
        else:
            # Alpha rows + Enter accent on row 2 + right arrow-up on row 1
            x_cur = 206.0
            # Left modifier
            mod_w = [38.0, 32.0, 26.0, 17.0][r_idx - 1]
            objs.append(mk_kb_box(f"kb_lm_{r_idx}", x_cur, x_cur + mod_w, s0, s1, 23.0, 34.5, MAT_KB_MOD))
            x_cur += mod_w + 3.0
            # Alphas across to x=456
            k_i = 0
            while x_cur + 17.0 < 458.0:
                objs.append(mk_kb_box(f"kb_a_{r_idx}_{k_i}", x_cur, x_cur + 16.5, s0, s1, 23.0, 34.5, MAT_KB_WHITE))
                x_cur += 19.5
                k_i += 1
            # Right modifier (Orange Enter on r_idx==2!)
            rm_mat = MAT_ORANGE if r_idx == 2 else MAT_KB_MOD
            objs.append(mk_kb_box(f"kb_rm_{r_idx}", x_cur, 496.0, s0, s1, 23.0, 34.8, rm_mat))
            # Right nav cluster
            if r_idx == 1:
                objs.append(mk_kb_box("kb_up", 524.0, 540.0, s0, s1, 23.0, 34.5, MAT_ORANGE))
            elif r_idx in (3, 4):
                for k in range(3):
                    xk = 505.0 + k * 19.5
                    objs.append(mk_kb_box(f"kb_nav_{r_idx}_{k}", xk, xk + 16.5, s0, s1, 23.0, 34.5, MAT_KB_MOD))
    return objs

# --- Device 6: Zokd PGBC01 Apple Watch Wireless Charger (Ø27.6 x 5.9 mm aluminum disc + braided rear cable) ---
def make_watch_charger():
    cx, cy, z0, h = 38.0, 86.0, 98.9, 5.9  # seated 5.4 mm deep -> protrudes sleek 0.5 mm above V2 watch_dock (z=104.3)!
    objs = [
        # Outer silver-aluminum ring body (Ø27.6 x 5.9 mm)
        mk_cyl_z("zokd_alu_body", cx, cy, z0, z0 + h, 13.8, MAT_HUB_ALU, segs=48),
        # Center glossy white magnetic charging puck face (Ø23.6 mm)
        mk_cyl_z("zokd_white_face", cx, cy, z0 + h - 0.3, z0 + h + 0.15, 11.8, MAT_W122_WHITE, segs=48),
        # Rear aluminum strain relief collar exiting along +Y into the 5.4 mm hidden cable channel
        mk_box("zokd_collar", cx - 2.3, cx + 2.3, cy + 13.0, cy + 20.5, z0 + 1.0, z0 + 5.0, MAT_HUB_ALU, bevel=0.6),
    ]
    # Braided silver-grey cable tucked completely inside hidden channel -> curving down behind console into desk gap
    cd = bpy.data.curves.new("zokd_cable_curve", type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = 1.65
    cd.bevel_resolution = 8
    sp = cd.splines.new("POLY")
    pts = [
        (cx, cy + 20.0, z0 + 3.0),
        (cx, 137.0,     z0 + 3.0),
        (cx, 146.0,     z0 - 1.0),
        (cx, 150.0,     55.0),
        (cx, 146.0,     10.0),
    ]
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1.0)
    co = bpy.data.objects.new("zokd_cable", cd)
    bpy.context.collection.objects.link(co)
    assign_mat(co, MAT_W122_CABLE)
    objs.append(co)
    return objs

w122_objs  = make_w122_charger()
watch_objs = make_watch_charger()
kb_objs    = make_tilted_keyboard()

# --- Hero Scene Environment (full-bleed desk + wall + dark felt mat) ---
hero_env = [
    mk_box("desk_top", -1400.0, 2200.0, -1100.0, 900.0, -30.0, 0.0, MAT_WOOD),
    mk_box("desk_mat", 40.0, 740.0, -390.0, -24.0, 0.0, 3.0, MAT_DESKMAT, bevel=1.5),
    mk_box("studio_wall", -1800.0, 2600.0, 260.0, 290.0, -200.0, 1500.0, MAT_WALL),
] + w122_objs + watch_objs + kb_objs

ALL_DEVICE_OBJS = spk_objs + hub_objs + ret_objs

# ---------------------------------------------------------------------------
# Crisp 3-Point Directional SUN Lighting (distance-independent -> strong 3D volume!)
# ---------------------------------------------------------------------------
def add_sun(name, azim_deg, elev_deg, energy, angle_deg=6.0, color=(1.0, 1.0, 1.0)):
    ld = bpy.data.lights.new(name, type="SUN")
    ld.energy = energy
    ld.angle = math.radians(angle_deg)
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    # Vector pointing FROM scene TOWARD sun
    v_sun = Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el))).normalized()
    lo.location = v_sun * 500.0
    lo.rotation_euler = (-v_sun).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(lo)
    return lo


# Key light from front-left-top, soft fill from right, crisp rim from rear-top
add_sun("KeySun",  azim_deg=-38.0, elev_deg=48.0, energy=2.5, angle_deg=8.0,  color=(1.0, 0.98, 0.95))
add_sun("FillSun", azim_deg=55.0,  elev_deg=28.0, energy=0.85, angle_deg=18.0, color=(0.90, 0.95, 1.0))
add_sun("RimSun",  azim_deg=165.0, elev_deg=42.0, energy=1.15, angle_deg=12.0, color=(0.98, 0.99, 1.0))

# Camera
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 68.0
cam_data.clip_start = 1.0
cam_data.clip_end = 15000.0
cam_obj = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam_obj)
scene.camera = cam_obj


# ---------------------------------------------------------------------------
# Camera auto-framing & visibility helpers
# ---------------------------------------------------------------------------
def set_vis(obj, visible):
    obj.hide_render = not visible
    obj.hide_viewport = not visible


def reset_all_hidden():
    for o in parts.values():
        set_vis(o, False)
        o.location = base_locs[o.name].copy()
        assign_mat(o, MAT_ORANGE if o.name in ORANGE_PARTS else MAT_WHITE)
    for o in ALL_DEVICE_OBJS + hero_env:
        set_vis(o, False)
    dev_speaker_root.location = SPK_V2_OFF.copy()
    dev_hub_root.location = (0.0, 0.0, 0.0)
    dev_ret_root.location = (0.0, 0.0, 0.0)


def bbox_world_corners(objs):
    pts = []
    bpy.context.view_layer.update()
    for o in objs:
        if o.hide_render or o.type not in ("MESH", "CURVE"):
            continue
        mw = o.matrix_world
        for c in o.bound_box:
            pts.append(mw @ Vector(c))
    return pts


def frame_camera(objs, azim_deg, elev_deg, res_x, res_y, pad=1.20, lens=68.0, extra_pts=None):
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    cam_data.lens = lens
    pts = bbox_world_corners(objs)
    if extra_pts:
        pts.extend(Vector(p) for p in extra_pts)
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    center = Vector(((min(xs)+max(xs))/2.0, (min(ys)+max(ys))/2.0, (min(zs)+max(zs))/2.0))

    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    v_dir = Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el))).normalized()

    cam_obj.location = center + v_dir * 1000.0
    cam_obj.rotation_euler = (-v_dir).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()

    cam_mat = cam_obj.matrix_world
    right = cam_mat.col[0].xyz.normalized()
    up = cam_mat.col[1].xyz.normalized()
    fwd = (-cam_mat.col[2].xyz).normalized()

    aspect = res_x / res_y
    sensor_w = cam_data.sensor_width
    sensor_h = sensor_w / aspect
    tan_hx = (sensor_w / 2.0) / lens
    tan_hy = (sensor_h / 2.0) / lens

    req_dist = 10.0
    for p in pts:
        rel = p - center
        dx = abs(rel.dot(right))
        dy = abs(rel.dot(up))
        dz = rel.dot(fwd)
        d_need_x = (dx * pad) / tan_hx - dz
        d_need_y = (dy * pad) / tan_hy - dz
        req_dist = max(req_dist, d_need_x, d_need_y)

    cam_obj.location = center + v_dir * req_dist
    cam_obj.rotation_euler = (-v_dir).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


def proj_pt(pt_3d):
    co = world_to_camera_view(scene, cam_obj, Vector(pt_3d))
    return [round(float(co.x), 4), round(float(1.0 - co.y), 4)]


def part_center(obj):
    bpy.context.view_layer.update()
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return sum(pts, Vector((0, 0, 0))) / len(pts)


def render_to(filename, transparent=True):
    scene.render.film_transparent = transparent
    scene.render.filepath = os.path.join(OUT_DIR, filename)
    bpy.ops.render.render(write_still=True)


# Crisp technical edge lines for manual illustrations
scene.render.use_freestyle = True
vl = scene.view_layers[0]
vl.use_freestyle = True
ls = vl.freestyle_settings.linesets.new("TechEdge")
ls.select_silhouette = True
ls.select_border = True
ls.select_crease = True
ls.select_edge_mark = False
vl.freestyle_settings.crease_angle = math.radians(130.0)
ls.linestyle.color = (0.16, 0.20, 0.23)
ls.linestyle.alpha = 0.50
ls.linestyle.thickness = 0.90


# ---------------------------------------------------------------------------
# 1. PHOTOREALISTIC DESK HERO RENDER (no Freestyle lines, warm oak desk + devices)
# ---------------------------------------------------------------------------
scene.render.use_freestyle = False
vl.use_freestyle = False
reset_all_hidden()
for o in parts.values():
    set_vis(o, True)
for o in ALL_DEVICE_OBJS + hero_env:
    set_vis(o, True)
# Slightly pull drawer open 32 mm for inviting, lifelike desktop hero shot
parts["drawer_body"].location = base_locs["drawer_body"] + Vector((0, -32.0, 0))
parts["drawer_handle"].location = base_locs["drawer_handle"] + Vector((0, -32.0, 0))

frame_camera(
    list(parts.values()) + ALL_DEVICE_OBJS + w122_objs + kb_objs,
    azim_deg=-22.0, elev_deg=20.0,
    res_x=1920, res_y=1080, pad=1.18, lens=58.0
)
render_to("hero_desk_render.png", transparent=False)


# ---------------------------------------------------------------------------
# Turn Freestyle back ON for crisp technical guide illustrations
# ---------------------------------------------------------------------------
scene.render.use_freestyle = True
vl.use_freestyle = True

# ---------------------------------------------------------------------------
# 2. OVERVIEW FRONT & REAR (Page 1 top 2 hero cards)
# ---------------------------------------------------------------------------
reset_all_hidden()
for o in parts.values():
    set_vis(o, True)
frame_camera(list(parts.values()), azim_deg=-24.0, elev_deg=23.0, res_x=1200, res_y=620, pad=1.12, lens=68.0)
render_to("overview_front.png", transparent=True)

frame_camera(list(parts.values()), azim_deg=156.0, elev_deg=23.0, res_x=1200, res_y=620, pad=1.12, lens=68.0)
render_to("overview_rear.png", transparent=True)


# ---------------------------------------------------------------------------
# 3. PART CATALOG P01 .. P10 (Page 1 grid)
# ---------------------------------------------------------------------------
CATALOG = [
    ("P01", ["mod_1_left"],                       -32.0, 25.0),
    ("P02", ["mod_2_spk_l"],                      -32.0, 25.0),
    ("P03", ["mod_3_spk_m"],                      -32.0, 25.0),
    ("P04", ["mod_4_spk_r"],                      -32.0, 25.0),
    ("P05", ["mod_5_hub"],                        -34.0, 25.0),
    ("P06", ["drawer_body", "drawer_handle"],     -34.0, 29.0),
    ("P07", ["retractable_case"],                 -34.0, 23.0),
    ("P08", ["hub_rear_plate"],                   142.0, 26.0),
    ("P09", ["bridge_back_1"],                    150.0, 28.0),
    ("P10", ["bridge_bot_1"],                     -34.0, 34.0),
    ("P11", ["kb_stand_l", "front_pillar_l"],     -38.0, 22.0),
    ("P12", ["watch_dock"],                       -34.0, 38.0),
]

for code, pnames, az, el in CATALOG:
    reset_all_hidden()
    objs = [parts[n] for n in pnames]
    for o in objs:
        set_vis(o, True)
    frame_camera(objs, azim_deg=az, elev_deg=el, res_x=520, res_y=360, pad=1.26, lens=60.0)
    render_to(f"catalog_{code}.png", transparent=True)


# ---------------------------------------------------------------------------
# 4. ASSEMBLY STEPS 01 .. 08 (Grey reference + Teal/Orange new + exact 2D annotations)
# ---------------------------------------------------------------------------
annotations = {}


def set_step_scene(ref_names, new_teal_names, new_orange_names, offsets=None, show_devices=None):
    reset_all_hidden()
    offsets = offsets or {}
    show_devices = show_devices or []
    vis_objs = []
    for n in ref_names:
        o = parts[n]
        set_vis(o, True)
        assign_mat(o, MAT_GREY_REF)
        vis_objs.append(o)
    for n in new_teal_names:
        o = parts[n]
        set_vis(o, True)
        assign_mat(o, MAT_NEW_TEAL)
        vis_objs.append(o)
    for n in new_orange_names:
        o = parts[n]
        set_vis(o, True)
        assign_mat(o, MAT_ORANGE)
        vis_objs.append(o)
    for n, off in offsets.items():
        if n in parts:
            parts[n].location = base_locs[n] + Vector(off)
    if "speaker" in show_devices:
        for o in spk_objs:
            set_vis(o, True)
        vis_objs.extend(spk_objs)
    if "hub" in show_devices:
        for o in hub_objs:
            set_vis(o, True)
        vis_objs.extend(hub_objs)
    if "retract" in show_devices:
        for o in ret_objs:
            set_vis(o, True)
        vis_objs.extend(ret_objs)
    return vis_objs


# STEP 01: Join P01 (mod_1_left) + P02 (mod_2_spk_l) with P09 & P10 — REAR VIEW
vis = set_step_scene(
    ref_names=["mod_1_left"],
    new_teal_names=["mod_2_spk_l"],
    new_orange_names=["bridge_back_1", "bridge_bot_1"],
    offsets={"mod_2_spk_l": (12, 0, 0), "bridge_back_1": (6, 30, 0), "bridge_bot_1": (6, -34, 0)},
)
frame_camera(vis, azim_deg=148.0, elev_deg=26.0, res_x=1100, res_y=720, pad=1.24, lens=65.0)
render_to("step_01.png", transparent=True)
annotations["step_01"] = {
    "labels": [
        {"code": "P01", "pt": proj_pt(part_center(parts["mod_1_left"])), "offset": [0.10, -0.22]},
        {"code": "P02", "pt": proj_pt(part_center(parts["mod_2_spk_l"])), "offset": [-0.10, -0.22]},
        {"code": "P09", "pt": proj_pt(part_center(parts["bridge_back_1"])), "offset": [0.06, 0.16]},
        {"code": "P10", "pt": proj_pt(part_center(parts["bridge_bot_1"])),  "offset": [-0.08, 0.16]},
    ],
    "arrows": [
        {"from": proj_pt((138, 178, 66)), "to": proj_pt((135, 144, 66))},
        {"from": proj_pt((138, -28, 3)),  "to": proj_pt((135, 6, 3))},
    ],
}

# STEP 02: Join P03 & P04 with P09 x2 & P10 x2 — REAR VIEW
vis = set_step_scene(
    ref_names=["mod_1_left", "mod_2_spk_l", "bridge_back_1", "bridge_bot_1"],
    new_teal_names=["mod_3_spk_m", "mod_4_spk_r"],
    new_orange_names=["bridge_back_2", "bridge_back_3", "bridge_bot_2", "bridge_bot_3"],
    offsets={
        "mod_3_spk_m": (10, 0, 0),
        "mod_4_spk_r": (20, 0, 0),
        "bridge_back_2": (5, 34, 0),
        "bridge_back_3": (15, 34, 0),
        "bridge_bot_2": (5, -28, 0),
        "bridge_bot_3": (15, -28, 0),
    },
)
frame_camera(vis, azim_deg=152.0, elev_deg=25.0, res_x=1100, res_y=720, pad=1.22, lens=68.0)
render_to("step_02.png", transparent=True)
annotations["step_02"] = {
    "labels": [
        {"code": "P03", "pt": proj_pt(part_center(parts["mod_3_spk_m"])), "offset": [0.00, -0.22]},
        {"code": "P04", "pt": proj_pt(part_center(parts["mod_4_spk_r"])), "offset": [-0.06, -0.20]},
        {"code": "P09", "pt": proj_pt(part_center(parts["bridge_back_2"])),  "offset": [0.08, 0.17]},
        {"code": "P10", "pt": proj_pt(part_center(parts["bridge_bot_3"])),   "offset": [-0.08, 0.15]},
    ],
    "arrows": [
        {"from": proj_pt((305, 184, 66)), "to": proj_pt((302, 146, 66))},
        {"from": proj_pt((481, 184, 66)), "to": proj_pt((476, 146, 66))},
    ],
}

# STEP 03: Join P05 (mod_5_hub) with P10 (front-bottom dovetail) — FRONT RIGHT VIEW
vis = set_step_scene(
    ref_names=["mod_1_left", "mod_2_spk_l", "mod_3_spk_m", "mod_4_spk_r",
               "bridge_back_1", "bridge_back_2", "bridge_back_3", "bridge_bot_1", "bridge_bot_2", "bridge_bot_3"],
    new_teal_names=["mod_5_hub"],
    new_orange_names=["bridge_bot_4"],
    offsets={"mod_5_hub": (16, 0, 0), "bridge_bot_4": (8, -32, 0)},
)
frame_camera(vis, azim_deg=-26.0, elev_deg=24.0, res_x=1100, res_y=720, pad=1.20, lens=68.0)
render_to("step_03.png", transparent=True)
annotations["step_03"] = {
    "labels": [
        {"code": "P05", "pt": proj_pt(part_center(parts["mod_5_hub"])), "offset": [0.06, -0.22]},
        {"code": "P10", "pt": proj_pt(part_center(parts["bridge_bot_4"])), "offset": [-0.04, 0.16]},
    ],
    "arrows": [
        {"from": proj_pt((642, -32, 4)), "to": proj_pt((636, 4, 4))},
    ],
}

# STEP 04: Slide in P06 (drawer_body + drawer_handle) — FRONT LEFT DETAIL VIEW
vis = set_step_scene(
    ref_names=["mod_1_left", "mod_2_spk_l", "bridge_back_1", "bridge_bot_1"],
    new_teal_names=["drawer_body"],
    new_orange_names=["drawer_handle"],
    offsets={"drawer_body": (0, -76, 0), "drawer_handle": (0, -76, 0)},
)
frame_camera(vis, azim_deg=-32.0, elev_deg=26.0, res_x=1100, res_y=720, pad=1.24, lens=65.0)
render_to("step_04.png", transparent=True)
annotations["step_04"] = {
    "labels": [
        {"code": "P06", "pt": proj_pt(part_center(parts["drawer_body"])), "offset": [-0.14, -0.18]},
        {"code": "P01", "pt": proj_pt(part_center(parts["mod_1_left"])),  "offset": [0.08, -0.22]},
    ],
    "arrows": [
        {"from": proj_pt((47, -112, 34)), "to": proj_pt((47, -48, 34))},
    ],
}

# STEP 05: Load Hagibis cable into P07 (retractable_case) and slide into M1 — FRONT LEFT DETAIL VIEW
vis = set_step_scene(
    ref_names=["mod_1_left", "mod_2_spk_l", "drawer_body", "drawer_handle", "bridge_back_1", "bridge_bot_1"],
    new_teal_names=[],
    new_orange_names=["retractable_case"],
    offsets={"retractable_case": (0, -68, 0)},
    show_devices=["retract"],
)
# Exact delta offset: Hagibis sits seated inside P07 (which moved -68 in Y)
dev_ret_root.location = (0.0, -68.0, 0.0)
frame_camera(vis, azim_deg=-26.0, elev_deg=24.0, res_x=1100, res_y=720, pad=1.24, lens=65.0)
render_to("step_05.png", transparent=True)
annotations["step_05"] = {
    "labels": [
        {"code": "P07", "pt": proj_pt(part_center(parts["retractable_case"])), "offset": [0.14, -0.20]},
        {"code": "伸缩线", "pt": proj_pt((109.0, -70.0, 42.0)), "offset": [-0.16, 0.14]},
    ],
    "arrows": [
        {"from": proj_pt((109.0, -96.0, 50.0)), "to": proj_pt((109.0, -40.0, 50.0))},
    ],
}

# STEP 06: Slide HP RGB Soundbar into center bay — FRONT VIEW
vis = set_step_scene(
    ref_names=["mod_1_left", "mod_2_spk_l", "mod_3_spk_m", "mod_4_spk_r", "mod_5_hub",
               "drawer_body", "drawer_handle", "retractable_case",
               "bridge_back_1", "bridge_back_2", "bridge_back_3",
               "bridge_bot_1", "bridge_bot_2", "bridge_bot_3", "bridge_bot_4"],
    new_teal_names=[],
    new_orange_names=[],
    show_devices=["speaker", "retract"],
)
dev_speaker_root.location = SPK_V2_OFF + Vector((0.0, -96.0, 0.0))
frame_camera(vis, azim_deg=-22.0, elev_deg=24.0, res_x=1100, res_y=720, pad=1.18, lens=68.0)
render_to("step_06.png", transparent=True)
annotations["step_06"] = {
    "labels": [
        {"code": "HP 音响", "pt": proj_pt((383.0, -56.0, 62.0)), "offset": [0.02, 0.22]},
    ],
    "arrows": [
        {"from": proj_pt((260.0, -108.0, 48.0)), "to": proj_pt((260.0, -36.0, 48.0))},
        {"from": proj_pt((506.0, -108.0, 48.0)), "to": proj_pt((506.0, -36.0, 48.0))},
    ],
}

# STEP 07: Rear-load Triangular Hub flush into P05, clamp with P08 (hub_rear_plate) & lock with P09 — REAR VIEW
vis = set_step_scene(
    ref_names=["mod_4_spk_r", "mod_5_hub", "bridge_bot_4"],
    new_teal_names=[],
    new_orange_names=["hub_rear_plate", "bridge_back_4"],
    offsets={"hub_rear_plate": (0, 68, 0), "bridge_back_4": (0, 96, 0)},
    show_devices=["hub"],
)
dev_hub_root.location = (0.0, 28.0, 0.0)
frame_camera(vis, azim_deg=148.0, elev_deg=24.0, res_x=1100, res_y=720, pad=1.22, lens=65.0)
render_to("step_07.png", transparent=True)
annotations["step_07"] = {
    "labels": [
        {"code": "P08", "pt": proj_pt(part_center(parts["hub_rear_plate"])), "offset": [-0.10, 0.18]},
        {"code": "P09", "pt": proj_pt(part_center(parts["bridge_back_4"])),     "offset": [0.10, -0.18]},
        {"code": "分线器", "pt": proj_pt((700.0, 68.0, 52.0)),               "offset": [-0.08, -0.22]},
    ],
    "arrows": [
        {"from": proj_pt((700.0, 218.0, 52.0)), "to": proj_pt((700.0, 154.0, 52.0))},
        {"from": proj_pt((634.0, 238.0, 66.0)), "to": proj_pt((634.0, 198.0, 66.0))},
    ],
}

# STEP 08: COMPLETED FULL COLOUR MODEL WITH ALL DEVICES — FRONT VIEW
reset_all_hidden()
for o in parts.values():
    set_vis(o, True)
for o in ALL_DEVICE_OBJS + w122_objs + watch_objs + kb_objs:
    set_vis(o, True)
frame_camera(list(parts.values()) + ALL_DEVICE_OBJS + w122_objs + watch_objs + kb_objs, azim_deg=-23.0, elev_deg=22.0, res_x=1100, res_y=720, pad=1.15, lens=68.0)
render_to("step_08.png", transparent=True)
annotations["step_08"] = {"labels": [], "arrows": []}

with open(os.path.join(OUT_DIR, "annotations.json"), "w", encoding="utf-8") as f:
    json.dump(annotations, f, ensure_ascii=False, indent=2)

print("ALL RENDERS COMPLETED SUCCESSFULLY!")
