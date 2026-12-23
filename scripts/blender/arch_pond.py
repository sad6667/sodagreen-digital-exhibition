"""《池堂怪谈》暗廊。+Y 指向远端天光缝，尺寸以米计。"""
from math import cos, radians, sin, pi
from mathutils import Vector, geometry
from finishes import basic
from surfaces import Surface, empty, steps, polar

FRONT, REAR, END = 9.4, 10.3, 19.6
JAMB, HEAD, SOFFIT = 2.2, 3.8, 5.8
SLIT = (-1.435, -1.225)
SLIT_TOP = 4.35


def half_width(y):
    if y < 13.5:
        return (3.89**2-(y-13.5)**2)**.5
    return 3.89-1.55*((y-13.5)/6.1)**2


def _wall(obj, path, low, high, key):
    # 沿平面路径前进，成品面朝向右侧。
    obj.ribbon([(x, y, low) for x, y in path], [(x, y, high) for x, y in path], key)


def _flat(obj, boundary, z, key, down=False):
    # 门前弓形和两侧补板有凹角，按真实边界剖分，避免宽度翻转和零宽端点。
    vertices = [Vector((x, y, z)) for x, y in boundary]
    start = len(obj.vertices)
    obj.vertices.extend(vertices)
    for tri in geometry.tessellate_polygon([vertices]):
        a, b, c = (vertices[i] for i in tri)
        if ((b-a).cross(c-a).z < 0) != down:
            tri = tri[::-1]
        obj.faces.append(tuple(start+i for i in tri))
        obj.keys.append(key)
        obj.uv.extend((vertices[i].x/2.4, vertices[i].y/2.4) for i in tri)


def _formwork(trim, path, low, high):
    """沿模板展开距离定位凹孔与竖缝，孔口贴合当前折面法线。"""
    pts = [Vector(p) for p in path]
    spans = [(a, b, (b-a).length) for a, b in zip(pts, pts[1:])]
    length = sum(d for _, _, d in spans)

    def frame(s):
        for a, b, d in spans:
            if s <= d:
                t = (b-a)/d
                return a+t*s, t, Vector((t.y, -t.x))
            s -= d

    rows = max(1, round((high-low)/1.22))
    cols = max(1, round(length/1.65))
    heights = steps(low, high, rows)
    for z in heights[1:-1]:
        line = []
        for i, p in enumerate(pts):
            t = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized()
            line.append(p+Vector((t.y, -t.x))*.003)
        _wall(trim, line, z-.003, z+.003, 'joint')
    for j in range(cols):
        if j:
            p, t, n = frame(length*j/cols)
            for z0, z1 in zip(heights, heights[1:]):
                _wall(trim, [p+n*.003+t*k for k in (-.003, .003)],
                      z0+.003, z1-.003, 'joint')
        for f in (.21, .79):
            p, t, n = frame(length*(j+f)/cols)
            for z0, z1 in zip(heights, heights[1:]):
                for z in (z0+.24, z1-.24):
                    def rim(r, depth):
                        return [(*(p+t*(r*cos(a))+n*depth), z+r*sin(a))
                                for a in steps(0, 2*pi, 12)]
                    trim.ribbon(rim(.024, .005), rim(.016, .002), 'basalt')
                    trim.ribbon(rim(.016, .002), rim(.00045, .002), 'joint')


def _portal(wall, outer, trim, width):
    # 门框和洞石共用一条交界线。门后侧收口只补至首段弧墙。
    def facade(obj, x0, x1, low, high, key):
        _wall(obj, [(x0, FRONT), (x1, FRONT)], low, high, key)

    facade(outer, -2.86, 2.86, 4.14, SOFFIT, 'wall')
    facade(outer, -2.45, 2.45, HEAD, 4.14, 'coal')
    for side in (-1, 1):
        a, b, c = side*JAMB, side*2.45, side*2.86
        facade(outer, *sorted((a, b)), 0, HEAD, 'coal')
        facade(outer, *sorted((b, c)), 0, 4.14, 'wall')
        path = [(a, FRONT), (a, REAR)][::-side]
        _wall(wall, path, -.045, HEAD, 'coal')
        _formwork(trim, path, 0, HEAD)
        _wall(outer, [(a, REAR), (side*width, REAR)][::-side], -.045, HEAD, 'coal')
    _wall(wall, [(width, REAR), (-width, REAR)], HEAD, SOFFIT, 'coal')
    wall.quad((-JAMB, FRONT, HEAD), (-JAMB, REAR, HEAD),
              (JAMB, REAR, HEAD), (JAMB, FRONT, HEAD), 'coal')
    _wall(trim, [(JAMB, FRONT), (-JAMB, FRONT)], -.045, 0, 'edge')


def _exterior(outer, side, ys):
    # 主廊在 ±18° 结束。两侧回墙在 ±15° 与原展弧相接。
    arc = [polar(a, 9.4, 0)[:2] for a in steps(0, side*18, 24)]
    tail = [polar(a, 17.6, 0)[:2] for a in steps(side*15, side*18, 2)]
    line = [(side*2.86, FRONT), (side*2.86, REAR)]
    line.extend((side*(half_width(y)+.16), y) for y in ys if y >= 11.3)
    _wall(outer, line[:2][::side], 0, SOFFIT, 'wall')
    _wall(outer, line[1:][::side], 0, SOFFIT, 'wall')
    _wall(outer, [line[-1], tail[0]][::side], 0, SOFFIT, 'wall')
    boundary = arc+tail[::-1]+line[::-1]
    _flat(outer, boundary, 0, 'floor')
    _flat(outer, boundary, SOFFIT, 'concrete', down=True)


def _cove(wall, trim, path):
    """玄武岩护墙下的连续折边槽，遮住光源与水中镜像，端头留暗。"""
    pts = [Vector(p) for p in path]
    normals = [Vector((b.y-a.y, a.x-b.x)).normalized() for a, b in zip(pts, pts[1:])]
    offsets = [normals[0]]
    for n, m in zip(normals, normals[1:]):
        offsets.append((n+m)/(1+n.dot(m)))
    offsets.append(normals[-1])

    def rail(d, z):
        return [(*(p+n*d), z) for p, n in zip(pts, offsets)]

    # 从内向外依次为下洗灯面、垂直遮光唇和上盖。下面敞开，光线落到水面。
    profile = [(0, .191), (.024, .191), (.105, .165), (.128, .165),
               (.128, .099), (.152, .099), (.152, .22), (0, .22)]
    for i, (a, b) in enumerate(zip(profile, profile[1:])):
        lower, upper = rail(*a), rail(*b)
        if i == 1:
            for start, end, key in ((0, 1, 'edge'), (1, len(pts)-2, 'amber'),
                                    (len(pts)-2, len(pts)-1, 'edge')):
                trim.ribbon(lower[start:end+1], upper[start:end+1], key)
        else:
            trim.ribbon(lower, upper, 'edge')
    # 水边斜切的消光石面接住灯芯下洗，端点和外沿自然沉入水中。
    wall.ribbon(rail(.177, -.005), rail(0, .076), 'apron')
    for k in (0, -1):
        # 灯槽端板封严至墙面，端头不可见光芯。
        p, n = pts[k], offsets[k]
        a, b = (0, .152) if k == 0 else (.152, 0)
        _wall(trim, [p+n*a, p+n*b], .099, .22, 'edge')


def _daylight(wall, outer, trim, width):
    # 真实透光井。窄口外张，日光照到一米开外的浅色墙上再漫反射入室。
    left, right = SLIT
    for a, b in ((-width, left), (right, width)):
        path = [(a, END), (b, END)]
        _wall(wall, path, -.045, .9, 'basalt')
        _wall(wall, path, .9, SOFFIT, 'coal')
        wall.join_light_strips(2, vertical=True)
        _formwork(trim, path, .9, SOFFIT)
    _wall(wall, [(left, END), (right, END)], SLIT_TOP, SOFFIT, 'coal')
    for side, x in ((-1, left), (1, right)):
        path = [(x, END), (x+side*.225, 20.24)][::-side]
        _wall(wall, path, 0, SLIT_TOP, 'concrete')
    sill = [(left, END), (right, END), (right+.225, 20.24), (left-.225, 20.24)]
    _flat(outer, sill, 0, 'basalt')
    _flat(outer, sill, SLIT_TOP, 'coal', down=True)
    _wall(trim, [(left, END), (right, END)], -.045, 0, 'edge')
    _wall(wall, [(-2.7, 21.05), (.04, 21.05)], 0, 5.8, 'concrete')
    _flat(outer, [(-2.7, 20.24), (.04, 20.24), (.04, 21.05), (-2.7, 21.05)],
          0, 'floor')


def _pool(wall, trim, water, edge):
    # 门内保持恒宽，后口在同一截面补齐到弧墙，不让水面楔入侧壁。
    for obj, z, key in ((wall, -.045, 'basalt'), (water, -.005, 'ink')):
        obj.quad((-JAMB, FRONT, z), (JAMB, FRONT, z),
                 (JAMB, REAR, z), (-JAMB, REAR, z), key)
        obj.ribbon([(x, y, z) for x, y in edge], [(-x, y, z) for x, y in edge], key)
    wall.ribbon([(-x, y, SOFFIT) for x, y in edge],
                [(x, y, SOFFIT) for x, y in edge], 'coal')

    # 以孤岛为心铺板，径向缝截到实际折线，不延伸入墙或相邻主廊。
    outline = [(JAMB, FRONT), (JAMB, REAR)]+edge
    boundary = [Vector(p) for p in outline+[(-x, y) for x, y in reversed(outline)]]
    center = Vector((0, 13.5))
    for r in (.96, 1.92, 2.88, 3.84):
        def ring(radius):
            return [(radius*sin(a), 13.5+radius*cos(a), -.043)
                    for a in steps(0, 2*pi, 128)]
        trim.ribbon(ring(r-.004), ring(r+.004), 'seam')
    for a in steps(0, 2*pi, 20)[:-1]:
        t = Vector((sin(a), cos(a)))
        n = Vector((t.y, -t.x))
        hits = [geometry.intersect_line_line_2d(center, center+t*8, p, q)
                for p, q in zip(boundary, boundary[1:]+boundary[:1])]
        end = min((p-center).length for p in hits if p is not None)-.015
        for start, stop in ((.65, .956), (.964, 1.916), (1.924, 2.876),
                            (2.884, 3.836), (3.844, end)):
            if stop > start:
                trim.ribbon(*[[(*(center+t*r+n*k), -.043) for r in (start, stop)]
                              for k in (.004, -.004)], 'seam')


def _clearance(objects):
    # MuseumEngine 的俯仰下限为 0.28 - 0.42 rad。低于相机最低点的面
    # 用垂直净距，其余逐三角形核算至焦点球的净距，覆盖任意水平拖拽角。
    focus = Vector((0, 13.5, 1.47))
    radius = 3.68
    low = focus.z+radius*sin(-.14)
    clearance = float('inf')
    for obj in objects:
        mesh = obj.data
        mesh.calc_loop_triangles()
        for face in mesh.loop_triangles:
            pts = [mesh.vertices[i].co for i in face.vertices]
            nearest = geometry.closest_point_on_tri(focus, *pts)
            clearance = min(clearance, max((nearest-focus).length-radius,
                                           low-max(p.z for p in pts)))
    clearance -= .022  # MuseumEngine 的相机呼吸位移
    print('POND orbit clearance', round(clearance, 4), 'm', flush=True)
    assert clearance > .04  # 近裁面


def build(m, atlas, parent):
    root = empty('PondFables', parent=parent)
    root.rotation_euler.z = radians(30)
    wall = Surface('BlackPassage', dict(m, apron=basic('Honed sill', (.095, .086, .078), .68)), atlas)
    outer = Surface('PassageReturns', m)
    trim = Surface('AmberReveals', dict(m, joint=basic('Carbon recess', (.004, .004, .004), .87)))
    water = Surface('PondWater', m)

    join = 17.6*cos(radians(15))
    outside = steps(REAR, 13.5, 24)[:-1]+steps(13.5, join, 18)
    ys = outside[:-1]+steps(join, END, 14)
    edge = [(half_width(y), y) for y in ys]
    _portal(wall, outer, trim, edge[0][0])
    _daylight(wall, outer, trim, edge[-1][0])
    _pool(wall, trim, water, edge)
    for side, slit in ((-1, SLIT[0]), (1, SLIT[1])):
        _exterior(outer, side, outside)
        path = [(side*x, y) for x, y in edge]
        _wall(wall, path[::-side], -.045, .9, 'basalt')
        _wall(wall, path[::-side], .9, SOFFIT, 'coal')
        wall.join_light_strips(2, vertical=True)
        _formwork(trim, path[::-side], .9, SOFFIT)
        # 光带在门后退让，避开入口正视与镜像反射。折角用等距斜接。
        cove = path[8:]+[(slit+side*.31, END), (slit+side*.15, END)]
        _cove(wall, trim, cove[::-side])
    trim.rod((0, 13.5, 5.62), (0, 13.5, SOFFIT), .102, 'edge', 32)
    _clearance([obj.finish(root) for obj in (wall, outer, trim, water)])
