"""石材变体、金属、建筑灯带与验模用镜面水。"""
import bpy
import numpy as np
import materials


def basic(name, color, rough=.5, metal=0., emission=0.):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rough
    if emission:
        shader.inputs['Emission Color'].default_value = (*color, 1)
        shader.inputs['Emission Strength'].default_value = emission
    return mat


TINTS = {
    'Honed limestone': (.94, .98, 1.),
    'Pearl granite': (1., 1., .99),
    'Winter formwork': (.8, .86, .95),
    'Carbon cast': (.112, .12, .126),
    'Auditorium ash': (.48, .43, .4),
    'Verdigris slate': (.62, .93, 1.),
}


def tinted(source, name):
    mat = source.copy()
    mat.name = name
    tree = mat.node_tree
    socket = tree.nodes.get('Principled BSDF').inputs['Base Color']
    color = socket.links[0].from_socket
    # Blender 5.3 的 glTF 导出器从 RGBA Mix 提取 baseColorFactor。
    multiply = tree.nodes.new('ShaderNodeMix')
    multiply.data_type = 'RGBA'
    multiply.blend_type = 'MULTIPLY'
    multiply.inputs['Factor'].default_value = 1
    inputs = {s.identifier: s for s in multiply.inputs}
    inputs['B_Color'].default_value = (*TINTS[name], 1)
    tree.links.new(color, inputs['A_Color'])
    tree.links.new(next(s for s in multiply.outputs if s.type == 'RGBA'), socket)
    return mat


def water(name, rgb, ripple):
    mat = basic(name, rgb, .054)
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    shader.inputs['IOR'].default_value = 1.335
    shader.inputs['Transmission Weight'].default_value = .93
    shader.inputs['Coat Weight'].default_value = .32
    shader.inputs['Coat Roughness'].default_value = .045
    # 同一份切线法线同时用于 Cycles 和导出；用相交波列打散长直反射。
    image = bpy.data.images.get('Water capillary waves')
    if image is None:
        size = 512
        y, x = np.indices((size, size), dtype=np.float32) * (2*np.pi/size)
        height = np.zeros_like(x)
        rng = np.random.default_rng(770)
        for _ in range(28):
            u, v = rng.integers(-13, 14), rng.integers(6, 38)
            height += np.sin(u*x + v*y + rng.uniform(0, 2*np.pi)) * .047
        rgba = np.ones((size, size, 4), np.float32)
        rgba[:, :, :3] = materials._normal(height)
        image = bpy.data.images.new('Water capillary waves', size, size, alpha=False, is_data=True)
        image.pixels.foreach_set(rgba.ravel())
        image.update()
        image.pack()
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    normal = tree.nodes.new('ShaderNodeNormalMap')
    normal.inputs['Strength'].default_value = ripple
    tree.links.new(tex.outputs['Color'], normal.inputs['Color'])
    tree.links.new(normal.outputs['Normal'], shader.inputs['Normal'])
    return mat


def palette():
    m = materials.build()
    m.update({
        'floor': tinted(m['travertine'], 'Honed limestone'),
        'wall': m['travertine'],
        'granite': tinted(m['concrete'], 'Pearl granite'),
        'cold': tinted(m['concrete'], 'Winter formwork'),
        'coal': tinted(m['concrete'], 'Carbon cast'),
        'live': tinted(m['concrete'], 'Auditorium ash'),
        'slate': tinted(m['basalt'], 'Verdigris slate'),
        'edge': basic('Pool reveal', (.021, .024, .024), .23, .68),
        'seam': basic('Mineral grout', (.15, .134, .113), .86),
        'lip': basic('Form tie bevel', (.22, .20, .175), .82),
        'holes': basic('Form tie recess', (.066, .055, .046), .9),
        'brass': basic('Satin gold', (.83, .54, .218), .27, .89),
        'wash': basic('Cove 3400K', (1., .69, .405), emission=6),
        'amber': basic('Cove 2500K', (1., .518, .237), emission=9.5),
        'water': water('Atrium mirror', (.20, .34, .405), .43),
        'ink': water('Obsidian water', (.148, .199, .224), .53),
        'brook': water('Spring channel', (.35, .455, .408), .61),
        'glass': basic('Clerestory', (.87, .95, 1.), .065),
    })
    carbon = m['coal'].node_tree
    roughness = carbon.nodes.get('Principled BSDF').inputs['Roughness']
    carbon.links.remove(roughness.links[0])
    roughness.default_value = .345
    glass = m['glass'].node_tree.nodes.get('Principled BSDF')
    glass.inputs['Transmission Weight'].default_value = 1.
    glass.inputs['IOR'].default_value = 1.46
    return m
