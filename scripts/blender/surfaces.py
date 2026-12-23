"""建筑构件用成排顶点展开。一条带对应一个独占的光照 UV 岛。"""
from math import ceil, cos, sin, radians, dist
import bpy
import numpy as np
from mathutils import Vector

SCALE = {'travertine': 1.35, 'concrete': 2.4, 'board': 2.4, 'earth': 3.8,
         'basalt': 1.35, 'granite': 1.6, 'cold': 2.4, 'coal': 2.4,
         'floor': 2.25, 'wall': 2.8, 'live': 2.4, 'slate': 1.35, 'ripples': 2.6,
         'shutters': 2.4}


def polar(angle, radius, z):
    a = radians(angle)
    return (sin(a) * radius, cos(a) * radius, z)


def local(angle, x, y, z):
    a = radians(angle)
    return (x*cos(a) + y*sin(a), y*cos(a) - x*sin(a), z)


def steps(start, end, count):
    return [start + (end-start)*i/count for i in range(count+1)]


def empty(name, location=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


class Surface:
    def __init__(self, name, materials, atlas=None):
        self.name, self.materials, self.atlas = name, materials, atlas
        self.vertices, self.faces, self.keys, self.uv, self.charts = [], [], [], [], []

    def ribbon(self, first, second, key, uv=None):
        # 沿长度共用顶点，弧墙光滑，折线转角以独立的带保留锐边。
        start = len(self.vertices)
        offset = len(self.uv)
        lengths = [0.]
        for i, (a, b) in enumerate(zip(first, second)):
            self.vertices.extend([a, b])
            if i:
                lengths.append(lengths[-1] + (dist(first[i-1], a) + dist(second[i-1], b))/2)
        width = max(dist(a, b) for a, b in zip(first, second))
        scale = SCALE.get(key, 1.)
        u0 = (len(self.charts)*.61803) % 1
        v0 = (len(self.charts)*.38128) % 1
        for i in range(len(first)-1):
            j = start+2*i
            self.faces.append((j, j+2, j+3, j+1))
            self.keys.append(key)
            for k, side in ((i, 0), (i+1, 0), (i+1, 1), (i, 1)):
                if key in ('water', 'ink', 'brook'):
                    x, y, _ = (first, second)[side][k]
                    self.uv.append((x/4.8, y/4.8))
                elif uv:
                    self.uv.append(uv(k, side))
                else:
                    self.uv.append((u0+lengths[k]/scale, v0+width*side/scale))
        if self.atlas:
            coords = [(lengths[k]/lengths[-1], side) for i in range(len(lengths)-1)
                      for k, side in ((i, 0), (i+1, 0), (i+1, 1), (i, 1))]
            self.charts.append((offset, lengths[-1], width, coords))

    def quad(self, a, b, c, d, key):
        self.ribbon([a, b], [d, c], key)

    def planar_fan(self, ring, z, key, center=(0.0, 0.0), flip=False):
        """无退化极点黑针的单一正交平面 UV 岛多边形（默认法线朝 +Z；flip=True 朝 -Z）。"""
        # 外环 ring 为 [(x, y), ...]（按顺时针或逆时针闭合顺序，不含重复末点）。
        # 内环取朝向 center 缩进 18% 的过渡环，再在 center 汇聚，避免长条尖刺三角形与多岛光斑接缝。
        pts = list(ring)
        n = len(pts)
        assert n >= 3
        cx, cy = center
        xs = [p[0] for p in pts] + [cx]
        ys = [p[1] for p in pts] + [cy]
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        span_x = max(1e-4, xmax - xmin)
        span_y = max(1e-4, ymax - ymin)
        # 计算带符号面积判断外环绕向（>0 为逆时针）
        area2 = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
        ccw = area2 > 0
        if (ccw and flip) or ((not ccw) and (not flip)):
            pts.reverse()
        inner = [(cx + 0.22 * (px - cx), cy + 0.22 * (py - cy)) for px, py in pts]
        start = len(self.vertices)
        offset = len(self.uv)
        scale = SCALE.get(key, 1.0)
        # 顶点布局：0 = center, 1..n = inner, n+1..2n = outer
        self.vertices.append((cx, cy, z))
        for px, py in inner:
            self.vertices.append((px, py, z))
        for px, py in pts:
            self.vertices.append((px, py, z))
        coords = []
        def emit(idxs):
            self.faces.append(idxs)
            self.keys.append(key)
            for vi in idxs:
                vx, vy, _ = self.vertices[vi]
                self.uv.append((vx / scale, vy / scale))
                coords.append(((vx - xmin) / span_x, (vy - ymin) / span_y))
        for i in range(n):
            ni = (i + 1) % n
            i0, i1 = start + 1 + i, start + 1 + ni
            o0, o1 = start + 1 + n + i, start + 1 + n + ni
            emit((start, i0, i1))
            emit((i0, o0, o1, i1))
        if self.atlas:
            self.charts.append((offset, span_x, span_y, coords))

    def join_light_strips(self, count, vertical=False):
        """连续的折墙或上下墙裙共享光图，两端的平铺纹理和硬法线仍独立。"""
        parts = self.charts[-count:]
        directions = (2, 1) if vertical else (1, 2)
        along, across = directions
        length = sum(c[along] for c in parts)
        width = parts[0][across]
        assert all(abs(c[across]-width) < 1e-5 for c in parts)
        points = []
        start = 0
        for part in parts:
            for u, v in part[3]:
                if vertical:
                    v = (start+v*part[along])/length
                else:
                    u = (start+u*part[along])/length
                points.append((u, v))
            start += part[along]
        w, h = (width, length) if vertical else (length, width)
        self.charts[-count:] = [(parts[0][0], w, h, points)]

    def wall(self, a, b, r, low, high, key, n=None):
        angles = steps(a, b, n or ceil(abs(b-a)/1.5))
        self.ribbon([polar(t, r, low) for t in angles], [polar(t, r, high) for t in angles], key)

    def deck(self, a, b, inner, outer, z, key, n=None):
        angles = steps(a, b, n or ceil(abs(b-a)/1.5))
        self.ribbon([polar(t, inner, z) for t in angles], [polar(t, outer, z) for t in angles], key)

    def arc(self, a, b, inner, outer, low, high, key, ends=True):
        self.wall(a, b, inner, low, high, key)
        self.wall(a, b, outer, high, low, key)
        self.deck(a, b, inner, outer, high, key)
        self.deck(a, b, outer, inner, low, key)
        if ends:
            for t, l, h in ((a, high, low), (b, low, high)):
                self.quad(polar(t, inner, l), polar(t, outer, l),
                          polar(t, outer, h), polar(t, inner, h), key)

    def box(self, x, y, z, w, d, h, key, angle=0):
        a = radians(angle)
        ca, sa = cos(a), sin(a)
        def p(i, j, k):
            lx, ly = i*w/2, j*d/2
            return (x + lx*ca + ly*sa, y + ly*ca - lx*sa, z + k*h/2)
        for i in (-1, 1):
            self.quad(p(-i, -1, i), p(i, -1, i), p(i, 1, i), p(-i, 1, i), key)
            self.quad(p(i, i, -1), p(-i, i, -1), p(-i, i, 1), p(i, i, 1), key)
            self.quad(p(i, -i, -1), p(i, i, -1), p(i, i, 1), p(i, -i, 1), key)

    def rod(self, p, q, radius, key, n=12):
        axis = (Vector(q)-Vector(p)).normalized()
        u = axis.orthogonal().normalized()*radius
        v = axis.cross(u)
        rim = [u*cos(radians(t))+v*sin(radians(t)) for t in steps(0, 360, n)]
        self.ribbon([Vector(p)+d for d in rim], [Vector(q)+d for d in rim], key)

    def ties(self, a, b, r, heights, pitch=.76):
        # 对拉螺杆凹孔的灰色锥口和暗底
        count = max(1, round(r*radians(b-a)/pitch))
        for j in range(count):
            angle = a+(b-a)*(j+.5)/count
            for z in heights:
                ring = steps(0, 360, 10)
                def circle(radius, depth):
                    return [local(angle, radius*cos(radians(t)), r-depth,
                                  z+radius*sin(radians(t))) for t in ring]
                self.ribbon(circle(.024, .004), circle(.016, .0028), 'lip')
                self.ribbon(circle(.016, .0028), circle(.0003, .0026), 'holes')

    def finish(self, parent=None):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent = parent
        slots = list(dict.fromkeys(self.keys))
        for key in slots:
            mesh.materials.append(self.materials[key])
        mesh.polygons.foreach_set('material_index', [slots.index(k) for k in self.keys])
        mesh.polygons.foreach_set('use_smooth', [True]*len(self.faces))
        base = mesh.uv_layers.new(name='UVMap')
        base.data.foreach_set('uv', [x for pair in self.uv for x in pair])
        if self.atlas:
            self.atlas.add(obj, self.charts)
        return obj


class Atlas:
    """按短边分层装箱。基础 UV 不受光图分区、旋转和扩边影响。"""
    def __init__(self, name, size):
        self.name, self.size = name, size
        self.objects, self.charts = [], []
        self.mask = np.zeros((size, size), dtype=bool)
        self.rectangles = []

    def add(self, obj, charts):
        self.objects.append(obj)
        obj['lightMap'] = 'lightmaps/'+self.name+'.webp'
        for offset, length, width, coords in charts:
            if length < width:
                length, width = width, length
                coords = [(v, 1-u) for u, v in coords]
            self.charts.append((length, width, obj, offset, coords))

    def _layout(self, density, gap, short_first):
        rows, total = [], 0
        for chart in self.charts:
            w, h = [max(4, round(m*density)) for m in chart[:2]]
            if w+gap > self.size:
                return None
            # 优先把短小岛转入高层尾部，给后续通长墙面留出完整宽度。
            candidates = sorted(rows, key=lambda r: r[1]) if short_first else rows
            row = next((r for r in candidates if r[0]+h+gap <= self.size and w <= r[1]), None)
            rotated = row is not None
            if rotated:
                w, h = h, w
            else:
                row = next((r for r in candidates if r[0]+w+gap <= self.size), None)
            if row is None:
                total += h+gap
                if total > self.size:
                    return None
                row = [0, h, []]
                rows.append(row)
            row[0] += w+gap
            row[2].append((w, h, chart, rotated))
        # 将窄余量分摊到整层，限制密度偏差，避免尾岛被过度拉伸。
        sy = min(1.16, (self.size-len(rows)*gap)/(total-len(rows)*gap))
        y = gap//2
        for used, height, row in rows:
            sx = min(1.16, (self.size-len(row)*gap)/(used-len(row)*gap))
            x = gap//2
            for w, h, chart, rotated in row:
                width = int(w*sx)
                depth = min(int(height*sy), int(h*1.16))
                yield x, y, width, depth, chart, rotated
                x += width+gap
            y += int(height*sy)+gap

    def pack(self):
        self.charts.sort(key=lambda c: (-c[1], -c[0]))
        # 只计有效岛，不将 Extend 扩边纳入利用率。
        gap = 24
        limit = self.size/sum(c[0]*c[1] for c in self.charts)**.5
        best, area = None, 0
        for i in range(160):
            density = limit*(1-i*.004)
            # 比较先填高层与先填矮层，保留有效面积更大的布局。
            for short_first in (False, True):
                placement = list(self._layout(density, gap, short_first))
                pixels = sum(w*h for _, _, w, h, _, _ in placement)
                if pixels > area:
                    best, area = placement, pixels
            if best and density < limit*(area/self.size**2)**.5/1.2:
                break
        if not best:
            raise RuntimeError('光照 UV 超出范围 '+self.name)
        buffers = {obj: np.empty((len(obj.data.loops), 2), np.float32) for obj in self.objects}
        for x, y, w, h, (_, _, obj, offset, coords), rotated in best:
            island = self.mask[y:y+h, x:x+w]
            assert island.size == w*h and not island.any()
            island[:] = True
            self.rectangles.append((x, y, w, h))
            if rotated:
                coords = [(v, 1-u) for u, v in coords]
            buffers[obj][offset:offset+len(coords)] = (np.asarray(coords)*(w,h)+(x,y))/self.size
        for obj, buf in buffers.items():
            mesh = obj.data
            uv = mesh.uv_layers.new(name='UVMap_Light')
            uv.data.foreach_set('uv', buf.ravel())
            mesh.uv_layers.active_index = 0
            mesh.uv_layers[0].active_render = True
        occupancy = self.mask.mean()
        print('ATLAS', self.name, len(best), 'charts', round(limit*occupancy**.5, 1),
              'px/m', round(100*occupancy, 3), '%', flush=True)
        if self.name in ('pond', 'gardens') and occupancy <= .75:
            raise RuntimeError(f'{self.name} 有效 UV 不足: {occupancy:.3%}')
