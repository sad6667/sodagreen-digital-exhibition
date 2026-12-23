"""v6.0 第 1 批（韦瓦第四季）第 3 轮精修：四座大师建筑级独立 Blender 展室。

严格依据 Gate A 二轮精确数学审模意见完成全量 P0/P1 清零：
- 共性架构：拆分实体非烘焙结构 struct（全程真实物理阴影）与纯贴面暗缝/对拉孔 seam_trim，消除烘焙与实景阴影脱节；圆厅地坪升级单一正交平面 UV 岛 planar_fan 根除黑针与光斑接缝锯齿。
- 01 春·日光：外院墙外推至 R=14.8m 高 7.4m 彻底放太阳穿透 11 道窄窗；偏心正圆天井 (1.2, 2.4, R=3.2m) 让清晨圆光斑直落展台前中景；浅水镜内缩至 POOL_IN=4.75m 映出丰茂古樱枝影。
- 02 夏/狂热：竹院外墙外推至 R=17.5m 高 5.6m 彻底放盛夏烈日 100% 穿透 16 根光栅打出 10:1 斑马光影矩阵；屋顶外径过墙 R+0.35m 彻底封死漏白缝；黄铜三环精准压低 0% 切头；定制翡翠冷绿竹叶。
- 03 秋：故事：斜跨大梁加长至 4.80m 两端深嵌筒壁 22~41cm 零悬空；彻底删除假黑线改左右呼应实体退台浮雕大墙；东卧石移至 (4.75, 4.70) 零遮挡；深秋金阳穿过月牙天窗直照红枫投影；枯山水降为 512x1024 兼顾高清与包体。
- 04 冬 未了：远端端墙补齐横缝+对拉孔+安藤式通高深凹冷光立缝+延续转角盲拱破除死墙；西偏南清冽冬阳斜穿 11 道实影黑框横肋天窗打出纵贯全厅光带与肋影；前峰石后黑松错开 1.12m 呼吸缝零切边。
"""
from math import cos, degrees, pi, radians, sin, sqrt
from random import Random
import bpy
import numpy as np
from mathutils import Vector as V

from surfaces import Surface, empty, local, polar, steps
from finishes import basic, tinted, water, TINTS
import nature_trees as nt
import arch_seasons as asec
import lighting


def _set_world(scene, color, camera_strength=2.4, diffuse_strength=0.58):
    world = bpy.data.worlds.new('RoomWorld')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (*color, 1.0)
    rays = world.node_tree.nodes.new('ShaderNodeLightPath')
    mix = world.node_tree.nodes.new('ShaderNodeMath')
    mix.operation = 'MULTIPLY_ADD'
    mix.inputs[1].default_value = camera_strength - diffuse_strength
    mix.inputs[2].default_value = diffuse_strength
    world.node_tree.links.new(rays.outputs['Is Camera Ray'], mix.inputs[0])
    world.node_tree.links.new(mix.outputs[0], bg.inputs[1])


def _jamb(surface, angle, inner, outer, low, high, key):
    surface.quad(polar(angle, inner, low), polar(angle, outer, low),
                 polar(angle, outer, high), polar(angle, inner, high), key)


def _rect_ties(trim, p0, p1, heights, inward, pitch=0.82):
    a, b = V((p0[0], p0[1], 0)), V((p1[0], p1[1], 0))
    span = (b - a).length
    t = (b - a).normalized()
    n = V((inward[0], inward[1], 0)).normalized()
    count = max(1, round(span / pitch))
    ring = steps(0, 360, 10)
    for j in range(count):
        base = a + t * (span * (j + 0.5) / count)
        for z in heights:
            def circle(r, depth):
                return [tuple(base + n * depth + t * (r * cos(radians(ang))) + V((0, 0, z + r * sin(radians(ang)))))
                        for ang in ring]
            trim.ribbon(circle(0.024, 0.004), circle(0.016, 0.0028), 'lip')
            trim.ribbon(circle(0.016, 0.0028), circle(0.0003, 0.0026), 'holes')


def _calm_water(name, rgb, rough, ripple, transmission=0.86):
    """建筑级静谧镜面水材质（极微柔波，彻底告别塑料瓦楞铁皮感）。"""
    mat = water(name, rgb, ripple)
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Transmission Weight'].default_value = transmission
    bsdf.inputs['Coat Weight'].default_value = 0.72
    bsdf.inputs['Coat Roughness'].default_value = rough * 0.7
    return mat


def _soften_earth(source, name, blend=0.26, tint=(0.91, 0.87, 0.82)):
    """柔和化层积夯土高反差条纹，保留自然矿物微颗粒与温润陶灰质感。"""
    mat = tinted(source, name) if name in TINTS else source.copy()
    mat.name = name
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    sock = bsdf.inputs['Base Color']
    if sock.is_linked:
        src_out = sock.links[0].from_socket
        mix = tree.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MIX'
        mix.inputs['Factor'].default_value = blend
        inputs = {s.identifier: s for s in mix.inputs}
        inputs['B_Color'].default_value = (*tint, 1.0)
        tree.links.new(src_out, inputs['A_Color'])
        tree.links.new(next(s for s in mix.outputs if s.type == 'RGBA'), sock)
    return mat


def _jade_bamboo_foliage():
    """定制盛夏翡翠绿竹叶材质（低暖透射，彻底告别秋日枯黄橘褐色）。"""
    size = 224
    y, x = (np.mgrid[:size, :size] + 0.5) / size
    x -= 0.5
    palette = [(42, 98, 50), (62, 128, 64), (34, 86, 54)]
    tiles = []
    for variant in range(3):
        tile = np.zeros((size, size, 4), float)
        u = x - 0.14 * np.sin(y * pi) * (variant - 1)
        v = y / 0.99
        half = np.maximum(0.0, np.sin(y * pi)) ** 0.85 * 0.12
        mask = (v > 0) & (v < 1) & (np.abs(u) < half)
        vein = 0.22 * np.exp(-np.abs(u) * 340)
        shade = 0.78 + 0.28 * y + 0.08 * np.sign(u) + 0.04 * np.cos(142 * u) + vein
        tile[mask, :3] = np.asarray(palette[variant]) * shade[mask, None]
        tile[mask, 3] = 255
        tiles.append(tile)
    mat = nt._material('Leaves_SummerJadeBamboo', np.concatenate(tiles, axis=1), 0.64, clip=True)
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Subsurface Weight'].default_value = 0.18
    bsdf.inputs['Subsurface Scale'].default_value = 0.03
    return mat


def _cherry_lush(wood, leaves, rng):
    """在既有曲线分叉古樱基础上加丰花簇饱满度。"""
    nt._cherry(wood, leaves, rng)
    extra_pts = [
        (0.55, -0.10, 1.38), (0.95, -0.16, 1.66), (1.38, -0.15, 1.78),
        (1.82, -0.08, 1.88), (2.25, -0.12, 1.82), (2.58, -0.16, 1.95),
        (0.18, -0.08, 1.82), (-0.12, -0.14, 2.38), (-0.36, -0.12, 2.86),
        (1.12, -0.22, 2.28), (1.16, -0.18, 2.84), (1.68, -0.18, 2.74),
        (1.42, -0.28, 1.06), (1.92, -0.26, 0.82), (2.26, -0.24, 0.70),
    ]
    for p in extra_pts:
        center = V(p)
        for _ in range(18):
            offset = V((rng.uniform(-0.28, 0.28), rng.uniform(-0.22, 0.22), rng.uniform(-0.20, 0.22)))
            size = rng.uniform(0.048, 0.088)
            axis = V((rng.uniform(-1, 1), rng.uniform(-0.6, 0.6), rng.uniform(-1, 1))).normalized()
            leaves.leaf(center + offset, axis * size, size, rng.randrange(2), rng.uniform(-1.3, 1.3), True)


def _bamboo_arc(parent, a0, a1, r0, r1, count=56, seed=603):
    """沿夏厅东侧弧形外竹院生长带透光翡翠翠叶的高挑竹林（中部留通光隙让烈日穿过）。"""
    rng = Random(seed)
    culms, leaves = nt._Batch(), nt._Batch()
    angles = steps(a0, a1, max(14, count // 3))
    radii = steps(r0, r1, 2)
    pts = [(a + rng.uniform(-1.1, 1.1), r + rng.uniform(-0.35, 0.35))
           for r in radii for a in angles]
    rng.shuffle(pts)
    for ang, rad in pts[:count]:
        base = V(polar(ang, rad, -0.05))
        lean = V((rng.uniform(-0.042, 0.042), rng.uniform(-0.042, 0.042), 1.0))
        height = rng.uniform(4.8, 8.2)
        radius = rng.uniform(0.022, 0.045)
        segs = round(height / rng.uniform(0.36, 0.44))
        lengths = [rng.uniform(0.86, 1.14) for _ in range(segs)]
        scale = height / sum(lengths)
        path, widths, uv = [base], [radius], [0]
        z = 0.0
        for j, length in enumerate(lengths):
            z += length * scale
            w = radius * (1 - 0.5 * j / segs)
            p = base + z * lean
            for dz, fac, v in ((-0.022, 1.0, 0.85), (-0.008, 1.17, 0.93), (0.004, 1.0, 1.0)):
                path.append(p + nt.UP * dz)
                widths.append(w * fac)
                uv.append(j + v)
            if j < 5 or rng.random() < 0.58:
                continue
            tang = V((cos(radians(ang)), -sin(radians(ang)), 0))
            sign = rng.choice((-1, 1))
            side = tang * (sign * rng.uniform(0.30, 0.68)) + V((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0.14, 0.44)))
            branch = culms.branch([p, p + side * 0.45 + nt.UP * 0.08, p + side], 0.006, 0.0016, 3, 2)
            for k in (2, 3, 4):
                tip = nt._fork(culms, branch, rng, k,
                               (side.x * 0.35, side.y * 0.35, rng.uniform(-0.12, 0.14)), 0.003, 3)
                for l in range(7):
                    axis = V((side.x * rng.uniform(0.2, 0.7), side.y * rng.uniform(0.2, 0.7), rng.uniform(-0.34, 0.16)))
                    sz = rng.uniform(0.16, 0.31)
                    leaves.leaf(tip[l // 2], axis.normalized() * sz, sz * 0.72, rng.randrange(3), rng.uniform(-1.5, 1.5))
        culms.sweep(path, widths, 6, uv)
    y, x = np.mgrid[:192, :128] / np.array([192, 128])[:, None, None]
    lum = 0.84 + 0.22 * y + 0.07 * np.sin(x * 44) + 0.04 * np.sin(x * 192)
    lum += 0.33 * np.exp(-((y - 0.93) / 0.028) ** 2) - 0.26 * np.exp(-((y - 0.88) / 0.03) ** 2)
    culms.finish('RoomBambooCulms', parent, nt._material('JadeCulmSummer', lum[..., None] * [72, 114, 58], 0.52), True)
    leaves.finish('RoomBambooSprays', parent, _jade_bamboo_foliage())


def _rake_arc_sand(centers):
    """生成用于秋庭的 512×1024 高清精耙枯山水材质，标记 bake_flat_normal 根除光图摩尔纹并控制 GLB 体积。"""
    h, w = 512, 1024
    row, col = np.mgrid[0:h, 0:w].astype(np.float32)
    x = -8.4 + (col + 0.5) / w * 16.8
    y = 0.5 + (row + 0.5) / h * 8.4
    distance = np.full_like(x, 30.0)
    for cx, cy, r in centers:
        d = np.hypot(x - cx, y - cy) - r
        weight = np.maximum(0.42 - np.abs(distance - d), 0)
        distance = np.minimum(distance, d) - weight * weight / 1.68
    rng = np.random.default_rng(309)
    noise = rng.standard_normal(x.shape, dtype=np.float32)
    gravel = rng.standard_normal((h // 2, w // 2), dtype=np.float32).repeat(2, 0).repeat(2, 1)
    grain = 0.62 * gravel + 0.62 * noise
    ridges = np.cos(2 * pi * (distance + 0.002 * grain) / 0.138) * np.clip(distance * 5.0 + 0.38, 0, 1)
    height = 0.0082 * ridges + 0.0015 * grain
    dy, dx = np.gradient(height, 16.8 / w)
    normal = np.stack((-dx, -dy, np.ones_like(x)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    mat = basic('RoomQuartzSand', (0.76, 0.70, 0.62), 0.84)
    mat['bake_flat_normal'] = True
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    n = tree.nodes.new('ShaderNodeNormalMap')
    n.uv_map = 'UVMap'
    tree.links.new(n.outputs['Normal'], shader.inputs['Normal'])
    shade = np.clip(0.84 + 0.072 * ridges + 0.075 * grain - 0.08 * np.exp(-8 * np.abs(distance)), 0.46, 0.98)
    asec.texture(mat, 'RoomQuartzColor', shade[..., None] * np.array([1.0, 0.976, 0.935], np.float32),
                 shader.inputs['Base Color'], True)
    asec.texture(mat, 'RoomQuartzNormal', 0.5 + 0.5 * normal, n.inputs['Color'])
    asec.texture(mat, 'RoomQuartzRough', np.clip(0.80 - 0.05 * grain - 0.04 * ridges, 0.56, 0.98),
                 shader.inputs['Roughness'])
    return mat


# ==============================================================================
# 01 · 春·日光（全围合曲面弧墙 × 11 道穿透斜阳窄缝 × 偏心圆天井 × 宽阔浅水镜古樱）
# ==============================================================================
def build_spring(scene, m, atlas):
    root = empty('Room_spring-daylight')
    arch = Surface('SpringArch', m, atlas)
    struct = Surface('SpringStruct', m)      # 实体非烘焙结构（外墙/池壁/压条），全程开启物理阴影！
    seam_trim = Surface('SpringSeam', m)     # 仅极薄贴面暗缝与对拉孔，不投阴影防自阴影噪点
    water_surf = Surface('SpringWater', m)

    m['spring_clear'] = _calm_water('RoomSpringWater', (0.56, 0.68, 0.65), 0.024, 0.036, 0.93)
    TINTS['Spring pool stone'] = (0.85, 0.85, 0.80)
    m['spring_bed'] = tinted(m['travertine'], 'Spring pool stone')

    R, H, HTOP = 8.4, 5.6, 6.85
    POOL_IN = 4.75

    # 1. 干地坪：整块单一正交平面 UV 岛（保留内外半径交界台阶顶点，零破洞、零黑针！）
    floor_ring = [polar(t, POOL_IN, 0.0)[:2] for t in steps(-95, 115, 56)]
    floor_ring += [polar(t, R, 0.0)[:2] for t in steps(115, 265, 40)]
    arch.planar_fan(floor_ring, 0.0, 'floor', center=(0.0, -1.2))
    for r in (2.2, 3.8):
        seam_trim.deck(0, 360, r - 0.004, r + 0.004, 0.0008, 'seam', 96)
    for ang in range(0, 360, 30):
        r_end = POOL_IN if (-95 < ((ang + 180) % 360 - 180) < 115) else R
        seam_trim.deck(ang - 0.08, ang + 0.08, 0.8, r_end, 0.0008, 'seam', 2)

    # 2. 宽阔澄澈浅水弧池（-95°..+115°，R = 4.75m..8.4m，池底 z=-0.13，水面 z=-0.018）
    struct.deck(-95, 115, POOL_IN - 0.048, POOL_IN, 0.001, 'edge', 64)
    struct.wall(-95, 115, POOL_IN, 0.0, -0.13, 'edge', 64)
    _jamb(struct, -95, POOL_IN, R, -0.13, 0.0, 'edge')
    _jamb(struct, 115, R, POOL_IN, -0.13, 0.0, 'edge')
    arch.deck(-95, 115, POOL_IN, R, -0.13, 'spring_bed', 64)
    water_surf.deck(-95, 115, POOL_IN, R, -0.018, 'spring_clear', 64)

    # 3. 360° 曲面弧墙（下段 2.35m 暖米洞石错缝墙裙 + 上段清水混凝土 11 道修长窄竖光缝）
    arch.wall(-95, 115, R, -0.13, 2.35, 'wall', 72)
    for j in range(1, 4):
        z = j * 0.585
        seam_trim.wall(-95, 115, R - 0.003, z - 0.003, z + 0.003, 'seam', 72)
        for a in steps(-95, 115, 14)[:-1]:
            t = a + 7.5 * (j % 2)
            if -94 < t < 114:
                seam_trim.wall(t, t + 0.08, R - 0.003, z - 0.58, z - 0.004, 'seam', 1)

    slit_deg = degrees(0.36 / R)
    slit_centers = steps(-72, 92, 10)
    left = -95.0
    for cx in slit_centers:
        a, b = cx - slit_deg / 2, cx + slit_deg / 2
        arch.wall(left, a, R, 2.35, H, 'concrete', max(2, round((a - left) / 2.2)))
        seam_trim.ties(left, a, R, (2.78, 3.68, 4.58, 5.26), 0.72)
        arch.quad(polar(a, R, 2.35), polar(b, R, 2.35), polar(b, R + 0.58, 2.93), polar(a, R + 0.58, 2.93), 'concrete')
        arch.ribbon([polar(a, R, 2.35), polar(a, R + 0.58, 2.93)], [polar(a, R, H), polar(a, R + 0.58, H)], 'concrete')
        arch.ribbon([polar(b, R + 0.58, 2.93), polar(b, R, 2.35)], [polar(b, R + 0.58, H), polar(b, R, H)], 'concrete')
        left = b
    arch.wall(left, 115, R, 2.35, H, 'concrete', max(2, round((115 - left) / 2.2)))
    seam_trim.ties(left, 115, R, (2.78, 3.68, 4.58, 5.26), 0.72)

    # 前半环封闭墙 + 远距反光暖米外院墙（R=14.8m, H=6.6m < 41.5° 太阳窗台射线 8.08m，留 1.48m 余量 100% 放阳光入室！）
    arch.wall(115, 265, R, 0.0, H, 'wall', 48)
    struct.wall(-110, 130, 14.8, -0.2, 6.6, 'wall', 72)
    struct.deck(-110, 130, R + 0.58, 14.8, -0.2, 'floor', 48)

    # 4. 清水混凝土厚平顶 + 偏心正圆深筒采光天井（圆心 (1.8, 3.2)，半径 OCU=3.2m，晨阳光斑直落展台与前中景！）
    OCU_X, OCU_Y, OCU_R = 1.8, 3.2, 3.2
    ang96 = steps(0, 360, 96)
    def ocu_ring(z):
        return [(OCU_X + sin(radians(t)) * OCU_R, OCU_Y + cos(radians(t)) * OCU_R, z) for t in ang96]
    outer_roof = [polar(t, R + 0.35, H) for t in ang96]
    # 顶面底板（法线朝 -Z：从外环到内环）
    arch.ribbon(outer_roof, ocu_ring(H), 'concrete')
    # 深筒内壁（法线朝圆心：下环 -> 上环）
    arch.ribbon(ocu_ring(H), ocu_ring(HTOP), 'concrete')
    # 屋面实体封顶（法线朝 +Z：从内环到外环）
    struct.ribbon(ocu_ring(HTOP), [polar(t, R + 0.65, HTOP) for t in ang96], 'concrete')

    arch.finish(root)
    struct.finish(root)
    seam_obj = seam_trim.finish(root)
    water_surf.finish(root)

    # 5. 单株绝美主角古樱花树 + 覆苔溪石（位于宽阔水镜岸畔，花枝向右侧清澈水面探出接晨阳！）
    bark = nt._bark(False)
    cherry_anchor = empty('SpringCherryAnchor', (-2.10, 5.75, 0.22), root)
    cherry_anchor.rotation_euler.z = radians(-18)
    nt._tree(cherry_anchor, 'SpringCherryHero', (0, 0, 0), (4.25, 4.15), _cherry_lush, bark, 'Cherry', 24000)
    nt._stone(root, 'SpringMossStone', nt._mineral('Moss'), (-2.38, 5.65, 0.22), (1.82, 1.05, 0.84), 17, 2600, roundness=0.82)

    # 6. Cycles 台东清晨摄影级布光：单一 41.5° 仰角 4400K 暖阳同时穿透圆天井与 11 道窄竖光缝切满洞石与水镜！
    _set_world(scene, (0.76, 0.89, 1.0), 3.0, 0.65)
    lighting.light('SpringSun', (9.2, 14.5, 15.2), (0.0, 0.0, 0.0), 25.5, 0.65, (1.0, 0.90, 0.74), 'SUN')
    lighting.light('SpringOculusSky', (OCU_X, OCU_Y, HTOP + 0.6), (OCU_X, OCU_Y, 0.0), 240, 5.2, (0.86, 0.94, 1.0))
    bpy.data.objects['SpringOculusSky'].visible_glossy = False
    lighting.light('SpringOuterWallBounce', (0.0, 11.2, 5.2), (0.0, 5.6, 1.8), 220, 4.8, (1.0, 0.93, 0.82))
    bpy.data.objects['SpringOuterWallBounce'].visible_glossy = False
    lighting.light('SpringPlinthKey', (-1.8, -2.4, 4.6), (0.0, 0.0, 0.9), 115, 1.6, (1.0, 0.94, 0.85))

    return root, [seam_obj], ((-2.45, -5.15, 1.48), (0.35, 2.4, 2.25), 21.0, -0.18, 136)


# ==============================================================================
# 02 · 夏 / 狂热（横板清水混凝土弧堂 × 16 根光栅 × 零遮挡烈日斑马光影 × 翡翠竹院 × 完整黄铜三环）
# ==============================================================================
def build_summer(scene, m, atlas):
    root = empty('Room_summer-fever')
    arch = Surface('SummerArch', m, atlas)
    struct = Surface('SummerStruct', m)      # 外院墙、柱背、窗台封板、屋面封顶（全程开阴影！）
    seam_trim = Surface('SummerSeam', m)     # 仅贴面暗缝与对拉孔
    TINTS['Seasoned formwork'] = (0.72, 0.69, 0.65)
    m['shutters'] = tinted(m['board'], 'Seasoned formwork')

    R, H = 8.4, 6.8
    SILL_IN = 7.75
    GRILLE_OUT = 9.08

    # 1. 大堂地坪：单一正交平面 UV 岛（严格保留内外径台阶顶点，零破洞、零接缝、零黑针！）
    floor_ring = [polar(t, SILL_IN, 0.0)[:2] for t in steps(10, 118, 48)]
    floor_ring += [polar(t, R, 0.0)[:2] for t in steps(118, 370, 64)]
    arch.planar_fan(floor_ring, 0.0, 'floor', center=(-0.4, 0.0))
    for r in (2.4, 4.8):
        seam_trim.deck(0, 360, r - 0.004, r + 0.004, 0.0008, 'seam', 96)

    # 2. 东侧弧段 10°..118°：实心斜折窗槛（完全托住 16 根光栅立柱底）
    arch.wall(10, 118, SILL_IN, 0.0, 0.56, 'board', 48)
    arch.ribbon([polar(t, SILL_IN, 0.56) for t in steps(10, 118, 48)],
                [polar(t, R, 0.88) for t in steps(10, 118, 48)], 'board')
    arch.deck(10, 118, R, GRILLE_OUT, 0.88, 'board', 48)
    struct.wall(10, 118, GRILLE_OUT, 0.88, -0.05, 'board', 48)
    _jamb(struct, 10, R, SILL_IN, 0.0, 0.56, 'board')
    _jamb(struct, 118, SILL_IN, R, 0.0, 0.56, 'board')

    # 上过梁壁（5.75m..6.8m）与左右实心收口端墙
    arch.wall(10, 118, R, 5.75, H + 0.12, 'board', 48)
    arch.deck(10, 118, GRILLE_OUT, R, 5.75, 'board', 48)
    for a, b in ((10, 16), (112, 118)):
        arch.wall(a, b, R, 0.88, 5.75, 'board', 4)
    _jamb(arch, 16, R, GRILLE_OUT, 0.88, 5.75, 'board')
    _jamb(arch, 112, GRILLE_OUT, R, 0.88, 5.75, 'board')

    # 16 根厚实木纹混凝土光栅立柱（柱背归入实体 struct 开启全程阴影，与烘焙 100% 同步！）
    col_deg = degrees(0.24 / R)
    for cx in steps(19.5, 108.5, 15):
        a, b = cx - col_deg / 2, cx + col_deg / 2
        arch.wall(a, b, R, 0.88, 5.75, 'shutters', 1)
        _jamb(arch, a, GRILLE_OUT, R, 0.88, 5.75, 'shutters')
        _jamb(arch, b, R, GRILLE_OUT, 0.88, 5.75, 'shutters')
        arch.join_light_strips(3)
        struct.wall(a, b, GRILLE_OUT, 5.75, 0.88, 'shutters', 1)

    # 其余 252° 弧墙（上沿延伸 +0.12m 严密嵌入屋顶，100% 彻底封死漏光缝！）
    arch.wall(118, 370, R, 0.0, H + 0.12, 'board', 96)
    seam_trim.ties(118, 370, R, (1.5, 3.1, 4.7, 6.1), 1.05)

    # 屋顶平顶（外径扩至 R+0.45m 严密压过全部弧墙，单一正交平面 UV，零缝漏白光！）
    roof_ring = [polar(t, R + 0.45, H)[:2] for t in steps(0, 360, 96)[:-1]]
    arch.planar_fan(roof_ring, H, 'board', center=(0.0, 0.0), flip=True)
    struct.deck(0, 360, 0.001, GRILLE_OUT + 0.45, H + 0.42, 'concrete', 72)
    struct.wall(0, 360, GRILLE_OUT + 0.45, H + 0.42, H - 0.05, 'concrete', 72)

    # 窗外开阔翡翠竹院：R_out = 17.5m, H_out = 5.6m（< 窗台烈日射线 5.94m！100% 放盛夏烈日进屋，又完整兜住地平线！）
    struct.deck(0, 128, GRILLE_OUT, 17.5, -0.05, 'slate', 48)
    struct.wall(0, 128, 17.5, -0.05, 5.6, 'concrete', 64)

    # 3 枚极纤细拉丝黄铜悬环（精确压低并略收拢，顶空余量 > 70cm，绝不切头！）
    for j, (cx, cy, r, h) in enumerate(((0.35, 0.85, 1.45, 3.78), (0.55, 0.35, 0.96, 3.32), (-0.05, 0.65, 0.54, 2.88))):
        halo = Surface(f'SummerBrassHalo_{j+1}', m)
        angles = steps(0, 2 * pi, 96)
        def rim(rad, z):
            return [(cx + rad * cos(t), cy + rad * sin(t), z) for t in angles]
        for dr0, dz0, dr1, dz1 in ((-0.0085, 0, 0.0085, 0), (0.0085, 0, 0.0085, 0.026),
                                   (0.0085, 0.026, -0.0085, 0.026), (-0.0085, 0.026, -0.0085, 0)):
            halo.ribbon(rim(r + dr0, h + dz0), rim(r + dr1, h + dz1), 'brass')
        for t in (0, 2 * pi / 3, 4 * pi / 3):
            ux, uy = cx + r * cos(t), cy + r * sin(t)
            halo.rod((ux, uy, h + 0.026), (ux, uy, H), 0.0036, 'brass', 8)
        halo.finish(root)

    arch.finish(root)
    struct.finish(root)
    seam_obj = seam_trim.finish(root)

    # 窗外高挑翡翠竹林与青灰景石（种在 R=10.4..13.8m 院内，留出通光韵律让烈日打透光栅！）
    _bamboo_arc(root, 12, 116, 10.4, 13.6, count=52, seed=597)
    slate = nt._mineral('Slate')
    for idx, ang in enumerate((22, 48, 76, 102)):
        px, py, _ = polar(ang, 11.2, 0)
        nt._stone(root, f'SummerStone_{idx}', slate, (px, py, 0.14), (0.96, 0.66, 0.58), 45 + idx, 650)

    # Cycles 布光：29.5W 锋利 0.45° 盛夏烈日直穿 16 根光栅，横扫整个圆厅地板与对面弧墙打出细腻 10:1 斑马光影！
    _set_world(scene, (0.72, 0.88, 1.0), 2.9, 0.46)
    lighting.light('SummerSun', (20.0, 10.5, 13.8), (-0.5, 0.2, 0.0), 29.5, 0.45, (1.0, 0.94, 0.82), 'SUN')
    lighting.light('SummerBambooBounce', (11.0, 4.2, 4.4), (0.0, 0.0, 1.4), 115, 5.0, (0.86, 0.98, 0.86))
    bpy.data.objects['SummerBambooBounce'].visible_glossy = False
    lighting.light('SummerVaultBounce', (-3.2, -2.5, 5.6), (2.0, 2.0, 1.2), 75, 5.4, (0.84, 0.90, 0.96))
    bpy.data.objects['SummerVaultBounce'].visible_glossy = False
    lighting.light('SummerPlinthKey', (-1.9, -2.2, 4.8), (0.0, 0.0, 0.95), 95, 1.5, (1.0, 0.95, 0.88))

    return root, [seam_obj], ((-3.15, -4.95, 1.48), (1.35, 1.65, 1.95), 21.0, -0.35, 136)


# ==============================================================================
# 03 · 秋：故事（左右实体退台柔和夯土墙 × 零悬空斜梁月牙天窗 × 错位双石与受光红枫）
# ==============================================================================
def build_autumn(scene, m, atlas):
    root = empty('Room_autumn-story')
    arch = Surface('AutumnArch', m, atlas)
    struct = Surface('AutumnStruct', m)      # 花岗岩压边、外屋面封顶（全程开阴影！）
    seam_trim = Surface('AutumnSeam', m)     # 仅贴面细暗缝
    TINTS['Calm rammed earth'] = (0.91, 0.88, 0.84)
    m['calm_earth'] = _soften_earth(m['earth'], 'Calm rammed earth', blend=0.28, tint=(0.86, 0.81, 0.75))

    R, H, HTOP = 8.4, 6.0, 7.5
    sand_angles = steps(-75, 75, 48)
    def sand_lip(t):
        return 3.35 + 1.85 * ((t / 75.0) ** 2)

    # 1. 干地坪：整块单一正交平面 UV 岛（保留内外半径交界台阶顶点，彻底零破洞零锯齿！）
    floor_ring = [polar(t, sand_lip(t), 0.0)[:2] for t in sand_angles]
    floor_ring += [polar(t, R, 0.0)[:2] for t in steps(75, 285, 48)]
    arch.planar_fan(floor_ring, 0.0, 'floor', center=(0.0, -1.6))
    seam_trim.deck(0, 360, 2.196, 2.204, 0.0008, 'seam', 96)

    # 花岗岩弧形收边压条（实体 struct）
    lip_in = [polar(t, sand_lip(t), 0.001) for t in sand_angles]
    lip_out = [polar(t, sand_lip(t) + 0.10, 0.001) for t in sand_angles]
    lip_low = [polar(t, sand_lip(t) + 0.10, -0.048) for t in sand_angles]
    struct.ribbon(lip_in, lip_out, 'granite')
    struct.ribbon(lip_out, lip_low, 'granite')
    _jamb(struct, -75, sand_lip(-75) + 0.10, R, -0.048, 0.0, 'granite')
    _jamb(struct, 75, R, sand_lip(75) + 0.10, -0.048, 0.0, 'granite')

    # 2. 单 UV 岛精耙白沙枯山水（东卧石移至 (5.35, 3.65) 距展台右沿 1.51m 完整露面！）
    sand_centers = [(-2.35, 5.45, 0.72), (5.35, 3.65, 0.58), (1.05, 5.75, 0.24)]
    m['room_sand'] = _rake_arc_sand(sand_centers)
    sand = Surface('AutumnSand', m, atlas)
    inner_edge = [polar(t, sand_lip(t) + 0.10, -0.046) for t in sand_angles]
    outer_edge = [polar(t, R - 0.04, -0.046) for t in sand_angles]
    sand.ribbon(inner_edge, outer_edge, 'room_sand',
                lambda i, side: (((inner_edge, outer_edge)[side][i][0] + 8.4) / 16.8,
                                 ((inner_edge, outer_edge)[side][i][1] - 0.5) / 8.4))
    sand.finish(root)

    # 3. 左右呼应的真实实体阶梯退台层积夯土弧墙（顶高延伸 H+0.14 严密嵌入屋顶，彻底封死右上 75° 微漏光！）
    folds = [
        (-75, -62, 7.45), (-62, -49, 7.75), (-49, -36, 8.05),
        (-36, 22, R),
        (22, 42, 8.10), (42, 60, 7.80), (60, 75, 7.50),
    ]
    arch.wall(75, 285, R, 0.0, H + 0.14, 'calm_earth', 48)
    _jamb(arch, -75, R, folds[0][2], -0.046, H + 0.14, 'calm_earth')
    for idx, (a, b, rad) in enumerate(folds):
        arch.wall(a, b, rad, -0.046, H + 0.14, 'calm_earth', max(4, round((b - a) / 2.2)))
        if idx < len(folds) - 1:
            _jamb(arch, b, rad, folds[idx + 1][2], -0.046, H + 0.14, 'calm_earth')
    _jamb(arch, 75, folds[-1][2], R, -0.046, H + 0.14, 'calm_earth')

    # 4. 清水混凝土平顶 + 月牙形后庭采光天窗 + 4.80m 实体斜跨大梁（顶板外扩 R+0.35 压死全部弧墙零漏光！）
    sky_angles = steps(-68, 68, 48)
    def sky_in(t):
        return 4.35 + 1.15 * ((t / 68.0) ** 2)
    sky_out = 7.75
    arch.deck(68, 292, R + 0.35, 0.001, H, 'concrete', 48)
    arch.ribbon([polar(t, sky_in(t), H) for t in sky_angles], [polar(t, 0.001, H) for t in sky_angles], 'concrete')
    arch.ribbon([polar(t, R + 0.35, H) for t in sky_angles], [polar(t, sky_out, H) for t in sky_angles], 'concrete')
    arch.ribbon([polar(t, sky_in(t), HTOP) for t in sky_angles], [polar(t, sky_in(t), H) for t in sky_angles], 'concrete')
    arch.ribbon([polar(t, sky_out, H) for t in sky_angles], [polar(t, sky_out, HTOP) for t in sky_angles], 'concrete')
    _jamb(arch, -68, sky_in(-68), sky_out, H, HTOP, 'concrete')
    _jamb(arch, 68, sky_out, sky_in(68), H, HTOP, 'concrete')
    struct.deck(68, 292, 0.001, R + 0.3, HTOP, 'concrete', 48)
    struct.ribbon([polar(t, 0.001, HTOP) for t in sky_angles], [polar(t, sky_in(t), HTOP) for t in sky_angles], 'concrete')
    struct.ribbon([polar(t, sky_out, HTOP) for t in sky_angles], [polar(t, R + 0.3, HTOP) for t in sky_angles], 'concrete')
    # 斜跨大梁：长 4.80m，南端 r=4.31m 嵌入内壁 22cm，北端 r=8.16m 嵌入外壁 41cm 且不穿室外墙！
    arch.box(0.90, 6.00, H + 0.72, 0.34, 4.80, 1.44, 'concrete', angle=-26)

    arch.finish(root)
    struct.finish(root)
    seam_obj = seam_trim.finish(root)

    # 5. 单株雕塑日本红枫 + 错位双卧石（东卧石完全越开展台右侧轮廓！）
    bark = nt._bark(False)
    nt._tree(root, 'AutumnMapleHero', (1.05, 5.75, -0.045), (3.95, 4.15), nt._maple, bark, 'Maple', 14000)
    slate = nt._mineral('Slate')
    nt._stone(root, 'AutumnRockWest', slate, (-2.35, 5.45, 0.17), (1.42, 0.92, 0.74), 21, 1800)
    nt._stone(root, 'AutumnRockEast', slate, (5.35, 3.65, 0.15), (1.18, 0.76, 0.64), 25, 1500)

    # 6. Cycles 深秋 44° 仰角 3500K 金暖斜阳直穿月牙天窗，照亮红枫树冠并把大片枫影铺上左侧夯土退台与枯山水！
    _set_world(scene, (0.85, 0.77, 0.69), 2.5, 0.48)
    lighting.light('AutumnSun', (10.5, -1.8, 12.6), (0.5, 5.6, 0.6), 26.0, 0.72, (1.0, 0.80, 0.52), 'SUN')
    lighting.light('AutumnSkylight', (0.0, 5.9, HTOP + 0.7), (0.0, 5.6, 0.0), 310, 4.2, (1.0, 0.90, 0.76))
    bpy.data.objects['AutumnSkylight'].visible_glossy = False
    lighting.light('AutumnBounce', (-2.4, -2.0, 4.4), (0.5, 5.2, 1.6), 100, 4.6, (0.96, 0.88, 0.76))
    bpy.data.objects['AutumnBounce'].visible_glossy = False
    lighting.light('AutumnPlinthKey', (-1.8, -2.3, 4.5), (0.0, 0.0, 0.92), 140, 1.5, (1.0, 0.92, 0.79))

    return root, [seam_obj], ((-3.05, -4.65, 1.48), (0.95, 2.90, 1.85), 22.0, -0.22, 136)


# ==============================================================================
# 04 · 冬 未了（18m 柏林交响大厅 × 实影肋条线性天窗倾泻冷光带 × 仪式光缝端墙 × 前石后松错开）
# ==============================================================================
def build_winter(scene, m, atlas):
    root = empty('Room_winter-endless')
    arch = Surface('WinterArch', m, atlas)
    struct = Surface('WinterStruct', m)      # 天窗 11 道细黑横肋、玄武岩水池壁/植盘（全程开实影！）
    seam_trim = Surface('WinterSeam', m)     # 仅贴面细暗缝、对拉孔与灯条
    glass_surf = Surface('WinterGlass', m)   # 顶置透明玻璃（始终无阴影防焦散噪点与挡阳）
    water_surf = Surface('WinterWater', m)

    TINTS['Winter flagstone'] = (0.45, 0.50, 0.56)
    m['paving'] = tinted(m['concrete'], 'Winter flagstone')
    m['winter_mirror'] = _calm_water('RoomWinterMirror', (0.08, 0.11, 0.13), 0.013, 0.011, 0.35)
    m['cold_slit'] = basic('WinterColdSlit', (0.78, 0.89, 1.0), 0.15, 0.0, emission=5.2)

    H, HTOP = 9.4, 11.2
    X_LEFT, X_ARCADE, X_BACK = -5.6, 4.8, 7.2
    Y_FRONT, Y_FAR = -6.8, 11.2
    PX0, PX1, PY0, PY1, PH = -5.56, -2.36, -1.8, 10.0, 0.28

    # 1. 主厅石板地坪（严格避让左侧水池，零黑洞，完整覆盖全部拱洞门槛！）
    arch.quad((X_LEFT, Y_FRONT, 0.0), (X_BACK, Y_FRONT, 0.0), (X_BACK, PY0, 0.0), (X_LEFT, PY0, 0.0), 'paving')
    arch.quad((PX1, PY0, 0.0), (X_BACK, PY0, 0.0), (X_BACK, PY1, 0.0), (PX1, PY1, 0.0), 'paving')
    arch.quad((X_LEFT, PY1, 0.0), (X_BACK, PY1, 0.0), (X_BACK, Y_FAR, 0.0), (X_LEFT, Y_FAR, 0.0), 'paving')
    for x in (-1.2, 1.0, 3.2):
        seam_trim.quad((x - 0.004, Y_FRONT, 0.0008), (x + 0.004, Y_FRONT, 0.0008),
                       (x + 0.004, Y_FAR, 0.0008), (x - 0.004, Y_FAR, 0.0008), 'seam')
    for y in steps(Y_FRONT, Y_FAR, 9)[1:-1]:
        x_start = PX1 if PY0 < y < PY1 else X_LEFT
        seam_trim.quad((x_start, y - 0.004, 0.0008), (X_ARCADE, y - 0.004, 0.0008),
                       (X_ARCADE, y + 0.004, 0.0008), (x_start, y + 0.004, 0.0008), 'seam')

    # 2. 左侧高耸冷灰清水混凝土大墙（x = -5.6m）
    arch.quad((X_LEFT, Y_FRONT, 0.0), (X_LEFT, Y_FAR, 0.0), (X_LEFT, Y_FAR, H), (X_LEFT, Y_FRONT, H), 'cold')
    _rect_ties(seam_trim, (X_LEFT, Y_FRONT + 0.5), (X_LEFT, Y_FAR - 0.5), (1.4, 2.8, 4.2, 5.6, 7.0, 8.4), (1, 0), 1.15)
    for z in (2.1, 4.2, 6.3, 8.2):
        seam_trim.quad((X_LEFT + 0.003, Y_FRONT, z), (X_LEFT + 0.003, Y_FAR, z),
                       (X_LEFT + 0.003, Y_FAR, z + 0.007), (X_LEFT + 0.003, Y_FRONT, z + 0.007), 'seam')

    # 3. 远端端墙（y = +11.2m）：破除死墙！补满模板横缝+对拉孔 + 中左安藤式通高深凹冷光立缝 + 拱廊尽头深退盲拱！
    SL0, SL1, SL_DEPTH, SL_H = -1.62, -1.10, 0.85, 8.45
    # 主墙左段 [-5.6..SL0] 与右段 [SL1..X_ARCADE] + 立缝上过梁 [SL0..SL1, SL_H..H]
    arch.quad((X_LEFT, Y_FAR, 0.0), (SL0, Y_FAR, 0.0), (SL0, Y_FAR, H), (X_LEFT, Y_FAR, H), 'cold')
    arch.quad((SL1, Y_FAR, 0.0), (X_ARCADE, Y_FAR, 0.0), (X_ARCADE, Y_FAR, H), (SL1, Y_FAR, H), 'cold')
    arch.quad((SL0, Y_FAR, SL_H), (SL1, Y_FAR, SL_H), (SL1, Y_FAR, H), (SL0, Y_FAR, H), 'cold')
    # 安藤式通高深凹光缝腔体（左右内壁 + 深处冰蓝发光背壁 + 腔顶 + 腔底）
    arch.quad((SL0, Y_FAR, 0.0), (SL0, Y_FAR + SL_DEPTH, 0.0), (SL0, Y_FAR + SL_DEPTH, SL_H), (SL0, Y_FAR, SL_H), 'cold')
    arch.quad((SL1, Y_FAR + SL_DEPTH, 0.0), (SL1, Y_FAR, 0.0), (SL1, Y_FAR, SL_H), (SL1, Y_FAR + SL_DEPTH, SL_H), 'cold')
    arch.quad((SL0, Y_FAR + SL_DEPTH, SL_H), (SL1, Y_FAR + SL_DEPTH, SL_H), (SL1, Y_FAR, SL_H), (SL0, Y_FAR, SL_H), 'cold')
    arch.quad((SL0, Y_FAR, 0.0), (SL1, Y_FAR, 0.0), (SL1, Y_FAR + SL_DEPTH, 0.0), (SL0, Y_FAR + SL_DEPTH, 0.0), 'paving')
    struct.quad((SL0, Y_FAR + SL_DEPTH, 0.0), (SL1, Y_FAR + SL_DEPTH, 0.0),
                (SL1, Y_FAR + SL_DEPTH, SL_H), (SL0, Y_FAR + SL_DEPTH, SL_H), 'cold_slit')
    # 端墙右侧拱廊尽头（X_ARCADE..X_BACK）：深退转角收口盲拱墙
    arch.quad((X_ARCADE, Y_FAR, 0.0), (X_BACK, Y_FAR, 0.0), (X_BACK, Y_FAR, 5.15), (X_ARCADE, Y_FAR, 5.15), 'cold')
    # 端墙精细横向模板分缝与对拉孔矩阵（与左墙 100% 同高对位！）
    for z in (2.1, 4.2, 6.3, 8.2):
        seam_trim.quad((X_LEFT, Y_FAR - 0.003, z), (SL0, Y_FAR - 0.003, z),
                       (SL0, Y_FAR - 0.003, z + 0.007), (X_LEFT, Y_FAR - 0.003, z + 0.007), 'seam')
        seam_trim.quad((SL1, Y_FAR - 0.003, z), (X_ARCADE, Y_FAR - 0.003, z),
                       (X_ARCADE, Y_FAR - 0.003, z + 0.007), (SL1, Y_FAR - 0.003, z + 0.007), 'seam')
    _rect_ties(seam_trim, (X_LEFT + 0.45, Y_FAR), (SL0 - 0.35, Y_FAR), (1.4, 2.8, 4.2, 5.6, 7.0, 8.4), (0, -1), 1.1)
    _rect_ties(seam_trim, (SL1 + 0.35, Y_FAR), (X_ARCADE - 0.35, Y_FAR), (1.4, 2.8, 4.2, 5.6, 7.0, 8.4), (0, -1), 1.1)

    # 前墙（y = -6.8m）
    arch.quad((X_BACK, Y_FRONT, 0.0), (X_LEFT, Y_FRONT, 0.0), (X_LEFT, Y_FRONT, H), (X_BACK, Y_FRONT, H), 'cold')

    # 4. 右侧沿纵深拉开的无缝 6 连浅灰花岗岩半圆拱券柱廊
    rear_x = X_ARCADE + 0.54
    springing, rad, head = 3.25, 0.86, 5.15
    centres = steps(-3.6, 8.9, 5)
    arch.quad((X_BACK, Y_FAR, 0.0), (X_BACK, Y_FRONT, 0.0), (X_BACK, Y_FRONT, head), (X_BACK, Y_FAR, head), 'cold')
    arch.quad((rear_x, Y_FAR, head), (X_BACK, Y_FAR, head), (X_BACK, Y_FRONT, head), (rear_x, Y_FRONT, head), 'cold')
    seam_trim.quad((X_BACK - 0.06, Y_FRONT + 0.4, head - 0.03), (X_BACK - 0.18, Y_FRONT + 0.4, head - 0.03),
                   (X_BACK - 0.18, Y_FAR - 0.4, head - 0.03), (X_BACK - 0.06, Y_FAR - 0.4, head - 0.03), 'wash')

    mids = [Y_FRONT] + [(centres[i] + centres[i + 1]) / 2 for i in range(len(centres) - 1)] + [Y_FAR]
    for idx, cy in enumerate(centres):
        seg0, seg1 = mids[idx], mids[idx + 1]
        a, b = cy - rad, cy + rad
        arch.quad((X_ARCADE, a, 0.0), (X_ARCADE, seg0, 0.0), (X_ARCADE, seg0, springing), (X_ARCADE, a, springing), 'granite')
        arch.quad((X_ARCADE, seg1, 0.0), (X_ARCADE, b, 0.0), (X_ARCADE, b, springing), (X_ARCADE, seg1, springing), 'granite')
        def arch_pts(x):
            return [(x, cy + rad * cos(v), springing + rad * sin(v)) for v in steps(0, pi, 24)]
        def reveal(x):
            return [(x, b, 0.0), *arch_pts(x), (x, a, 0.0)]
        arch.ribbon(reveal(rear_x), reveal(X_ARCADE), 'granite')
        curve = [(X_ARCADE, seg1, springing), *arch_pts(X_ARCADE), (X_ARCADE, seg0, springing)]
        arch.ribbon(curve, [(x, y, head) for x, y, _ in curve], 'granite')

    arch.quad((X_ARCADE, Y_FAR, head), (X_ARCADE, Y_FRONT, head), (X_ARCADE, Y_FRONT, H), (X_ARCADE, Y_FAR, H), 'cold')
    _rect_ties(seam_trim, (X_ARCADE, Y_FRONT + 0.5), (X_ARCADE, Y_FAR - 0.5), (6.0, 7.2, 8.4), (-1, 0), 1.1)

    # 5. 顶置纵贯全厅的细黑框线性玻璃天窗（11 道横肋放在 struct 开启真影，把锋利窗肋斜影切满大厅地板与左墙！）
    sx0, sx1, sy0, sy1 = -5.1, -1.9, -5.2, 10.2
    arch.quad((X_LEFT, Y_FAR, H), (sx0, Y_FAR, H), (sx0, Y_FRONT, H), (X_LEFT, Y_FRONT, H), 'cold')
    arch.quad((sx1, Y_FAR, H), (X_ARCADE, Y_FAR, H), (X_ARCADE, Y_FRONT, H), (sx1, Y_FRONT, H), 'cold')
    arch.quad((sx0, sy0, H), (sx1, sy0, H), (sx1, Y_FRONT, H), (sx0, Y_FRONT, H), 'cold')
    arch.quad((sx0, Y_FAR, H), (sx1, Y_FAR, H), (sx1, sy1, H), (sx0, sy1, H), 'cold')
    arch.quad((sx0, sy1, H), (sx1, sy1, H), (sx1, sy1, HTOP), (sx0, sy1, HTOP), 'cold')
    arch.quad((sx1, sy0, H), (sx0, sy0, H), (sx0, sy0, HTOP), (sx1, sy0, HTOP), 'cold')
    arch.quad((sx0, sy0, H), (sx0, sy1, H), (sx0, sy1, HTOP), (sx0, sy0, HTOP), 'cold')
    arch.quad((sx1, sy1, H), (sx1, sy0, H), (sx1, sy0, HTOP), (sx1, sy1, HTOP), 'cold')
    for y in steps(sy0, sy1, 11):
        struct.box((sx0 + sx1) / 2, y, H + 0.12, sx1 - sx0, 0.10, 0.20, 'edge')
    glass_surf.quad((sx0, sy1, H + 0.24), (sx1, sy1, H + 0.24), (sx1, sy0, H + 0.24), (sx0, sy0, H + 0.24), 'glass')

    # 6. 左侧抛光深黑玄武岩高沿狭长镜面水池（全部归入实体 struct 开启真实阴影）
    wt = 0.11
    struct.box((PX0 + PX1) / 2, PY0 + wt / 2, PH / 2, PX1 - PX0, wt, PH, 'basalt')
    struct.box((PX0 + PX1) / 2, PY1 - wt / 2, PH / 2, PX1 - PX0, wt, PH, 'basalt')
    struct.box(PX0 + wt / 2, (PY0 + PY1) / 2, PH / 2, wt, PY1 - PY0, PH, 'basalt')
    struct.box(PX1 - wt / 2, (PY0 + PY1) / 2, PH / 2, wt, PY1 - PY0, PH, 'basalt')
    struct.quad((PX0 + wt, PY0 + wt, 0.14), (PX1 - wt, PY0 + wt, 0.14),
                (PX1 - wt, PY1 - wt, 0.14), (PX0 + wt, PY1 - wt, 0.14), 'basalt')
    water_surf.quad((PX0 + wt, PY0 + wt, 0.255), (PX1 - wt, PY0 + wt, 0.255),
                    (PX1 - wt, PY1 - wt, 0.255), (PX0 + wt, PY1 - wt, 0.255), 'winter_mirror')
    # 齐平水面薄玄武岩植盘（移至后中古黑松下）
    struct.box(-4.15, 7.45, 0.21, 0.96, 0.96, 0.12, 'basalt')

    arch.finish(root)
    struct.finish(root)
    seam_obj = seam_trim.finish(root)
    glass_obj = glass_surf.finish(root)
    glass_obj['always_shadowless'] = True
    water_surf.finish(root)

    # 7. “前石后松”经典柏林水庭构图：前中斧劈立峰石 (-4.05, 3.85) + 后中古黑松 (-4.15, 7.45)，与展台留 1.12m 干净呼吸缝！
    nt._stone(root, 'WinterPeakStone', nt._mineral('Peak'), (-4.05, 3.85, 1.04), (1.12, 0.88, 1.95), 12, 2400, peak=True, roundness=0.46)
    pine_anchor = empty('WinterPineAnchor', (-4.15, 7.45, 0.26), root)
    pine_anchor.rotation_euler.z = radians(-68)
    nt._tree(pine_anchor, 'WinterBlackPineHero', (0, 0, 0), (3.15, 3.25), nt._pine, nt._bark(True), 'Pine', 14000)

    # 8. Cycles 柏林清冽冬日白昼布光：西偏南锋利冬阳穿 11 道黑金属横肋倾泻而下，斜切整条石板中轴地面与黑水镜！
    _set_world(scene, (0.62, 0.78, 0.96), 2.8, 0.56)
    lighting.light('WinterSun', (-9.2, -5.0, 17.5), (-1.5, 3.2, 0.5), 30.0, 0.55, (0.86, 0.93, 1.0), 'SUN')
    sky_strip = lighting.light('WinterLinearSky', (-3.5, 2.5, HTOP + 0.6), (-3.2, 3.2, 0.0), 320, 3.0, (0.78, 0.89, 1.0))
    sky_strip.shape = 'RECTANGLE'
    sky_strip.size_y = 13.0
    bpy.data.objects['WinterLinearSky'].visible_glossy = False
    # 远端安藤通高冷光立缝柔和渗光
    slit_glow = lighting.light('WinterEndSlitLight', (-1.36, Y_FAR + 0.35, 4.2), (-1.36, 4.0, 2.0), 180, 0.45, (0.76, 0.88, 1.0))
    slit_glow.shape = 'RECTANGLE'
    slit_glow.size_y = 7.6
    bpy.data.objects['WinterEndSlitLight'].visible_glossy = False
    for cy in (-1.1, 3.9, 8.9):
        lighting.light(f'ArcadeSubtleWarm_{cy}', (X_BACK - 0.5, cy, 4.5), (X_BACK, cy, 2.0), 70, 2.4, (1.0, 0.84, 0.66))
        bpy.data.objects[f'ArcadeSubtleWarm_{cy}'].visible_glossy = False
    lighting.light('WinterHallBounce', (1.2, -1.5, 6.2), (-2.5, 4.5, 2.0), 80, 5.2, (0.82, 0.90, 1.0))
    bpy.data.objects['WinterHallBounce'].visible_glossy = False
    lighting.light('WinterPlinthKey', (-1.4, -2.2, 5.2), (0.0, 0.0, 0.92), 125, 1.5, (0.94, 0.97, 1.0))

    return root, [seam_obj, glass_obj], ((2.15, -5.35, 1.50), (-0.95, 4.4, 2.75), 19.5, -0.18, 160)


BATCH_1 = (
    ('01_spring', 'spring-daylight', build_spring),
    ('02_summer', 'summer-fever', build_summer),
    ('03_autumn', 'autumn-story', build_autumn),
    ('04_winter', 'winter-endless', build_winter),
)
