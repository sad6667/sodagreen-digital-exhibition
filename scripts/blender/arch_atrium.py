"""主厅、屋面、常设展弧及圆形浅水院，尺寸以米计。"""
from math import pi, sin, cos, radians
import numpy as np
from surfaces import Surface, polar, local, empty, steps


def display_bay(stone, joints, angle, a, b):
    """以黄铜踢脚底座为界分割地面。被封住的矩形不占用光图，保留实体铺装。"""
    half = .574
    front, back = 13.5-.314, 13.5+.314
    angles = steps(a-angle, b-angle, 48)

    def paving(inner, outer):
        def uv(k, side):
            x, y, _ = local(-angle, *(inner, outer)[side][k])
            return x/2.46, y/2.46
        stone.ribbon(inner, outer, 'floor', uv)

    def cut(r, side):
        # 与相邻石板共用折线边界。按 X 截断圆弧，补点落在原弦上。
        pts = [polar(t, r, 0) for t in angles]
        x = side*half
        i = next(i for i, p in enumerate(pts) if p[0] >= x)
        p, q = pts[i-1], pts[i]
        y = p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0])
        return i, (x, y, 0)

    def end(r, y, reverse):
        left, p = cut(r, -1)
        right, q = cut(r, 1)
        arc = [local(angle, *p), *[polar(angle+t, r, 0) for t in angles[left:right]], local(angle, *q)]
        edge = [local(angle, local(-angle, *v)[0], y, 0) for v in arc]
        paving(*((edge, arc) if reverse else (arc, edge)))

    for side in (-1, 1):
        i, p = cut(13, side)
        j, q = cut(14.8, side)
        def line(r, index, corner):
            ts = angles[:index] if side < 0 else angles[index:]
            pts = [polar(t, r, 0) for t in ts]
            pts = np.array(pts+[corner] if side < 0 else [corner]+pts)
            fractions = (pts[:, 0]-pts[0, 0])/(pts[-1, 0]-pts[0, 0])
            return fractions, pts
        # 以共用参数采样两条折线，保留内外弧上所有的转折点。
        lines = line(13, i, p), line(14.8, j, q)
        knots = np.union1d(lines[0][0], lines[1][0])
        def sample(t, pts):
            x, y = (np.interp(knots, t, axis) for axis in pts.T[:2])
            return [local(angle, u, v, 0) for u, v in zip(x, y)]
        paving(*(sample(*curve) for curve in lines))
    end(13, front, False)
    end(14.8, back, True)
    joints.quad(*(local(angle, x, y, 0) for x, y in
                  ((-half, front), (half, front), (half, back), (-half, back))), 'floor')


def floor(m, light, parent):
    stone = Surface('RadialPaving', m, light)
    joints = Surface('FloorJoints', m)
    for i in range(11):
        a, b = i*30-15, i*30+15
        if i == 0:
            a = -12
        if i == 10:
            b = 312
        levels = [6.25, 7.85, 9.4, 11.15, 13, 14.8]
        if i == 0:
            levels.append(15.65)
        elif i == 1:
            levels.extend([16.2, 16.94])
        elif i not in (2, 3):
            levels.extend([16.2, 17.6])
        for j, (r, s) in enumerate(zip(levels, levels[1:])):
            joints.deck(a, b, s-.003, s, .0007, 'seam', 48)
            count = 2 if j < 2 else 4
            if r == 13:
                display_bay(stone, joints, i*30, a, b)
                for t in steps(a, b, count)[:-1]:
                    joints.deck(t-.012, t+.012, r, s, .0008, 'seam')
                continue
            # 分板只改变饰面 UV；整排石材在光图共用一张连续展开图。
            for k in range(count):
                t = a+(b-a)*k/count
                angles = steps(t, t+(b-a)/count, 48//count)
                arc0 = [polar(v, r, 0) for v in angles]
                arc1 = [polar(v, s, 0) for v in angles]
                direction = radians(t+4+7*sin(13*i+5*j+k))
                def uv(p, side):
                    x, y, _ = (arc0, arc1)[side][p]
                    return ((x*cos(direction)-y*sin(direction))/2.46+k*.19,
                            (x*sin(direction)+y*cos(direction))/2.46+j*.37)
                stone.ribbon(arc0, arc1, 'floor', uv)
                joints.deck(t-.012, t+.012, r, s, .0008, 'seam')
            stone.join_light_strips(count)
    for r, s in ((6.25, 7.85), (7.85, 9.4)):
        stone.deck(312, 348, r, s, 0, 'floor', 48)
        joints.deck(312, 348, s-.003, s, .0007, 'seam', 48)
    stone.finish(parent)
    joints.finish(parent)


def pool(m, parent):
    rim = Surface('FlushBasaltRim', m)
    # 齐地石压边向下包到池底，两道磨边错开高光。
    for inner, outer, z in ((6.2, 6.212, -.002), (6.212, 6.246, 0), (6.246, 6.25, -.001)):
        rim.deck(0, 360, inner, outer, z, 'basalt', 480)
    rim.wall(0, 360, 6.2, -.18, -.002, 'edge', 480)
    rim.wall(0, 360, 6.212, -.002, 0, 'basalt', 480)
    rim.wall(0, 360, 6.246, 0, -.001, 'edge', 480)
    rim.deck(0, 360, .0001, 6.2, -.18, 'slate', 480)
    for i in range(1, 6):
        rim.deck(0, 360, 1.03*i-.006, 1.03*i+.006, -.178, 'seam', 480)
    for t in range(0, 360, 15):
        rim.deck(t-.078, t+.078, .05, 6.2, -.179, 'seam')
    rim.finish(parent)
    level = empty('WaterLevel', (0, 0, -.04), parent)
    level['radius'] = 6.2
    level['depth'] = .14
    # 网页由 Reflector 接管水面，验模时用折射水着色器。
    water = Surface('PreviewMirror', m)
    water.deck(0, 360, .0001, 6.2, -.04, 'water', 480)
    return water.finish()


def oculus(slab, seam):
    # 每格从边界向孔心收环，凿入筒壁 19 mm。展平圆柱面后给孔壁留出独立的 UV。
    radius, height = 6.6, 2.19
    half = radius*radians(2.5)
    directions = [(cos(t), sin(t)) for t in steps(0, 2*pi, 16)]
    for a in range(0, 360, 30):
        start = len(slab.uv)
        uv_light = []
        for j in range(6):
            t = a+5*j+2.5
            for k in range(2):
                z = 5.805+height*(k+.5)/2
                def ring(r, depth):
                    points = []
                    for u, v in directions:
                        factor = max(abs(u), abs(v))
                        x = r*u if r else half*u/factor
                        y = r*v if r else height*.25*v/factor
                        angle = t+x/radius*180/pi
                        points.append(polar(angle, radius+depth, z+y))
                    return points
                edges = [ring(0, 0), ring(.032, 0), ring(.021, .006), ring(.019, .019)]
                # 取实际表面的米制坐标计算 UV，孔底与孔壁隔开。
                for i, (outer, inner) in enumerate(zip(edges, edges[1:])):
                    def uv(q, side):
                        u, v = directions[q]
                        r = (0, .032, .021, .012)[i+side]
                        factor = max(abs(u), abs(v))
                        x = r*u if r else half*u/factor
                        y = r*v if r else height*.25*v/factor
                        s = (j+.5)*2*half+x
                        h = (k+.5)*height/2+y
                        uv_light.append((s/(12*half), h/height))
                        return (s/2.4+a*.019, h/2.4)
                    slab.ribbon(outer, inner, 'concrete' if i < 2 else 'lip', uv)
                    slab.charts.pop()
                # 孔底面是深色小件，不占用光图。
                base = len(seam.vertices)
                seam.vertices.extend(edges[-1][:-1])
                seam.faces.append(tuple(range(base, base+16)))
                seam.keys.append('holes')
                seam.uv.extend(directions[:-1])
        slab.charts.append((start, 12*half, height, uv_light))
    for t in range(0, 360, 10):
        for z, bevel in ((5.8, .005), (8, -.005)):
            angles = steps(t, t+10, 16)
            start = [polar(a, 6.605, z) for a in angles]
            end = [polar(a, 6.6, z+bevel) for a in angles]
            seam.ribbon(*((start, end) if bevel > 0 else (end, start)), 'concrete')
        seam.wall(t, t+.05, 6.598, 5.805, 7.995, 'seam')
        seam.wall(t, t+10, 6.598, 6.896, 6.904, 'seam', 16)


def roof(m, light, parent):
    slab = Surface('FlatRoof', m, light)
    seam = Surface('Shuttering', m)
    exterior = Surface('RoofExterior', m)
    # 暗廊顶及相邻补板由 arch_pond 负责。主顶止于内墙，杜绝相叠的背面投影。
    for a, b in [(-12, 15), *[(t, t+30) for t in range(15, 285, 30)], (285, 312), (312, 348)]:
        limits = [6.605, 9.4]
        if a != 312:
            limits.extend((12.6, 14.8))
            if a not in (45, 75):
                limits.append(17.6)
        for r, s in zip(limits, limits[1:]):
            slab.deck(a, b, s, r, 5.8, 'concrete', 48)
            seam.deck(a, b, s, s-.007, 5.798, 'seam', 48)
        for t in (a, (a+b)/2):
            seam.deck(t, t+.034, limits[-1], 6.605, 5.798, 'seam')
    for t in range(0, 360, 15):
        exterior.deck(t, t+15, 6.605, 14.8, 8., 'concrete', 24)
    for a, b in ((-15, 45), (105, 315), (315, 345)):
        end = 20.28 if a == 315 else 18.2
        for t in range(a, b, 15):
            exterior.deck(t, t+15, 14.8, end, 8., 'concrete', 24)
            exterior.wall(t, t+15, end, 8., 5.8, 'concrete')
            # 外檐挑出内墙的部分独立收口，避免给不可见檐底分配光图。
            if a != 315:
                exterior.deck(t, t+15, end, 17.6, 5.8, 'concrete', 24)
    oculus(slab, seam)
    slab.finish(parent)
    seam.finish(parent)
    exterior.finish(parent)


def gallery(m, light, parent):
    walls = Surface('PermanentGallery', m, light)
    joints = Surface('ShadowGaps', m)
    reveals = Surface('WallJoints', m)
    for a in range(105, 285, 15):
        # 竖向分隔条占据的 0.16° 不重复铺洞石，连续墙裙共用光照展开。
        start = a+.16 if a % 30 == 15 else a
        walls.wall(start, a+15, 17.6, 0, 5.8, 'wall', 24)
        for j in range(1, 5):
            reveals.wall(a, a+15, 17.598, 1.15*j-.003, 1.15*j+.003, 'seam')
        for t in (a, a+7.5):
            reveals.wall(t, t+.03, 17.597, 0., 5.7, 'seam')
        if a % 30 == 15:
            reveals.arc(a, a+.16, 17.575, 17.6, 0, 5.8, 'edge')
    for a, key in ((285, 'concrete'), (295, 'live'), (305, 'live')):
        walls.wall(a, a+10, 17.6, 0, 5.8, key)
    for i in range(100):
        a = 285+i*.3
        joints.arc(a, a+.068, 17.55, 17.6, .1, 5.55, 'live')
    for t in (294, 300, 306):
        joints.rod(polar(t, 13.6, 5.56), polar(t, 13.6, 5.8), .115, 'edge', 32)
        joints.rod(polar(t, 13.6, 5.55), polar(t, 13.6, 5.56), .094, 'wash', 32)
    joints.arc(105, 315, 17.32, 17.38, 5.57, 5.8, 'concrete')
    joints.wall(105, 315, 17.39, 5.72, 5.63, 'wash')
    walls.finish(parent)
    reveals.finish(parent)
    joints.finish(parent)


def build(m, atlases):
    parent = empty('Museum')
    atrium = empty('Atrium', parent=parent)
    for i in range(12):
        station = empty('Station_%02d' % i, polar(i*30, 13.5, 0), parent)
        station.rotation_euler.z = -i*pi/6
    floor(m, atlases['court'], atrium)
    roof(m, atlases['roof'], atrium)
    gallery(m, atlases['court'], parent)
    return parent, pool(m, atrium)
