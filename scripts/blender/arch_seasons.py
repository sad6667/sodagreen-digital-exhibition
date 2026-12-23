"""四座开放微庭。使用同一圆心，弧度参数以正北为起点顺时针计。"""
from math import cos, sin, pi, radians, degrees, ceil
import numpy as np
import bpy
from surfaces import Surface, steps, local, polar, empty
from finishes import basic, tinted, TINTS

# 3 号展台焦点半径 13.5 m，最大环视半径 3.68 m，另留呼吸和近裁面净距。
WINTER_FRONT = 17.32


def jamb(surface, angle, inner, outer, low, high, key):
    """从内缘向外缘展开时，法线指向角度增大的一侧。"""
    surface.quad(polar(angle, inner, low), polar(angle, outer, low),
                 polar(angle, outer, high), polar(angle, inner, high), key)


def texture(mat, name, values, socket, color=False):
    # 只用 glTF 可直接导出的图像纹理。烘焙时也固定读取材质 UV。
    h, w = values.shape[:2]
    image = bpy.data.images.new(name, w, h, alpha=False, is_data=True)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[:, :, :3] = values if values.ndim == 3 else values[..., None]
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    if color:
        image.colorspace_settings.name = 'sRGB'
    tree = mat.node_tree
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    uv = tree.nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    tree.links.new(uv.outputs['UV'], tex.inputs['Vector'])
    tree.links.new(tex.outputs['Color'], socket)


def spring_light(source):
    # 顺着洞石墙裙的米制 UV，水纹随离水高度迅速衰减。
    mat = source.copy()
    mat.name = 'Brook limestone'
    shader = mat.node_tree.nodes.get('Principled BSDF')
    y, x = np.mgrid[0:384, 0:384].astype(np.float32)/384
    s = 2*pi*(x+.049*np.sin(4*pi*y)+.018*np.sin(8*pi*(x+y)))
    t = 2*pi*(y+.026*np.cos(6*pi*x)+.012*np.sin(14*pi*(x-y)))
    lines = np.sin(4*s+2*t)+np.cos(7*t-3*s)+.48*np.sin(8*s+6*t)
    value = np.exp(-12*lines**2-5.6*y)*(1-np.exp(-38*y))
    texture(mat, 'Brook reflections', np.sqrt(value), shader.inputs['Emission Color'], True)
    shader.inputs['Emission Strength'].default_value = .36
    return mat


def spring(m, atlas, parent):
    inner = Surface('SpringWindows', m, atlas)
    trim = Surface('SpringSills', m)
    water = Surface('CherryBrook', m)
    m['ripples'] = spring_light(m['wall'])
    inner.wall(-15, -12, 17.6, 0, 2.3, 'wall')
    bank = steps(-12, 15, 48)
    inner.ribbon([polar(t, 17.6, -.13) for t in bank], [polar(t, 17.6, 2.3) for t in bank],
                 'ripples', lambda i, side: (3.14*i/48, .92*side))
    for j in range(4):
        z = j*.575
        if j:
            trim.wall(-15, 15, 17.597, z-.003, z+.003, 'seam', 64)
        for a in steps(-15, 15, 6)[:-1]:
            t = a+2.5*(j%2)
            trim.wall(t, t+.022, 17.597, z+.003, z+.572, 'seam')

    width = degrees(.42/17.6)
    left = -15
    for t in steps(-12.8, 12.8, 6):
        a, b = t-width/2, t+width/2
        inner.wall(left, a, 17.6, 2.3, 5.8, 'concrete')
        trim.ties(left, a, 17.6, (2.68, 3.52, 4.22, 5.09), .6)
        inner.quad(polar(a, 17.6, 2.3), polar(b, 17.6, 2.3),
                   polar(b, 18.08, 2.78), polar(a, 18.08, 2.78), 'concrete')
        for edge, direction in ((a, 1), (b, -1)):
            foot = [polar(edge, 17.6, 2.3), polar(edge, 18.08, 2.78)]
            head = [polar(edge, r, 5.8) for r in (17.6, 18.08)]
            inner.ribbon(foot[::direction], head[::direction], 'concrete')
            first, second = (17.994, 18.035) if direction == 1 else (18.035, 17.994)
            jamb(trim, edge+direction*.012, first, second, 2.78, 5.8, 'edge')
        left = b
    inner.wall(left, 15, 17.6, 2.3, 5.8, 'concrete')
    trim.ties(left, 15, 17.6, (2.68, 3.52, 4.22, 5.09), .6)
    trim.deck(-12, 15, 15.65, 15.69, 0., 'edge', 48)
    trim.wall(-12, 15, 15.69, 0., -.13, 'edge', 48)
    jamb(trim, -12, 15.69, 17.6, -.13, 0, 'edge')
    jamb(trim, 15, 17.6, 15.69, -.13, 0, 'edge')
    inner.deck(-12, 15, 15.69, 17.6, -.13, 'slate', 48)
    trim.wall(-15, 15, 20., 0., 2.82, 'concrete')
    water.deck(-12, 15, 15.69, 17.6, -.022, 'brook', 48)
    inner.finish(parent)
    trim.finish(parent)
    water.finish(parent)


def summer(m, atlas, parent):
    screen = Surface('SummerBriseSoleil', m, atlas)
    trim = Surface('BambooCourt', m)
    TINTS['Seasoned formwork'] = (.70, .67, .63)
    m['shutters'] = tinted(m['board'], 'Seasoned formwork')
    # 斜窗槛连续折向室内，将列柱间的投影由弧墙引到地面。
    screen.wall(15, 45, 16.94, 0, .59, 'board', 48)
    screen.ribbon([polar(t, 16.94, .59) for t in steps(15, 45, 48)],
                  [polar(t, 17.6, .85) for t in steps(15, 45, 48)], 'board')
    jamb(trim, 15, 17.6, 16.94, 0, .59, 'board')
    start = len(trim.vertices)
    trim.vertices.extend([polar(15, 17.6, .59), polar(15, 16.94, .59), polar(15, 17.6, .85)])
    trim.faces.append((start, start+1, start+2))
    trim.keys.append('board')
    trim.uv.extend(((0, 0), (.275, 0), (0, .108)))
    screen.wall(15, 45, 17.6, 4.95, 5.8, 'board', 48)
    for a, b in ((15, 17.5), (42.5, 45)):
        screen.wall(a, b, 17.6, .85, 4.95, 'board')
    jamb(screen, 17.5, 17.6, 18.2, .85, 4.95, 'board')
    jamb(screen, 42.5, 18.2, 17.6, .85, 4.95, 'board')
    # 仅在各柱间净空铺窗台、过梁底面，避免实体内部重叠。
    left = 17.5
    for t in steps(19.2, 40.8, 11):
        a, b = t-.355, t+.355
        screen.deck(left, a, 17.6, 18.2, .85, 'board')
        screen.deck(left, a, 18.2, 17.6, 4.95, 'board')
        screen.wall(a, b, 17.6, .85, 4.95, 'shutters')
        jamb(screen, a, 18.2, 17.6, .85, 4.95, 'shutters')
        jamb(screen, b, 17.6, 18.2, .85, 4.95, 'shutters')
        trim.wall(a, b, 18.2, 4.95, .85, 'shutters')
        for z in (1.86, 2.88, 3.9):
            trim.wall(a, b, 17.597, z, z+.005, 'seam')
        left = b
    screen.deck(left, 42.5, 17.6, 18.2, .85, 'board')
    screen.deck(left, 42.5, 18.2, 17.6, 4.95, 'board')
    trim.wall(17.5, 42.5, 18.2, .85, -.02, 'board')
    trim.deck(15, 45, 18.2, 22.2, -.02, 'slate')
    trim.wall(15, 45, 22.2, -.02, 1.18, 'concrete')
    for j, (x, radius, height) in enumerate(((0, 1.68, 4.24), (.1, 1.1, 4.06), (-.11, .65, 3.36))):
        ring = Surface('BrassHalo_%d' % (j+1), m)
        vertices = steps(0, 2*pi, 112)
        def rim(r, z):
            return [local(30, x+r*cos(t), 13.85+r*sin(t), z) for t in vertices]
        for r, h, s, k in ((-.014, 0, .014, 0), (.014, 0, .014, .042),
                            (.014, .042, -.014, .042), (-.014, .042, -.014, 0)):
            ring.ribbon(rim(radius+r, height+h), rim(radius+s, height+k), 'brass')
        for t in (0, 2*pi/3, 4*pi/3):
            u, v = x+radius*cos(t), 13.85+radius*sin(t)
            ring.rod(local(30, u, v, height+.042), local(30, u, v, 5.8), .0045, 'brass', 8)
        ring.finish(parent)
    screen.finish(parent)
    trim.finish(parent)


# 坐标以各庭院中心线为纵轴，沙面和贴图共用同一组种植点。
ROCKS = ((-1.45, 16.65, .605, .395), (2.92, 15.92, .47, .32))


def rake_material():
    # 只采样沙庭覆盖的矩形，约 4.7 mm/像素。
    h, w = 768, 2048
    row, col = np.mgrid[0:h, 0:w].astype(np.float32)
    x = (col+.5)/w*9.6-4.8
    y = (row+.5)/h*3.6+14.5
    distance = np.full_like(x, 20)
    for cx, cy, rx, ry in (*ROCKS, (1.45, 16.45, .15, .15)):
        d = np.hypot(x-cx, y-cy)-(rx+ry)*.5
        weight = np.maximum(.32-np.abs(distance-d), 0)
        distance = np.minimum(distance, d)-weight*weight/1.28
    rng = np.random.default_rng(301)
    noise = rng.standard_normal(x.shape, dtype=np.float32)
    gravel = rng.standard_normal((h//2, w//2), dtype=np.float32).repeat(2, 0).repeat(2, 1)
    grain = .66*gravel+.65*noise
    ridges = np.cos(2*pi*(distance+.0018*grain)/.108)*np.clip(distance*6+.3, 0, 1)
    height = .0085*ridges+.00175*grain
    dy, dx = np.gradient(height, 9.6/w)
    normal = np.stack((-dx, -dy, np.ones_like(x)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    mat = basic('Quartz sand', (.69, .626, .535), .84)
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    n = tree.nodes.new('ShaderNodeNormalMap')
    n.uv_map = 'UVMap'
    tree.links.new(n.outputs['Normal'], shader.inputs['Normal'])
    shade = np.clip(.80+.074*ridges+.105*grain-.12*np.exp(-9*np.abs(distance)), .35, .98)
    texture(mat, 'Quartz grains', shade[..., None]*np.array([1., .974, .926], np.float32),
            shader.inputs['Base Color'], True)
    texture(mat, 'Raked gravel', .5+.5*normal, n.inputs['Color'])
    texture(mat, 'Gravel roughness', np.clip(.79-.064*grain-.043*ridges, .50, .98),
            shader.inputs['Roughness'])
    return mat


def sand_garden(m, atlas, stone, frame, parent, folds):
    m['sand'] = rake_material()
    sand = Surface('Karesansui', m, atlas)
    angles = steps(45, 75, 48)

    def lip(t):
        return 14.94+1.38*((t-60)/15)**2

    def boundary(offset, z):
        return [polar(t, lip(t)+offset, z) for t in angles]

    stone.ribbon([polar(a, 14.8, 0) for a in angles], boundary(0, 0), 'floor')
    frame.ribbon(boundary(0, 0), boundary(.09, 0), 'granite')
    frame.ribbon(boundary(.09, 0), boundary(.09, -.043), 'granite')
    jamb(frame, 45, 16.41, folds[0][2], -.043, 0, 'granite')
    jamb(frame, 75, folds[-1][2], 16.41, -.043, 0, 'granite')

    def point(t, r):
        x, y, _ = local(-60, *polar(t, r, 0))
        # 在两块卧石的根脚堆出缓坡，离开石沿即还原平整的耙纹。
        rise = 0
        for cx, cy, rx, ry in ROCKS:
            d2 = ((x-cx)/rx)**2+((y-cy)/ry)**2
            rise += .065*max(0, 1-d2/2.55)**2
        return polar(t, r, -.043+rise)

    for a, b, r in folds:
        ts = sorted(set([a, b]+[t for t in angles if a < t < b]))
        outer = r-.085
        frame.ribbon([polar(t, outer, -.043) for t in ts],
                     [polar(t, r, -.043) for t in ts], 'granite')
        prev = [point(t, lip(t)+.09) for t in ts]
        first_chart = len(sand.charts)
        for u in steps(0, 1, 12 if a >= 51.6 else 1)[1:]:
            line = [point(t, (lip(t)+.09)*(1-u)+outer*u) for t in ts]

            def sand_uv(k, side):
                x, y, _ = local(-60, *(prev, line)[side][k])
                return ((x+4.8)/9.6, (y-14.5)/3.6)

            sand.ribbon(prev, line, 'sand', sand_uv)
            prev = line
        # 各排沙垄用相同角度索引展开，行间共享光图坐标，保留原始耙纹 UV。
        rows = sand.charts[first_chart:]
        if len(rows) > 1:
            n = len(ts)-1
            coords = [(k/n, (j+side)/len(rows))
                      for j in range(len(rows)) for i in range(n)
                      for k, side in ((i, 0), (i+1, 0), (i+1, 1), (i, 1))]
            length = sum(row[1] for row in rows)/len(rows)
            width = sum(row[2] for row in rows)
            sand.charts[first_chart:] = [(rows[0][0], length, width, coords)]
    sand.finish(parent)


def autumn_roof(stone, frame, folds):
    # 在弧形开口的两道边上留出梁端，避免横梁穿出天窗。
    angles = steps(45, 75, 48)

    def lip(t):
        return 16.18-1.16*sin(pi*(t-45)/30)

    def outer(t):
        return min(17.45, 16.31+.12*(t-45))

    def line(ts, radius, z):
        return [polar(t, radius(t), z) for t in ts]

    stone.ribbon(line(angles, lip, 5.8), line(angles, lambda t: 14.8, 5.8), 'concrete')
    frame.ribbon(line(angles, lambda t: 14.8, 8), line(angles, lip, 8), 'concrete')
    for a, b, r in folds:
        assert r-outer(b) > .08
        ts = [a]+[t for t in angles if a < t < b]+[b]
        stone.ribbon(line(ts, lambda t: r, 5.8), line(ts, outer, 5.8), 'concrete')
    for curve, i, z0, z1 in ((lip, 17, 8, 5.8), (outer, 24, 5.8, 8)):
        for ts in (angles[:i+1], angles[i+2:]):
            if curve is outer:
                ts = sorted(set(ts+[b for _, b, _ in folds if ts[0] < b < ts[-1]]))
            stone.ribbon(line(ts, curve, z0), line(ts, curve, z1), 'concrete')
    beam = angles[17:19]
    far = angles[24:26]
    stone.ribbon(line(far, outer, 5.8), line(beam, lip, 5.8), 'concrete')
    frame.ribbon(line(beam, lip, 8), line(far, outer, 8), 'concrete')
    for k, (z0, z1) in enumerate(((8, 5.8), (5.8, 8))):
        stone.quad(polar(beam[k], lip(beam[k]), z0), polar(far[k], outer(far[k]), z0),
                   polar(far[k], outer(far[k]), z1), polar(beam[k], lip(beam[k]), z1), 'concrete')
    jamb(stone, 45, lip(45), outer(45), 5.8, 8, 'concrete')
    jamb(stone, 75, outer(75), lip(75), 5.8, 8, 'concrete')


def autumn(m, atlas, parent):
    stone = Surface('AutumnStrata', m, atlas)
    frame = Surface('FoldedSkylight', m)
    folds = [(45+1.65*j, 45+1.65*(j+1), 16.6+.33*j) for j in range(4)]
    folds.append((51.6, 75, 17.92))

    # 以沿墙展开的累计长度和同一世界标高作 UV，退台两侧岩层对缝。
    def panel(a, b, r, s, z0, z1, offset):
        n = max(1, ceil((b-a)/.625))
        points = list(zip(steps(a, b, n), steps(r, s, n)))
        span = radians(b-a)*r+abs(s-r)
        stone.ribbon([polar(t, d, z0) for t, d in points],
                     [polar(t, d, z1) for t, d in points], 'earth',
                     lambda i, side: ((offset+span*i/n)/3.8, (z0, z1)[side]/3.8))
        return offset+span

    panel(45, 45, 17.6, 16.6, 0, 5.8, 0)
    u = 1
    for i, (a, b, r) in enumerate(folds[:-1]):
        u = panel(a, b, r, r, -.043, 5.8, u)
        u = panel(b, b, r, folds[i+1][2], -.043, 5.8, u)
    stone.join_light_strips(2*(len(folds)-1))

    def wall(a, b, z0, z1):
        panel(a, b, 17.92, 17.92, z0, z1, u+radians(a-51.6)*17.92)

    z0 = -.043
    for a, b, low in ((57, 74.4, .92), (55, 72, 2.03), (53, 70, 3.14)):
        high = low+.53
        wall(51.6, 75, z0, low)
        wall(51.6, a, low, high)
        start = u+radians(a-51.6)*17.92
        start = panel(a, a, 17.92, 18.25, low, high, start)
        start = panel(a, b, 18.25, 18.25, low, high, start)
        panel(b, b, 18.25, 17.92, low, high, start)
        wall(b, 75, low, high)
        stone.join_light_strips(5)
        n = ceil((b-a)/.625)
        stone.deck(a, b, 17.92, 18.25, low, 'earth', n)
        stone.deck(a, b, 18.25, 17.92, high, 'earth', n)
        z0 = high
    wall(51.6, 75, z0, 5.8)
    jamb(stone, 75, 17.92, WINTER_FRONT, 0, 5.8, 'cold')
    autumn_roof(stone, frame, folds)
    sand_garden(m, atlas, stone, frame, parent, folds)
    stone.finish(parent)
    frame.finish(parent)


def winter_arcade(stone, trim, front):
    # 五跨共用后廊。端部的两根边柱向外接至后墙，廊内没有分隔墙。
    rear, back = front+.43, 18.9
    springing, radius, head = 2.44, .512, 3.58
    half = degrees(radius/front)
    centres = steps(84.75, 102.75, 4)
    start, end = centres[0]-half, centres[-1]+half
    stone.wall(start, end, back, 0, head, 'cold', 36)
    stone.deck(start, end, rear, back, 0, 'paving', 36)
    stone.deck(start, end, back, rear, head, 'cold', 36)
    jamb(stone, start, rear, back, 0, head, 'cold')
    jamb(stone, end, back, rear, 0, head, 'cold')
    trim.ties(start, end, back, (.3, .89, 1.49, 2.09, 2.69, 3.28), .71)
    for z in (1.19, 2.39):
        trim.wall(start, end, back-.003, z, z+.006, 'seam', 36)
    for t in centres:
        trim.wall(t, t+.02, back-.003, 0, head, 'seam')
        trim.deck(t, t+.018, rear, back, .001, 'edge')

    # 拱腹用向下的绕序，券脸从两侧半柱宽处一直铺到平直的上口。
    left = 82.5
    for t in centres:
        a, b = t-half, t+half
        stone.wall(left, a, front, 0, springing, 'granite')
        trim.deck(a, b, front, rear, 0, 'paving', 6)
        if a < 90:
            trim.wall(a, min(90, b), front, .28, 0, 'basalt')

        def arch(r):
            return [polar(t+half*cos(v), r, springing+radius*sin(v)) for v in steps(pi, 0, 24)]

        face = arch(front)
        def reveal(r):
            return [polar(a, r, 0), *arch(r), polar(b, r, 0)]
        stone.ribbon(reveal(rear), reveal(front), 'granite')
        curve = [polar(t-2.25, front, springing), *face, polar(t+2.25, front, springing)]
        stone.ribbon(curve, [(x, y, head) for x, y, _ in curve], 'granite',
                     lambda i, side: (i/26, (head if side else curve[i][2])/1.6))

        for v in steps(0, pi, 12)[1:-1]:
            def joint(d, u):
                return polar(t+degrees(d*cos(v+u)/front), front-.003, springing+d*sin(v+u))
            trim.quad(joint(radius, .004), joint(radius, -.004),
                      joint(radius+.145, -.004), joint(radius+.145, .004), 'seam')
        for z in steps(0, springing, 5)[1:]:
            trim.wall(left, a, front-.003, z-.005, z, 'seam')
            jamb(trim, a+.01, front, rear, z-.005, z, 'seam')
            jamb(trim, b-.01, rear, front, z-.005, z, 'seam')
        left = b
    stone.wall(left, 105, front, 0, springing, 'granite')
    for z in steps(0, springing, 5)[1:]:
        trim.wall(left, 105, front-.003, z-.005, z, 'seam')
    trim.wall(82.5, 105, front-.003, 3.178, 3.184, 'seam', 48)
    for a in steps(82.5, 105, 5)[:-1]:
        trim.wall(a, a+.017, front-.003, springing, head, 'seam')
    stone.wall(82.5, 105, front, head, 5.8, 'cold', 36)
    jamb(stone, 105, front, 17.6, 0, 5.8, 'cold')


def winter_skylight(stone, trim, front):
    # 主厅板边每 30° 分 48 段。玻璃落在井口下缘，从室内也能看清分格。
    inner, outer = 14.8, 16.05
    stone.wall(75, 105, inner, 8, 5.8, 'cold', 48)
    stone.wall(75, 105, outer, 5.8, 8, 'cold', 48)
    jamb(stone, 75, inner, outer, 5.8, 8, 'cold')
    jamb(stone, 105, outer, inner, 5.8, 8, 'cold')
    stone.deck(75, 105, front, outer, 5.8, 'cold', 48)
    trim.deck(75, 105, outer, 18.12, 8, 'cold', 48)
    trim.deck(75, 105, inner+.034, inner, 5.876, 'edge', 48)
    trim.deck(75, 105, outer, outer-.034, 5.876, 'edge', 48)
    for t in steps(75, 105, 10)[:-1]:
        a, b = t+.085, t+3-.085
        trim.deck(a, b, outer, inner, 6.025, 'glass', 4)
        jamb(trim, a, inner, outer, 5.876, 6.025, 'edge')
        jamb(trim, b, outer, inner, 5.876, 6.025, 'edge')
    for t in steps(75, 105, 10):
        trim.deck(max(75, t-.085), min(105, t+.085), outer-.034, inner+.034, 5.876, 'edge')


def winter_pool(trim, water, front):
    from math import asin
    # 石盘和水面分开开孔，盘底与斧劈石都坐落在池底标高。
    # 固定 1.20 m 水面，拱廊为相机留出的退距由后侧玄武岩压顶消化。
    inner, outer = 15.78, 16.98
    low, high = 75.96, 89.74
    x0, x1 = -1.15-.47, -1.15+.47
    def edges(r):
        return [90+degrees(asin(x/r)) for x in (x0, x1)]
    a, b = edges(inner)
    c, d = edges(outer)
    # 水面、竖边和压顶沿同一批角度分段，斜视不能漏出缝隙。
    for r, first, last in ((inner, a, b), (outer, c, d)):
        for start, end, n in ((75.7, low, 1), (low, first, 12), (first, last, 12),
                              (last, high, 12), (high, 90, 1)):
            if r == inner:
                trim.wall(start, end, 15.7, 0, .274, 'basalt', n)
                ts = steps(start, end, n)
                trim.ribbon([polar(t, 15.7, .274) for t in ts],
                            [polar(t, 15.706, .28) for t in ts], 'basalt')
                trim.deck(start, end, 15.706, inner, .28, 'basalt', n)
            else:
                trim.deck(start, end, outer, front, .28, 'basalt', n)
            if start >= low and end <= high:
                z0, z1 = (.28, .20) if r == inner else (.20, .28)
                trim.wall(start, end, r, z0, z1, 'basalt', n)
    for t in steps(75.7, 90, 5)[1:-1]:
        trim.wall(t, t+.017, 15.698, 0, .274, 'edge')
    jamb(trim, 75.7, front, 15.7, 0, .28, 'basalt')
    jamb(trim, 90, 15.7, front, 0, .28, 'basalt')
    # 端头压条向池沿下嵌入 1 mm，避免掠视时浮点舍入露出亮缝。
    trim.deck(75.664, 75.704, 15.7, front, .001, 'edge')
    trim.deck(89.996, 90.036, 15.7, front, .001, 'edge')
    jamb(trim, low, inner, outer, .20, .28, 'basalt')
    jamb(trim, high, outer, inner, .20, .28, 'basalt')
    trim.deck(75.7, low, inner, outer, .28, 'basalt')
    trim.deck(high, 90, inner, outer, .28, 'basalt')

    def border(z, width):
        return [local(90, -1.15+x*width, 16.3+y*width, z)
                for x, y in ((-1,-1), (1,-1), (1,1), (-1,1), (-1,-1))]

    base, rim, soil = border(.20, .47), border(.324, .47), border(.318, .434)
    for i in range(4):
        j = i+1
        trim.quad(base[i], base[j], rim[j], rim[i], 'basalt')
        trim.quad(rim[i], rim[j], soil[j], soil[i], 'basalt')
    trim.quad(*soil[:4], 'live')

    # 固定方盘两端的切向横坐标，分四块铺满池底和水平面。
    for surface, z, key in ((trim, .20, 'basalt'), (water, .252, 'ink')):
        def curve(r, a, b):
            return [polar(t, r, z) for t in steps(a, b, 12)]
        surface.ribbon(curve(inner, low, a), curve(outer, low, c), key)
        surface.ribbon(curve(inner, b, high), curve(outer, d, high), key)
        for y, r, begin, end in ((15.83, inner, a, b), (16.77, outer, c, d)):
            line = [local(90, x, y, z) for x in steps(x0, x1, 12)]
            arc = curve(r, begin, end)
            first, second = (arc, line) if r == inner else (line, arc)
            surface.ribbon(first, second, key)


def winter(m, atlas, parent):
    stone = Surface('WinterArcade', m, atlas)
    trim = Surface('WinterDetails', m)
    water = Surface('WinterPool', m)
    TINTS['Winter flagstone'] = (.40, .45, .51)
    m['paving'] = tinted(m['concrete'], 'Winter flagstone')
    front = WINTER_FRONT
    stone.wall(75, 82.5, front, 0, 5.8, 'cold', 12)
    trim.ties(75, 82.5, front, [.55+.58*i for i in range(9)], .57)
    trim.ties(82.5, 105, front, (3.88, 4.46, 5.04, 5.62), .67)
    for z in (1.16, 2.32, 3.48, 4.64):
        trim.wall(75, 82.5 if z < 3.58 else 105,
                  front-.003, z, z+.006, 'seam', 12 if z < 3.58 else 48)
    for t in steps(75, 82.5, 2)[1:-1]+steps(82.5, 105, 5)[:-1]:
        trim.wall(t, t+.02, front-.003, 0 if t < 82.5 else 3.58, 5.8, 'seam')
    winter_arcade(stone, trim, front)
    winter_skylight(stone, trim, front)

    # 以连续的环形石板承接主厅的 48 段边界，水池两端另行补足地面。
    stone.deck(75, 105, 14.8, 15.7, 0, 'paving', 48)
    stone.deck(75, 75.7, 15.7, front, 0, 'paving', 2)
    stone.deck(90, 105, 15.7, front, 0, 'paving', 24)
    trim.deck(75, 105, 14.8, 14.823, .001, 'edge', 48)
    trim.deck(75, 105, 15.695, 15.7, .001, 'edge', 48)
    for t in steps(75, 105, 8)[:-1]:
        trim.deck(t, t+.016, 14.823, front if t > 90 else 15.695, .001, 'edge')
    winter_pool(trim, water, front)
    stone.finish(parent)
    trim.finish(parent)
    water.finish(parent)


def build(m, atlases, parent):
    for fn, key in ((spring, 'east'), (summer, 'east'), (autumn, 'gardens'), (winter, 'gardens')):
        fn(m, atlases[key], empty(fn.__name__.title(), parent=parent))
