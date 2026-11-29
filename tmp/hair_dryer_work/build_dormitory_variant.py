# 新增：基于展示版派生宿舍横放版，保留 Blender 分件并导出合批后的 Unity 网格。
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

output = Path(sys.argv[sys.argv.index('--') + 1])
bpy.ops.wm.open_mainfile(filepath=str(output / 'AER_01_HairDryer.blend'))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.name = 'AER 01 | Dormitory'
product = bpy.data.collections['AER 01 | Product']
root = bpy.data.objects['AER_01_HairDryer']
root.name = 'DormitoryHairDryer'
power = bpy.data.collections['04 | Power cord']

# 修改：外壳、饰圈和按键改为哑光配色，沿用原有网格。
palette = (
    ('HD_PetrolPlastic', '587777', .71, 0, ('Deep petrol satin',)),
    ('HD_GraphitePlastic', '333B3D', .72, 0, ('Graphite polymer', 'Brushed copper')),
    ('HD_Grille', '434C4D', .76, .02, ('Intake graphite',)),
    ('HD_Rubber', '202526', .87, 0, ('Soft-touch black', 'Recessed black')),
    ('HD_Markings', '9EACA8', .76, 0, ('Warm silver markings',)),
    ('HD_PlugContacts', '858B89', .53, .35, ('Nickel plug contacts',)),
)


def linear_color(hex_color):
    values = [int(hex_color[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    return tuple(((value + .055) / 1.055) ** 2.4 if value > .04045 else value / 12.92 for value in values) + (1,)


materials = {}
for name, hex_color, roughness, metal, originals in palette:
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = linear_color(hex_color)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metal
    for original in originals:
        materials[f'AER | {original}'] = mat

for obj in product.all_objects:
    if obj.type == 'MESH':
        for slot in obj.material_slots:
            slot.material = materials[slot.material.name]

# 修改：让机身外壳与手柄软胶同时接触桌面，字标面朝上。
bpy.context.view_layer.update()
plug_parts = [obj for obj in power.objects if obj.name.startswith(('Molded plug', 'Plug contact'))]
old_cable = bpy.data.objects['Flexible power cable']
body_parts = [obj for obj in product.all_objects if obj.type == 'MESH' and obj != old_cable and obj not in plug_parts]


def world_vertices(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [evaluated.matrix_world @ vertex.co for vertex in evaluated.data.vertices]


def bottom(points, angle):
    return min(math.sin(angle) * point.y + math.cos(angle) * point.z for point in points)


shell_vertices = world_vertices(bpy.data.objects['Main shell'])
heel_vertices = world_vertices(bpy.data.objects['Rubber handle heel'])
angle = min((math.radians(-84 + step * .1) for step in range(121)), key=lambda roll: abs(bottom(shell_vertices, roll) - bottom(heel_vertices, roll)))
ground = min(bottom(world_vertices(obj), angle) for obj in body_parts)
offset = Vector((0, 0, .0004 - ground))
sideways = Matrix.Translation(offset) @ Matrix.Rotation(angle, 4, 'X')
for obj in body_parts:
    obj.matrix_world = sideways @ obj.matrix_world

# 删除：原展示版的地面走线；新增：横放状态下的一圈桌面电源线。
bpy.data.objects.remove(old_cable, do_unlink=True)
plug_inlet = Vector((.116, .084, .005))
cord_points = [sideways @ Vector((.0698, .0017, .0068)), Vector((.085, .011, .0055)), Vector((.110, .017, .0026)), Vector((.153, .024, .0026)), Vector((.193, .045, .0026)), Vector((.207, .080, .0026)), Vector((.190, .116, .0026)), Vector((.154, .130, .0026)), Vector((.131, .115, .0026)), plug_inlet]
cord = bpy.data.curves.new('Desktop cord routing', 'CURVE')
cord.dimensions = '3D'
cord.resolution_u = 9
cord.bevel_depth = .0018
cord.bevel_resolution = 2
cord.use_fill_caps = True
spline = cord.splines.new('BEZIER')
spline.bezier_points.add(len(cord_points) - 1)
for point, position in zip(spline.bezier_points, cord_points):
    point.co = position
    point.handle_left_type = 'AUTO'
    point.handle_right_type = 'AUTO'
cable = bpy.data.objects.new('Flexible power cable', cord)
power.objects.link(cable)
cable.parent = root
cord.materials.append(bpy.data.materials['HD_Rubber'])

# 修改：沿电源线末端方向转动插头，让外壳落在桌面上。
original_anchor = Vector((.070, .053, .0059))
new_anchor = plug_inlet + Vector((0, 0, .00085))
tangent = cord_points[-2] - plug_inlet
yaw = math.atan2(tangent.y, tangent.x) - math.radians(40)
plug_pose = Matrix.Translation(new_anchor) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation(-original_anchor)
for obj in plug_parts:
    obj.matrix_world = plug_pose @ obj.matrix_world

bpy.context.view_layer.update()
body_min = min(point.z for obj in body_parts for point in world_vertices(obj))
plug_min = min(point.z for obj in plug_parts for point in world_vertices(obj))
curve_mesh = cable.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
cord_min = min(point.co.z for point in curve_mesh.vertices)
cable.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
assert .0001 <= body_min < .001 and plug_min >= 0 and cord_min >= 0, (body_min, plug_min, cord_min)
print(f'DESK_CONTACT roll={math.degrees(angle):.1f} body_mm={body_min*1000:.2f} cord_mm={cord_min*1000:.2f} plug_mm={plug_min*1000:.2f}')

# 修改：打开 Blender 时展示横放状态，源文件保留独立零件。
camera = scene.camera
camera.location = (-.18, .37, .36)
target = Vector((.041, .098, .020))
camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.ortho_scale = .409
scene.render.filepath = '//AER_01_Dormitory.png'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            viewport = area.spaces.active.region_3d
            viewport.view_rotation = camera.rotation_euler.to_quaternion()
            viewport.view_location = target
            viewport.view_distance = .49
            viewport.view_perspective = 'ORTHO'
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(output / 'AER_01_Dormitory.blend'), compress=True)

# 新增：FBX 按材质合并静态网格，减少 Unity 中的渲染器数量。
bpy.ops.object.select_all(action='DESELECT')
product_parts = [obj for obj in product.all_objects if obj.type in {'MESH', 'CURVE'}]
for obj in product_parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = cable
bpy.ops.object.convert(target='MESH')
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)  # 新增：烘焙摆放姿态，导入后各网格包围盒与实际几何对齐。
export_objects = []
for name, _, _, _, _ in palette:
    bpy.ops.object.select_all(action='DESELECT')
    parts = [obj for obj in product.all_objects if obj.type == 'MESH' and obj.data.materials[0].name == name]
    assert parts, name
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    combined = bpy.context.object
    combined.name = name
    combined.data.name = name
    export_objects.append(combined)

bpy.ops.object.select_all(action='DESELECT')
for obj in [root, *export_objects]:
    obj.select_set(True)
bpy.context.view_layer.objects.active = root
bpy.ops.export_scene.fbx(filepath=str(output / 'AER_01_Dormitory.fbx'), use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', object_types={'EMPTY', 'MESH'}, bake_anim=False)
print(f'EXPORTED groups={len(export_objects)}')

