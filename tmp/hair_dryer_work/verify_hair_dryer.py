# 新增：回读交付文件，验证零件、材质、比例和滤网网格。
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

folder = Path(sys.argv[sys.argv.index('--') + 1])


def measure(objects):
    meshes = {obj.name: obj for obj in objects if obj.type == 'MESH'}
    assert len(meshes) == 29, sorted(meshes)
    graph = bpy.context.evaluated_depsgraph_get()
    bounds = []
    triangles = 0
    for obj in meshes.values():
        assert obj.data.materials, obj.name
        assert obj.parent and obj.parent.name == 'AER_01_HairDryer', obj.name
        evaluated = obj.evaluated_get(graph)
        data = evaluated.to_mesh()
        data.calc_loop_triangles()
        triangles += len(data.loop_triangles)
        bounds.extend(evaluated.matrix_world @ Vector(point) for point in evaluated.bound_box)
        evaluated.to_mesh_clear()
    dimensions = [max(point[i] for point in bounds) - min(point[i] for point in bounds) for i in range(3)]
    return set(meshes), sorted(dimensions), triangles


bpy.ops.wm.open_mainfile(filepath=str(folder / 'AER_01_HairDryer.blend'))
product = bpy.data.collections['AER 01 | Product']
assert bpy.context.scene.unit_settings.system == 'METRIC'
assert bpy.context.scene.camera and bpy.context.scene.camera.name == '01 | Front three-quarter'
assert not any(image.source == 'FILE' and not image.packed_file for image in bpy.data.images)
parts, source_size, source_triangles = measure(product.all_objects)
vent = bpy.data.objects['Radial vent grille'].evaluated_get(bpy.context.evaluated_depsgraph_get())
topology = bmesh.new()
topology.from_mesh(vent.data)
assert all(edge.is_manifold for edge in topology.edges), 'Vent is not watertight'
topology.free()
for filename in ('AER_01_Front.png', 'AER_01_Rear.png'):
    preview = bpy.data.images.load(str(folder / filename))
    assert tuple(preview.size) == (1000, 900), filename

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(folder / 'AER_01_HairDryer.fbx'))
fbx_parts, fbx_size, fbx_triangles = measure(bpy.context.scene.objects)
assert parts == fbx_parts, (parts, fbx_parts)
assert all(abs(first - second) < .0002 for first, second in zip(source_size, fbx_size)), (source_size, fbx_size)
assert source_triangles == fbx_triangles, (source_triangles, fbx_triangles)
print(f'VERIFIED 29 mesh parts, {fbx_triangles:,} triangles, bounding dimensions cm: {[round(value * 100, 2) for value in fbx_size]}')
