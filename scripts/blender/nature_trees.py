"""四季微庭。长度为米，局部 +Y 朝向外墙，原点为中庭圆心。"""
from math import atan2, cos, pi, sin, sqrt, tau
from random import Random

import bmesh
import bpy
import numpy as np
from mathutils import Vector as V, noise

UP = V((0, 0, 1))


def _node(name, parent=None, location=(0, 0, 0), mesh=None):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


def _material(name, rgb, rough, height=None, clip=False):
    """颜色按 sRGB 字节定义，法线为线性数据。打包后可无路径导出。"""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    bsdf.inputs['Specular IOR Level'].default_value = .25

    def tex(pixels, suffix, linear=False):
        h, w, channels = pixels.shape
        rgba = np.ones((h, w, 4), np.float32)
        rgba[:, :, :channels] = np.clip(pixels, 0, 1)
        img = bpy.data.images.new(name + suffix, width=w, height=h, alpha=channels == 4)
        img.colorspace_settings.name = 'Non-Color' if linear else 'sRGB'
        img.pixels.foreach_set(rgba.ravel())
        img.update()
        img.pack()
        node = tree.nodes.new('ShaderNodeTexImage')
        node.image = img
        node.location = (-700, -350 if linear else 100)
        return node

    color = tex(rgb / 255., '_Color')
    tree.links.new(color.outputs['Color'], bsdf.inputs['Base Color'])
    if isinstance(rough, np.ndarray):
        # glTF 的材质贴图以 G 保存粗糙度，B 为非金属的零值。
        bsdf.inputs['Specular IOR Level'].default_value = .5
        packed = tex(np.stack((np.ones_like(rough), rough, np.zeros_like(rough)), axis=-1),
                     '_ORM', True)
        packed.location = (-700, -760)
        channels = tree.nodes.new('ShaderNodeSeparateColor')
        channels.location = (-340, -760)
        tree.links.new(packed.outputs['Color'], channels.inputs[0])
        tree.links.new(channels.outputs[1], bsdf.inputs['Roughness'])
        tree.links.new(channels.outputs[2], bsdf.inputs['Metallic'])
    else:
        bsdf.inputs['Roughness'].default_value = rough
    if clip:
        cut = tree.nodes.new('ShaderNodeMath')
        cut.operation = 'GREATER_THAN'
        cut.inputs[1].default_value = .45
        cut.location = (-350, -160)
        tree.links.new(color.outputs['Alpha'], cut.inputs[0])
        tree.links.new(cut.outputs[0], bsdf.inputs['Alpha'])
        mat.alpha_threshold = .45
        mat.use_backface_culling = False
        mat.use_transparent_shadow = True
    if height is not None:
        dy, dx = np.gradient(height)
        normal = np.stack((-dx, -dy, np.ones_like(dx)), axis=-1)
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        data = tex(.5 + .5 * normal, '_Normal', True)
        bump = tree.nodes.new('ShaderNodeNormalMap')
        bump.location = (-340, -450)
        tree.links.new(data.outputs['Color'], bump.inputs['Color'])
        tree.links.new(bump.outputs[0], bsdf.inputs['Normal'])
    return mat


def _field(rng, size, cols, rows):
    """周期性平滑插值噪声，用于树皮鳞片、岩石晶粒、苔藓斑块。"""
    a = rng.normal(size=(rows, cols))

    def interp(values, count):
        t = np.arange(size) * count / size
        i = t.astype(int)
        f = t - i
        w = f * f * (3 - 2 * f)
        return values[:, i] * (1 - w) + values[:, (i + 1) % count] * w

    return interp(interp(a, cols).T, rows).T


def _pine_scales(rng, n):
    # 切向较窄、纵向较长的鳞片。首尾共用随机种点，树皮环绕主干时接缝连续。
    y, x = np.mgrid[:n, :n] / n
    cols, rows = 17, 7
    x = x*cols + .11*_field(rng, n, 21, 13)
    y = y*rows + .08*_field(rng, n, 32, 9)
    cx, cy = np.floor(x).astype(int), np.floor(y).astype(int)
    seeds = rng.uniform(.1, .9, (rows, cols, 2))
    near = far = np.full_like(x, np.inf)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            sx, sy = seeds[(cy+j) % rows, (cx+i) % cols].transpose(2, 0, 1)
            d = np.hypot(x-cx-i-sx, y-cy-j-sy)
            far = np.minimum(far, np.maximum(near, d))
            near = np.minimum(near, d)
    return 1 - np.exp(-7*(far-near))


def _bark(pine):
    rng = np.random.default_rng(77 if pine else 87)
    n = 384
    grain = rng.normal(size=(n, n))
    furrows = _field(rng, n, 34, 8) + .5 * _field(rng, n, 95, 15)
    ridges = 1 - np.exp(-abs(furrows) * 3)
    ridges += .24 * _field(rng, n, 67, 31) + .17 * grain
    if pine:
        scales = _pine_scales(rng, n)
        ridges = scales*(.68 + .32*ridges) + .11*_field(rng, n, 12, 6)
        color = [20, 15, 13] + ridges[..., None]*[85, 72, 58]
        return _material('PineScales', color, .79, ridges*6.1)
    color = [55, 40, 30] + ridges[..., None] * [50, 44, 39]
    return _material('FissuredBark', color, .89, ridges * 2.8)


def _foliage(kind):
    """每个叶片在同一张图集内选取形态与色相，卡片底部为叶柄。"""
    rng = np.random.default_rng(111)
    size = {'Maple': 384, 'Pine': 320, 'Cherry': 256, 'Bamboo': 224}[kind]
    y, x = (np.mgrid[:size, :size] + .5) / size
    x -= .5
    tiles = []
    for variant in range(3):
        tile = np.zeros((size, size, 4), float)

        def paint(mask, color, shade):
            tile[mask, :3] = np.asarray(color) * np.broadcast_to(shade, x.shape)[mask, None]
            tile[mask, 3] = 255

        def blade(u, v, half, color, shade=1):
            vein = .24 * np.exp(-abs(u) * 340)
            paint((v > 0) & (v < 1) & (abs(u) < half), color, shade + vein)

        if kind == 'Maple':
            tone = [(173, 98, 56), (201, 138, 76), (138, 65, 46)][variant]
            blade(x, y / .34, .007, (114, 70, 41))
            for i in (3, -3, 2, -2, 1, -1, 0):
                a = i * .61 + rng.uniform(-.035, .035)
                u = x*cos(a) - (y-.30)*sin(a)
                v = (x*sin(a) + (y-.30)*cos(a)) / [.66, .54, .45, .28][abs(i)]
                teeth = .008 * ((v * 16) % 1)
                w = np.interp(v, [0, .17, .44, .65, 1], [.04, .083, .074, .046, 0])
                sides = .16 * np.exp(-abs(np.sin((v - abs(u)*2.6) * 31)) * 9)
                blade(u, v, (w+teeth)*(1-.12*abs(i)), tone, .78 + .29*v + sides + .07*np.sign(u))
        elif kind == 'Cherry':
            if variant == 2:
                blade(x, y / .68, .015, (107, 82, 48))
                for a in (-.81, .55, -.18):
                    u = x*cos(a) - (y-.24)*sin(a)
                    v = (x*sin(a) + (y-.24)*cos(a)) / .55
                    blade(u, v, .085*np.sin(pi*v), (121, 135, 59), .7 + .5*v)
                bud = np.hypot(x/.125, (y-.78)/.19)
                paint(bud < 1, (247, 138, 147), 1.09 - .38*bud + x)
            else:
                r = np.hypot(x, y-.5)
                a = np.arctan2(x, y-.5) + variant * .5
                p = (a + pi/5) % (tau/5) - pi/5
                edge = .48 - .37*(abs(p)/.63)**3.2 - .053*np.exp(-abs(p)*21)
                vein = .019*np.sin(39*p + 4*r)
                tone = np.array([255, 241 - 13*variant, 242 - 9*variant])
                paint(r < edge, tone, .91 + .26*r + vein)
                paint(r < .105, (226, 144, 149), .91 + r)
                stamens = (abs(np.sin(9*a)) < .1) & (r < .18)
                paint(stamens, (255, 226, 153), 1)
                paint((abs(np.sin(9*a)) < .47) & (abs(r-.18) < .011), (248, 184, 84), 1)
        elif kind == 'Pine':
            blade(x, y / .53, .016, (87, 66, 40))
            for _ in range(78):
                a = rng.uniform(-1.31, 1.31)
                base = rng.uniform(.025, .39)
                length = rng.uniform(.28, .44) * (1.34 - abs(a)*.32)
                v = (x*sin(a) + (y-base)*cos(a)) / length
                u = x*cos(a) - (y-base)*sin(a) + .026*v*v*sin(a)
                w = rng.uniform(.004, .012) * (1 - .86*v)
                paint((v > 0) & (v < 1) & (abs(u) < w), (80, 108, 63),
                      (.5 + .6*v + .13*variant) * rng.uniform(.7, 1.17))
        else:
            u = x - .14 * np.sin(y*pi) * (variant - 1)
            blade(u, y/.99, np.maximum(0, np.sin(y*pi))**.85 * .12,
                  [(71, 94, 47), (116, 133, 89), (65, 89, 65)][variant],
                  .76 + .28*y + .08*np.sign(u) + .04*np.cos(142*u))
        tiles.append(tile)
    return _material('Leaves_' + kind, np.concatenate(tiles, axis=1), .75, clip=True)

class _Batch:
    """同材质独立枝条或叶片合为一个可直接导出的 Mesh。"""
    def __init__(self):
        self.points, self.faces, self.uv = [], [], []

    def sweep(self, path, radii, sides, coords=None):
        # 沿中心线平行传输截面，避免斜枝翻转，UV 横向绕枝一圈。
        offset = len(self.points)
        u = (path[1]-path[0]).orthogonal().normalized()
        arc = 0
        for i, (p, radius) in enumerate(zip(path, radii)):
            direction = (path[min(i+1, len(path)-1)] - path[max(i-1, 0)]).normalized()
            v = direction.cross(u).normalized()
            u = v.cross(direction)
            for j in range(sides):
                a = tau*j/sides
                relief = 1 + .066*sin(a*5 + i*.2) if sides >= 9 else 1
                self.points.append(p + radius*relief*(cos(a)*u + sin(a)*v))
            if i:
                nxt = arc + (p - path[i-1]).length / .49
                y0, y1 = (coords[i-1], coords[i]) if coords else (arc, nxt)
                for j in range(sides):
                    k = offset + (i-1)*sides
                    a, b = k+j, k+(j+1) % sides
                    self.faces.append((a, b, b+sides, a+sides))
                    self.uv.extend(((j/sides, y0), ((j+1)/sides, y0),
                                    ((j+1)/sides, y1), (j/sides, y1)))
                arc = nxt

    def branch(self, points, radius, tip, sides=5, steps=2):
        # 在内插曲线的控制点处分叉，向外逐渐细化。
        knots = [V(p) for p in points]
        ext = [knots[0]*2-knots[1], *knots, knots[-1]*2-knots[-2]]
        path = []
        for i in range(len(knots)-1):
            a,b,c,d = ext[i:i+4]
            for j in range(steps):
                t = j / steps
                path.append(b + .5*t*((c-a) + t*((2*a-5*b+4*c-d) + t*(-a+3*b-3*c+d))))
        path.append(knots[-1])
        radii = [tip + (radius-tip)*(1-i/(len(path)-1))**1.13 for i in range(len(path))]
        self.sweep(path, radii, sides)
        return path

    def leaf(self, base, axis, width, variant, roll, center=False):
        u = axis.cross(V((0, -1, .16)))
        if u.length < .00001:
            u = axis.orthogonal()
        u.normalize()
        u = .5 * width * (u*cos(roll) + axis.normalized().cross(u)*sin(roll))
        if center:
            base = base - .5*axis
        k = len(self.points)
        self.points.extend([base-u, base+u, base+axis+u, base+axis-u])
        self.faces.append((k, k+1, k+2, k+3))
        self.uv.extend([((variant+s)/3, t) for s,t in ((0,0), (1,0), (1,1), (0,1))])

    def finish(self, name, parent, mat, smooth=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        uv = mesh.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv', np.asarray(self.uv, np.float32).ravel())
        if smooth:
            mesh.shade_smooth()
        mesh.materials.append(mat)
        mesh.update()
        return _node(name, parent, mesh=mesh)


def _fork(wood, path, rng, k, offset, radius, sides=4, steps=2):
    p = path[k]
    bend = V((rng.uniform(-.18, .18), rng.uniform(-.18, .18), rng.uniform(-.1, .22)))
    q = p + V(offset)
    mid = p.lerp(q, .52) + bend * (p-q).length
    return wood.branch([p, mid, q], radius, .0016, sides, steps)


def _cherry(wood, leaves, rng):
    # 主干起势、向右挑出的长枝与一枝低垂枝取自图 03。
    trunk = wood.branch([(0,0,0),(.04,-.04,.31),(.17,-.04,.65),(.29,-.07,.9),
                         (.61,-.13,1.21),(.93,-.15,1.44),(1.42,-.14,1.57),
                         (1.85,-.04,1.62),(2.29,-.09,1.57),(2.68,-.16,1.77)], .056, .002, 10, 4)
    left = wood.branch([trunk[12],(.27,-.06,1.29),(.21,-.04,1.72),(.12,-.11,2.08),
                        (-.07,-.16,2.5),(-.42,-.13,3.02)], .025, .002, 7, 4)
    top = wood.branch([trunk[20],(1.04,-.17,1.88),(1.2,-.23,2.34),(1.16,-.23,2.72),
                       (1.05,-.12,3.17)], .019, .002, 7, 4)
    leaders = [trunk[20:], left[4:], top,
               wood.branch([trunk[16],(1.05,-.3,1.15),(1.46,-.3,1.0),(1.91,-.27,.72),
                            (2.35,-.27,.59)], .012, .002, 6, 3),
               wood.branch([top[8],(1.41,-.27,2.63),(1.75,-.18,2.88),(2.06,-.1,3.11)], .011, .002, 6, 4),
               wood.branch([trunk[26],(1.74,-.2,1.98),(1.96,-.21,2.35),(2.16,-.18,2.6)], .011, .002, 5, 3),
               wood.branch([trunk[10],(.03,-.1,1.08),(-.31,-.14,1.32),(-.58,-.12,1.59)], .012, .002, 5, 3)]

    def blossoms(p, sign):
        # 每簇共用一根花梗，沿梗螺旋错开花心；枝末仍留出未开的苞尖。
        d = V((sign*rng.uniform(.038,.084), rng.uniform(-.062,.062), rng.uniform(-.044,.07)))
        wood.branch([p, p+d], .0016, .0007, 3, 1)
        u = d.orthogonal().normalized()
        v = d.normalized().cross(u)
        count = rng.randint(7, 12)
        phase = rng.uniform(0, tau)
        for j in range(count):
            a = phase + j*2.4
            bud = p + d*(.23 + .77*j/(count-1)) + (u*cos(a)+v*sin(a))*rng.uniform(.009,.021)
            size = rng.uniform(.042, .073)
            axis = V((sin(a), rng.uniform(-.5, .5), cos(a))).normalized()
            leaves.leaf(bud, axis*size, size, rng.randrange(2), rng.uniform(-1.1, 1.1), True)

    for line in leaders:
        for i in range(1, len(line)-1, 3):
            sign = rng.choice((-1, 1))
            sprig = _fork(wood, line, rng, i,
                          (sign*rng.uniform(.13,.38), rng.uniform(-.17,.17), rng.uniform(.08,.45)), .005)
            for j, side in ((2, -sign), (4, sign)):
                tip = _fork(wood, sprig, rng, j, (side*rng.uniform(.08,.2),
                            rng.uniform(-.1,.1),rng.uniform(.04,.19)), .0026, 3)
                for k in (1, 2, 4):
                    blossoms(tip[k], -side if k == 2 else side)
                leaves.leaf(tip[-1], (tip[-1]-tip[-2]).normalized()*.075, .056, 2, rng.uniform(-1,1))
            blossoms(line[i], -sign)
        blossoms(line[-3], 1)
        blossoms(line[-2], -1)
        for a,b in zip(line[-4:], line[-3:]):
            leaves.leaf(b, (b-a).normalized()*.11, .08, 2, rng.uniform(-1,1))


def _maple(wood, leaves, rng):
    trunk = wood.branch([(0,0,-.04),(-.02,.02,.16),(-.055,0,.41),(.016,0,.82),
                         (-.11,.05,1.24),(-.21,.1,1.64),(-.18,.07,2.02),(-.27,0,2.38),
                         (-.36,-.07,2.69),(-.31,-.09,3.04),(-.22,-.06,3.43)], .063,.003,10,4)
    # 根颈呈不对称的放射状，贴沙的支根在不同距离潜入沙层。
    for j in range(8):
        a = tau*j/8 + rng.uniform(-.14, .14)
        u = V((cos(a), sin(a), 0))
        v = UP.cross(u)*rng.uniform(-.042,.042)
        reach = rng.uniform(.14,.25)
        wood.branch([trunk[3], u*.071 + UP*.035, u*(reach*.72) + v + UP*.004,
                     u*reach + v*.68 - UP*.023], rng.uniform(.032,.048), .004, 6, 2)
    right = wood.branch([trunk[12],(.21,-.1,1.15),(.29,-.12,1.61),(.27,-.09,1.92),
                         (.46,-.04,2.27),(.51,.04,2.51)], .033,.005,7,4)
    # 基点、方向、纵深、层高。不同高度的侧枝向庭院两侧错落展开。
    limbs = [(trunk,16,-.72,-.32,1.18), (right,4,.95,-.33,1.16),
             (right,6,1.54,-.08,1.86), (trunk,18,-1.46,.11,1.91),
             (right,12,.91,.32,2.26), (trunk,23,-.93,-.5,2.3),
             (trunk,24,1.29,.12,2.83), (trunk,28,-1.19,-.09,2.75),
             (trunk,29,-.95,.27,3.13), (trunk,32,.81,-.48,3.19),
             (right,16,1.25,-.31,2.55), (trunk,36,.28,.23,3.46),
             (trunk,36,-.64,-.19,3.36), (trunk,40,-.39,.07,3.47),
             (right,9,.33,-.46,1.94), (trunk,32,-.12,-.51,2.92)]
    for line,k,x,y,z in limbs:
        sign = 1 if x > 0 else -1
        p, q = line[k], V((x,y,z))
        radius = .003 if k == 40 else (.016 if k < 28 else .01)
        branch = wood.branch([p, p.lerp(q,.33)+V((-.047*sign,.04,.09)),
                              p.lerp(q,.65)+V((.03,-.025,.095)),q], radius,.002,6,3)
        for idx in (3, 5, 7, 9):
            sprig = _fork(wood, branch, rng, idx, (sign*rng.uniform(.09,.29),
                           rng.uniform(-.25,.25), rng.uniform(-.1,.22)), min(.0052,radius))
            for j in (1, 2, 3, 4):
                tip = _fork(wood, sprig, rng, j, (sign*rng.uniform(.04,.23),
                            (-1)**j*rng.uniform(.08,.23), rng.uniform(-.065,.14)), .0027, 3, 1)
                variant = rng.choices((0,1,2), weights=(4, 1.5 if x>0 else 3, 3))[0]
                for leaf in range(9):
                    a = leaf*2.4 + rng.uniform(-.3,.3)
                    axis = V((cos(a), .82*sin(a), rng.uniform(-.79,.31))).normalized()
                    size = rng.uniform(.096,.185)
                    leaves.leaf(tip[leaf//3], axis*size, size*1.14,
                                variant if rng.random() < .76 else rng.randrange(3), rng.uniform(-1.6,1.6))


def _pine(wood, leaves, rng):
    trunk = wood.branch([(0,0,0),(-.08,-.02,.23),(-.06,.03,.45),(.15,.08,.65),
                         (.28,.01,.86),(.31,-.04,1.04),(.13,-.09,1.26),(.12,-.11,1.44),
                         (.27,-.12,1.65),(.25,-.04,1.88),(.38,-.07,2.09),
                         (.31,-.09,2.28),(.39,-.08,2.46)], .123, .017, 12, 4)
    for j in range(8):
        angle = tau*j/8
        u = V((cos(angle), sin(angle), 0))
        wood.branch([trunk[2], .14*u + UP*.038, .23*u + UP*.018,
                     .33*u - UP*.016], .055, .007, 7, 2)
    # 按台阶状生长的六个云片。各片有独立侧枝和末级针叶短枝。
    pads = [(20,1.19,-.16,.98,.61), (26,-.56,-.22,1.29,.61),
            (32,.98,.02,1.64,.55), (36,-.14,-.19,1.91,.54),
            (41,.79,-.08,2.14,.43), (45,.29,-.08,2.46,.55)]
    for k,x,y,z,span in pads:
        a, c = trunk[k], V((x,y,z))
        arm = wood.branch([a,a.lerp(c,.31)+V((.014,-.022,.085)),
                           a.lerp(c,.68)-V((.01,.027,.012)),c],
                          .043 if k < 35 else .029, .009, 7, 3)
        for j in range(8):
            angle = 2.4*j
            center = c + V((.74*span*cos(angle), .25*sin(angle), rng.uniform(-.05,.05)))
            p = arm[3+j%6]
            rib = wood.branch([p, p.lerp(center,.53) - UP*rng.uniform(.032,.096),center], .013,.003,5,2)
            for h in range(6):
                theta = h*2.4 + angle
                q = center + V((.26*span*cos(theta), .14*sin(theta), rng.uniform(.018,.119)))
                if k == 45:
                    q.z += .087 * (1 - abs(q.x-x)/span)
                start = rib[2+h%3]
                twig = wood.branch([start, start.lerp(q,.58)-UP*.035, q], .005, .001, 3, 1)
                for l in range(3):
                    b = l*2.4 + theta
                    d = V((.83*cos(b), .77*sin(b), rng.uniform(.42,1.6))).normalized()
                    length = rng.uniform(.12, .24)
                    leaves.leaf(twig[-1] - .009*UP, length*d, length*.97, rng.randrange(3), rng.uniform(-1.4,1.4))


def _tree(parent, name, location, dimensions, grow, bark, leaf, limit):
    wood, leaves = _Batch(), _Batch()
    grow(wood, leaves, Random(57))
    coords = np.asarray(wood.points + leaves.points)
    scale = V((dimensions[0]/np.ptp(coords[:,0]), 1, dimensions[1]/coords[:,2].max()))
    for batch in (wood, leaves):
        batch.points = [p*scale for p in batch.points]
    root = _node(name, parent, location)
    wood.finish(name+'_Branches', root, bark, True)
    leaves.finish(name+'_Canopy', root, _foliage(leaf))
    tris = sum(len(o.data.loop_triangles) for o in root.children)
    if tris > limit:
        raise ValueError(f'{name}: {tris} > {limit} tris')


def _bamboo(parent):
    rng = Random(597)
    culms, leaves = _Batch(), _Batch()
    # 分三列错开种植。中间保留低梢，让斜入光穿过竹冠照到竖向光栅。
    stand = (-3.96, -3.36, -2.59, -1.91, -1.32, -.44, .69, 1.7, 2.27, 3.16, 3.89)
    for i in range(33):
        x = stand[i%11] + rng.uniform(-.23,.23)
        r = 19.16 + (i//11)*.39 + rng.uniform(-.13,.13)
        base = V((x, sqrt(r*r - x*x), -.04))
        lean = V((rng.uniform(-.066,.066), rng.uniform(-.017,.017), 1))
        light_gap = -.09 < x < 1.55
        height = rng.uniform(2.92,3.54) if light_gap else rng.uniform(3.68,6.48)
        radius = rng.uniform(.016,.044) * (.54 + .1*height)
        count = round(height/rng.uniform(.3,.38))
        lengths = [rng.uniform(.85,1.14) for _ in range(count)]
        scale = height/sum(lengths)
        path, widths, uv = [base], [radius], [0]
        z = 0
        for j, length in enumerate(lengths):
            z += length*scale
            width = radius * (1-.53*j/count)
            p = base + z*lean
            for dz, factor, v in [(-.025,1,.85), (-.009,1.17,.93), (.004,1,1)]:
                path.append(p + UP*dz)
                widths.append(width*factor)
                uv.append(j+v)
            if j < 3 or rng.random() < .48:
                continue
            sign = rng.choice((-1, 1))
            side = V((sign*rng.uniform(.28,.71), rng.uniform(-.24,.24), rng.uniform(.11,.48)))
            if abs((p+side).x) > 4.02 or (p.z > 3.6 and -.09 < (p+side).x < 1.55):
                side.x = -side.x
            branch = culms.branch([p, p+side*.45+UP*.08, p+side], .006, .0016, 3, 2)
            for k in (2, 3, 4):
                tip = _fork(culms, branch, rng, k,
                            (side.x*.37,rng.uniform(-.19,.19),rng.uniform(-.13,.14)),.003,3)
                for l in range(9):
                    axis = V((side.x*rng.uniform(.16,.67),rng.uniform(-.22,.22),rng.uniform(-.38,.16)))
                    size = rng.uniform(.15,.34)
                    leaves.leaf(tip[l//2], axis.normalized()*size, size*.72, rng.randrange(3), rng.uniform(-1.5,1.5))
        culms.sweep(path, widths, 6, uv)
    y,x = np.mgrid[:192,:128] / np.array([192,128])[:,None,None]
    lum = .8 + .22*y + .07*np.sin(x*44) + .04*np.sin(x*192)
    lum += .33*np.exp(-((y-.93)/.028)**2) - .26*np.exp(-((y-.88)/.03)**2)
    culms.finish('BambooCulms', parent, _material('JadeCulm', lum[...,None]*[84,103,54], .58), True)
    leaves.finish('BambooSprays', parent, _foliage('Bamboo'))


def _mineral(kind):
    rng = np.random.default_rng(176)
    size = 448
    v,u = np.mgrid[:size,:size] / size
    low = _field(rng,size,11,7)
    grain = rng.normal(size=(size,size))
    speckle = grain*.56 + .4*_field(rng,size,128,100) + .32*_field(rng,size,35,28)
    vein = np.cos(173*v + low*1.1 + np.sin(u*tau)*7 + speckle*.45)
    relief = speckle*.44 + low*.32
    if kind == 'Moss':
        rock = [129,123,109] + (28*speckle + low*19)[...,None]
        # 高处较湿润的岩面长出不连续的黄绿苔带，藓缘叠加细碎颗粒。
        patch = _field(rng,size,17,9) + .31*speckle + 3.6*(v-.57)
        moss = np.clip(2.7*(patch-.47),0,1)
        cover = [84,96,37] + (30*speckle + low*13)[...,None]
        rgb = rock*(1-moss[...,None]) + cover*moss[...,None]
        relief += moss*(1.9 + .49*grain)
    elif kind == 'Peak':
        # 冷灰岩面混有小片反光的矿晶，粗糙度与明亮晶粒一一对应。
        mica = np.clip((_field(rng,size,74,56) + .42*speckle - .91)*1.9, 0, 1)
        rgb = [53,58,65] + (20*speckle + low*10 + mica*32)[...,None]
        rough = np.clip(.66 + speckle*.07 - mica*.38, .25, .88)
        return _material('PeakMineral', rgb, rough, relief + mica*.32)
    else:
        rgb = [79,74,67] + (18*speckle + low*8 + vein*8)[...,None]
        relief += .2*vein
    return _material(kind+'Mineral', rgb, .85, relief)


def _stone(parent, name, material, center, dims, seed, goal, *, peak=False, roundness=.69):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6 if goal > 1000 else 5, radius=1)
    uv = bm.loops.layers.uv.new('UVMap')
    # 在变形前按纬度生成苔藓生长分布，跨子午线的 UV 单独展开。
    for face in bm.faces:
        coords = [((atan2(p.y,p.x)/tau + .5), .5 + atan2(p.z, sqrt(p.x*p.x+p.y*p.y))/pi)
                  for p in (loop.vert.co for loop in face.loops)]
        seam = max(u for u,v in coords) - min(u for u,v in coords) > .5
        for loop,(u,v) in zip(face.loops,coords):
            loop[uv].uv = (u+1 if seam and u < .5 else u, v)

    shift = V((seed*1.53,seed*3.51,seed*.47))
    planes = [V(t).normalized() for t in ((1,-1,.51),(-1,-.24,.94),(.4,-.6,1),
                                          (-.3,-1,-.55),(-1,-.71,.13),(.3,1,.55),(1,.14,-.37),
                                          (.16,-1,.08),(-.57,-.91,.62),(.7,-.67,-.5))]
    for vert in bm.verts:
        p = V((np.sign(v)*abs(v)**roundness for v in vert.co))
        q = p + shift
        f1,f2 = noise.voronoi(q*2.1)[0][:2]
        fissure = max(.0,.1 - (f2-f1))
        if peak:
            p.x *= .93-.14*p.z
            p.y *= .98-.09*p.z
            p.x += .13*p.z
            # 向内沿射线截出大斧劈面，保留相邻切面交线，避免挤压纹理。
            p /= max(1, max(p.dot(plane)/(.79 + .045*(i%4))
                            for i,plane in enumerate(planes)))
        else:
            p.z += .13*p.x + .085*sin(5*p.x + seed)
        displacement = noise.noise(q*1.5)*(.034 if peak else .20)
        displacement += (.015 if peak else .041)*noise.noise(q*5)
        displacement += (.009 if peak else .018)*noise.noise(q*19) - (.23 if peak else .38)*fissure
        if not peak and roundness < .8:
            displacement += .018*sin(23*p.z + noise.noise(q*4))
        vert.co = p*(1+displacement)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = _node(name, parent, center, mesh)
    mod = obj.modifiers.new('Preserve mineral ridges','DECIMATE')
    mod.ratio = goal / len(mesh.polygons)
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    result = bpy.data.meshes.new_from_object(evaluated)
    obj.modifiers.clear()
    obj.data = result
    bpy.data.meshes.remove(mesh)
    result.name = name
    result.materials.append(material)
    data = np.array([v.co[:] for v in result.vertices])
    fitted = (data - data.min(axis=0))/np.ptp(data,axis=0) - .5
    result.vertices.foreach_set('co', np.asarray(fitted*dims, np.float32).ravel())
    result.update()
    result.shade_smooth()
    result.set_sharp_from_angle(angle=.22 if peak else .64)


def build():
    """在当前集合内创建四个造景父节点及对应的子网格。"""
    spring, summer, autumn, winter = sectors = [
        _node(t + 'Garden') for t in ('Spring','Summer','Autumn','Winter')]
    for i,sector in enumerate(sectors):
        sector.rotation_euler.z = -i*pi/6
    bark = _bark(False)
    _tree(spring,'SpringCherryTree',(-2.2,17.02,.26),(3,3.25),_cherry,bark,'Cherry',12000)
    _tree(autumn,'AutumnMapleTree',(1.45,16.45,-.043),(3.4,3.6),_maple,bark,'Maple',14000)
    _tree(winter,'WinterBlackPine',(-1.15,16.3,.318),(2.69,2.7),_pine,_bark(True),'Pine',14000)
    _bamboo(summer)
    _stone(spring,'MossyRiverStone',_mineral('Moss'),(-2.45,16.89,.276),
           (1.58,.88,.79),17,2700,roundness=.83)
    slate = _mineral('Slate')
    _stone(autumn,'SandBedWest',slate,(-1.45,16.65,-.05),(1.21,.79,.79),21,1800)
    _stone(autumn,'SandBedEast',slate,(2.92,15.92,-.05),(.94,.64,.62),25,1650)
    _stone(winter,'AxeCutPeak',_mineral('Peak'),(-2.65,16.15,.975),
           (.93,.74,1.55),12,2250,peak=True,roundness=.47)
    for i,x in enumerate((-3.4,-1.6,1.35,3.41)):
        y = sqrt(18.72**2-x*x)
        _stone(summer,'GroveStone'+str(i),slate,(x,y,.08),(.85,.51,.52),45+i,520)
    return sectors

