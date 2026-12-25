"""
Render a short, CPU-friendly 3D deserted-city sequence with Blender.
Run: blender --background --python scripts/render_blender_scene.py
Optional: OUTPUT_VIDEO=/tmp/blender-preview.mp4
"""
import math
import os
import bpy
from mathutils import Vector

# Start from a clean scene.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    pass

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
# Disable denoising: Ubuntu's Blender package is built without OpenImageDenoiser.
scene.cycles.use_denoising = False
scene.render.threads_mode = "FIXED"
scene.render.threads = 4
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 12
scene.frame_start = 1
scene.frame_end = 96
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = os.environ.get("OUTPUT_VIDEO", "/tmp/blender-city-preview.mp4")
scene.render.use_file_extension = True
scene.world.color = (0.025, 0.035, 0.055)
scene.view_settings.view_transform = "AgX"

def material(name, color, roughness=0.8, metallic=0.0, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    if emission:
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = emission
    return m

asphalt = material("Weathered asphalt", (0.055, 0.067, 0.075))
concrete = material("Pale concrete", (0.28, 0.30, 0.29))
facades = [
    material("Facade warm stone", (0.31, 0.25, 0.20)),
    material("Facade faded blue", (0.16, 0.23, 0.27)),
    material("Facade charcoal", (0.12, 0.15, 0.17)),
    material("Facade old plaster", (0.39, 0.34, 0.27)),
]
glass = material("Dark empty windows", (0.025, 0.055, 0.075), roughness=0.25, metallic=0.35)
window_glow = material("A few distant amber windows", (0.8, 0.43, 0.12), emission=0.7)
metal = material("Oxidized metal", (0.12, 0.16, 0.17), metallic=0.65)
foliage = material("Dusty green foliage", (0.12, 0.19, 0.13))
trunk_mat = material("Tree bark", (0.16, 0.105, 0.065))
line_mat = material("Faded road markings", (0.62, 0.56, 0.40))
car_mat = material("Abandoned car paint", (0.12, 0.19, 0.22), metallic=0.45, roughness=0.35)

def cube(name, loc, scale, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        o.data.materials.append(mat)
    if bevel:
        mod = o.modifiers.new("Soft worn edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return o

def cylinder(name, loc, radius, depth, mat, vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    return o

# Ground, road and sidewalks.
cube("Endless city ground", (0, 12, -0.42), (42, 90, 0.7), concrete)
cube("Empty asphalt avenue", (0, 12, -0.045), (9.0, 90, 0.12), asphalt)
for x in (-4.8, 4.8):
    cube("Raised sidewalk", (x, 12, 0.04), (0.65, 90, 0.28), concrete, 0.06)
for y in range(-20, 55, 7):
    cube("Faded center line", (0, y, 0.025), (0.12, 3.2, 0.025), line_mat)

# Buildings recede down both sides; individual window panels give readable scale.
for side in (-1, 1):
    for i, y in enumerate(range(-2, 48, 9)):
        width = 4.0 + (i % 2) * 0.8
        height = 8.0 + ((i * 7) % 5) * 1.5
        x = side * (7.2 + (i % 3) * 0.35)
        facade = facades[(i + (side == 1)) % len(facades)]
        cube("City block building", (x, y, height / 2), (width, 8.5, height), facade, 0.08)
        # Flat roof parapet and rooftop service structures.
        cube("Roof parapet", (x, y, height + 0.18), (width + 0.12, 8.6, 0.35), concrete)
        cube("Rooftop utility", (x - side * 0.4, y + 1.0, height + 0.75), (1.1, 1.4, 1.1), metal, 0.08)
        for floor in range(max(2, int(height // 2.4))):
            z = 1.35 + floor * 2.25
            for col in range(3):
                wx = x + (col - 1) * (width * 0.27)
                wy = y - 4.28 if side == -1 else y + 4.28
                pane_mat = window_glow if (i == 3 and floor == 1 and col == 1) else glass
                cube("Recessed dark window", (wx, wy, z), (0.72, 0.055, 1.05), pane_mat, 0.025)
        # Occasional fire escape rails.
        if i % 2 == 0:
            for floor in range(1, min(4, int(height // 2.5))):
                z = floor * 2.3 + 0.45
                cube("Fire escape platform", (x - side * (width / 2 + 0.12), y, z), (0.32, 2.0, 0.12), metal)
                for yy in (-0.9, 0.9):
                    cylinder("Fire escape support", (x - side * (width / 2 + 0.12), y + yy, z - 0.55), 0.045, 1.0, metal)

# Street lamps, with subtle pools of light.
for side in (-1, 1):
    for y in range(-4, 39, 14):
        x = side * 4.45
        cylinder("Streetlamp pole", (x, y, 2.0), 0.07, 4.0, metal)
        cube("Streetlamp head", (x - side * 0.35, y, 4.0), (0.8, 0.22, 0.16), window_glow, 0.05)
        light_data = bpy.data.lights.new("Faint sodium streetlight", "AREA")
        light_data.energy = 35
        light_data.color = (1.0, 0.55, 0.28)
        light_data.shape = "DISK"
        light_data.size = 3.0
        light_obj = bpy.data.objects.new("Streetlight glow", light_data)
        scene.collection.objects.link(light_obj)
        light_obj.location = (x - side * 0.35, y, 3.8)

# Two abandoned vehicles establish scale and visual storytelling.
for x, y, angle in [(-2.0, 3.0, 0.04), (2.0, 18.0, -0.08)]:
    car = cube("Dust-covered abandoned car body", (x, y, 0.72), (1.75, 3.5, 0.85), car_mat, 0.22)
    car.rotation_euler[2] = angle
    roof = cube("Car roof", (x, y + 0.05, 1.32), (1.48, 1.8, 0.48), glass, 0.18)
    roof.rotation_euler[2] = angle
    for wx in (-0.83, 0.83):
        for wy in (-1.12, 1.12):
            wheel = cylinder("Flat abandoned tire", (x + wx, y + wy, 0.43), 0.34, 0.18, metal, 16)
            wheel.rotation_euler[1] = math.pi / 2

# Trees: trunks and canopies sway very slightly in the wind.
for side in (-1, 1):
    for y in (1, 13, 27, 40):
        x = side * 5.45
        cylinder("Tree trunk", (x, y, 1.5), 0.18, 3.0, trunk_mat)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(x, y, 3.45))
        canopy = bpy.context.object
        canopy.name = "Wind-touched tree canopy"
        canopy.scale = (1.05, 0.95, 1.25)
        canopy.data.materials.append(foliage)
        canopy.keyframe_insert(data_path="rotation_euler", frame=1)
        canopy.rotation_euler[1] = 0.045
        canopy.rotation_euler[0] = 0.025
        canopy.keyframe_insert(data_path="rotation_euler", frame=24)
        canopy.rotation_euler[1] = -0.045
        canopy.rotation_euler[0] = -0.02
        canopy.keyframe_insert(data_path="rotation_euler", frame=48)
        canopy.rotation_euler[1] = 0.045
        canopy.rotation_euler[0] = 0.025
        canopy.keyframe_insert(data_path="rotation_euler", frame=72)
        canopy.rotation_euler[1] = -0.045
        canopy.rotation_euler[0] = -0.02
        canopy.keyframe_insert(data_path="rotation_euler", frame=96)

# A rooftop wind turbine rotates throughout the shot (independent object motion).
turbine_x, turbine_y, turbine_z = 8.0, 31.0, 12.5
cylinder("Wind turbine mast", (turbine_x, turbine_y, turbine_z - 1.4), 0.09, 2.8, metal)
hub = cylinder("Wind turbine hub", (turbine_x, turbine_y, turbine_z), 0.22, 0.35, metal)
hub.rotation_euler[1] = math.pi / 2
for angle in (0, 2 * math.pi / 3, 4 * math.pi / 3):
    blade = cube("Wind turbine blade", (turbine_x, turbine_y, turbine_z + 1.05), (0.14, 0.28, 2.0), concrete, 0.06)
    blade.parent = hub
    blade.matrix_parent_inverse = hub.matrix_world.inverted()
    blade.rotation_euler[1] = angle
hub.rotation_euler[1] = 0
hub.keyframe_insert(data_path="rotation_euler", frame=1)
hub.rotation_euler[1] = math.tau * 2
hub.keyframe_insert(data_path="rotation_euler", frame=96)

# Slow drifting dust motes in the foreground.
dust_mat = material("Dust motes", (0.55, 0.48, 0.34), emission=0.25)
for i in range(16):
    x = -3.5 + (i % 8) * 0.95
    y = -2.0 + (i // 8) * 4.0
    z = 0.8 + (i % 5) * 0.55
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=0.045, location=(x, y, z))
    mote = bpy.context.object
    mote.name = "Floating dust particle"
    mote.data.materials.append(dust_mat)
    mote.location.x -= 0.8
    mote.keyframe_insert(data_path="location", frame=1)
    mote.location.x += 1.6
    mote.location.z += 0.25
    mote.keyframe_insert(data_path="location", frame=96)

# Cinematic camera push down the deserted avenue.
camera_data = bpy.data.cameras.new("Cinematic avenue camera")
camera = bpy.data.objects.new("Cinematic avenue camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera_data.lens = 38
camera.location = (0.0, -17.0, 4.2)
camera.rotation_euler = (math.radians(82), 0, 0)
camera.keyframe_insert(data_path="location", frame=1)
camera.keyframe_insert(data_path="rotation_euler", frame=1)
camera.location = (0.0, -10.0, 4.0)
camera.rotation_euler = (math.radians(82), 0, 0)
camera.keyframe_insert(data_path="location", frame=96)
camera.keyframe_insert(data_path="rotation_euler", frame=96)

# Overcast late-afternoon sun and a cool ambient fill.
sun_data = bpy.data.lights.new("Overcast directional sunlight", "SUN")
sun_data.energy = 1.4
sun_data.angle = math.radians(18)
sun = bpy.data.objects.new("Overcast directional sunlight", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(28), math.radians(-18), math.radians(-25))

fill_data = bpy.data.lights.new("Cool cinematic fill", "AREA")
fill_data.energy = 900
fill_data.shape = "DISK"
fill_data.size = 12
fill = bpy.data.objects.new("Cool cinematic fill", fill_data)
scene.collection.objects.link(fill)
fill.location = (0, -4, 13)
fill.rotation_euler = (math.radians(18), 0, 0)

# A mild contrast curve and restrained glow from the street lamps.
scene.use_nodes = True
nodes = scene.node_tree.nodes
links = scene.node_tree.links
nodes.clear()
rl = nodes.new("CompositorNodeRLayers")
glare = nodes.new("CompositorNodeGlare")
glare.glare_type = "FOG_GLOW"
glare.threshold = 1.4
glare.quality = "LOW"
comp = nodes.new("CompositorNodeComposite")
links.new(rl.outputs["Image"], glare.inputs["Image"])
links.new(glare.outputs["Image"], comp.inputs["Image"])

# Smooth animation curves.
for obj in scene.objects:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "BEZIER"

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath="/tmp/blender-city-preview.blend")
print("Rendering deserted-city Blender prototype to:", scene.render.filepath)
bpy.ops.render.render(animation=True)
print("Finished Blender prototype.")
