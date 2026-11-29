# 新增：在 Blender 中生成电吹风部件，导出 FBX 并渲染正反两张预览。
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

output = Path(sys.argv[sys.argv.index('--') + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'AER 01 | Hair Dryer'
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'CENTIMETERS'
bpy.context.preferences.filepaths.save_version = 0


def collection(name, parent):
    result = bpy.data.collections.new(name)
    parent.children.link(result)
    return result


model = collection('AER 01 | Product', scene.collection)
housing = collection('01 | Housing', model)
airflow = collection('02 | Airflow', model)
controls = collection('03 | Controls', model)
power = collection('04 | Power cord', model)
studio = collection('Studio | Lights and cameras', scene.collection)
root = bpy.data.objects.new('AER_01_HairDryer', None)
model.objects.link(root)
root.empty_display_size = .014


def material(name, color, metallic, roughness, coat=0):
    result = bpy.data.materials.new(name)
    result.diffuse_color = (*color, 1)
    result.use_nodes = True
    shader = result.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Coat Weight'].default_value = coat
    shader.inputs['Coat Roughness'].default_value = .29
    return result


teal = material('AER | Deep petrol satin', (.014, .112, .125), .28, .36, .15)  # 修改：压低亮度，让深青色在棚灯下保持饱和。
dark = material('AER | Graphite polymer', (.016, .021, .026), .04, .42)
rubber = material('AER | Soft-touch black', (.014, .018, .022), 0, .48)
cavity = material('AER | Recessed black', (.006, .008, .010), 0, .57)
copper = material('AER | Brushed copper', (.58, .247, .130), .77, .28)
grille = material('AER | Intake graphite', (.062, .071, .078), .46, .33)
print_ink = material('AER | Warm silver markings', (.64, .69, .67), .28, .44)
nickel = material('AER | Nickel plug contacts', (.48, .53, .55), .85, .27)
floor_mat = material('Studio | Slate', (.052, .068, .085), .07, .44)


def register(obj, target, surface):
    for origin in list(obj.users_collection):
        origin.objects.unlink(obj)
    target.objects.link(obj)
    if target != studio:
        obj.parent = root
    obj.data.materials.append(surface)
    return obj


def mesh(name, vertices, faces, surface, target, smooth=True):
    center = sum((Vector(point) for point in vertices), Vector()) / len(vertices)
    data = bpy.data.meshes.new(name)
    data.from_pydata([Vector(point) - center for point in vertices], [], faces)
    data.validate()
    data.update()
    topology = bmesh.new()
    topology.from_mesh(data)
    loose = [vertex for vertex in topology.verts if not vertex.link_edges]
    if loose:
        bmesh.ops.delete(topology, geom=loose, context='VERTS')
    bmesh.ops.recalc_face_normals(topology, faces=list(topology.faces))
    topology.to_mesh(data)
    topology.free()
    for polygon in data.polygons:
        polygon.use_smooth = smooth
    obj = bpy.data.objects.new(name, data)
    obj.location = center
    return register(obj, target, surface)


def shape(name, rings, surface, target, closed=False):
    count = len(rings[0])
    vertices = [point for ring in rings for point in ring]
    faces = []
    connections = len(rings) if closed else len(rings) - 1
    for section in range(connections):
        start = section * count
        end = ((section + 1) % len(rings)) * count
        for index in range(count):
            next_index = (index + 1) % count
            faces.append((start + index, start + next_index, end + next_index, end + index))
    if not closed:
        faces.extend([tuple(reversed(range(count))), tuple(range(len(vertices) - count, len(vertices)))])
    return mesh(name, vertices, faces, surface, target)


def axial(name, profile, surface, target, z_center=.152, n=64, closed=False, y_center=0, transform=None):
    rings = []
    for x, ry, rz, exponent in profile:
        ring = []
        for index in range(n):
            angle = math.tau * index / n
            cos, sin = math.cos(angle), math.sin(angle)
            y = y_center + ry * math.copysign(abs(cos) ** exponent, cos)
            z = z_center + rz * math.copysign(abs(sin) ** exponent, sin)
            ring.append(transform(x, y, z) if transform else (x, y, z))
        rings.append(ring)
    return shape(name, rings, surface, target, closed)


def round_profile(profile, flatten=.95):
    return [(x, radius, radius * flatten, 1) for x, radius in profile]


def bevel(obj, width, segments=3):
    modifier = obj.modifiers.new('Edge radii', 'BEVEL')
    modifier.width = width
    modifier.segments = segments
    return modifier


def box(name, size, position, radius, surface, target, rotation=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position, rotation=(0, 0, rotation))
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    register(obj, target, surface)
    bevel(obj, radius)
    modifier = obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    modifier.keep_sharp = True
    return obj


# 新增：以闭合截面网格制作曲面外壳、可拆风嘴和独立饰环。
body = [(-.061, .0292), (-.060, .0305), (-.057, .0313), (-.050, .0328), (-.041, .0345), (-.030, .0371), (-.018, .0397), (-.004, .0421), (.012, .0440), (.028, .0450), (.042, .0450), (.053, .0441), (.063, .0426), (.069, .0414), (.072, .0402), (.073, .0389)]
shell = body + [(.072, .0358), (.069, .0352), (-.057, .0266), (-.061, .0268)]
axial('Main shell', round_profile(shell), teal, housing, closed=True)
trim = [(-.064, .0288), (-.0637, .0295), (-.0628, .0299), (-.0618, .0300), (-.0611, .0296), (-.0609, .0288), (-.0610, .0278), (-.064, .0278)]
axial('Copper nozzle collar', round_profile(trim), copper, airflow, closed=True)
nozzle = [(-.064, .0292, .0277, 1), (-.066, .0294, .0278, 1), (-.071, .0293, .0269, .99), (-.077, .0300, .0247, .95), (-.086, .0316, .0195, .89), (-.095, .0341, .0141, .80), (-.104, .0357, .0114, .70), (-.115, .0364, .0093, .62), (-.122, .0367, .0089, .59), (-.1240, .0365, .0087, .59), (-.1250, .0355, .0078, .59), (-.1250, .0338, .0063, .59), (-.1242, .0328, .0056, .60), (-.1220, .0325, .0054, .61), (-.114, .0322, .0059, .64), (-.103, .0318, .0081, .72), (-.092, .0302, .0127, .83), (-.081, .0278, .0180, .92), (-.071, .0258, .0223, 1), (-.064, .0256, .0239, 1)]
axial('Concentrator nozzle', nozzle, dark, airflow, closed=True)
axial('Recess behind outlet', round_profile([(-.063, .0257), (-.061, .0258), (-.057, .0258)]), cavity, airflow)
for index, z_offset in enumerate((-.009, 0, .009), 1):
    span = .042 if z_offset else .046
    box(f'Outlet vane {index}', (.002, span, .0014), (-.064, 0, .152 + z_offset), .0005, grille, airflow)

intake_trim = [(.0735, .0382), (.0737, .0393), (.0747, .0397), (.0772, .0394), (.0785, .0387), (.0790, .0378), (.0789, .0358), (.0777, .0351), (.0735, .0355)]
axial('Copper intake rim', round_profile(intake_trim), copper, airflow, closed=True)
axial('Intake chamber', round_profile([(.061, .036), (.063, .036), (.064, .0356)]), cavity, airflow)
axial('Intake bezel', round_profile([(.076, .0366), (.0786, .0368), (.0799, .0363), (.0803, .0352), (.0800, .0337), (.0788, .0332), (.076, .0337)]), dark, airflow, closed=True)


# 新增：进风滤网使用四圈真实开孔，边缘倒圆。
steps = 96  # 修改：减少滤网面数，同时保留最外圈 24 个开孔。
radii = [.0040, .0067, .0113, .0125, .0177, .0189, .0243, .0255, .0323, .0338, .0347]
slot_bands = {1: (12, 5, 0), 3: (12, 5, 3), 5: (16, 4, 2), 7: (24, 3, 0)}
vertices = []
for radius in radii:
    x = .0807 - .0018 * (radius / radii[-1]) ** 1.6
    for index in range(steps):
        angle = math.tau * index / steps
        vertices.append((x, radius * math.cos(angle), .152 + radius * .95 * math.sin(angle)))
faces = [tuple(reversed(range(steps)))]
for band in range(len(radii) - 1):
    for index in range(steps):
        slot = slot_bands.get(band)
        if slot and (index + slot[2]) % (steps // slot[0]) < slot[1]:
            continue
        neighbor = (index + 1) % steps
        faces.append((band * steps + index, band * steps + neighbor, (band + 1) * steps + neighbor, (band + 1) * steps + index))
filter_obj = mesh('Radial vent grille', vertices, faces, grille, airflow)
if filter_obj.data.polygons[0].normal.x < 0:
    topology = bmesh.new()
    topology.from_mesh(filter_obj.data)
    bmesh.ops.reverse_faces(topology, faces=list(topology.faces))
    topology.to_mesh(filter_obj.data)
    topology.free()
modifier = filter_obj.modifiers.new('Grille thickness', 'SOLIDIFY')
modifier.thickness = .0015
bevel(filter_obj, .00016, 1)
axial('Intake center cap', round_profile([(.0801, .0055), (.0810, .0055), (.0817, .0049), (.0819, .0042)]), dark, airflow, n=32)
axial('Intake center pin', round_profile([(.0818, .0015), (.0822, .0015), (.0824, .00115)]), copper, airflow, n=24)


# 新增：把手、控制面板及按钮分别建模。
# 修改：手柄和底部软胶共用截面算法，在接合处对齐轮廓，删除原先会重叠露边的底部截面。
def grip_rings(profile):
    rings = []
    for z, center_x, rx, ry in profile:
        ring = []
        for index in range(48):
            angle = math.tau * index / 48
            cos, sin = math.cos(angle), math.sin(angle)
            x = center_x + rx * math.copysign(abs(cos) ** .83, cos)
            y = ry * math.copysign(abs(sin) ** .83, sin)
            ring.append((x, y, z))
        rings.append(ring)
    return rings


handle_profile = [(.00630, .0418, .0137, .0120), (.00655, .0418, .0139, .0122), (.008, .0415, .0140, .0124), (.015, .040, .0148, .0135), (.024, .038, .0155, .0144), (.035, .0355, .0161, .0150), (.048, .032, .0170, .0154), (.061, .028, .0175, .0158), (.074, .024, .0182, .0163), (.087, .020, .0193, .0176), (.100, .0168, .0201, .0195), (.112, .0145, .0222, .0231), (.120, .014, .0245, .0260), (.129, .014, .0265, .0280)]
shape('Swept handle', grip_rings(handle_profile), teal, housing)

foot_profile = [(.0002, .042, .0090, .0078), (.0006, .042, .0110, .0096), (.0020, .042, .0126, .0108), (.0043, .0419, .0136, .0119), (.00585, .0418, .01385, .01215), (.00630, .0418, .0137, .0120)]
shape('Rubber handle heel', grip_rings(foot_profile), rubber, housing)


def panel_surface(x, y, z):
    return x - (z - .078) * .365, y, z


rail = [(.0120, .0100, .0234, .61), (.0040, .0108, .0245, .61), (.0025, .0106, .0244, .61), (.0014, .0097, .0234, .61)]
axial('Inset control panel', rail, dark, controls, z_center=.078, n=40, transform=panel_surface)
slot = [(.0016, .0053, .0088, .66), (.0010, .0056, .0086, .66), (.0006, .0053, .0080, .66)]
axial('Rocker switch recess', slot, cavity, controls, z_center=.074, n=32, transform=panel_surface)
rocker = [(.0012, .0043, .0064, .69), (-.0006, .0042, .0061, .69), (-.0015, .0036, .0051, .70)]
axial('Speed rocker', rocker, rubber, controls, z_center=.075, n=32, transform=panel_surface)
cold_shot = [(.0016, .0050, .0046, .91), (-.0004, .0050, .0046, .91), (-.0012, .0045, .0041, .91), (-.0015, .0041, .0037, .91)]
axial('Copper cool-shot button', cold_shot, copper, controls, z_center=.092, n=40, transform=panel_surface)
for index, (y, radius) in enumerate(((-.0036, .00054), (0, .00068), (.0036, .00083)), 1):
    marker = [(x, radius * scale, radius * scale, 1) for x, scale in ((.0015, 1), (.0011, 1), (.0009, .75))]
    axial(f'Speed marking {index}', marker, print_ink, controls, z_center=.062, y_center=y, n=16, transform=panel_surface)


# 新增：贴合筒身的丝印随模型导出为网格。
def label(name, inscription, x_pos, z_pos, width):
    data = bpy.data.curves.new(name, 'FONT')
    data.body = inscription
    font_path = Path('C:/Windows/Fonts/bahnschrift.ttf')
    if font_path.is_file():
        data.font = bpy.data.fonts.load(str(font_path))
    obj = bpy.data.objects.new(name, data)
    housing.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.object
    if not data.users:  # 新增：移除转换后闲置的文字曲线，释放外部字体引用。
        bpy.data.curves.remove(data)
    obj.parent = root
    obj.data.materials.append(print_ink)
    scale = width / obj.dimensions.x
    for vertex in obj.data.vertices:
        x = x_pos + vertex.co.x * scale
        z = z_pos + vertex.co.y * scale
        for (left_x, left_r), (right_x, right_r) in zip(body, body[1:]):
            if left_x <= x <= right_x:
                factor = (x - left_x) / (right_x - left_x)
                radius = left_r + (right_r - left_r) * factor
                break
        offset = z - .152
        y = -math.sqrt(radius * radius - (offset / .95) ** 2) - .00020
        vertex.co = (x, y, z)
    obj.data.update()


label('Housing wordmark', 'A E R   /   0 1', -.022, .158, .040)
label('Housing submark', 'A I R F L O W   S E R I E S', -.0218, .1517, .027)
for font in list(bpy.data.fonts):  # 新增：删除转为网格后闲置的外部字体引用。
    if not font.users and font.filepath != '<builtin>':
        bpy.data.fonts.remove(font)


# 新增：电源线、尾部护套和插头单独分件。
grommet = [(.051, .0074), (.056, .0074), (.058, .0063), (.059, .0058), (.061, .0056), (.0617, .0048), (.0634, .0048), (.064, .0040), (.0660, .0039), (.0668, .0032), (.0703, .0027), (.071, .0025)]
axial('Cord strain relief', round_profile(grommet, .94), rubber, power, z_center=.0108, n=32, transform=lambda x, y, z: (x, y + (x - .051) * .09, z - (x - .051) * .21))
cord = bpy.data.curves.new('Cord routing', 'CURVE')
cord.dimensions = '3D'
cord.resolution_u = 10
cord.bevel_depth = .0020
cord.bevel_resolution = 3
cord.use_fill_caps = True
points = [(.068, .0018, .0072), (.078, .0029, .0040), (.093, .008, .0021), (.120, .023, .00205), (.144, .047, .00205), (.145, .073, .00205), (.124, .089, .00205), (.100, .083, .00205), (.084, .065, .00215), (.070, .053, .0049)]
spline = cord.splines.new('BEZIER')
spline.bezier_points.add(len(points) - 1)
for point, coordinate in zip(spline.bezier_points, points):
    point.co = coordinate
    point.handle_left_type = 'AUTO'
    point.handle_right_type = 'AUTO'
cable = register(bpy.data.objects.new('Flexible power cable', cord), power, rubber)
bpy.ops.object.select_all(action='DESELECT')
cable.select_set(True)
bpy.context.view_layer.objects.active = cable
bpy.ops.object.convert(target='MESH')

plug_pos = Vector((.070, .053, .0059))
angle = math.radians(40)
direction = Vector((math.cos(angle), math.sin(angle), 0))
side = Vector((-math.sin(angle), math.cos(angle), 0))


def plug_space(x, y, z):
    return plug_pos + x * direction + y * side + Vector((0, 0, z))


plug_shape = [(.005, .0032, .0030, 1), (.002, .0042, .0035, .86), (-.001, .0052, .0042, .75), (-.005, .0080, .0051, .56), (-.009, .0091, .0054, .48), (-.019, .0094, .0054, .43), (-.023, .0093, .0053, .43), (-.024, .0084, .0045, .43)]
axial('Molded plug housing', plug_shape, dark, power, z_center=0, n=48, transform=plug_space)
for index, lateral in enumerate((-.0044, .0044), 1):
    box(f'Plug contact {index}', (.013, .00155, .0040), plug_space(-.030, lateral, 0), .00045, nickel, power, angle)


# 新增：独立灯光和相机生成两张商品预览，FBX 只包含产品。
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, .0002))
ground = bpy.context.object
ground.name = 'Studio backdrop'
register(ground, studio, floor_mat)


def area(name, position, target, watts, size, color, width=None):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = watts
    data.color = color
    data.shape = 'RECTANGLE' if width else 'DISK'
    data.size = size
    if width:
        data.size_y = width
    obj = bpy.data.objects.new(name, data)
    studio.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


area('Key softbox', (-.24, -.30, .39), (-.025, 0, .11), 8.5, .38, (1, .90, .81), .22)
area('Strip highlight', (.045, .17, .28), (0, 0, .12), 9.5, .33, (.72, .88, 1), .085)
area('Low fill', (.16, -.26, .17), (.02, 0, .12), 4.8, .24, (.85, .94, 1))
area('Warm rim', (.28, .10, .21), (.06, 0, .12), 3.6, .20, (1, .76, .61), .09)


def camera(name, position, target, scale):
    data = bpy.data.cameras.new(name)
    data.type = 'ORTHO'
    data.ortho_scale = scale
    data.clip_start = .005
    obj = bpy.data.objects.new(name, data)
    studio.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    return obj


hero = camera('01 | Front three-quarter', (-.31, -.57, .30), (.006, .017, .096), .317)
rear = camera('02 | Rear three-quarter', (.36, -.53, .269), (.010, .02, .096), .329)  # 修改：为后视图风嘴预留更多边距。
scene.world = bpy.data.worlds.new('Studio environment')
scene.world.use_nodes = True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value = (.26, .32, .42, 1)
scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value = .23
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 40
scene.cycles.use_denoising = True
scene.render.resolution_x = 1000
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = -.25
scene.camera = hero

bpy.ops.object.select_all(action='DESELECT')
export_objects = list(model.all_objects)
for obj in export_objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = root
bpy.ops.export_scene.fbx(filepath=str(output / 'AER_01_HairDryer.fbx'), use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', object_types={'EMPTY', 'MESH'}, use_mesh_modifiers=True, bake_anim=False)

evaluated = bpy.context.evaluated_depsgraph_get()
triangle_count = 0
for obj in export_objects:
    if obj.type != 'MESH':
        continue
    product_mesh = obj.evaluated_get(evaluated).to_mesh()
    product_mesh.calc_loop_triangles()
    triangle_count += len(product_mesh.loop_triangles)
    obj.evaluated_get(evaluated).to_mesh_clear()
print(f'PRODUCT_CHECK mesh_count={len(export_objects) - 1} triangles={triangle_count}', flush=True)

bpy.ops.object.select_all(action='DESELECT')
for obj in studio.objects:
    obj.hide_set(True)
for screen in bpy.data.screens:
    for editor in screen.areas:
        if editor.type == 'VIEW_3D':
            viewport = editor.spaces.active
            viewport.shading.color_type = 'MATERIAL'
            viewport.overlay.show_floor = False
            viewport.overlay.show_axis_x = False
            viewport.overlay.show_axis_y = False
            viewport.overlay.show_extras = False
            viewport.clip_start = .001
            viewport.region_3d.view_rotation = hero.rotation_euler.to_quaternion()
            viewport.region_3d.view_location = (.009, .018, .095)
            viewport.region_3d.view_distance = .405
            viewport.region_3d.view_perspective = 'ORTHO'
scene.render.filepath = '//AER_01_Front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(output / 'AER_01_HairDryer.blend'), compress=True)

for obj in studio.objects:
    obj.hide_set(False)
for camera_obj, filename in ((hero, 'AER_01_Front.png'), (rear, 'AER_01_Rear.png')):
    scene.camera = camera_obj
    scene.render.filepath = str(output / filename)
    bpy.ops.render.render(write_still=True)

