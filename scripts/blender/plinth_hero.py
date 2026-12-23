"""图 08 展台。米制，正面为 -Y。仅在 build 中创建数据，不依赖当前选择。"""
from math import asin, atan2, cos, hypot, pi, radians, sin, tau

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector


TOP = 1.04
# 后移至配重在水平摆动时的最大扫掠半径之外。
SLEEVE = Vector((.35, .242, 1.38))
LEAN = radians(-11)
SPINDLE = (-.229, -.012)
ARM = (.044, .095, 1.125)
PARK = radians(7)
TIP = (-.016, -.315, -.027)
MAT_Z = 1.085
DISC_Z = MAT_Z + .0015
GROOVE_Z = .0013


def _material(name, color, roughness, metal=0., emission=0.):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1.)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metal
    if emission:
        shader.inputs['Emission Color'].default_value = (*color, 1.)
        shader.inputs['Emission Strength'].default_value = emission
    return mat


def _normal_map(mat, image, strength):
    tree = mat.node_tree
    texture = tree.nodes.new('ShaderNodeTexImage')
    texture.image = image
    normal = tree.nodes.new('ShaderNodeNormalMap')
    normal.inputs['Strength'].default_value = strength
    tree.links.new(texture.outputs['Color'], normal.inputs['Color'])
    tree.links.new(normal.outputs['Normal'], tree.nodes.get('Principled BSDF').inputs['Normal'])
    return mat


def _brushed(name, color, roughness):
    """沿 UV 横向拉丝，适用于踢脚、L 形折边与唱盘厚边。"""
    image = bpy.data.images.get('Linear brushed finish')
    if not image:
        image = bpy.data.images.new('Linear brushed finish', 64, 256, alpha=False, is_data=True)
        slope = np.random.default_rng(2900).normal(0, .11, (256, 1))
        rgba = np.ones((256, 64, 4), dtype=np.float32)
        rgba[:, :, 0] = .5
        rgba[:, :, 1] = .5 + .5 * slope
        rgba[:, :, 2] = .5 + .5 * np.sqrt(1. - slope**2)
        image.pixels.foreach_set(rgba.ravel())
        image.update()
        image.pack()
    return _normal_map(_material(name, color, roughness, .93), image, .78)


def _machined(mat, strength):
    """车削方向沿圆周变化。将微槽斜率直接写进切线空间法线贴图，GLB 也能保留。"""
    size = 512
    name = 'Phono radial tool marks'
    image = bpy.data.images.get(name)
    if not image:
        image = bpy.data.images.new(name, size, size, alpha=False, is_data=True)
        image.colorspace_settings.name = 'Non-Color'
        y, x = np.indices((size, size), dtype=np.float32) - (size - 1) * .5
        r = np.hypot(x, y)
        slope = .24 * np.sin(r * 2.54) + .075 * np.cos(r * .91)
        slope += .045 * np.sin(r * .28)
        slope *= np.clip(r / 15., 0., 1.)
        rgba = np.ones((size, size, 4), dtype=np.float32)
        rgba[:, :, 0] = .5 + .5 * slope * x / r
        rgba[:, :, 1] = .5 + .5 * slope * y / r
        rgba[:, :, 2] = .5 + .5 * np.sqrt(1. - slope**2)
        image.pixels.foreach_set(rgba.ravel())
        image.update()
        image.pack()
    return _normal_map(mat, image, strength)


def _node(name, parent, location=(0, 0, 0), data=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


class Parts:
    """按运动部件合批。旋转件以轴心作为网格原点，全部尺寸直接写到顶点。"""
    def __init__(self):
        self.bm = bmesh.new()
        self.materials = []

    def index(self, mat):
        if mat not in self.materials:
            self.materials.append(mat)
        return self.materials.index(mat)

    def face(self, vertices, mat, smooth=False):
        face = self.bm.faces.new(vertices)
        face.material_index = self.index(mat)
        face.smooth = smooth
        return face

    def rectangle(self, left, right, bottom, top, z, seam=False):
        points = [(left, bottom), (right, bottom)]
        if seam:
            points.extend([(right, -.0055), (right, .0055)])
        points.extend([(right, top), (left, top)])
        return [self.bm.verts.new((x, y, z)) for x, y in points]

    def bridge(self, a, b, mat, skip=None, smooth=False):
        for i in range(len(a)):
            if i == skip:
                continue
            j = (i + 1) % len(a)
            self.face([a[i], a[j], b[j], b[i]], mat, smooth)

    def bevel(self, points, width, segments=2):
        edges = {edge for v in points for edge in v.link_edges}
        self.bm.normal_update()
        edges = [edge for edge in edges if edge.calc_face_angle(0) > .01]
        bmesh.ops.bevel(self.bm, geom=edges, offset=width, segments=segments,
                        affect='EDGES', material=-1, profile=.5)

    def box(self, mat, center, dims, bevel=0., yaw=0.):
        x, y, z = (v * .5 for v in dims)
        low = self.rectangle(-x, x, -y, y, -z)
        high = self.rectangle(-x, x, -y, y, z)
        self.face(low[::-1], mat)
        self.bridge(low, high, mat)
        self.face(high, mat)
        transform = Matrix.Rotation(yaw, 3, 'Z')
        for v in low + high:
            v.co = transform @ v.co + Vector(center)
        if bevel:
            self.bevel(low + high, bevel)

    def lathe(self, mat, base, profile, count=32, axis=(0, 0, 1), hollow=False):
        """截面从下至上，空心件截面还沿内壁返回。曲面与水平面分开着色。"""
        rot = Vector(axis).to_track_quat('Z', 'Y')
        origin = Vector(base)
        circle = [(cos(tau*i/count), sin(tau*i/count)) for i in range(count)]
        rings = [[self.bm.verts.new(origin + rot @ Vector((x*r, y*r, z)))
                  for x, y in circle] for r, z in profile]
        if hollow:
            rings.append(rings[0])
        else:
            self.face(rings[0][::-1], mat)
            self.face(rings[-1], mat)
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            dz = abs(profile[i][1] - profile[(i + 1) % len(profile)][1])
            self.bridge(a, b, mat, smooth=dz > 1e-6)

    def rod(self, mat, start, end, radius, count=16):
        axis = Vector(end) - Vector(start)
        self.lathe(mat, start, ((radius, 0.), (radius, axis.length)), count, axis)

    def finish(self, name, parent, location=(0, 0, 0), tile=1., planar=False):
        mesh = bpy.data.meshes.new(name)
        for mat in self.materials:
            mesh.materials.append(mat)
        self.bm.normal_update()
        layer = self.bm.loops.layers.uv.new('UVMap')
        for face in self.bm.faces:
            axis = max(range(3), key=lambda i: abs(face.normal[i]))
            for loop in face.loops:
                x, y, z = loop.vert.co
                if planar or axis == 2:
                    s, t = x, y
                elif axis == 1:
                    s, t = x, z
                else:
                    s, t = y, z
                loop[layer].uv = (.5 + s/tile, .5 + t/tile)
        self.bm.to_mesh(mesh)
        self.bm.free()
        mesh.update()
        return _node(name, parent, location, mesh)


def _channel(body, low, rim, opening, floor, stone):
    # 台面横切至右立面，再沿立面切到底。留出 9 mm 深、11 mm 宽的连续槽。
    cuts = []
    for i in (2, 3):
        inner = [body.bm.verts.new(vertex.co + Vector(offset)) for vertex, offset in (
            (low[i], (-.009, 0, 0)), (rim[i], (-.009, 0, -.009)),
            (opening[i], (0, 0, -.009)))]
        cuts.append(inner)
        wall = [low[i], rim[i], opening[i], *reversed(inner)]
        body.face(wall[::-1] if i == 2 else wall, stone)
    a, b = cuts
    body.face([a[0], b[0], b[1], a[1]], stone)
    body.face([a[1], b[1], b[2], a[2]], stone)
    body.face([opening[2], a[2], b[2], opening[3], floor[3], floor[2]], stone)
    body.face((low[:3] + [a[0], b[0]] + low[3:])[::-1], stone)


def _base_trim(root, dark):
    metal = _brushed('BrushedKickplate', (.72, .495, .21), .176)
    trim = Parts()
    # 正面距槽口 2 mm，黄铜宽 8 mm、厚 5.4 mm，折角是同一实体。
    profile = [(.618, .045), (.618, TOP-.002), (.15, TOP-.002),
               (.15, TOP-.0074), (.6126, TOP-.0074), (.6126, .045)]
    front, back = [[trim.bm.verts.new((x, y, z)) for x, z in profile] for y in (-.004, .004)]
    trim.face(front, metal)
    trim.face(back[::-1], metal)
    trim.bridge(back, front, metal)
    trim.bevel(front + back, .0008)
    # 立面拉丝沿长边向下转折。
    obj = trim.finish('BrassLInlay', root, tile=.105)
    for poly in obj.data.polygons:
        if abs(poly.normal.x) > .9:
            for i in poly.loop_indices:
                uv = obj.data.uv_layers.active.data[i].uv
                uv.x, uv.y = uv.y, uv.x

    foot = Parts()
    foot.box(metal, (0, 0, .024), (1.18, .66, .036), .0012)
    foot.box(dark, (0, 0, .0435), (1.174, .654, .003), .0004)
    foot.box(dark, (0, 0, .003), (1.148, .628, .006), .0006)
    foot.finish('BrassKickplate', root, tile=.14)
    # 2900 K 暖白的线性 RGB。灯面只朝地面发光，藏在踢脚最低处的回边内。
    light = Parts()
    glow = _material('PlinthGlow2900K', (1., .46, .14), .52, emission=1.6)
    glow.use_backface_culling = True
    outer = light.rectangle(-.587, .587, -.327, .327, .0059)
    inner = light.rectangle(-.577, .577, -.317, .317, .0059)
    light.bridge(inner, outer, glow)
    light.finish('KickplateLight', root)


def _cabinet(root, pond, stone, dark):
    body = Parts()
    w, d, base, top = (.80, .46, .14, .88) if pond else (.62, .36, .045, TOP)
    low = body.rectangle(-w, w, -d, d, base, not pond)
    rim = body.rectangle(-w, w, -d, d, top, not pond)
    opening = body.rectangle(-.554, .15, -.276, .276, top, not pond)
    floor = body.rectangle(-.554, .15, -.276, .276, top-.025, not pond)
    for a, b in ((low, rim), (rim, opening), (opening, floor)):
        body.bridge(a, b, stone, skip=None if pond else 2)
    body.face(floor, dark)
    if pond:
        body.face(low[::-1], stone)
        support = Parts()
        support.box(dark, (0, 0, .07), (1.16, .54, .14), .006)
        support.finish('IslandRecess', root)
    else:
        _channel(body, low, rim, opening, floor, stone)
        _base_trim(root, dark)
    body.bevel(low + rim + opening, .0025, 3)
    body.finish('BasaltIsland' if pond else 'TravertineCabinet', root, tile=1.35)


def _walnut_frame(root, walnut):
    # 45° 拼角的实木边框和芯板各自倒角，侧边顺纹，外缘距石材 3 mm。
    panel = Parts()
    panel.box(walnut, (-.202, 0, 1.031), (.659, .507, .018), .0011)
    outer = [(-.551, -.273), (.147, -.273), (.147, .273), (-.551, .273)]
    inner = [(-.532, -.254), (.128, -.254), (.128, .254), (-.532, .254)]
    for i in range(4):
        j = (i + 1) % 4
        corners = (outer[i], outer[j], inner[j], inner[i])
        a, b = [[panel.bm.verts.new((x, y, z)) for x, y in corners] for z in (TOP-.018, TOP)]
        panel.face(a[::-1], walnut)
        panel.face(b, walnut)
        panel.bridge(a, b, walnut)
        panel.bevel(a+b, .0008)
    deck = panel.finish('WalnutDeck', root, tile=.8)
    for poly in deck.data.polygons:
        if abs(poly.normal.z) > .5 and abs(poly.center.x+.202) > .3299:
            for i in poly.loop_indices:
                uv = deck.data.uv_layers.active.data[i].uv
                uv.x, uv.y = uv.y, uv.x


def _deck(root, walnut, brass, dark):
    _walnut_frame(root, walnut)
    fittings = Parts()
    fittings.box(dark, (-.202, 0, 1.0185), (.703, .551, .007))
    fittings.lathe(dark, (-.499, -.219, TOP), [(.016, 0), (.016, .0015)], 32)
    fittings.lathe(brass, (-.499, -.219, TOP),
                   [(.013, .0015), (.013, .005), (.0117, .006)], 32)
    fittings.lathe(dark, (*SPINDLE, TOP), [(.193, 0), (.204, .008), (.204, .012)], 64)
    fittings.lathe(brass, (*SPINDLE, TOP),
                   [(.0048, .012), (.0048, .066), (.0039, .068), (.002, .069)], 24)
    fittings.lathe(brass, (*ARM[:2], TOP),
                   [(.044, 0), (.044, .006), (.041, .009), (.027, .009),
                    (.025, .013), (.025, .03), (.023, .032), (.017, .032),
                    (.017, .051)], 40)
    for i in range(3):
        a = tau*i/3.
        p = (ARM[0]+.034*cos(a), ARM[1]+.034*sin(a), TOP+.009)
        fittings.lathe(dark, p, [(.003, 0), (.0026, .0006)], 12)
    # 托臂叉口和抬臂拨杆固定在木面，臂杆可绕云台俯仰、摆动。
    side = Matrix.Rotation(PARK, 3, 'Z') @ Vector((1., 0, 0))
    saddle = Vector(ARM) + Matrix.Rotation(PARK, 3, 'Z') @ Vector((0, -.190, 0))
    saddle.z -= .008 * (.190-.014)/(.279-.014) + .0068 + .003
    fittings.rod(brass, (*saddle.xy, TOP), saddle, .0045)
    fittings.rod(dark, saddle - .011*side, saddle + .011*side, .003)
    for sign in (-1, 1):
        point = saddle + sign*.010*side
        fittings.rod(brass, point, point + Vector((0, 0, .013)), .002)
    fittings.rod(brass, (.078, .065, TOP), (.078, .065, 1.063), .005)
    fittings.rod(brass, (.078, .065, 1.063), (.091, .031, 1.07), .002)
    fittings.finish('DeckHardware', root)

    platter = Parts()
    rim = _brushed('BrushedPlatter', (.76, .512, .25), .235)
    rubber = _machined(_material('CharcoalMat', (.035, .034, .033), .61), .32)
    platter.lathe(rim, (0, 0, 0), [(.244, -.033), (.248, -.032), (.25, -.029),
                                   (.25, -.008), (.249, -.007), (.25, -.006),
                                   (.249, -.004), (.247, -.003), (.005, -.003),
                                   (.005, -.033)], 112, hollow=True)
    face = [(.241, -.003), (.241, -.001), (.240, 0)]
    for r in (.233, .228, .223, .116, .111, .106):
        face.extend([(r, 0.), (r-.00075, -.00042), (r-.0015, 0.)])
    face.extend([(.0052, 0.), (.0052, -.003)])
    platter.lathe(rubber, (0, 0, 0), face, 112, hollow=True)
    platter.finish('TurntablePlatter', root, (*SPINDLE, MAT_Z), tile=.5)


def _tonearm(root, brass, dark):
    arm = Parts()
    red = _material('TerracottaCartridge', (.55, .064, .024), .39)
    arm.lathe(brass, (0, 0, 0),
              [(.015, -.034), (.019, -.03), (.019, .012), (.017, .014)], 36)
    arm.rod(brass, (-.022, 0, 0), (.022, 0, 0), .009, 24)
    arm.rod(dark, (-.023, 0, 0), (.023, 0, 0), .0055)
    arm.lathe(brass, (0, 0, 0),
              [(.008, .016), (.008, .041), (.020, .041), (.022, .043),
               (.022, .073), (.02, .075), (.007, .075), (.007, .087)], 36, (0, 1, 0))
    arm.rod(dark, (0, .066, 0), (0, .068, 0), .0223, 36)
    arm.rod(brass, (0, -.014, 0), (0, -.279, -.008), .0068, 24)
    for y in (-.026, -.265):
        arm.rod(brass, (0, y, .03*y), (0, y-.014, .03*y-.00042), .0084, 24)
    # 斜置壳体、并排沉头螺钉、红陶唱头和针尖随唱臂整体转动。
    angle = radians(-21)
    arm.box(brass, (-.008, -.293, -.006), (.029, .056, .011), .002, angle)
    arm.box(dark, (-.011, -.301, -.013), (.023, .032, .009), .001, angle)
    arm.box(red, (-.015, -.312, -.019), (.022, .018, .007), .001, angle)
    # 锥尖单独建点，使唱针在落下时精确接触音轨表面。
    point = arm.bm.verts.new(TIP)
    crown = [arm.bm.verts.new((-.015 + .0011*cos(tau*i/12), -.312 + .0011*sin(tau*i/12), -.022))
             for i in range(12)]
    arm.face(crown, dark)
    for i in range(12):
        arm.face([point, crown[i], crown[i-1]], dark, True)
    arm.rod(brass, (.001, -.298, -.004), (.029, -.302, .006), .0018)
    for x in (-.007, .007):
        p = (-.012 + x*cos(angle), -.304 + x*sin(angle), -.0005)
        arm.lathe(dark, p, [(.0026, 0), (.0022, .0009)], 12)
    arm.finish('TonearmPivot', root, ARM).rotation_euler.z = PARK


def _easel(root, brass):
    frame = Parts()
    # 用封套局部坐标计算爪位，使画架和纸板下沿共用相同的 11° 倾角。
    for side in (-1, 1):
        x = .164 * side

        def point(y, z):
            return SLEEVE + Matrix.Rotation(LEAN, 3, 'X') @ Vector((x, y, z))

        foot = (SLEEVE.x + x*1.12, SLEEVE.y-.069, TOP)
        back = (SLEEVE.x + x*.94, SLEEVE.y+.049, TOP)
        toe = point(-.013, -.2855)
        heel = point(.013, -.2855)
        frame.rod(brass, foot, point(0, -.2855), .0052)
        frame.rod(brass, back, point(.013, -.213), .0045)
        frame.rod(brass, toe, heel, .0055)
        frame.rod(brass, heel, point(.013, -.193), .005)
        frame.rod(brass, toe, point(-.013, -.236), .005)
        for p in (foot, back):
            frame.lathe(brass, p, [(.008, 0), (.008, .002), (.006, .003)], 16)
    frame.finish('BrassEasel', root)


def _artwork(sleeve, side):
    # 翻到背面时仍从画面左下角开始排 UV，避免背面专辑镜像。
    name = 'SleeveFront' if side == -1 else 'SleeveBack'
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(side*x, side*.006, z) for x, z in
                      ((.28, -.28), (-.28, -.28), (-.28, .28), (.28, .28))],
                     [], [(0, 1, 2, 3)])
    uv = mesh.uv_layers.new(name='UVMap')
    for loop, pair in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = pair
    mesh.materials.append(_material(name, (.65, .538, .392), .8))
    mesh.update()
    _node(name, sleeve, data=mesh)


def _sleeve(root):
    sleeve = _node('SleevePivot', root, SLEEVE)
    sleeve.rotation_euler.x = LEAN
    case = Parts()
    linen = _material('LinenBinding', (.56, .462, .35), .8)
    # 两夹层出口相反。前袋向右，翻面后后袋也向观众右侧开口。
    for side in (-1, 1):
        _artwork(sleeve, side)
        case.box(linen, (0, side*.0051, 0), (.56, .0014, .56))
        case.box(linen, (0, 0, side*.278), (.56, .0088, .004))
        case.box(linen, (side*.278, side*.0024, 0), (.004, .004, .552))
    case.box(linen, (0, 0, 0), (.56, .0008, .552))
    case.finish('SleeveBinding', sleeve)

    disc = Parts()
    silver = _machined(_material('Disc2Silver', (.72, .74, .77), .22, .95), .64)
    disc.lathe(silver, (0, 0, 0), [(.239, -.0013), (.24, -.0004), (.24, .0004),
                                 (.239, .0013), (.006, .0013), (.006, -.0013)],
               96, hollow=True)
    bonus = disc.finish('BonusSilverDisc', sleeve, (0, .0024, 0), tile=.48)
    bonus.rotation_euler.x = -pi/2

    # 银碟完全收进后袋。主碟直属唱机模组，落盘时无需重新挂接。
    record = Parts()
    vinyl = _machined(_material('GroovedVinyl', (.004, .004, .005), .135), .71)
    tracks = [(.239, -.0015), (.24, -.0005), (.24, .0005), (.239, .0015),
              (.235, .0015), (.234, GROOVE_Z)]
    # 密纹由同心法线生成，曲间空白和导出槽用实体切面承接高光。
    for r in (.231, .210, .182, .156, .129, .096, .083):
        tracks.extend([(r, GROOVE_Z), (r-.00055, .0011), (r-.0011, GROOVE_Z)])
    tracks.extend([(.079, GROOVE_Z), (.078, .0015), (.0058, .0015), (.0058, -.0015)])
    record.lathe(vinyl, (0, 0, 0), tracks, 128, hollow=True)
    location = SLEEVE + Matrix.Rotation(LEAN, 3, 'X') @ Vector((.191, -.0024, 0))
    obj = record.finish('VinylDisc', root, location, tile=.48)
    obj.rotation_euler.x = pi/2 + LEAN
    label = Parts()
    paper = _material('VinylLabel', (.63, .469, .285), .63)
    label.lathe(paper, (0, 0, 0), [(.076, .00155), (.076, .00175),
                                  (.0059, .00175), (.0059, .00155)], 64, hollow=True)
    label.finish('VinylLabel', obj, tile=.152, planar=True)


def playback(root):
    """仅变换传入的验模副本。共享网格、模板与其他展位均保持待机态。"""
    parts = root.children_recursive
    disc, = (o for o in parts if 'VinylDisc' in o.name)
    arm, = (o for o in parts if 'TonearmPivot' in o.name)
    disc.location = (*SPINDLE, DISC_Z)
    disc.rotation_euler = (0, 0, 0)
    # 先绕局部 X 轴下落，后绕 Z 轴转入音轨。用针尖到轴心的实际距离求俯角。
    drop = ARM[2] - DISC_Z - GROOVE_Z
    pitch = asin(drop / hypot(TIP[1], TIP[2])) - atan2(-TIP[2], -TIP[1])
    arm.rotation_euler = (pitch, 0, radians(-29))


def build(pond, materials):
    """两款使用相同的台面装置、动画轴心及坐标系。传入石材和木材不做修改。"""
    root = _node('PlinthPond' if pond else 'PlinthStandard', None)
    brass = _material('SatinBrass', (.80, .525, .247), .275, .88)
    dark = _material('BlackenedBronze', (.019, .014, .011), .32, .59)
    _cabinet(root, pond, materials['basalt' if pond else 'travertine'], dark)
    assembly = _node('DeckAssembly', root, (0, 0, .88 - TOP if pond else 0.))
    _deck(assembly, materials['walnut'], brass, dark)
    _tonearm(assembly, brass, dark)
    _easel(assembly, brass)
    _sleeve(assembly)
    return root
