"""分区 Cycles 漫射光与 AO。光照与材质解耦，按节点 extras 关联外置 WebP。"""
import json
from pathlib import Path
from struct import unpack_from
from time import perf_counter

import bpy
import numpy as np
from finishes import TINTS


def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.context.view_layer.update()


def bake_pass(scene, atlas, kind, samples):
    scene.cycles.samples = samples
    size = atlas.size
    target = bpy.data.images.new(atlas.name+'_'+kind, size, size, alpha=False, float_buffer=True, is_data=True)
    materials = {mat for obj in atlas.objects for mat in obj.data.materials}
    active = {}
    for mat in materials:
        nodes = mat.node_tree.nodes
        node = nodes.new('ShaderNodeTexImage')
        node.image = target
        nodes.active = node
        active[mat] = node
    try:
        options = {'pass_filter': {'DIRECT', 'INDIRECT'}} if kind == 'DIFFUSE' else {}
        result = bpy.ops.object.bake(type=kind, margin=16, margin_type='EXTEND',
                                     use_clear=True, uv_layer='UVMap_Light', **options)
        if 'FINISHED' not in result:
            raise RuntimeError((kind, result))
        data = np.empty((size, size, 4), dtype=np.float32)
        target.pixels.foreach_get(data.ravel())
        if not np.isfinite(data).all() or np.max(data[:, :, :3]) <= 0:
            raise RuntimeError('无有效光照: '+atlas.name+' '+kind)
        return data[:, :, :3]
    finally:
        for mat, node in active.items():
            mat.node_tree.nodes.remove(node)
        bpy.data.images.remove(target)


def denoise_map(values, path, atlas):
    # Bake 不会自动走相机去噪器。独立合成场景对线性光照执行 OIDN，
    # 再用 Standard 映射编码为 sRGB，避开展厅相机的曝光和 AgX 曲线。
    size = values.shape[0]
    scene = bpy.data.scenes.new('Lightmap denoising')
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 1
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'OPEN_EXR'
    scene.render.image_settings.color_depth = '16'
    scene.render.image_settings.color_mode = 'RGB'
    cache = Path(__file__).parent/'cache'/'lightmaps'
    cache.mkdir(parents=True, exist_ok=True)
    filtered = cache/(atlas.name+'.exr')
    scene.render.filepath = str(filtered)
    scene.view_settings.view_transform = 'Standard'
    scene.render.dither_intensity = 0
    tree = bpy.data.node_groups.new('Lightmap filter', 'CompositorNodeTree')
    scene.compositing_node_group = tree
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    src = tree.nodes.new('CompositorNodeImage')
    src.image = image = bpy.data.images.new('DiffuseAO', size, size, alpha=False,
                                            float_buffer=True, is_data=True)
    buffer = np.ones((size, size, 4), np.float32)
    buffer[:, :, :3] = values
    image.pixels.foreach_set(buffer.ravel())
    image.update()
    filter_node = tree.nodes.new('CompositorNodeDenoise')
    out = tree.nodes.new('NodeGroupOutput')
    tree.links.new(src.outputs[0], filter_node.inputs['Image'])
    tree.links.new(filter_node.outputs[0], out.inputs[0])
    try:
        bpy.ops.render.render(scene=scene.name, write_still=True)
        # 在去噪后延展，避免将单个未收敛的边缘采样复制成整条噪声。
        result = bpy.data.images.load(str(filtered), check_existing=False)
        try:
            result.pixels.foreach_get(buffer.ravel())
            extend_charts(buffer[:, :, :3], atlas)
            result.pixels.foreach_set(buffer.ravel())
            result.update()
            scene.render.image_settings.file_format = 'WEBP'
            scene.render.image_settings.quality = 92
            result.save_render(str(path), scene=scene)
        finally:
            bpy.data.images.remove(result)
    finally:
        bpy.data.scenes.remove(scene)
        bpy.data.node_groups.remove(tree)
        bpy.data.images.remove(image)


def extend_charts(values, atlas):
    # Cycles 的 EXTEND 会沿 UV 边缘复制模板缝、压条遮住的亚像素。
    # 以各岛内部一圈完整纹素重新外推。重叠填边归最近的岛，不改岛内光照。
    radius = 16
    distance = np.full(atlas.mask.shape, np.inf, np.float32)
    for x, y, w, h in atlas.rectangles:
        x0, y0 = max(0, x-radius), max(0, y-radius)
        xs = np.arange(x0, min(x+w+radius, atlas.size))
        ys = np.arange(y0, min(y+h+radius, atlas.size))
        src_x = np.clip(xs, x, x+w-1)
        src_y = np.clip(ys, y, y+h-1)
        d = (xs-src_x)**2 + (ys-src_y)[:, None]**2
        area = np.s_[y0:y0+len(ys), x0:x0+len(xs)]
        nearest = distance[area]
        update = (d < nearest) & ~atlas.mask[area]
        j, i = np.nonzero(update)
        # 在 UV 岛长边上保留细节，只在跨出边界的方向向内退让。
        dx, dy = min(3, (w-1)//2), min(3, (h-1)//2)
        u = np.where(xs == src_x, xs, np.clip(xs, x+dx, x+w-1-dx))
        v = np.where(ys == src_y, ys, np.clip(ys, y+dy, y+h-1-dy))
        values[area][update] = values[v[j], u[i]]
        nearest[update] = d[update]
    valid = atlas.mask | np.isfinite(distance)
    values[~valid] = 0
    fill_gutters(values, valid)


def fill_gutters(rgb, valid):
    """沿 Mip 链向下汇总再向上回填。只处理 Extend 以外未写入的空白。"""
    if valid.all():
        return
    n = len(valid)//2
    count = valid.reshape(n, 2, n, 2).sum(axis=(1, 3))
    parent = rgb.reshape(n, 2, n, 2, 3).sum(axis=(1, 3))
    parent /= np.maximum(count, 1)[:, :, None]
    fill_gutters(parent, count > 0)
    for i in range(2):
        for j in range(2):
            missing = ~valid[i::2, j::2]
            rgb[i::2, j::2][missing] = parent[missing]


def check_webp(path, mask):
    # 重新解码实际交付文件。按 sRGB 编码值计算归一化亮度，排除 UV 外扩边。
    image = bpy.data.images.load(str(path), check_existing=False)
    try:
        image.colorspace_settings.name = 'Non-Color'
        rgba = np.empty((*mask.shape, 4), np.float32)
        image.pixels.foreach_get(rgba.ravel())
        luma = rgba[:, :, :3] @ np.array([.2126, .7152, .0722], np.float32)
        for area, pixels in (('UV', luma[mask]), ('ALL', luma)):
            p95, p99 = np.percentile(pixels, (95, 99))
            print('WEBP', path.name, area, 'p95', round(p95, 5), 'p99', round(p99, 5),
                  'max', round(float(pixels.max()), 5), flush=True)
            if not 0 < p99 <= .92:
                raise RuntimeError(f'{path}: {area} p99={p99}')
    finally:
        bpy.data.images.remove(image)


def bake(scene, atlas, destination):
    start = perf_counter()
    select(atlas.objects)
    scene.world.light_settings.distance = .65
    samples = 128 if atlas.name == 'pond' else 64
    diffuse = bake_pass(scene, atlas, 'DIFFUSE', samples)
    ao = bake_pass(scene, atlas, 'AO', 32)
    values = diffuse*(.76+.24*ao)
    # 线性区由节点内的还原倍数恢复。对极亮的直射尾部保色相压缩，
    # 给去噪和 WebP 振铃留下余量，避免逐通道截白。
    peak = values.max(axis=2)
    scale = max(1., float(np.percentile(peak[atlas.mask], 99.7))/.63)
    for obj in atlas.objects:
        obj['lightMapScale'] = scale
    values /= scale
    over = np.maximum(peak/scale-.65, 0)
    values *= ((.65 + .19*over/(.19+over))/(.65+over))[:, :, None]
    out = destination/'lightmaps'/(atlas.name+'.webp')
    out.parent.mkdir(parents=True, exist_ok=True)
    denoise_map(values, out, atlas)
    check_webp(out, atlas.mask)
    print('BAKE', atlas.name, out.stat().st_size, 'bytes', round(perf_counter()-start, 2), 's',
          'scale', round(scale, 5), 'samples', samples, flush=True)


def export_glb(objects, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    select(objects)
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format='GLB', use_selection=True, export_apply=True,
        export_yup=True, export_texcoords=True, export_normals=True, export_materials='EXPORT',
        export_extras=True, export_image_format='WEBP', export_image_quality=84,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
        export_draco_position_quantization=16, export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=16)
    if 'FINISHED' not in result:
        raise RuntimeError('GLB export failed: '+str(path))


def verify(destination):
    for path in sorted(destination.glob('*.glb')):
        data = path.read_bytes()
        length = unpack_from('<I', data, 12)[0]
        gltf = json.loads(data[20:20+length])
        nodes = {n['name']: n for n in gltf['nodes']}
        assert all(img['mimeType'] == 'image/webp' for img in gltf['images'])
        if path.name.startswith('plinth_'):
            required = {'VinylDisc', 'TonearmPivot', 'SleevePivot', 'SleeveFront',
                        'SleeveBack', 'BonusSilverDisc', 'TurntablePlatter'}
            assert required.issubset(nodes), required-set(nodes)
        else:
            assert {'Station_%02d' % i for i in range(12)}.issubset(nodes)
            assert 'WaterLevel' in nodes and 'PreviewMirror' not in nodes
            leaves = [m for m in gltf['materials'] if m['name'].startswith('Leaves_')]
            assert len(leaves) == 4 and all(m['alphaMode'] == 'MASK' and
                                             abs(m['alphaCutoff']-.45) < 1e-5 for m in leaves)
            normal_maps = {m['name'] for m in gltf['materials'] if 'normalTexture' in m}
            assert {'Quartz sand', 'Obsidian water', 'Spring channel', 'travertine'} <= normal_maps
            materials = {m['name']: m['pbrMetallicRoughness'] for m in gltf['materials']}
            for name, rgb in TINTS.items():
                pbr = materials[name]
                assert 'baseColorTexture' in pbr and np.allclose(
                    pbr.get('baseColorFactor', [1]*4), (*rgb, 1)), name
        triangles = 0
        for node in nodes.values():
            if 'mesh' not in node:
                continue
            lightmap = node.get('extras', {}).get('lightMap')
            for primitive in gltf['meshes'][node['mesh']]['primitives']:
                assert 'KHR_draco_mesh_compression' in primitive['extensions']
                triangles += gltf['accessors'][primitive['indices']]['count']//3
                if lightmap:
                    assert (destination/lightmap).is_file()
                    assert node['extras']['lightMapScale'] > 0
                    assert 'TEXCOORD_1' in primitive['attributes']
        print('ASSET', path.name, len(data), 'bytes', triangles, 'triangles', flush=True)
    size = sum(path.stat().st_size for path in destination.rglob('*') if path.is_file())
    print('MODELS', size, 'bytes', flush=True)
    if size > 15_000_000:
        raise RuntimeError('超出 15 MB 预算')
