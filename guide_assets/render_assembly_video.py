import os
import math
import bpy
import bmesh
from mathutils import Vector, Euler

JOB_DIR = r"C:\Users\Windows\print3d\jobs\modular_desktop_organizer_desk"
ASM_DIR = os.path.join(JOB_DIR, "mesh", "assembly")
FRAMES_DIR = os.path.join(JOB_DIR, "guide_assets", "video_frames")
os.makedirs(FRAMES_DIR, exist_ok=True)

# Clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'

if hasattr(scene, "eevee"):
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16
    if hasattr(scene.eevee, "use_shadows"):
        scene.eevee.use_shadows = True

scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Punchy'
scene.view_settings.exposure = 0.0

# World
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
bg = wn.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.86, 0.89, 0.91, 1.0)
bg.inputs["Strength"].default_value = 0.32
wo = wn.new("ShaderNodeOutputWorld")
wl.new(bg.outputs["Background"], wo.inputs["Surface"])


def make_mat(name, color, rough=0.45, metal=0.0, spec=0.5, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if emit is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


mat_white = make_mat("PLA_White", (0.86, 0.87, 0.88), rough=0.46)
mat_orange = make_mat("PLA_Orange", (0.94, 0.36, 0.08), rough=0.38)
mat_metal_alu = make_mat("Alu_Silver", (0.58, 0.60, 0.63), rough=0.28, metal=0.88)
mat_black = make_mat("Dark_Body", (0.09, 0.10, 0.11), rough=0.35)
mat_mesh = make_mat("Spk_Mesh", (0.14, 0.15, 0.17), rough=0.60)
mat_rgb = make_mat("RGB_Glow", (0.20, 0.85, 0.98), rough=0.2, emit=(0.15, 0.85, 1.0), emit_str=3.5)
mat_white_dev = make_mat("Dev_White", (0.92, 0.93, 0.94), rough=0.26)
mat_silver = make_mat("Chrome", (0.80, 0.82, 0.85), rough=0.18, metal=0.92)
mat_kb_dark = make_mat("KB_Case", (0.16, 0.17, 0.19), rough=0.42)
mat_kb_key = make_mat("KB_Key_W", (0.88, 0.87, 0.84), rough=0.48)
mat_kb_mod = make_mat("KB_Key_G", (0.42, 0.44, 0.47), rough=0.48)
mat_kb_acc = make_mat("KB_Key_O", (0.95, 0.44, 0.10), rough=0.42)

# Subtle matte wood desk surface + soft studio back wall
mat_desk = make_mat("Desk_Oak", (0.58, 0.44, 0.30), rough=0.60, spec=0.22)
bpy.ops.mesh.primitive_plane_add(size=2600.0, location=(400.0, 120.0, -0.2))
desk = bpy.context.active_object
desk.name = "Desk_Surface"
desk.data.materials.append(mat_desk)
if hasattr(scene.eevee, "use_gtao"):
    scene.eevee.use_gtao = True

# 3-Point Studio SUN Lighting (distance-independent in mm scale, crisp 3D shading!)
def add_sun(name, rot_deg, energy, angle_deg=8.0, color=(1.0, 1.0, 1.0)):
    ld = bpy.data.lights.new(name, type='SUN')
    ld.energy = energy
    ld.angle = math.radians(angle_deg)
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    scene.collection.objects.link(lo)
    return lo


add_sun("KeySun",  (52, 0, -34), 3.0, 10.0, (1.0, 0.98, 0.95))
add_sun("FillSun", (48, 0, 138), 1.35, 22.0, (0.90, 0.95, 1.0))
add_sun("RimSun",  (32, 0, 180), 1.10, 16.0, (1.0, 0.99, 0.96))

# Import all 20 V2 printed parts from handoff STLs
PART_NAMES = [
    "mod_1_left", "mod_2_spk_l", "mod_3_spk_m", "mod_4_spk_r", "mod_5_hub",
    "drawer_body", "drawer_handle", "retractable_case", "hub_rear_plate",
    "bridge_back_1", "bridge_back_2", "bridge_back_3", "bridge_back_4",
    "bridge_bot_1", "bridge_bot_2", "bridge_bot_3", "bridge_bot_4",
    "kb_stand_l", "kb_stand_r", "front_pillar_l", "front_pillar_r", "watch_dock",
]
ORANGE_PARTS = {
    "drawer_handle", "retractable_case", "hub_rear_plate",
    "bridge_back_1", "bridge_back_2", "bridge_back_3", "bridge_back_4",
    "bridge_bot_1", "bridge_bot_2", "bridge_bot_3", "bridge_bot_4",
}

parts = {}
for pname in PART_NAMES:
    stl_path = os.path.join(ASM_DIR, f"{pname}.stl")
    bpy.ops.wm.stl_import(filepath=stl_path)
    obj = bpy.context.active_object
    obj.name = pname
    obj.data.materials.clear()
    obj.data.materials.append(mat_orange if pname in ORANGE_PARTS else mat_white)
    parts[pname] = obj

# Helper to build simple clean device proxies parented to roots
def add_box(name, cx, cy, cz, sx, sy, sz, mat, parent=None, rot_x=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    o = bpy.context.active_object
    o.name = name
    o.scale = (sx, sy, sz)
    o.rotation_euler = (math.radians(rot_x), 0.0, 0.0)
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def add_cyl(name, cx, cy, cz, r, h, mat, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=h, location=(cx, cy, cz))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


# 1. HP Soundbar proxy (seated cleanly behind front pillars inside the 502 mm bay, y=42..112, z=12.5..80.5)
spk_root = bpy.data.objects.new("dev_speaker_root", None)
scene.collection.objects.link(spk_root)
add_box("spk_body", 391.0, 77.0, 46.5, 480.0, 68.0, 66.0, mat_black, spk_root)
add_box("spk_grille", 391.0, 42.6, 46.5, 462.0, 2.0, 56.0, mat_mesh, spk_root)
add_box("spk_rgb_top", 391.0, 41.5, 73.0, 460.0, 1.2, 2.6, mat_rgb, spk_root)
add_box("spk_rgb_l", 160.0, 41.5, 46.5, 2.6, 1.2, 54.0, mat_rgb, spk_root)
add_box("spk_rgb_r", 622.0, 41.5, 46.5, 2.6, 1.2, 54.0, mat_rgb, spk_root)
add_cyl("spk_knob", 391.0, 40.8, 46.5, 16.0, 3.0, mat_rgb, spk_root)
bpy.data.objects["spk_knob"].rotation_euler = (math.radians(90.0), 0.0, 0.0)
add_cyl("spk_knob_in", 391.0, 40.2, 46.5, 13.5, 3.2, mat_black, spk_root)
bpy.data.objects["spk_knob_in"].rotation_euler = (math.radians(90.0), 0.0, 0.0)

# 2. Blueendless Hub proxy (sloped 68.85° flush on front face!)
hub_root = bpy.data.objects.new("dev_hub_root", None)
scene.collection.objects.link(hub_root)
slope_deg = 21.1515
rad = math.radians(slope_deg)
n_hat = Vector((0.0, math.cos(rad), -math.sin(rad)))
s_hat = Vector((0.0, math.sin(rad), math.cos(rad)))
p_mid = Vector((716.0, 0.0, 0.0)) + s_hat * 57.5 + n_hat * 18.0
add_box("hub_body", p_mid.x, p_mid.y, p_mid.z, 118.0, 36.0, 56.0, mat_metal_alu, hub_root, rot_x=slope_deg)
p_face = Vector((716.0, 0.0, 0.0)) + s_hat * 57.5 + n_hat * 0.4
for idx, ox in enumerate([-42, -28, -14, 2, 16, 30, 44]):
    w_p = 3.2 if idx < 3 else 5.2
    h_p = 9.0 if idx < 3 else 13.5
    m_p = mat_black if idx < 3 else mat_orange
    add_box(f"hub_p{idx}", p_face.x + ox, p_face.y, p_face.z, w_p, 1.5, h_p, m_p, hub_root, rot_x=slope_deg)

# 3. Hagibis Retractable Cable proxy (flush slope-aligned!)
ret_root = bpy.data.objects.new("dev_ret_root", None)
scene.collection.objects.link(ret_root)
p_ret = Vector((107.0, 0.0, 0.0)) + s_hat * 65.5 + n_hat * 29.0
add_box("ret_body", p_ret.x, p_ret.y, p_ret.z, 25.0, 50.0, 51.0, mat_white_dev, ret_root, rot_x=slope_deg)
p_plug = Vector((107.0, 0.0, 0.0)) + s_hat * 61.0 + n_hat * 1.2
add_box("ret_plug", p_plug.x, p_plug.y, p_plug.z, 12.5, 6.5, 22.0, mat_silver, ret_root, rot_x=slope_deg)

# 4. W122 Wireless Charger + Zokd Watch Charger
w122_root = bpy.data.objects.new("dev_w122_root", None)
scene.collection.objects.link(w122_root)
add_cyl("w122_pad", 725.0, 78.0, 96.0, 31.0, 12.0, mat_white_dev, w122_root)
add_cyl("w122_top", 725.0, 78.0, 102.2, 26.5, 0.8, mat_silver, w122_root)

watch_root = bpy.data.objects.new("dev_watch_root", None)
scene.collection.objects.link(watch_root)
add_cyl("watch_puck", 38.0, 86.0, 101.6, 13.7, 5.6, mat_white_dev, watch_root)
add_cyl("watch_ring", 38.0, 86.0, 104.5, 11.5, 0.4, mat_silver, watch_root)

# 5. Mechanical Keyboard proxy seated on 19° cradles (tilted toward user: front low, rear high)
kb_root = bpy.data.objects.new("dev_kb_root", None)
scene.collection.objects.link(kb_root)
kb_deg = 19.0
kr = math.radians(kb_deg)
# Cradle ramp starts at front lip (y=41, z=102.5) rising backward at +19°
t_kb = Vector((0.0, math.cos(kr), math.sin(kr)))    # along keyboard depth (+Y, +Z)
n_kb = Vector((0.0, -math.sin(kr), math.cos(kr)))   # normal facing up-and-forward (-Y, +Z)
kb_front_bot = Vector((391.0, 46.0, 106.0))
kb_center = kb_front_bot + t_kb * 66.0 + n_kb * 9.5
add_box("kb_case", kb_center.x, kb_center.y, kb_center.z, 355.0, 132.0, 18.0, mat_kb_dark, kb_root, rot_x=kb_deg)
for row in range(5):
    y_off = -48.0 + row * 23.0
    cols = 14 if row < 4 else 9
    for col in range(cols):
        x_off = -152.0 + col * (304.0 / max(cols - 1, 1))
        pos = kb_center + t_kb * y_off + n_kb * 13.0 + Vector((x_off, 0.0, 0.0))
        km = mat_kb_acc if (row == 4 and col == 0) or (row == 1 and col == cols - 1) or (row == 0 and col >= cols - 2) else (
            mat_kb_mod if col in (0, cols - 1) else mat_kb_key
        )
        kw = 18.0 if not (row == 0 and col == 4) else 86.0
        add_box(f"k_{row}_{col}", pos.x, pos.y, pos.z, kw, 17.5, 8.5, km, kb_root, rot_x=kb_deg)

# Smooth ease-in-out animation helper
def set_smooth_interp(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    act = ad.action
    fcurves = getattr(act, "fcurves", None)
    if fcurves is None and hasattr(act, "layers"):
        fcurves = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in getattr(strip, "channelbags", []):
                    fcurves.extend(cb.fcurves)
    if not fcurves:
        return
    for fc in fcurves:
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'


def animate_move(obj, start_f, end_f, offset, hide_before=True):
    base = obj.location.copy()
    off_vec = Vector(offset)
    if hide_before and start_f > 1:
        obj.hide_render = True
        obj.hide_viewport = True
        obj.keyframe_insert(data_path="hide_render", frame=1)
        obj.keyframe_insert(data_path="hide_viewport", frame=1)
        obj.keyframe_insert(data_path="hide_render", frame=start_f - 1)
        obj.keyframe_insert(data_path="hide_viewport", frame=start_f - 1)
        obj.hide_render = False
        obj.hide_viewport = False
        obj.keyframe_insert(data_path="hide_render", frame=start_f)
        obj.keyframe_insert(data_path="hide_viewport", frame=start_f)
    obj.location = base + off_vec
    obj.keyframe_insert(data_path="location", frame=start_f)
    obj.location = base
    obj.keyframe_insert(data_path="location", frame=end_f)
    set_smooth_interp(obj)


def animate_group(root_obj, start_f, end_f, offset, hide_before=True):
    animate_move(root_obj, start_f, end_f, offset, hide_before=hide_before)
    if hide_before and start_f > 1:
        for ch in root_obj.children:
            ch.hide_render = True
            ch.hide_viewport = True
            ch.keyframe_insert(data_path="hide_render", frame=1)
            ch.keyframe_insert(data_path="hide_viewport", frame=1)
            ch.keyframe_insert(data_path="hide_render", frame=start_f - 1)
            ch.keyframe_insert(data_path="hide_viewport", frame=start_f - 1)
            ch.hide_render = False
            ch.hide_viewport = False
            ch.keyframe_insert(data_path="hide_render", frame=start_f)
            ch.keyframe_insert(data_path="hide_viewport", frame=start_f)


# Timeline: 510 frames @ 30fps = 17.0 seconds
# 1–95:   5 main chassis modules lock together (M1..M5)
# 95–190: Orbit to Rear + install 4 bottom bridges & 3 rear bridges (M3×12)
# 190–275: Rear view — install Blueendless hub, hub_rear_plate (M3×14 ×4), bridge_back_4
# 275–360: Orbit back to Front — slide drawer, sloped Hagibis cartridge, HP soundbar
# 360–435: Bolt twin 19° keyboard cradles + watch dock + W122 wireless charger
# 435–510: Lower mechanical keyboard onto cradles + final hero showcase orbit

animate_move(parts["mod_1_left"],    1,  28, (0, 0, 140), hide_before=False)
animate_move(parts["mod_2_spk_l"],  20,  46, (80, 0, 120))
animate_move(parts["mod_3_spk_m"],  36,  62, (90, 0, 120))
animate_move(parts["mod_4_spk_r"],  52,  78, (100, 0, 120))
animate_move(parts["mod_5_hub"],    68,  94, (120, 0, 120))

# Bottom flush bridges slide up/forward into base pockets
animate_move(parts["bridge_bot_1"], 95, 118, (0, -70, -25))
animate_move(parts["bridge_bot_2"],102, 125, (0, -70, -25))
animate_move(parts["bridge_bot_3"],109, 132, (0, -70, -25))
animate_move(parts["bridge_bot_4"],116, 139, (0, -70, -25))

# Rear M3 bridges press onto rear face (visible during rear orbit!)
animate_move(parts["bridge_back_1"],142, 168, (0, 110, 0))
animate_move(parts["bridge_back_2"],150, 176, (0, 110, 0))
animate_move(parts["bridge_back_3"],158, 184, (0, 110, 0))

# Rear view: Blueendless hub + rear clamping plate + 4th back bridge
animate_group(hub_root,             192, 224, (0, 160, 0))
animate_move(parts["hub_rear_plate"],226, 250, (0, 130, 0))
animate_move(parts["bridge_back_4"],252, 274, (0, 120, 0))

# Front view: Drawer + Sloped Hagibis cartridge + HP Soundbar
animate_move(parts["drawer_body"],   286, 314, (0, -140, 0))
animate_move(parts["drawer_handle"], 286, 314, (0, -140, 0))
animate_move(parts["retractable_case"], 306, 334, (0, -135, 0))
animate_group(ret_root,              318, 344, (0, -165, 0))
animate_group(spk_root,              332, 368, (0, -195, 0))

# Top bolted accessories: twin 19° cradles + twin removable front pillars (after soundbar!) + watch dock + W122
animate_move(parts["kb_stand_l"],     370, 394, (0, 0, 135))
animate_move(parts["kb_stand_r"],     376, 400, (0, 0, 135))
animate_move(parts["front_pillar_l"], 394, 418, (0, -110, 0))
animate_move(parts["front_pillar_r"], 398, 422, (0, -110, 0))
animate_move(parts["watch_dock"],     402, 422, (0, 0, 120))
animate_group(watch_root,             410, 428, (0, 0, 135))
animate_group(w122_root,              414, 432, (0, 0, 135))

# Mechanical keyboard lands smoothly on 19° bolted cradles
animate_group(kb_root,              434, 466, (0, -40, 190))

# Camera rig orbiting smoothly around center (400, 72, 65)
cam_target = bpy.data.objects.new("CamTarget", None)
cam_target.location = (400.0, 72.0, 68.0)
scene.collection.objects.link(cam_target)

cam_data = bpy.data.cameras.new("MainCam")
cam_data.lens = 52.0
cam_data.clip_start = 1.0
cam_data.clip_end = 10000.0
cam_obj = bpy.data.objects.new("MainCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

track = cam_obj.constraints.new(type='TRACK_TO')
track.target = cam_target
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'


def set_cam_orbit(frame, azim_deg, elev_deg, dist, target_xyz=(400.0, 72.0, 68.0)):
    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    tx, ty, tz = target_xyz
    cam_target.location = (tx, ty, tz)
    cam_target.keyframe_insert(data_path="location", frame=frame)
    # azim=0 -> front (-Y); azim=180 -> rear (+Y)
    cx = tx + dist * math.cos(el) * math.sin(az)
    cy = ty - dist * math.cos(el) * math.cos(az)
    cz = tz + dist * math.sin(el)
    cam_obj.location = (cx, cy, cz)
    cam_obj.keyframe_insert(data_path="location", frame=frame)


# Smooth choreographed camera path
set_cam_orbit(1,   -26, 26, 1220)
set_cam_orbit(94,  -16, 22, 1180)
set_cam_orbit(140, 148, 24, 1140)   # swing smoothly to rear for M3 bridges
set_cam_orbit(200, 162, 22, 980, (580, 90, 58))   # zoom slightly toward hub rear assembly
set_cam_orbit(272, 146, 25, 1120, (440, 80, 62))
set_cam_orbit(315, -28, 22, 1140, (370, 65, 65))  # swing back to front hero side
set_cam_orbit(385, -20, 26, 1160, (400, 72, 72))
set_cam_orbit(466, -24, 23, 1180, (400, 72, 82))
set_cam_orbit(510,  18, 24, 1180, (400, 72, 82))  # slow final hero pan

for obj in (cam_obj, cam_target):
    set_smooth_interp(obj)

scene.frame_start = 1
scene.frame_end = 510
scene.render.filepath = os.path.join(FRAMES_DIR, "frame_")
bpy.ops.render.render(animation=True)
print("ASSEMBLY VIDEO FRAMES RENDERED!")
