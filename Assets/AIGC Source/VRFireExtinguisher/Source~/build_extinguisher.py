# 新增文件：用 Blender 生成可拆分的灭火器、软管骨骼、交互锚点和实际渲染预览。
import bpy
import json
import math
from mathutils import Vector
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
EXPORT = SOURCE.parent / 'Models' # 修改：源文件迁入 Source~ 后，模型仍输出到同一素材包。
PREVIEWS = SOURCE.parent / 'Previews' # 新增：预览图集中放在 Unity 可见的 Previews 目录。
SOURCE.mkdir(parents=True, exist_ok=True)
EXPORT.mkdir(parents=True, exist_ok=True)
PREVIEWS.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1
bpy.context.preferences.filepaths.save_version = 0 # 新增：重复构建时不积累 .blend1 备份。

def material(name, color, metal=0, roughness=0.35):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = roughness
    return mat

RED = material('FE_RedPaint', (0.56, 0.012, 0.019), 0.45, 0.25)
BLACK = material('FE_BlackRubber', (0.015, 0.019, 0.023), 0, 0.52)
STEEL = material('FE_Steel', (0.62, 0.66, 0.7), 0.87, 0.2)
BRASS = material('FE_Brass', (0.48, 0.29, 0.09), 0.75, 0.27)
WHITE = material('FE_LabelWhite', (0.91, 0.93, 0.93), 0, 0.45)
LABEL = material('FE_Label', (1, 1, 1), 0, 0.7) # 新增：标签使用独立白色材质，方便直接指定图片。
GREEN = material('FE_GaugeGreen', (0.02, 0.42, 0.13), 0, 0.45)

def empty(name, parent=None, location=(0, 0, 0), rotation=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    obj.rotation_euler = rotation
    obj.empty_display_type = 'ARROWS'
    obj.empty_display_size = 0.025
    return obj

root = empty('VR_FireExtinguisher')
body = empty('Bottle', root)
pin = empty('SafetyPin', root, (-0.014, 0, 0.51))
lever = empty('SqueezeLever', body, (-0.047, 0, 0.506))
nozzle = empty('Nozzle', root, (-0.127, 0, 0.16), (0, math.pi, 0)) # 修改：喷嘴停放在提手握持端的相反侧。

def finish(obj, name, mat, parent, bevel=0):
    obj.name = name
    obj.data.materials.append(mat)
    obj.parent = parent
    if bevel:
        mod = obj.modifiers.new('EdgeBevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj

def cylinder(name, radius, depth, location, mat, parent=body, rotation=(0, 0, 0), vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth)
    obj = bpy.context.object
    obj.location = location
    obj.rotation_euler = rotation
    return finish(obj, name, mat, parent, 0.001)

def lathe(name, rings, mat, parent=body, sides=48, closed=False):
    verts = [(r * math.cos(a * 2 * math.pi / sides), r * math.sin(a * 2 * math.pi / sides), z) for z, r in rings for a in range(sides)]
    faces = [(row * sides + a, row * sides + (a + 1) % sides, (row + 1) * sides + (a + 1) % sides, (row + 1) * sides + a) for row in range(len(rings) - 1) for a in range(sides)]
    if closed:
        faces.extend([((len(rings) - 1) * sides + a, (len(rings) - 1) * sides + (a + 1) % sides, (a + 1) % sides, a) for a in range(sides)]) # 新增：环形锁耳保留真正的通孔。
    else:
        faces.extend([tuple(reversed(range(sides))), tuple((len(rings) - 1) * sides + a for a in range(sides))])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    return finish(obj, name, mat, parent)

def polygon_prism(name, outline, width, mat, parent):
    verts = [(x, y, z) for y in (-width / 2, width / 2) for x, z in outline]
    n = len(outline)
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    faces.extend([(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    return finish(obj, name, mat, parent, 0.002)

def tube(name, points, radius, mat, parent, cyclic=False, resolution=3):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = radius
    curve.bevel_resolution = 2
    curve.resolution_u = resolution
    spline = curve.splines.new('POLY')
    spline.points.add(len(points) - 1)
    for target, point in zip(spline.points, points):
        target.co = (*point, 1)
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.parent = parent
    curve.materials.append(mat)
    return obj

# 新增：瓶体外壳与固定附件合并，避免每个小零件都占一个 Renderer。
lathe('BottleShell', [(0.012, 0.069), (0.018, 0.078), (0.03, 0.084), (0.365, 0.084), (0.385, 0.082), (0.402, 0.074), (0.419, 0.057), (0.431, 0.035), (0.434, 0.026)], RED)
lathe('BaseBoot', [(0, 0.074), (0.005, 0.086), (0.029, 0.087), (0.035, 0.085)], BLACK)
cylinder('NeckCollar', 0.028, 0.012, (0, 0, 0.437), BRASS)
cylinder('ValveHousing', 0.022, 0.037, (0, 0, 0.46), BRASS)
cylinder('ValveStem', 0.009, 0.026, (0, 0, 0.488), BRASS)
cylinder('HoseConnector', 0.014, 0.041, (-0.029, 0.009, 0.463), BRASS, rotation=(0, -math.pi / 2, 0)) # 修改：阀门出管口朝向提手的前方。
polygon_prism('CarryHandle', [(-0.055, 0.487), (-0.036, 0.504), (0.021, 0.505), (0.111, 0.497), (0.127, 0.486), (0.129, 0.476), (0.113, 0.478), (0.02, 0.489), (-0.033, 0.488), (-0.052, 0.476)], 0.027, BLACK, body)
polygon_prism('LeverVisual', [(-0.014, -0.007), (-0.014, 0.01), (0.009, 0.019), (0.066, 0.035), (0.157, 0.046), (0.178, 0.041), (0.178, 0.032), (0.159, 0.032), (0.067, 0.023), (0.014, 0.006)], 0.028, RED, lever)
locking_ear = lathe('LeverPinEye', [(-0.014, 0.009), (0.014, 0.009), (0.014, 0.0036), (-0.014, 0.0036)], RED, lever, 24, True)
locking_ear.location = (0.033, 0, 0.004)
locking_ear.rotation_euler.x = math.pi / 2
receiver = lathe('FixedPinReceiver', [(-0.004, 0.008), (0.004, 0.008), (0.004, 0.0036), (-0.004, 0.0036)], BLACK, body, 24, True)
receiver.location = (-0.014, 0.024, 0.51)
receiver.rotation_euler.x = math.pi / 2
cylinder('HingeBolt', 0.0085, 0.036, (-0.047, 0, 0.506), STEEL, rotation=(math.pi / 2, 0, 0), vertices=24)
cylinder('GaugeRim', 0.018, 0.009, (-0.025, -0.023, 0.46), STEEL, rotation=(math.pi / 2, 0, 0))
cylinder('GaugeFace', 0.0158, 0.0012, (-0.025, -0.028, 0.46), WHITE, rotation=(math.pi / 2, 0, 0))
tube('GaugeGreenArc', [(-0.025 + 0.0108 * math.cos(t), -0.029, 0.46 + 0.0108 * math.sin(t)) for t in [0.55 + i * 0.08 for i in range(24)]], 0.0015, GREEN, body)
tube('GaugeNeedle', [(-0.025, -0.03, 0.46), (-0.022, -0.03, 0.47)], 0.0007, BLACK, body)

# 修改：删除标签立体文字、图标和分隔线，只保留带 0～1 UV 的独立标签曲面。
verts = []
label_center = Vector((0, -0.0855, (0.105 + 0.326) / 2))
for z in (0.105, 0.326):
    for i in range(25):
        angle = -0.72 + i * 1.44 / 24
        verts.append(Vector((0.0855 * math.sin(angle), -0.0855 * math.cos(angle), z)) - label_center)
mesh = bpy.data.meshes.new('LabelMesh')
mesh.from_pydata(verts, [], [(i, i + 1, i + 26, i + 25) for i in range(24)])
mesh.update()
uv = mesh.uv_layers.new(name='UVMap') # 新增：整张图片覆盖整个标签，左下角为 (0, 0)，右上角为 (1, 1)。
for polygon in mesh.polygons:
    for loop in polygon.loop_indices:
        vertex = mesh.loops[loop].vertex_index
        uv.data[loop].uv = (vertex % 25 / 24, vertex // 25)
obj = bpy.data.objects.new('Label', mesh)
scene.collection.objects.link(obj)
finish(obj, 'Label', LABEL, body)
obj.location = label_center

# 新增：保险销、压把和喷嘴分别拥有独立父物体与正确旋转/抓握原点。
cylinder('PinShaft', 0.0027, 0.09, (0, -0.01, 0), STEEL, pin, (math.pi / 2, 0, 0), 16) # 修改：销轴穿过活动锁耳与固定锁耳，拔出距离与门控一致。
tube('PinRing', [(0.02 * math.cos(i * 2 * math.pi / 40), -0.055, 0.02 * math.sin(i * 2 * math.pi / 40)) for i in range(40)], 0.0026, STEEL, pin, True)
tube('PinRingLink', [(0, -0.053, 0), (0, -0.055, 0.018)], 0.0025, STEEL, pin)
lathe('NozzleGripVisual', [(-0.075, 0.013), (-0.065, 0.017), (-0.053, 0.019), (-0.03, 0.018), (0, 0.019), (0.027, 0.017), (0.05, 0.014), (0.06, 0.013)], BLACK, nozzle, 32)
lathe('NozzleOutletVisual', [(0.054, 0.0098), (0.085, 0.0098), (0.085, 0.006), (0.057, 0.006)], STEEL, nozzle, 24)
cylinder('NozzleInletVisual', 0.014, 0.012, (0, 0, -0.074), BRASS, nozzle, vertices=24)

body_grip = empty('BodyGrip', body, (0.055, 0, 0.491))
empty('LeverHingeAxis', body, tuple(lever.location), (-math.pi / 2, 0, 0)) # 新增：压把铰链方向明确导出为锚点。
pin_socket = empty('PinSocket', body, tuple(pin.location))
empty('PinPullAxis', pin_socket, rotation=(math.pi / 2, 0, 0))
empty('PinGrip', pin, (0, -0.055, 0))
empty('NozzleGrip', nozzle)
spray = empty('SprayOrigin', nozzle, (0, 0, 0.096))
inlet = empty('HoseInlet', nozzle, (0, 0, -0.08), (0, math.pi, 0))
dock = empty('NozzleDock', body, tuple(nozzle.location), tuple(nozzle.rotation_euler))
outlet = empty('HoseOutlet', body, (-0.05, 0.009, 0.463), (0, -math.pi / 2, 0)) # 修改：软管起点与前方接口对齐。

def bezier(t, points):
    a, b, c, d = points
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d

path = [Vector((-0.05, 0.009, 0.463)), Vector((-0.205, 0.009, 0.463)), Vector((-0.127, 0, 0.35)), Vector((-0.127, 0, 0.24))] # 修改：整根光滑软管随接口移到提手的相反侧。
samples = 72
sides = 10
HOSE_RADIUS = 0.0102 # 修改：固定软管半径，删除原来沿管长生成的余弦波纹。
verts = []
for row in range(samples + 1):
    t = row / samples
    point = bezier(t, path)
    direction = (bezier(min(1, t + 0.001), path) - bezier(max(0, t - 0.001), path)).normalized()
    side = Vector((0, 1, 0))
    up = direction.cross(side).normalized()
    verts.extend([point + HOSE_RADIUS * (math.cos(i * 2 * math.pi / sides) * side + math.sin(i * 2 * math.pi / sides) * up) for i in range(sides)]) # 修改：生成均匀、光滑的橡胶管表面。
faces = [(r * sides + i, r * sides + (i + 1) % sides, (r + 1) * sides + (i + 1) % sides, (r + 1) * sides + i) for r in range(samples) for i in range(sides)]
mesh = bpy.data.meshes.new('HoseMesh')
mesh.from_pydata(verts, [], faces)
mesh.update()
hose = bpy.data.objects.new('Hose', mesh)
scene.collection.objects.link(hose)
finish(hose, 'Hose', BLACK, root)

# 修改：保留 12 节可编辑软管骨骼，后续交互由用户手动配置。
armature = bpy.data.armatures.new('HoseSkeleton')
rig = bpy.data.objects.new('HoseRig', armature)
scene.collection.objects.link(rig)
rig.parent = root
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
count = 12
for i in range(count):
    bone = armature.edit_bones.new(f'Hose_{i:02d}')
    bone.head = bezier(i / count, path)
    bone.tail = bezier((i + 1) / count, path)
    if i:
        bone.parent = armature.edit_bones[f'Hose_{i - 1:02d}']
        bone.use_connect = True
    bone.inherit_scale = 'NONE' # 新增：软管弯曲时避免父骨骼拉伸逐节累积。
bpy.ops.object.mode_set(mode='OBJECT')
for i in range(count):
    group = hose.vertex_groups.new(name=f'Hose_{i:02d}')
    for row in range(samples + 1):
        position = row / samples * count - 0.5
        weight = max(0, 1 - abs(position - i))
        if row == 0 and i == 0:
            weight = 1
        if row == samples and i == count - 1:
            weight = 1
        if weight:
            group.add(list(range(row * sides, (row + 1) * sides)), weight, 'REPLACE')
mod = hose.modifiers.new('FlexibleHose', 'ARMATURE')
mod.object = rig
rig.show_in_front = True

def combine_children(parent, name, exclude=()):
    objects = [obj for obj in parent.children if obj.type in {'MESH', 'CURVE', 'FONT'} and obj.name not in exclude] # 修改：允许标签保留独立 Renderer。
    if not objects:
        return
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.convert(target='MESH')
    if len(objects) > 1:
        bpy.ops.object.join() # 修改：单个网格不执行重复合并。
    obj = bpy.context.object
    obj.name = name
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for polygon in obj.data.polygons:
        polygon.use_smooth = len(polygon.vertices) == 4
    return obj

combine_children(body, 'BottleVisual', ('Label',)) # 修改：不再把标签合并进瓶体网格。
combine_children(pin, 'PinVisual')
combine_children(lever, 'LeverVisual')
combine_children(nozzle, 'NozzleVisual')
bpy.context.view_layer.update()
asset_objects = [root] + list(root.children_recursive)
for obj in asset_objects:
    obj['asset_role'] = obj.name
root['height_m'] = 0.552
# 删除：模型不再预设拔销距离和软管交互范围，这些参数由后续手动教学配置。
root['description'] = 'Separate safety pin, hinged squeeze lever, handheld nozzle, 12-bone hose, grip and spray anchors.'

# 新增：源文件保存完整结构，FBX 只导出模型与锚点，不导出灯光和摄影机。
bpy.ops.object.select_all(action='DESELECT')
for obj in asset_objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.export_scene.fbx(filepath=str(EXPORT / 'VR_FireExtinguisher.fbx'), use_selection=True, object_types={'EMPTY', 'MESH', 'ARMATURE'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', add_leaf_bones=False, bake_anim=False, use_custom_props=True)

def camera(name, position, target, scale):
    bpy.ops.object.camera_add(location=position)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    obj.data.type = 'ORTHO'
    obj.data.ortho_scale = scale
    return obj

def light(name, position, power, size, target):
    bpy.ops.object.light_add(type='AREA', location=position)
    obj = bpy.context.object
    obj.name = name
    obj.data.energy = power
    obj.data.shape = 'DISK'
    obj.data.size = size
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

floor_mat = material('StudioFloor', (0.19, 0.215, 0.25), 0, 0.8)
bpy.ops.mesh.primitive_plane_add(size=200)
floor = bpy.context.object
floor.name = 'StudioFloor'
floor.location.z = -0.001
floor.data.materials.append(floor_mat)
light('Key', (0.5, -0.7, 1.1), 65, 0.8, (0, 0, 0.28))
light('Fill', (-0.7, -0.3, 0.65), 35, 0.8, (0, 0, 0.3))
light('Rim', (0.4, 0.45, 0.8), 90, 0.6, (0, 0, 0.33))
scene.camera = camera('PreviewCamera', (0.7, -1.8, 0.85), (0.018, 0, 0.278), 0.72)
scene.world.color = (0.14, 0.14, 0.14)
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1400
scene.render.resolution_y = 1400
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.render.filepath = str(PREVIEWS / 'preview.png') # 修改：避免重新生成时写回旧 ArtSource 目录。
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA' # 新增：打开源文件即可看到已构图的模型。
            area.spaces.active.shading.color_type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'VR_FireExtinguisher.blend'))
bpy.ops.render.render(write_still=True)

stats = {}
for obj in asset_objects:
    if obj.type == 'MESH':
        obj.data.calc_loop_triangles()
        stats[obj.name] = len(obj.data.loop_triangles)
report = {'blender': bpy.app.version_string, 'triangles': stats, 'total_triangles': sum(stats.values()), 'hose_bones': count, 'parts': ['Bottle', 'Label', 'SafetyPin', 'SqueezeLever', 'Nozzle', 'Hose'], 'anchors': ['BodyGrip', 'LeverHingeAxis', 'PinSocket', 'PinPullAxis', 'PinGrip', 'NozzleGrip', 'NozzleDock', 'HoseOutlet', 'HoseInlet', 'SprayOrigin']}
(SOURCE / 'model_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print('EXTINGUISHER_BUILD_OK', json.dumps(report))
