import bpy
import math
import os
from mathutils import Vector


OUT_DIR = os.path.abspath("output")
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
        for datablock in list(datablocks):
            if datablock.users == 0:
                datablocks.remove(datablock)


def material(name, color, emission=0.0, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name=name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        if "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = (*color, 1.0)
        elif "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def cube(name, location, scale, mat=None, bevel=0.12):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        modifier = obj.modifiers.new("soft_edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
        obj.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    if mat:
        obj.data.materials.append(mat)
    return obj


def text_object(name, body, location, size=0.55, mat=None, align="CENTER", extrude=0.02):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.align_x = align
    curve.size = size
    curve.extrude = extrude
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (math.radians(90), 0, 0)
    if mat:
        obj.data.materials.append(mat)
    return obj


def cylinder(name, location, radius, depth, mat=None, vertices=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    return obj


def torus(name, location, major_radius, minor_radius, mat=None):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=32,
        minor_segments=8,
        location=location,
        major_radius=major_radius,
        minor_radius=minor_radius,
    )
    obj = bpy.context.object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    return obj


def character(name, location, shirt_mat, skin_mat, pants_mat, facing=0.0, scale=1.0):
    x, y, z = location
    parts = []
    parts.append(cube(name + "_torso", (x, y, z + 1.15 * scale), (0.72 * scale, 0.38 * scale, 0.95 * scale), shirt_mat))
    parts.append(cube(name + "_head", (x, y, z + 2.25 * scale), (0.58 * scale, 0.58 * scale, 0.58 * scale), skin_mat))
    parts.append(cube(name + "_left_leg", (x - 0.28 * scale, y, z + 0.38 * scale), (0.24 * scale, 0.34 * scale, 0.72 * scale), pants_mat))
    parts.append(cube(name + "_right_leg", (x + 0.28 * scale, y, z + 0.38 * scale), (0.24 * scale, 0.34 * scale, 0.72 * scale), pants_mat))
    parts.append(cube(name + "_left_arm", (x - 0.95 * scale, y, z + 1.15 * scale), (0.22 * scale, 0.32 * scale, 0.95 * scale), shirt_mat))
    parts.append(cube(name + "_right_arm", (x + 0.95 * scale, y, z + 1.15 * scale), (0.22 * scale, 0.32 * scale, 0.95 * scale), shirt_mat))
    return parts


def look_at(obj, target):
    direction = target - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


clear_scene()

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.use_gtao = True
scene.eevee.use_bloom = True
scene.eevee.bloom_intensity = 0.035
scene.render.resolution_x = 320
scene.render.resolution_y = 568
scene.render.resolution_percentage = 100
scene.eevee.taa_render_samples = 4
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.fps = 6
scene.frame_start = 1
scene.frame_end = 360
scene.render.filepath = os.path.join(OUT_DIR, "blender_part.mp4")

# World and camera
world = bpy.data.worlds.new("Twilight World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.035, 0.045, 0.12, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.32
scene.world = world

camera_data = bpy.data.cameras.new("Camera")
camera = bpy.data.objects.new("Camera", camera_data)
bpy.context.collection.objects.link(camera)
camera.location = (0, -12, 7)
camera.data.lens = 42
look_at(camera, Vector((0, 0, 2)))
scene.camera = camera

# Lighting
bpy.ops.object.light_add(type="AREA", location=(-5, -6, 10))
key = bpy.context.object
key.data.energy = 1300
key.data.shape = "DISK"
key.data.size = 7
bpy.ops.object.light_add(type="SUN", location=(0, 0, 12))
sun = bpy.context.object
sun.rotation_euler = (math.radians(25), 0, math.radians(-35))
sun.data.energy = 1.4

# Materials
grass = material("Grass", (0.18, 0.58, 0.22))
dirt = material("Dirt", (0.32, 0.20, 0.10))
stone = material("Stone", (0.42, 0.44, 0.48))
blue = material("Blue clothes", (0.12, 0.42, 0.95))
red = material("Hero red", (0.95, 0.18, 0.12))
white = material("White clothes", (0.88, 0.88, 0.82))
skin = material("Skin", (0.88, 0.64, 0.48))
dark = material("Dark pants", (0.10, 0.12, 0.18))
gold = material("Gold", (1.0, 0.72, 0.12), emission=0.2, metallic=0.5)
purple = material("Portal", (0.42, 0.12, 1.0), emission=1.2)
cyan = material("Portal core", (0.12, 0.75, 1.0), emission=1.5)
portal_void = material("Portal void", (0.025, 0.012, 0.09), roughness=0.9)
black = material("Gate", (0.08, 0.08, 0.12))
white_text = material("White text", (1, 1, 1), emission=0.4)

# Ground and distant cubes
cube("ground", (0, 0, -0.5), (13, 13, 0.5), grass)
city_blocks = []
for i in range(-10, 11):
    if i % 2 == 0:
        city_blocks.append(
            cube("city_block", (i * 1.15, 7 + (i % 3) * 0.3, 0.7), (0.7, 0.7, 1.0 + (i % 4) * 0.25), stone)
        )

# Two moons establish the arrival in a new world.
moon_mats = [
    material("Moon one", (0.93, 0.78, 0.52), emission=0.18),
    material("Moon two", (0.70, 0.76, 1.0), emission=0.18),
]
for name, location, radius, moon_mat in [
    ("MoonOne", (-2.4, 7.0, 5.4), 0.82, moon_mats[0]),
    ("MoonTwo", (2.4, 7.2, 5.8), 0.56, moon_mats[1]),
]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=radius, location=location)
    moon = bpy.context.object
    moon.name = name
    moon.data.materials.append(moon_mat)

# Portal
portal = torus("Portal", (0, 3.5, 4.1), 3.2, 0.22, purple)
portal_inner = torus("PortalInner", (0, 3.46, 4.1), 2.75, 0.12, cyan)
portal_core = cylinder("PortalCore", (0, 3.5, 4.1), 2.7, 0.03, purple, 48)
portal_core.rotation_euler[0] = math.radians(90)
portal_core.data.materials.clear()
portal_core.data.materials.append(portal_void)

world_chunks = []
for index, (x, y, z) in enumerate([
    (-5.0, 0.4, 0.4), (-3.5, 2.0, 0.3), (4.4, 0.7, 0.45),
    (5.4, 2.1, 0.35), (-1.0, 4.8, 0.3), (2.5, 5.2, 0.4),
]):
    world_chunks.append(
        cube("WorldChunk" + str(index), (x, y, z), (1.3, 0.55, 0.75), dirt, bevel=0.04)
    )

# Gate
gate_left = cube("GateLeft", (-4.8, 3.2, 2.2), (0.45, 0.7, 4.2), black)
gate_right = cube("GateRight", (4.8, 3.2, 2.2), (0.45, 0.7, 4.2), black)
gate_top = cube("GateTop", (0, 3.2, 6.2), (5.2, 0.7, 0.45), black)

# Characters
hero = character("Hero", (-1.6, 0.2, 0), blue, skin, dark)
hero_lvl = text_object("HeroLabel", "KITOBXON\nDaraja: 1\nKuch: Tez o'rganish", (-1.6, -0.1, 4.6), 0.27, gold)
crowd = [
    character("Crowd1", (-5.2, 0.8, 0), red, skin, dark),
    character("Crowd2", (-3.8, 1.0, 0), white, skin, dark),
    character("Crowd3", (3.7, 1.0, 0), red, skin, dark),
    character("Crowd4", (5.2, 0.8, 0), white, skin, dark),
]
champion = character("Champion", (1.7, 0.2, 0), red, skin, dark)
champ_label = text_object("ChampionLabel", "QAHRAMON\nDaraja: 99", (1.7, -0.1, 4.2), 0.30, white_text)
girl = character("Girl", (0.1, 1.3, 0), white, skin, red)
guard = character("Guard", (4.5, 2.2, 0), dark, skin, dark)

# Set useful portals hidden at end, gate initially open
portal.hide_render = False
portal_inner.hide_render = False
portal_core.hide_render = False
gate_left.hide_render = False
gate_right.hide_render = False
gate_top.hide_render = False

# Scene text cards
scene1 = text_object("Scene1Title", "BOSHQA DUNYO\n1-QISM", (0, -1.0, 5.0), 0.34, white_text)
scene1_card = cube("Scene1Card", (0, -1.3, 5.0), (5.0, 0.08, 0.9), black)
scene1_card.hide_render = False

scene2 = text_object("Scene2Title", "KITOBXON?", (0, -1.0, 5.3), 0.48, gold)
scene2.hide_render = True
scene3 = text_object("Scene3Title", "XIYONAT", (0, -1.0, 5.3), 0.58, red)
scene3.hide_render = True
ending = text_object("Ending", "1-qism tugadi\nVa u endi kuch bilan o'rganadi...", (0, -1.0, 5.1), 0.38, white_text)
ending.hide_render = True

# Keyframes helper
def set_hide(obj, frame, hidden):
    obj.hide_viewport = hidden
    obj.hide_render = hidden
    obj.keyframe_insert(data_path="hide_viewport", frame=frame)
    obj.keyframe_insert(data_path="hide_render", frame=frame)


for obj in [scene2, scene3, ending]:
    set_hide(obj, 1, True)

for gate in (gate_left, gate_right, gate_top):
    set_hide(gate, 1, True)
    set_hide(gate, 647, True)
    set_hide(gate, 648, False)

set_hide(scene2, 287, True)
set_hide(scene2, 288, False)
set_hide(scene2, 647, False)
set_hide(scene2, 648, True)
set_hide(scene3, 647, True)
set_hide(scene3, 648, False)
set_hide(scene3, 1007, False)
set_hide(scene3, 1008, True)
set_hide(ending, 1007, True)
set_hide(ending, 1008, False)

# Scene 1 portal animation
portal.scale = (0.05, 0.05, 0.05)
portal.keyframe_insert("scale", frame=24)
portal.scale = (1.0, 1.0, 1.0)
portal.keyframe_insert("scale", frame=170)
portal.rotation_euler[1] = 0
portal.keyframe_insert("rotation_euler", frame=24)
portal.rotation_euler[1] = math.radians(360)
portal.keyframe_insert("rotation_euler", frame=288)

portal_inner.scale = (0.05, 0.05, 0.05)
portal_inner.keyframe_insert("scale", frame=24)
portal_inner.scale = (1.0, 1.0, 1.0)
portal_inner.keyframe_insert("scale", frame=170)

portal_core.scale = (0.01, 0.01, 0.01)
portal_core.keyframe_insert("scale", frame=1)
portal_core.scale = (1.0, 1.0, 1.0)
portal_core.keyframe_insert("scale", frame=170)

for index, block in enumerate(city_blocks + world_chunks):
    block.keyframe_insert("location", frame=168)
    block.keyframe_insert("scale", frame=168)
    block.location = (0, 3.35, 4.1)
    block.scale = (0.02, 0.02, 0.02)
    block.keyframe_insert("location", frame=288)
    block.keyframe_insert("scale", frame=288)

falling_groups = [hero] + crowd + [champion, girl, guard]
for index, group in enumerate(falling_groups):
    for obj in group:
        landing = obj.location.copy()
        obj.location.z += 6.5 + (index % 3) * 0.55
        obj.keyframe_insert("location", frame=1)
        obj.location = landing
        obj.keyframe_insert("location", frame=260 + index * 3)

set_hide(hero_lvl, 1, True)
set_hide(hero_lvl, 288, True)
set_hide(hero_lvl, 289, False)
set_hide(hero_lvl, 1007, False)
set_hide(hero_lvl, 1008, True)

set_hide(champ_label, 1, True)
set_hide(champ_label, 288, True)
set_hide(champ_label, 289, False)
set_hide(champ_label, 1007, False)
set_hide(champ_label, 1008, True)

# Hero and champion reveal/mood
for i, frame in enumerate(range(289, 648, 12)):
    hero[0].location.z += 0.02
    hero[0].keyframe_insert("location", frame=frame)

# Girl leaves hero and turns to champion
girl_start = girl[0].location.copy()
girl[0].keyframe_insert("location", frame=648)
for part in girl:
    part.location.x -= 0.8
    part.location.y += 0.5
girl[0].keyframe_insert("location", frame=760)

# Closing gate
gate_left.keyframe_insert("location", frame=648)
gate_right.keyframe_insert("location", frame=648)
gate_left.location.x = -0.8
gate_right.location.x = 0.8
gate_left.keyframe_insert("location", frame=1008)
gate_right.keyframe_insert("location", frame=1008)

# Lighting transition
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.32
world.node_tree.nodes["Background"].inputs["Strength"].keyframe_insert("default_value", frame=648)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.18
world.node_tree.nodes["Background"].inputs["Strength"].keyframe_insert("default_value", frame=1008)

# End card fade/hold
set_hide(scene1, 1, False)
set_hide(scene1_card, 1, False)
set_hide(scene1, 287, False)
set_hide(scene1_card, 287, False)
set_hide(scene1, 288, True)
set_hide(scene1_card, 288, True)

# Keep the 60-second timing while rendering at a lower frame rate.
for action in bpy.data.actions:
    for fcurve in action.fcurves:
        for keyframe in fcurve.keyframe_points:
            keyframe.co.x *= 0.25
            keyframe.handle_left.x *= 0.25
            keyframe.handle_right.x *= 0.25

# Render
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "isekai_scene.blend"))
bpy.ops.render.render(animation=True)
