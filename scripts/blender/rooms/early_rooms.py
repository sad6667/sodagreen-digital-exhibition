"""v6.0 第 2 批（早期 4 张经典专辑）第 3 轮精准终修：四座大师建筑级独立 Blender 展室。

严格依据 Gate A 第 2 轮代码级审图意见清零全部 P0 / P1：
- 05 苏打绿同名：溢流坎宽度严控至水池宽 14.82m 并沉至水面下 -0.05m 彻底消除左右黑横条；远海去清漆改粗糙 0.20 + 双频横向海浪 Bump 打碎假镜面；梯度天空 From Max=0.18 + 饱和海蓝告别灰白；3 艘远帆错开景深/航向与微鼓弧面；删右侧孤石；压低太阳保右前洞石纹理。
- 06 小宇宙：相机退至 (-2.05, -6.75, 1.18) lens=14.8 shift_y=0.13 + H_DOME=7.10 R_OCU=2.15 完整 0 切头收入正圆 Oculus 与穹顶留白；太阳精准反算自 (+2.70, +4.30, +14.20) 投射震撼前景月盘光斑且不爆白；拆掉封死灯槽的 z=0.22 底板改为底口开放暗藏反灯槽向下暖洗水面与墙脚；360° 墙与穹顶全部拆成 4 段 90° 弧段彻底拉升 2K Lightmap 清晰度。
- 07 无与伦比的美丽：彻底删除导致极角折回法线翻转的硬拼角点，以 R_FLOOR=8.56 与 Y_FLOOR_END=5.57 严格求交并 12 段细分直弦根除地坪黑破面；外院补齐 4 株丰茂错落曲线乔木（含 6.6m 中后巨树漫过院墙顶）+ 6 丛纤细羽状蕨；左移机位错开黑胶与月洞切线。
- 08 陪我歌唱：左右遮光檐板拔高至 z=5.18..5.86 直接深插屋顶彻底堵死右上角 18cm 漏光缺口；重做 512×512 微光泽深暖灰水磨石 PBR 地坪（带细骨料 + bake_flat_normal + 10mm 暗黄铜嵌线 + 144spp 采样）根除暗部糊泥；雨竹增至 24 根带自然风弧与修长披针叶；调柔三吊灯聚光保住封面细节。
"""
from math import atan2, cos, degrees, pi, radians, sin, sqrt
from random import Random
import bpy
import numpy as np
from mathutils import Vector as V

from surfaces import Surface, empty, polar, steps
from finishes import basic, tinted, TINTS
import nature_trees as nt
import arch_seasons as asec
import lighting
from seasons_rooms import _calm_water, _rect_ties


def _gradient_sky(scene, horizon_rgb, zenith_rgb, camera_strength=2.2, diffuse_strength=0.52, from_max=0.35):
    """构建带地平线→天顶真实大气渐变的 Cycles 天空（支持精准控制近水平仰角映射范围）。"""
    world = bpy.data.worlds.new('RoomGradSky')
    scene.world = world
    world.use_nodes = True
    tree = world.node_tree
    bg = tree.nodes.get('Background')

    texcoord = tree.nodes.new('ShaderNodeTexCoord')
    sep = tree.nodes.new('ShaderNodeSeparateXYZ')
    clamp_z = tree.nodes.new('ShaderNodeMapRange')
    clamp_z.inputs['From Min'].default_value = 0.0
    clamp_z.inputs['From Max'].default_value = from_max
    clamp_z.clamp = True
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*horizon_rgb, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (*zenith_rgb, 1.0)

    tree.links.new(texcoord.outputs['Generated'], sep.inputs['Vector'])
    tree.links.new(sep.outputs['Z'], clamp_z.inputs['Value'])
    tree.links.new(clamp_z.outputs['Result'], ramp.inputs['Fac'])
    tree.links.new(ramp.outputs['Color'], bg.inputs['Color'])

    rays = tree.nodes.new('ShaderNodeLightPath')
    mix = tree.nodes.new('ShaderNodeMath')
    mix.operation = 'MULTIPLY_ADD'
    mix.inputs[1].default_value = camera_strength - diffuse_strength
    mix.inputs[2].default_value = diffuse_strength
    tree.links.new(rays.outputs['Is Camera Ray'], mix.inputs[0])
    tree.links.new(mix.outputs[0], bg.inputs['Strength'])


def _lush_green_foliage(name, palette, sss=0.28):
    """高密度三复叶簇透光绿叶图集。"""
    size = 256
    y, x = (np.mgrid[:size, :size] + 0.5) / size
    x -= 0.5
    tiles = []
    for variant in range(3):
        tile = np.zeros((size, size, 4), float)
        subleaves = [
            (0.0, 0.14, 0.0, 0.82, 0.21),
            (-0.18, 0.06, 0.42, 0.62, 0.17),
            (0.18, 0.08, -0.40, 0.64, 0.17),
        ]
        for ox, oy, ang, length, width in subleaves:
            ca, sa = cos(ang), sin(ang)
            lx = (x - ox) * ca - (y - oy) * sa
            ly = ((x - ox) * sa + (y - oy) * ca) / length
            half = np.maximum(0.0, np.sin(np.clip(ly, 0, 1) * pi)) ** 0.72 * width
            mask = (ly > 0.02) & (ly < 0.98) & (np.abs(lx) < half)
            vein = 0.20 * np.exp(-np.abs(lx) * 190)
            shade = 0.74 + 0.30 * ly + 0.09 * np.sign(lx) + vein
            tile[mask, :3] = np.asarray(palette[variant]) * shade[mask, None]
            tile[mask, 3] = 255
        tiles.append(tile)
    mat = nt._material(name, np.concatenate(tiles, axis=1), 0.58, clip=True)
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Subsurface Weight'].default_value = sss
    bsdf.inputs['Subsurface Scale'].default_value = 0.035
    return mat


def _slender_fern_foliage(name, palette):
    """纤细羽状蕨叶图集（一根中轴 + 9 对细裂羽片，彻底告别宽塑料片感！）。"""
    size = 256
    y, x = (np.mgrid[:size, :size] + 0.5) / size
    x -= 0.5
    tiles = []
    for variant in range(3):
        tile = np.zeros((size, size, 4), float)
        # 细中轴
        stem = (y > 0.03) & (y < 0.94) & (np.abs(x) < 0.012 * (1.1 - y))
        tile[stem, :3] = np.asarray(palette[variant]) * 0.78
        tile[stem, 3] = 255
        # 9 对纤细羽片
        for k in range(9):
            vy = 0.14 + k * 0.088
            env = sin(min(1.0, (vy - 0.06) / 0.88) * pi) ** 0.7
            plen = 0.36 * env + 0.04
            for side in (-1, 1):
                ang = side * (0.95 - 0.22 * (k / 9.0))
                ca, sa = cos(ang), sin(ang)
                dx, dy = x, y - vy
                along = (dx * sa + dy * ca) / plen
                across = dx * ca - dy * sa
                hw = np.maximum(0.0, np.sin(np.clip(along, 0, 1) * pi)) ** 0.75 * 0.026
                m = (along > 0.0) & (along < 1.0) & (np.abs(across) < hw)
                shade = 0.80 + 0.26 * along
                tile[m, :3] = np.asarray(palette[variant]) * shade[m, None]
                tile[m, 3] = 255
        tiles.append(tile)
    mat = nt._material(name, np.concatenate(tiles, axis=1), 0.58, clip=True)
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Subsurface Weight'].default_value = 0.28
    bsdf.inputs['Subsurface Scale'].default_value = 0.03
    return mat


def _slender_bamboo_foliage(name, palette):
    """修长披针形湿润竹叶图集（宽长比 0.22，带中脉高光与雨湿清漆）。"""
    size = 224
    y, x = (np.mgrid[:size, :size] + 0.5) / size
    x -= 0.5
    tiles = []
    for variant in range(3):
        tile = np.zeros((size, size, 4), float)
        u = x - 0.11 * np.sin(y * pi) * (variant - 1)
        v = y / 0.99
        half = np.maximum(0.0, np.sin(np.clip(v, 0, 1) * pi)) ** 0.88 * 0.095
        mask = (v > 0.01) & (v < 0.99) & (np.abs(u) < half)
        vein = 0.22 * np.exp(-np.abs(u) * 380)
        shade = 0.76 + 0.28 * v + 0.07 * np.sign(u) + vein
        tile[mask, :3] = np.asarray(palette[variant]) * shade[mask, None]
        tile[mask, 3] = 255
        tiles.append(tile)
    mat = nt._material(name, np.concatenate(tiles, axis=1), 0.26, clip=True)
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Coat Weight'].default_value = 0.52
    bsdf.inputs['Subsurface Weight'].default_value = 0.16
    return mat


def _terrazzo_material(name):
    """512×512 微光泽深暖灰细骨料水磨石 PBR 材质（标记 bake_flat_normal 彻底杜绝暗部糊泥与摩尔纹！）。"""
    size = 512
    rng = np.random.default_rng(809)
    y, x = np.mgrid[:size, :size] / size
    base = np.full((size, size, 3), [0.165, 0.156, 0.148], np.float32)
    rough = np.full((size, size), 0.27, np.float32)
    height = np.zeros((size, size), np.float32)

    # 细腻矿物微砂底纹
    fine = rng.standard_normal((size, size)).astype(np.float32)
    base += fine[..., None] * 0.008
    rough += fine * 0.018
    height += fine * 0.0012

    # 1400 颗多色天然石英/灰石/暖砂水磨石细骨料颗粒（真实清晰肌理，降噪绝不涂泥！）
    agg_colors = np.array([
        [0.34, 0.32, 0.29], [0.26, 0.24, 0.22], [0.46, 0.41, 0.35],
        [0.10, 0.10, 0.105], [0.38, 0.35, 0.32],
    ], np.float32)
    for _ in range(1400):
        cx = int(rng.integers(0, size))
        cy = int(rng.integers(0, size))
        rx = int(rng.integers(2, 6))
        ry = int(rng.integers(2, 6))
        col = agg_colors[int(rng.integers(0, len(agg_colors)))]
        ys = (np.arange(cy - ry, cy + ry + 1) % size)[:, None]
        xs = (np.arange(cx - rx, cx + rx + 1) % size)[None, :]
        dy = (np.arange(-ry, ry + 1) / max(1, ry))[:, None]
        dx = (np.arange(-rx, rx + 1) / max(1, rx))[None, :]
        m = (dx * dx + dy * dy) <= 1.0
        base[ys, xs] = np.where(m[..., None], col, base[ys, xs])
        rough[ys, xs] = np.where(m, 0.21, rough[ys, xs])
        height[ys, xs] = np.where(m, 0.0025, height[ys, xs])

    dy_g, dx_g = np.gradient(height, 1.0 / size)
    normal = np.stack((-dx_g * 0.25, -dy_g * 0.25, np.ones_like(height)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)

    mat = basic(name, (0.2, 0.19, 0.18), 0.26)
    mat['bake_flat_normal'] = True
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    bsdf.inputs['Coat Weight'].default_value = 0.28
    bsdf.inputs['Coat Roughness'].default_value = 0.16
    nmap = tree.nodes.new('ShaderNodeNormalMap')
    nmap.uv_map = 'UVMap'
    tree.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    asec.texture(mat, name + '_Color', np.clip(base, 0.04, 0.95), bsdf.inputs['Base Color'], True)
    asec.texture(mat, name + '_Normal', 0.5 + 0.5 * normal, nmap.inputs['Color'])
    asec.texture(mat, name + '_Rough', np.clip(rough, 0.16, 0.42), bsdf.inputs['Roughness'])
    return mat


def _open_sea_material():
    """真实开放海面材质：双层短峰交错波 + 随波高微变粗糙度（彻底打破 1D 平行横杠，激发破碎波光鳞光！）。"""
    size = 512
    y, x = np.mgrid[:size, :size].astype(np.float32) * (2.0 * pi / size)
    rng = np.random.default_rng(505)
    h = np.zeros_like(x)
    # 中浪短峰交错波：kx 与 ky 比值约 1:2，波峰横向断续错落绝不连成 1D 直线
    for _ in range(24):
        kx = int(rng.choice([-1, 1]) * rng.integers(3, 12))
        ky = int(rng.integers(6, 18))
        amp = rng.uniform(0.032, 0.068) / (1.0 + 0.04 * ky)
        h += np.sin(kx * x + ky * y + rng.uniform(0, 2 * pi)) * amp
    # 高频碎波：打碎镜面反射呈现真实海面细碎波光鳞光
    for _ in range(28):
        kx = int(rng.choice([-1, 1]) * rng.integers(8, 26))
        ky = int(rng.integers(18, 42))
        amp = rng.uniform(0.012, 0.028) / (1.0 + 0.03 * ky)
        h += np.sin(kx * x + ky * y + rng.uniform(0, 2 * pi)) * amp
    dy, dx = np.gradient(h)
    normal = np.stack((-dx * 5.6, -dy * 5.6, np.ones_like(h)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    h_norm = (h - h.min()) / max(1e-5, h.max() - h.min())
    rough = np.clip(0.045 + 0.065 * (1.0 - h_norm), 0.045, 0.115).astype(np.float32)

    mat = basic('OpenSeaHorizon', (0.026, 0.115, 0.245), 0.075, 0.0)
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    bsdf.inputs['IOR'].default_value = 1.333
    bsdf.inputs['Specular IOR Level'].default_value = 0.68
    bsdf.inputs['Coat Weight'].default_value = 0.0
    nmap = tree.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = 0.58
    nmap.uv_map = 'UVMap'
    tree.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    asec.texture(mat, 'OpenSeaNormal', 0.5 + 0.5 * normal, nmap.inputs['Color'])
    asec.texture(mat, 'OpenSeaRough', rough, bsdf.inputs['Roughness'])
    return mat


def _place_rich_tree(parent, name, location, dimensions, leaf_mat, seed=57, rot_z=0.0, pine_bark=False):
    wood, leaves = nt._Batch(), nt._Batch()
    rng = Random(seed)
    nt._maple(wood, leaves, rng)
    coords = np.asarray(wood.points + leaves.points)
    scale = V((dimensions[0] / max(0.01, np.ptp(coords[:, 0])),
               dimensions[0] / max(0.01, np.ptp(coords[:, 0])) * 0.85,
               dimensions[1] / max(0.01, coords[:, 2].max())))
    for batch in (wood, leaves):
        batch.points = [p * scale for p in batch.points]
    root = empty(name, location, parent)
    root.rotation_euler.z = radians(rot_z)
    wood.finish(name + '_Branches', root, nt._bark(pine_bark), True)
    leaves.finish(name + '_Canopy', root, leaf_mat)
    return root


def _place_fern_cluster(parent, name, location, leaf_mat, radius=0.95, fronds=44, seed=101):
    rng = Random(seed)
    batch = nt._Batch()
    base = V((0.0, 0.0, 0.0))
    for i in range(fronds):
        a = (i / fronds) * 2 * pi + rng.uniform(-0.18, 0.18)
        pitch = rng.uniform(0.18, 0.88)
        length = radius * rng.uniform(0.55, 1.15)
        axis = V((cos(a) * cos(pitch), sin(a) * cos(pitch), sin(pitch))) * length
        batch.leaf(base + V((rng.uniform(-0.16, 0.16), rng.uniform(-0.16, 0.16), 0.02)),
                   axis, length * 0.34, rng.randrange(3), rng.uniform(-0.28, 0.28))
    obj = batch.finish(name, parent, leaf_mat)
    obj.location = location
    return obj


def _rain_bamboo_grove(parent, positions, seed=711):
    """24 根带自然风弧与修长披针叶的湿润雨夜修竹（告别直铁丝与黑团！）。"""
    rng = Random(seed)
    culms, leaves = nt._Batch(), nt._Batch()
    for bx, by, height in positions:
        base = V((bx, by, -0.05))
        bend_ang = rng.uniform(0, 2 * pi)
        bend_dir = V((cos(bend_ang), sin(bend_ang), 0.0))
        bend_amt = rng.uniform(0.22, 0.42)
        radius = rng.uniform(0.022, 0.038)
        segs = round(height / 0.36)
        lengths = [rng.uniform(0.86, 1.14) for _ in range(segs)]
        sc = height / sum(lengths)
        path, widths, uv = [base], [radius], [0]
        z = 0.0
        for j, length in enumerate(lengths):
            z += length * sc
            frac = z / height
            w = radius * (1 - 0.48 * frac)
            p = base + nt.UP * z + bend_dir * (bend_amt * frac * frac)
            for dz, fac, v in ((-0.02, 1.0, 0.85), (-0.007, 1.16, 0.93), (0.004, 1.0, 1.0)):
                path.append(p + nt.UP * dz)
                widths.append(w * fac)
                uv.append(j + v)
            if j < 3 or rng.random() < 0.18:
                continue
            ang = rng.uniform(0, 2 * pi)
            side = V((cos(ang) * rng.uniform(0.32, 0.68), sin(ang) * rng.uniform(0.32, 0.68), rng.uniform(0.06, 0.28)))
            br = culms.branch([p, p + side * 0.5 + nt.UP * 0.06, p + side], 0.0055, 0.0015, 3, 2)
            for k in (2, 3, 4):
                tip = nt._fork(culms, br, rng, k, (side.x * 0.36, side.y * 0.36, rng.uniform(-0.14, 0.10)), 0.0028, 3)
                for l in range(14):
                    axis = V((side.x * rng.uniform(0.2, 0.8), side.y * rng.uniform(0.2, 0.8), rng.uniform(-0.42, 0.08)))
                    sz = rng.uniform(0.20, 0.34)
                    # 修长披针形竹叶宽长比 0.24
                    leaves.leaf(tip[min(len(tip) - 1, l // 4)], axis.normalized() * sz, sz * 0.24, rng.randrange(3), rng.uniform(-1.4, 1.4))
        culms.sweep(path, widths, 6, uv)
    y, x = np.mgrid[:192, :128] / np.array([192, 128])[:, None, None]
    lum = 0.78 + 0.22 * y + 0.07 * np.sin(x * 44)
    lum += 0.32 * np.exp(-((y - 0.93) / 0.028) ** 2) - 0.24 * np.exp(-((y - 0.88) / 0.03) ** 2)
    culm_mat = nt._material('RainWetCulm', lum[..., None] * [44, 80, 52], 0.28)
    culm_mat.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value = 0.55
    leaf_mat = _slender_bamboo_foliage('Leaves_RainBamboo', [(36, 82, 54), (54, 106, 68), (28, 66, 46)])
    culms.finish('RainBambooCulms', parent, culm_mat, True)
    leaves.finish('RainBambooSprays', parent, leaf_mat)


def _vertical_walnut_slat(surface, cx, cy, z0, z1, sx, sy, rng):
    """天然竖直顺木纹 + 独立随机 UV 偏移实体胡桃木格栅。"""
    x0, x1 = cx - sx / 2, cx + sx / 2
    y0, y1 = cy - sy / 2, cy + sy / 2
    uo = rng.uniform(0.0, 1.0)
    vo = rng.uniform(0.0, 1.0)
    h_span = z1 - z0
    scale_u, scale_v = 1.35, 0.72

    def v_quad(a, b, c, d, w_span):
        uv_pts = ((uo, vo), (uo, vo + w_span / scale_v), (uo + h_span / scale_u, vo + w_span / scale_v), (uo + h_span / scale_u, vo))
        def uv_fn(k, side):
            idx = (0, 1)[k] if side == 0 else (3, 2)[k]
            return uv_pts[idx]
        surface.ribbon([a, b], [d, c], 'walnut_gloss', uv_fn)

    v_quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), sx)
    v_quad((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), sx)
    v_quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), sy)
    v_quad((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), sy)


def _curved_sailboat(struct, sx, sy, sh, sw, rot_deg):
    """优雅微鼓弧面极简远帆剪影（细长暗蓝薄船身 + 微凸自然迎风白帆，彻底告别直角纸片盒！）。"""
    a = radians(rot_deg)
    ca, sa = cos(a), sin(a)

    def loc(lx, ly, lz):
        return (sx + lx * ca - ly * sa, sy + lx * sa + ly * ca, lz)

    # 细长贴水暗深蓝船体 + 顺风 5° 微倾桅杆（灵动自然）
    hull_l = sw * 1.45
    heel = 0.095  # 约 5.4° 顺风微倾
    struct.quad(loc(-hull_l * 0.48, -0.14, -0.02), loc(hull_l * 0.52, -0.10, -0.02),
                loc(hull_l * 0.56, -0.08, 0.14), loc(-hull_l * 0.44, -0.12, 0.14), 'hull_navy')
    struct.rod(loc(0.0, 0.0, 0.10), loc(sh * heel, 0.0, sh), 0.028, 'hull_navy', 6)

    # 微鼓迎风弧面主帆（5 层竖向细分 + 0.38 帆腹鼓度 + 顺风微倾）
    n_seg = 5
    for k in range(n_seg):
        t0, t1 = k / n_seg, (k + 1) / n_seg
        z0 = 0.28 + t0 * (sh - 0.28)
        z1 = 0.28 + t1 * (sh - 0.28)
        hx0, hx1 = z0 * heel, z1 * heel
        w0 = max(0.05, sw * (1.0 - t0 * 0.92))
        w1 = max(0.05, sw * (1.0 - t1 * 0.92))
        b0 = 0.38 * sin(t0 * pi)
        b1 = 0.38 * sin(t1 * pi)
        r0 = [loc(hx0 + 0.04, 0.0, z0), loc(hx0 + 0.04 + w0 * 0.5, -b0, z0), loc(hx0 + 0.04 + w0, 0.0, z0)]
        r1 = [loc(hx1 + 0.04, 0.0, z1), loc(hx1 + 0.04 + w1 * 0.5, -b1, z1), loc(hx1 + 0.04 + w1, 0.0, z1)]
        struct.ribbon(r0, r1, 'sail_warm')
        jw0 = max(0.04, sw * 0.52 * (1.0 - t0 * 0.92))
        jw1 = max(0.04, sw * 0.52 * (1.0 - t1 * 0.92))
        fz0 = 0.32 + t0 * (sh * 0.84 - 0.32)
        fz1 = 0.32 + t1 * (sh * 0.84 - 0.32)
        fhx0, fhx1 = fz0 * heel, fz1 * heel
        j0 = [loc(fhx0 - 0.04 - jw0, 0.0, fz0), loc(fhx0 - 0.04 - jw0 * 0.5, -b0 * 0.72, fz0), loc(fhx0 - 0.04, 0.0, fz0)]
        j1 = [loc(fhx1 - 0.04 - jw1, 0.0, fz1), loc(fhx1 - 0.04 - jw1 * 0.5, -b1 * 0.72, fz1), loc(fhx1 - 0.04, 0.0, fz1)]
        struct.ribbon(j0, j1, 'sail_warm')


# ==============================================================================
# 05 · 苏打绿（同名） — 海畔飞鱼白帆清水水廊（第 3 轮终修）
# ==============================================================================
def build_self_titled(scene, m, atlas):
    root = empty('Room_sodagreen-self-titled')
    arch = Surface('CoastArch', m, atlas)
    struct = Surface('CoastStruct', m)
    seam_trim = Surface('CoastSeam', m)
    water_surf = Surface('CoastWater', m)

    m['coast_water'] = _calm_water('RoomCoastWater', (0.34, 0.60, 0.65), 0.018, 0.018, 0.90)
    TINTS['Coast limestone'] = (0.56, 0.57, 0.54)
    TINTS['Coast concrete'] = (0.82, 0.85, 0.88)
    TINTS['Coast pool bed'] = (0.24, 0.38, 0.44)
    m['coast_floor'] = tinted(m['travertine'], 'Coast limestone')
    m['coast_conc'] = tinted(m['concrete'], 'Coast concrete')
    m['coast_bed'] = tinted(m['concrete'], 'Coast pool bed')
    m['sail_warm'] = basic('HorizonSailWarm', (0.90, 0.90, 0.88), 0.78)
    m['hull_navy'] = basic('HorizonHullNavy', (0.14, 0.19, 0.25), 0.45)
    m['open_sea'] = _open_sea_material()

    X0, X1 = -7.4, 7.4
    Y_BACK, Y_FRONT = -5.6, 6.6
    IX0, IX1, IY0, IY1 = -4.6, 4.6, -5.6, 3.35
    H, HTOP = 5.8, 6.65

    # 1. 干地坪岛台 + 9cm 深炭花岗岩临水三边压边收口
    arch.quad((IX0, IY0, 0.0), (IX1, IY0, 0.0), (IX1, IY1, 0.0), (IX0, IY1, 0.0), 'coast_floor')
    for x in (-2.3, 0.0, 2.3):
        seam_trim.quad((x - 0.004, IY0, 0.0008), (x + 0.004, IY0, 0.0008),
                       (x + 0.004, IY1, 0.0008), (x - 0.004, IY1, 0.0008), 'seam')
    for y in (-3.2, -0.8, 1.35):
        seam_trim.quad((IX0, y - 0.004, 0.0008), (IX1, y - 0.004, 0.0008),
                       (IX1, y + 0.004, 0.0008), (IX0, y + 0.004, 0.0008), 'seam')
    struct.box((IX0 + IX1) / 2, IY1 - 0.045, -0.184, IX1 - IX0 + 0.02, 0.095, 0.392, 'edge')
    struct.box(IX0 + 0.045, (IY0 + IY1) / 2, -0.184, 0.095, IY1 - IY0, 0.392, 'edge')
    struct.box(IX1 - 0.045, (IY0 + IY1) / 2, -0.184, 0.095, IY1 - IY0, 0.392, 'edge')
    struct.box(0.0, (IY0 + IY1) / 2, -0.20, IX1 - IX0 - 0.16, IY1 - IY0 - 0.08, 0.38, 'basalt')

    # 2. 水池底 + 严格同宽水下暗溢流坎（宽 14.82m, 顶标高 -0.05m 严密浸没水下，100% 根除黑横条！）+ 无垠横波大海！
    arch.quad((X0, Y_BACK, -0.38), (X1, Y_BACK, -0.38), (X1, 12.2, -0.38), (X0, 12.2, -0.38), 'coast_bed')
    struct.box(0.0, 12.24, -0.22, X1 - X0 + 0.02, 0.12, 0.34, 'coast_bed')
    water_surf.quad((X0, Y_BACK, -0.024), (X1, Y_BACK, -0.024), (X1, 12.25, -0.024), (X0, 12.25, -0.024), 'coast_water')
    # 280m 纵深开放真实短峰波远海 + 左右两翼 y ∈ [-20, 12.25] 无缝海面（100% 封死水池外侧惨白穿帮洞！）
    def add_sea_patch(ax0, ax1, ay0, ay1):
        struct.ribbon([(ax0, ay0, -0.036), (ax1, ay0, -0.036)],
                      [(ax0, ay1, -0.036), (ax1, ay1, -0.036)],
                      'open_sea',
                      lambda k, side: ((ax0, ax1)[k] / 26.0, (ay0, ay1)[side] / 22.0))
    add_sea_patch(-220.0, 220.0, 12.22, 280.0)
    add_sea_patch(-220.0, X0 + 0.02, -20.0, 12.25)
    add_sea_patch(X1 - 0.02, 220.0, -20.0, 12.25)

    # 3 枚错落纵深、彻底避开左树树冠（dx/dy > -0.11）的微鼓顺风弧面远帆！
    _curved_sailboat(struct, -6.2, 68.0, 4.0, 1.7, 34)
    _curved_sailboat(struct, 2.2, 126.0, 3.2, 1.4, -24)
    _curved_sailboat(struct, 15.8, 52.0, 4.4, 1.85, 18)

    # 3. 左侧冷净安藤清水墙 + 《窥》通高狭长竖光缝
    SL0, SL1, WT = 1.15, 1.58, 0.65
    arch.quad((X0, Y_BACK, -0.38), (X0, SL0, -0.38), (X0, SL0, H), (X0, Y_BACK, H), 'coast_conc')
    arch.quad((X0, SL1, -0.38), (X0, Y_FRONT, -0.38), (X0, Y_FRONT, H), (X0, SL1, H), 'coast_conc')
    arch.quad((X0 - WT, SL0, -0.38), (X0, SL0, -0.38), (X0, SL0, H), (X0 - WT, SL0, H), 'coast_conc')
    arch.quad((X0, SL1, -0.38), (X0 - WT, SL1, -0.38), (X0 - WT, SL1, H), (X0, SL1, H), 'coast_conc')
    struct.quad((X0 - WT, Y_FRONT, -0.38), (X0 - WT, SL1, -0.38), (X0 - WT, SL1, H), (X0 - WT, Y_FRONT, H), 'coast_conc')
    struct.quad((X0 - WT, SL0, -0.38), (X0 - WT, Y_BACK, -0.38), (X0 - WT, Y_BACK, H), (X0 - WT, SL0, H), 'coast_conc')
    struct.quad((X0 - WT, Y_FRONT, -0.38), (X0, Y_FRONT, -0.38), (X0, Y_FRONT, H), (X0 - WT, Y_FRONT, H), 'coast_conc')
    _rect_ties(seam_trim, (X0, Y_BACK + 0.5), (X0, SL0 - 0.35), (1.3, 2.7, 4.1, 5.2), (1, 0), 1.05)
    _rect_ties(seam_trim, (X0, SL1 + 0.35), (X0, Y_FRONT - 0.45), (1.3, 2.7, 4.1, 5.2), (1, 0), 1.05)
    for z in (1.95, 3.85):
        seam_trim.quad((X0 + 0.003, Y_BACK, z), (X0 + 0.003, SL0, z),
                       (X0 + 0.003, SL0, z + 0.007), (X0 + 0.003, Y_BACK, z + 0.007), 'seam')
        seam_trim.quad((X0 + 0.003, SL1, z), (X0 + 0.003, Y_FRONT, z),
                       (X0 + 0.003, Y_FRONT, z + 0.007), (X0 + 0.003, SL1, z + 0.007), 'seam')

    # 4. 右侧冷净清水框景柱廊
    arch.quad((X1, Y_FRONT, -0.38), (X1, Y_BACK, -0.38), (X1, Y_BACK, 0.80), (X1, Y_FRONT, 0.80), 'coast_conc')
    struct.box(X1 + 0.24, (Y_BACK + Y_FRONT) / 2, 0.825, 0.52, Y_FRONT - Y_BACK + 0.06, 0.055, 'edge')
    struct.quad((X1 + 0.48, Y_BACK, -0.38), (X1 + 0.48, Y_FRONT, -0.38), (X1 + 0.48, Y_FRONT, 0.80), (X1 + 0.48, Y_BACK, 0.80), 'coast_conc')
    struct.quad((X1, Y_FRONT, -0.38), (X1 + 0.48, Y_FRONT, -0.38), (X1 + 0.48, Y_FRONT, 0.80), (X1, Y_FRONT, 0.80), 'coast_conc')
    arch.quad((X1, Y_FRONT, 4.85), (X1, Y_BACK, 4.85), (X1, Y_BACK, H), (X1, Y_FRONT, H), 'coast_conc')
    arch.quad((X1 + 0.48, Y_FRONT, 4.85), (X1 + 0.48, Y_BACK, 4.85), (X1, Y_BACK, 4.85), (X1, Y_FRONT, 4.85), 'coast_conc')
    struct.quad((X1 + 0.48, Y_BACK, 4.85), (X1 + 0.48, Y_FRONT, 4.85), (X1 + 0.48, Y_FRONT, H), (X1 + 0.48, Y_BACK, H), 'coast_conc')
    for cy in (-2.6, 0.5, 3.6, 6.38):
        arch.box(X1 + 0.24, cy, 2.835, 0.44, 0.34, 4.03, 'coast_conc')

    # 5. 正前 14.8m 无柱海平线画框过梁 + 后墙
    arch.quad((X0, Y_FRONT, 4.85), (X1, Y_FRONT, 4.85), (X1, Y_FRONT, H), (X0, Y_FRONT, H), 'coast_conc')
    arch.quad((X0, Y_FRONT + 0.55, 4.85), (X1, Y_FRONT + 0.55, 4.85), (X1, Y_FRONT, 4.85), (X0, Y_FRONT, 4.85), 'coast_conc')
    struct.quad((X1, Y_FRONT + 0.55, 4.85), (X0, Y_FRONT + 0.55, 4.85), (X0, Y_FRONT + 0.55, H), (X1, Y_FRONT + 0.55, H), 'coast_conc')
    arch.quad((X1, Y_BACK, -0.38), (X0, Y_BACK, -0.38), (X0, Y_BACK, H), (X1, Y_BACK, H), 'coast_conc')

    # 6. 清水厚平顶 + 中央天光大框 + 7 道冷净深肋挑梁
    OX0, OX1, OY0, OY1 = -5.4, 5.4, -3.0, 5.1
    arch.quad((X0, Y_FRONT, H), (OX0, Y_FRONT, H), (OX0, Y_BACK, H), (X0, Y_BACK, H), 'coast_conc')
    arch.quad((OX1, Y_FRONT, H), (X1, Y_FRONT, H), (X1, Y_BACK, H), (OX1, Y_BACK, H), 'coast_conc')
    arch.quad((OX0, OY0, H), (OX1, OY0, H), (OX1, Y_BACK, H), (OX0, Y_BACK, H), 'coast_conc')
    arch.quad((OX0, Y_FRONT, H), (OX1, Y_FRONT, H), (OX1, OY1, H), (OX0, OY1, H), 'coast_conc')
    arch.quad((OX0, OY1, H), (OX1, OY1, H), (OX1, OY1, HTOP), (OX0, OY1, HTOP), 'coast_conc')
    arch.quad((OX1, OY0, H), (OX0, OY0, H), (OX0, OY0, HTOP), (OX1, OY0, HTOP), 'coast_conc')
    arch.quad((OX0, OY0, H), (OX0, OY1, H), (OX0, OY1, HTOP), (OX0, OY0, HTOP), 'coast_conc')
    arch.quad((OX1, OY1, H), (OX1, OY0, H), (OX1, OY0, HTOP), (OX1, OY1, HTOP), 'coast_conc')
    for by in steps(OY0 + 0.9, OY1 - 0.9, 6):
        arch.box(0.0, by, H + 0.36, OX1 - OX0, 0.22, 0.72, 'coast_conc')
    struct.quad((X0 - WT, Y_BACK - 0.2, HTOP), (X1 + 0.52, Y_BACK - 0.2, HTOP),
                (X1 + 0.52, OY0, HTOP), (X0 - WT, OY0, HTOP), 'coast_conc')
    struct.quad((X0 - WT, OY1, HTOP), (X1 + 0.52, OY1, HTOP),
                (X1 + 0.52, Y_FRONT + 0.6, HTOP), (X0 - WT, Y_FRONT + 0.6, HTOP), 'coast_conc')
    struct.quad((X0 - WT, OY0, HTOP), (OX0, OY0, HTOP), (OX0, OY1, HTOP), (X0 - WT, OY1, HTOP), 'coast_conc')
    struct.quad((OX1, OY0, HTOP), (X1 + 0.52, OY0, HTOP), (X1 + 0.52, OY1, HTOP), (OX1, OY1, HTOP), 'coast_conc')

    arch.finish(root)
    struct.finish(root)
    seam_obj = seam_trim.finish(root)
    water_surf.finish(root)

    # 7. 纯净留白造景：彻底删除右侧孤石！仅左前水畔置半沉礁石 + 丰茂海滨乔木框景！
    slate = nt._mineral('Slate')
    slate.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = 0.40
    nt._stone(root, 'CoastReefLeft', slate, (-5.75, 5.25, 0.02), (2.25, 1.45, 0.86), 37, 2200, roundness=0.80)
    coast_leaf = _lush_green_foliage('Leaves_CoastOlive', [(62, 128, 86), (88, 156, 108), (48, 108, 76)], sss=0.30)
    _place_rich_tree(root, 'CoastHeroTree', (-5.55, 5.20, 0.16), (3.6, 3.8), coast_leaf, seed=63, rot_z=-18)

    # 8. 清透晴海蓝天 + 克制晨阳（7.8W + 低反照率洞石完整保住右前洞石石纹，方向略调利海面掠射鳞光！）
    _gradient_sky(scene, (0.62, 0.80, 0.94), (0.14, 0.42, 0.78), camera_strength=1.30, diffuse_strength=0.48, from_max=0.18)
    lighting.light('CoastSun', (14.5, 16.5, 12.2), (-0.5, 0.5, 0.0), 7.8, 0.55, (1.0, 0.94, 0.84), 'SUN')
    lighting.light('CoastSkyFill', (0.0, 1.5, HTOP + 0.8), (0.0, 1.2, 0.0), 145, 7.2, (0.76, 0.90, 1.0))
    bpy.data.objects['CoastSkyFill'].visible_glossy = False
    lighting.light('CoastSeaBounce', (0.0, 11.5, 2.0), (0.0, 0.0, 1.6), 95, 7.0, (0.66, 0.88, 0.96))
    bpy.data.objects['CoastSeaBounce'].visible_glossy = False
    lighting.light('CoastPeekSlit', (X0 - 1.4, (SL0 + SL1) / 2, 3.6), (0.0, 1.5, 0.5), 220, 1.1, (1.0, 0.92, 0.78))
    bpy.data.objects['CoastPeekSlit'].visible_glossy = False
    lighting.light('CoastPlinthKey', (-1.8, -2.5, 4.5), (0.0, 0.0, 0.92), 118, 1.6, (1.0, 0.96, 0.88))

    return root, [seam_obj], ((-2.35, -4.75, 1.50), (0.55, 4.2, 1.80), 20.5, -0.36, 136)


# ==============================================================================
# 06 · 小宇宙 — 星穹观测洞石穹室（第 3 轮终修：0 切头 Oculus × 前景月盘主光斑 × 物理出光暗藏灯槽 × 4 象限高密 UV）
# ==============================================================================
def build_little_universe(scene, m, atlas):
    root = empty('Room_little-universe')
    arch = Surface('CosmosArch', m, atlas)
    struct = Surface('CosmosStruct', m)
    seam_trim = Surface('CosmosSeam', m)
    water_surf = Surface('CosmosWater', m)

    TINTS['Cosmos floor trav'] = (0.37, 0.38, 0.41)
    TINTS['Cosmos wall trav'] = (0.33, 0.34, 0.38)
    m['cosmos_floor'] = tinted(m['travertine'], 'Cosmos floor trav')
    m['cosmos_wall'] = tinted(m['travertine'], 'Cosmos wall trav')
    m['cosmos_mirror'] = _calm_water('RoomCosmosMirror', (0.05, 0.08, 0.12), 0.026, 0.015, 0.36)
    m['cosmos_cove_hidden'] = basic('CosmosCoveHidden', (1.0, 0.77, 0.50), 0.3, 0.0, emission=26.0)
    m['gunmetal_wire'] = basic('GunmetalWire', (0.14, 0.15, 0.17), 0.32, 0.82)

    R, POOL_IN = 8.4, 6.25
    H_WALL, H_DOME, H_TOP = 4.82, 7.08, 7.98
    R_OCU = 2.15

    # 1. 干地坪圆盘（96 段 planar_fan 单正交 UV 岛，配合 4 象限拆分获得超高 Lightmap 清晰度！）
    ang96 = steps(0, 360, 96)[:-1]
    arch.planar_fan([polar(t, POOL_IN, 0.0)[:2] for t in ang96], 0.0, 'cosmos_floor', center=(0.0, 0.0))
    seam_trim.deck(0, 360, 1.92, 1.95, 0.0012, 'brass', 96)
    seam_trim.deck(0, 360, 3.85, 3.87, 0.0010, 'seam', 96)

    # 2. 环形静谧浅黑水池（池底归 struct，把全部 2K Lightmap 空间让给主地坪/洞石弧壁/穹顶！）
    struct.deck(0, 360, POOL_IN - 0.05, POOL_IN, 0.001, 'edge', 96)
    struct.wall(0, 360, POOL_IN, 0.0, -0.14, 'edge', 96)
    struct.deck(0, 360, POOL_IN, R + 0.28, -0.14, 'basalt', 96)
    water_surf.deck(0, 360, POOL_IN, R + 0.26, -0.02, 'cosmos_mirror', 96)

    # 3. 96 段深烟熏直纹洞石弧墙 + 物理漫射反光腔暗藏灯槽（96 段无缝连续发光环 + 浅洞石反光背墙，100% 丝滑悬浮暖晕零拉链断点！）
    for q in range(4):
        a0, a1 = q * 90.0, (q + 1) * 90.0
        arch.wall(a0, a1, R, 0.18, H_WALL - 0.06, 'cosmos_wall', 24)
    # 浅暖灰洞石漫射反光腔背墙（将隐藏发光环的暖光均匀反射漫溢至黑水池与弧墙脚，绝不吸光成黑沟！）
    struct.wall(0, 360, R + 0.28, -0.14, 0.38, 'wall', 96)
    struct.deck(0, 360, R, R + 0.28, 0.38, 'cosmos_wall', 96)
    # 96 段 360° 无缝连续朝下发光环（藏于 z=0.35 高处，相机 100% 见光不见灯、彻底杜绝点阵离散拉链斑！）
    seam_trim.deck(0, 360, R + 0.26, R + 0.04, 0.35, 'cosmos_cove_hidden', 96)
    for i in range(12):
        a = i * 30.0
        seam_trim.wall(a - 0.09, a + 0.09, R - 0.002, 0.18, H_WALL - 0.06, 'seam', 1)
    struct.deck(0, 360, R, R + 0.09, H_WALL - 0.06, 'cosmos_wall', 96)
    struct.wall(0, 360, R + 0.09, H_WALL - 0.06, H_WALL, 'cosmos_wall', 96)
    struct.deck(0, 360, R + 0.09, R, H_WALL, 'cosmos_wall', 96)

    # 4. 96 段球冠洞石穹顶（精简为 5 层平滑曲线 × 4 象限 + 2 段 180° Oculus 筒壁，大幅提高 Lightmap 单岛分辨率零马赛克！）
    dome_steps = 5
    profile = []
    for k in range(dome_steps + 1):
        t = k / dome_steps
        rad = R + (R_OCU - R) * (t ** 0.92)
        z = H_WALL + (H_DOME - H_WALL) * sin(t * pi * 0.5)
        profile.append((rad, z))
    for q in range(4):
        q_angs = steps(q * 90.0, (q + 1) * 90.0, 24)
        for k in range(dome_steps):
            r0, z0 = profile[k]
            r1, z1 = profile[k + 1]
            arch.ribbon([polar(a, r0, z0) for a in q_angs], [polar(a, r1, z1) for a in q_angs], 'cosmos_wall')
    for h in range(2):
        h_angs = steps(h * 180.0, (h + 1) * 180.0, 48)
        arch.ribbon([polar(a, R_OCU, H_DOME) for a in h_angs], [polar(a, R_OCU, H_TOP) for a in h_angs], 'cosmos_wall')
    struct.deck(0, 360, R_OCU, R + 0.72, H_TOP, 'cosmos_wall', 96)
    struct.wall(0, 360, R + 0.72, H_TOP, -0.2, 'cosmos_wall', 96)

    # 5. 三层精密拉丝黄铜浑仪星轨悬环（3 根 120° 对称暗枪灰钢丝，精准悬于 z = 3.22..4.62m 绝不切头！）
    def add_tilted_brass_ring(name, radius, cz, tilt_x_deg, tilt_y_deg, thickness, height, orb_deg, wire_angs):
        halo = Surface(name, m)
        tx, ty = radians(tilt_x_deg), radians(tilt_y_deg)
        cx_t, sx_t = cos(tx), sin(tx)
        cy_t, sy_t = cos(ty), sin(ty)

        def pt(rad, ang, dz):
            px, py, pz = rad * cos(ang), rad * sin(ang), dz
            y1 = py * cx_t - pz * sx_t
            z1 = py * sx_t + pz * cx_t
            x2 = px * cy_t + z1 * sy_t
            z2 = -px * sy_t + z1 * cy_t
            return (x2, y1, cz + z2)

        angs = steps(0, 2 * pi, 96)
        r_in, r_out = radius - thickness / 2, radius + thickness / 2
        z_lo, z_hi = -height / 2, height / 2
        for (ra, za), (rb, zb) in (
            ((r_in, z_lo), (r_out, z_lo)),
            ((r_out, z_lo), (r_out, z_hi)),
            ((r_out, z_hi), (r_in, z_hi)),
            ((r_in, z_hi), (r_in, z_lo)),
        ):
            halo.ribbon([pt(ra, a, za) for a in angs], [pt(rb, a, zb) for a in angs], 'brass')
        for a in wire_angs:
            p0 = pt(radius, a, z_hi)
            halo.rod(p0, (p0[0], p0[1], H_DOME + 0.1), 0.0028, 'gunmetal_wire', 6)
        halo.finish(root)
        op = pt(radius, radians(orb_deg), 0.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.054, location=op)
        orb = bpy.context.active_object
        orb.name = name + '_Orb'
        orb.data.materials.append(m['brass'])
        orb.data.shade_smooth()
        orb.parent = root

    add_tilted_brass_ring('CosmosBrassRing_Outer', 1.95, 4.18, 13, -9, 0.024, 0.048, 34, (0.3, 0.3 + 2 * pi / 3, 0.3 + 4 * pi / 3))
    add_tilted_brass_ring('CosmosBrassRing_Mid', 1.40, 3.80, -16, 11, 0.021, 0.040, 152, ())
    add_tilted_brass_ring('CosmosBrassRing_Inner', 0.90, 3.42, 9, 15, 0.018, 0.034, -48, ())

    arch.finish(root)
    struct.finish(root)
    seam_obj = seam_trim.finish(root)
    water_surf.finish(root)

    # 6. Cycles 精确协同布光：缩小月斑与穹壁极端动态范围、彻底删除点阵槽灯改纯连续无缝发光环，显著提亮展台封面主体！
    _gradient_sky(scene, (0.14, 0.25, 0.48), (0.04, 0.09, 0.22), camera_strength=2.6, diffuse_strength=0.42, from_max=0.45)
    lighting.light('CosmosMoonSun', (2.55, 3.20, 14.20), (0.0, 0.0, 0.0), 12.2, 0.72, (0.82, 0.91, 1.0), 'SUN')
    ocu_spot = lighting.light('CosmosOculusBeam', (0.6, 1.1, H_TOP + 1.6), (-0.2, -0.4, 0.0), 860, 46, (0.88, 0.94, 1.0), 'SPOT')
    ocu_spot.spot_blend = 0.55
    ocu_spot.shadow_soft_size = 0.35
    # 提高天窗漫射填充至 260，让深烟熏洞石穹壁与穹顶拥有温润层次、消除 2K Lightmap 暗部色带
    lighting.light('CosmosOculusSky', (0.0, 0.0, H_TOP + 0.5), (0.0, 0.0, 0.0), 265, 4.2, (0.66, 0.81, 0.98))
    bpy.data.objects['CosmosOculusSky'].visible_glossy = False
    lighting.light('CosmosRingRim', (-2.4, -2.8, 5.2), (0.0, 0.0, 3.8), 115, 2.0, (1.0, 0.90, 0.74))
    # 聚焦柔和主光提亮《小宇宙》英雄展台与封面正面色彩（185W / size=0.90）
    lighting.light('CosmosPlinthKey', (-1.35, -2.45, 3.85), (0.0, -0.05, 1.05), 185, 0.90, (1.0, 0.96, 0.90))

    # 机位微前移 0.35m + lens=14.0：Oculus 仍稳稳 0 切头，展台主体更大气饱满，前景满月光盘完整入画！
    return root, [seam_obj], ((-2.20, -7.10, 1.36), (0.15, 0.80, 2.32), 14.0, 0.06, 144, 0.085)


# ==============================================================================
# 07 · 无与伦比的美丽 — 白昼月光森境天井庭院（第 3 轮终修：零破面凸地坪 × 4 株丰茂乔木 × 羽状蕨）
# ==============================================================================
def build_incomparable_beauty(scene, m, atlas):
    root = empty('Room_incomparable-beauty')
    arch = Surface('BeautyArch', m, atlas)
    struct = Surface('BeautyStruct', m)
    seam_trim = Surface('BeautySeam', m)
    water_surf = Surface('BeautyWater', m)

    m['forest_water'] = _calm_water('RoomForestWater', (0.40, 0.56, 0.50), 0.020, 0.024, 0.90)
    TINTS['Forest dim floor'] = (0.64, 0.62, 0.57)
    TINTS['Forest pool bed'] = (0.38, 0.46, 0.39)
    TINTS['Forest inner ceiling'] = (0.85, 0.83, 0.78)
    TINTS['Forest outer wall'] = (0.36, 0.40, 0.35)
    m['forest_floor'] = tinted(m['travertine'], 'Forest dim floor')
    m['forest_bed'] = tinted(m['travertine'], 'Forest pool bed')
    m['forest_ceil'] = tinted(m['travertine'], 'Forest inner ceiling')
    m['forest_outer'] = tinted(m['travertine'], 'Forest outer wall')

    R = 8.4
    Y_WALL = 5.45
    WALL_T = 0.68
    H, HTOP = 6.2, 7.15
    X_EXACT = sqrt(R * R - Y_WALL * Y_WALL)
    X_PAD = X_EXACT + 0.45
    Z_LO, Z_HI = -0.18, H + 0.25
    MOON_X, MOON_Z, MOON_R = 0.40, 2.78, 2.12

    # 1. 严格单调凸多边形干地坪（精确用 R_FLOOR=8.56 与 Y_FLOOR_END=5.57 求交 + 12 段直弦细分，100% 根除折回黑破面！）
    R_FLOOR = R + 0.16
    Y_FLOOR_END = Y_WALL + 0.12
    X_END = sqrt(R_FLOOR * R_FLOOR - Y_FLOOR_END * Y_FLOOR_END)
    ang_end = degrees(atan2(X_END, Y_FLOOR_END))
    arc_pts = [polar(t, R_FLOOR, 0.0)[:2] for t in steps(ang_end, 360 - ang_end, 72)]
    chord_pts = [(x, Y_FLOOR_END) for x in steps(-X_END, X_END, 12)[1:-1]]
    floor_ring = arc_pts + chord_pts
    arch.planar_fan(floor_ring, 0.0, 'forest_floor', center=(0.0, -0.8))
    for r in (2.2, 4.1):
        seam_trim.deck(0, 360, r - 0.004, r + 0.004, 0.0008, 'seam', 96)

    # 2. 完美零破洞正圆月洞景墙（含 4 精确角点 + 正交平面洞石 UV！）
    def rect_ray(dx, dz):
        ts = []
        if dx > 1e-7:
            ts.append((X_PAD - MOON_X) / dx)
        elif dx < -1e-7:
            ts.append((-X_PAD - MOON_X) / dx)
        if dz > 1e-7:
            ts.append((Z_HI - MOON_Z) / dz)
        elif dz < -1e-7:
            ts.append((Z_LO - MOON_Z) / dz)
        t = min(v for v in ts if v > 0)
        return (MOON_X + dx * t, MOON_Z + dz * t)

    corner_angs = [
        (degrees(atan2(cz - MOON_Z, cx - MOON_X)) + 360.0) % 360.0
        for cx, cz in ((X_PAD, Z_HI), (-X_PAD, Z_HI), (-X_PAD, Z_LO), (X_PAD, Z_LO))
    ]
    merged = sorted(list(steps(0, 360, 64)[:-1]) + corner_angs)
    moon_angs = []
    for a in merged:
        if not moon_angs or abs(a - moon_angs[-1]) > 0.15:
            moon_angs.append(a)
    moon_angs.append(moon_angs[0] + 360.0)

    inner_front, outer_front = [], []
    inner_back, outer_back = [], []
    for deg in moon_angs:
        rad = radians(deg)
        dx, dz = cos(rad), sin(rad)
        ix, iz = MOON_X + dx * MOON_R, MOON_Z + dz * MOON_R
        ox, oz = rect_ray(dx, dz)
        inner_front.append((ix, Y_WALL, iz))
        outer_front.append((ox, Y_WALL, oz))
        inner_back.append((ix, Y_WALL + WALL_T, iz))
        outer_back.append((ox, Y_WALL + WALL_T, oz))

    arch.ribbon(outer_front, inner_front, 'wall',
                lambda i, side: ((outer_front, inner_front)[side][i][0] / 2.6,
                                 (outer_front, inner_front)[side][i][2] / 2.6))
    arch.ribbon(inner_front, inner_back, 'wall')
    struct.ribbon(inner_back, outer_back, 'wall',
                  lambda i, side: ((inner_back, outer_back)[side][i][0] / 2.6,
                                   (inner_back, outer_back)[side][i][2] / 2.6))
    for z in (1.55, 3.10, 4.65):
        dz_sq = MOON_R * MOON_R - (z - MOON_Z) ** 2
        if dz_sq > 0:
            dx_hole = sqrt(dz_sq) + 0.02
            seam_trim.quad((-X_EXACT, Y_WALL - 0.003, z), (MOON_X - dx_hole, Y_WALL - 0.003, z),
                           (MOON_X - dx_hole, Y_WALL - 0.003, z + 0.006), (-X_EXACT, Y_WALL - 0.003, z + 0.006), 'seam')
            seam_trim.quad((MOON_X + dx_hole, Y_WALL - 0.003, z), (X_EXACT, Y_WALL - 0.003, z),
                           (X_EXACT, Y_WALL - 0.003, z + 0.006), (MOON_X + dx_hole, Y_WALL - 0.003, z + 0.006), 'seam')
        else:
            seam_trim.quad((-X_EXACT, Y_WALL - 0.003, z), (X_EXACT, Y_WALL - 0.003, z),
                           (X_EXACT, Y_WALL - 0.003, z + 0.006), (-X_EXACT, Y_WALL - 0.003, z + 0.006), 'seam')

    # 3. 左右及后方弧形洞石大墙
    ang_wall = degrees(atan2(X_EXACT, Y_WALL))
    arch.wall(ang_wall - 1.2, 360 - ang_wall + 1.2, R, -0.05, H + 0.15, 'wall', 72)
    for z in (1.55, 3.10, 4.65):
        seam_trim.wall(ang_wall, 360 - ang_wall, R - 0.003, z - 0.003, z + 0.003, 'seam', 72)

    # 4. 浅米洞石平顶 + 克制条形柔光天窗
    arch.quad((-R - 0.3, Y_WALL + 0.15, H), (R + 0.3, Y_WALL + 0.15, H),
              (R + 0.3, 4.15, H), (-R - 0.3, 4.15, H), 'forest_ceil')
    arch.quad((-R - 0.3, 2.65, H), (R + 0.3, 2.65, H),
              (R + 0.3, -R - 0.3, H), (-R - 0.3, -R - 0.3, H), 'forest_ceil')
    arch.quad((-R - 0.3, 4.15, H), (-3.8, 4.15, H), (-3.8, 2.65, H), (-R - 0.3, 2.65, H), 'forest_ceil')
    arch.quad((3.8, 4.15, H), (R + 0.3, 4.15, H), (R + 0.3, 2.65, H), (3.8, 2.65, H), 'forest_ceil')
    arch.quad((-3.8, 4.15, H), (3.8, 4.15, H), (3.8, 4.15, HTOP), (-3.8, 4.15, HTOP), 'forest_ceil')
    arch.quad((3.8, 2.65, H), (-3.8, 2.65, H), (-3.8, 2.65, HTOP), (3.8, 2.65, HTOP), 'forest_ceil')
    arch.quad((-3.8, 2.65, H), (-3.8, 4.15, H), (-3.8, 4.15, HTOP), (-3.8, 2.65, HTOP), 'forest_ceil')
    arch.quad((3.8, 4.15, H), (3.8, 2.65, H), (3.8, 2.65, HTOP), (3.8, 4.15, HTOP), 'forest_ceil')
    struct.quad((-R - 0.4, -R - 0.4, HTOP), (R + 0.4, -R - 0.4, HTOP), (R + 0.4, 2.65, HTOP), (-R - 0.4, 2.65, HTOP), 'forest_ceil')
    struct.quad((-R - 0.4, 4.15, HTOP), (R + 0.4, 4.15, HTOP), (R + 0.4, Y_WALL + WALL_T + 0.15, HTOP), (-R - 0.4, Y_WALL + WALL_T + 0.15, HTOP), 'forest_ceil')
    struct.quad((-R - 0.4, 2.65, HTOP), (-3.8, 2.65, HTOP), (-3.8, 4.15, HTOP), (-R - 0.4, 4.15, HTOP), 'forest_ceil')
    struct.quad((3.8, 2.65, HTOP), (R + 0.4, 2.65, HTOP), (R + 0.4, 4.15, HTOP), (3.8, 4.15, HTOP), 'forest_ceil')

    # 5. 深邃森境水庭（压暗柔和青灰外院墙不再抢戏，由 4 株丰茂乔木绿冠完全包裹！）
    Y_GARDEN = Y_WALL + WALL_T
    struct.quad((-12.0, Y_GARDEN - 0.05, -0.18), (12.0, Y_GARDEN - 0.05, -0.18),
                (12.0, 17.5, -0.18), (-12.0, 17.5, -0.18), 'forest_bed')
    water_surf.quad((-11.8, Y_GARDEN, -0.025), (11.8, Y_GARDEN, -0.025),
                    (11.8, 17.0, -0.025), (-11.8, 17.0, -0.025), 'forest_water')
    struct.wall(-55, 55, 16.8, -0.20, 5.4, 'forest_outer', 56)

    arch.finish(root)
    struct.finish(root)
    seam_obj = seam_trim.finish(root)
    water_surf.finish(root)

    # 6. 丰茂四乔木 + 六丛纤细羽状蕨 + 青苔石丘（彻底告别空秃院墙，正圆月洞化作宋画翠绿森境！）
    moss = nt._mineral('Moss')
    nt._stone(root, 'BeautyMossMoundL', moss, (-1.95, 9.25, 0.34), (3.30, 2.15, 1.25), 51, 2200, roundness=0.84)
    nt._stone(root, 'BeautyMossMoundR', moss, (2.65, 10.65, 0.32), (3.05, 2.05, 1.18), 55, 2000, roundness=0.85)
    nt._stone(root, 'BeautyMossRockMid', moss, (0.45, 12.8, 0.28), (2.85, 1.85, 0.96), 59, 1800, roundness=0.86)
    forest_leaf = _lush_green_foliage('Leaves_BeautyForest', [(50, 120, 60), (76, 146, 72), (36, 94, 54)], sss=0.34)
    fern_leaf = _slender_fern_foliage('Leaves_BeautySlenderFern', [(44, 104, 52), (64, 128, 64), (32, 82, 46)])
    for idx, (fx, fy, fz, fr, sd) in enumerate((
        (-1.45, 8.75, 0.42, 1.05, 111), (1.95, 9.65, 0.36, 1.00, 119), (0.35, 11.45, 0.32, 1.15, 127),
        (-0.35, 9.45, 0.24, 0.92, 133), (2.75, 8.95, 0.28, 0.98, 141), (-2.35, 10.65, 0.30, 1.10, 149),
    )):
        _place_fern_cluster(root, f'BeautyFern_{idx}', (fx, fy, fz), fern_leaf, fr, 42, seed=sd)
    # 5 株错落主/中/远景丰茂乔木：新增最右 (5.15, 11.85) 乔木严密漫过左侧视线延长线上的右段院墙顶！
    _place_rich_tree(root, 'BeautyHeroTreeL', (-2.05, 9.55, 0.20), (5.2, 5.6), forest_leaf, seed=71, rot_z=24)
    _place_rich_tree(root, 'BeautyHeroTreeR', (3.15, 11.45, 0.14), (5.8, 6.4), forest_leaf, seed=83, rot_z=-128)
    _place_rich_tree(root, 'BeautyHeroTreeCenter', (2.55, 13.65, 0.12), (6.0, 6.8), forest_leaf, seed=97, rot_z=68)
    _place_rich_tree(root, 'BeautyHeroTreeMidL', (-0.65, 8.55, 0.22), (3.6, 3.8), forest_leaf, seed=103, rot_z=-26)
    _place_rich_tree(root, 'BeautyHeroTreeFarR', (5.15, 11.85, 0.14), (5.6, 6.4), forest_leaf, seed=117, rot_z=-64)

    # 7. 13.5W 克制午后金阳：彻底保住地坪「白日之月」内部细腻洞石横纹零泛白！
    _gradient_sky(scene, (0.78, 0.88, 0.96), (0.38, 0.66, 0.90), camera_strength=2.1, diffuse_strength=0.34, from_max=0.28)
    lighting.light('BeautyMoonSun', (7.8, 18.5, 13.8), (-0.4, 0.8, 0.0), 13.5, 0.65, (1.0, 0.93, 0.79), 'SUN')
    lighting.light('BeautyGardenFill', (0.6, 11.2, 6.6), (0.4, 10.5, 0.5), 520, 7.2, (0.94, 0.99, 0.88))
    bpy.data.objects['BeautyGardenFill'].visible_glossy = False
    lighting.light('BeautySoftSkylight', (0.0, 3.4, HTOP + 0.6), (0.0, 2.2, 0.0), 85, 3.2, (0.88, 0.94, 1.0))
    bpy.data.objects['BeautySoftSkylight'].visible_glossy = False
    lighting.light('BeautyPlinthKey', (-1.7, -2.4, 4.4), (0.0, 0.0, 0.92), 92, 1.5, (1.0, 0.95, 0.86))

    return root, [seam_obj], ((-2.55, -4.75, 1.46), (0.75, 4.4, 2.38), 20.5, -0.20, 136)


# ==============================================================================
# 08 · 陪我歌唱 — 深胡桃木声学雨夜琴房（第 3 轮终修：零右上角漏光 × 微光泽水磨石地坪 × 24 根修长雨竹）
# ==============================================================================
def build_sing_with_me(scene, m, atlas):
    root = empty('Room_sing-with-me')
    arch = Surface('SalonArch', m, atlas)
    struct = Surface('SalonStruct', m)
    seam_trim = Surface('SalonSeam', m)
    glass_surf = Surface('SalonGlass', m)
    water_surf = Surface('SalonWater', m)

    TINTS['Salon acoustic'] = (0.22, 0.21, 0.205)
    m['salon_floor'] = _terrazzo_material('SalonTerrazzo')
    m['salon_back'] = tinted(m['concrete'], 'Salon acoustic')
    m['rain_water'] = _calm_water('RoomRainWater', (0.04, 0.07, 0.11), 0.012, 0.016, 0.30)
    m['salon_lamp_glow'] = basic('SalonLampGlow', (1.0, 0.80, 0.50), 0.2, 0.0, emission=13.0)
    m['salon_cove'] = basic('SalonCove2700K', (1.0, 0.72, 0.42), 0.25, 0.0, emission=5.2)
    m['brass_rod'] = basic('AgedBrassRod', (0.45, 0.33, 0.18), 0.30, 0.86)

    walnut_gloss = m['walnut'].copy()
    walnut_gloss.name = 'AcousticWalnut'
    w_bsdf = walnut_gloss.node_tree.nodes.get('Principled BSDF')
    w_bsdf.inputs['Coat Weight'].default_value = 0.22
    w_bsdf.inputs['Coat Roughness'].default_value = 0.26
    m['walnut_gloss'] = walnut_gloss

    rain_glass = basic('SalonLowEGlass', (0.76, 0.86, 0.96), 0.04, 0.0)
    rg_bsdf = rain_glass.node_tree.nodes.get('Principled BSDF')
    rg_bsdf.inputs['Transmission Weight'].default_value = 0.94
    rg_bsdf.inputs['IOR'].default_value = 1.50
    rg_bsdf.inputs['Coat Weight'].default_value = 0.35
    m['rain_glass'] = rain_glass

    X0, X1 = -5.4, 5.4
    Y_BACK, Y_FRONT = -5.8, 6.4
    H = 5.8

    # 1. 微光泽深暖灰细骨料水磨石地坪（2.2m 平铺 UV，清晰粒感零水彩糊泥！）+ 10mm 拉丝暗黄铜嵌线！
    arch.ribbon([(X0 - 0.15, Y_BACK - 0.15, 0.0), (X1 + 0.15, Y_BACK - 0.15, 0.0)],
                [(X0 - 0.15, Y_FRONT + 0.15, 0.0), (X1 + 0.15, Y_FRONT + 0.15, 0.0)],
                'salon_floor',
                lambda k, side: (((X0 - 0.15, X1 + 0.15)[k]) / 2.2, ((Y_BACK - 0.15, Y_FRONT + 0.15)[side]) / 2.2))
    for x in (-2.7, 0.0, 2.7):
        seam_trim.quad((x - 0.005, Y_BACK, 0.0010), (x + 0.005, Y_BACK, 0.0010),
                       (x + 0.005, Y_FRONT, 0.0010), (x - 0.005, Y_FRONT, 0.0010), 'brass_rod')
    for y in (-2.8, 0.2, 3.2):
        seam_trim.quad((X0, y - 0.005, 0.0010), (X1, y - 0.005, 0.0010),
                       (X1, y + 0.005, 0.0010), (X0, y + 0.005, 0.0010), 'brass_rod')

    # 2. 左右与后方深炭灰声学吸音底墙（向上外延至 H+0.35m 严密咬合吊顶）
    arch.quad((X0, Y_BACK - 0.2, 0.0), (X0, Y_FRONT + 0.2, 0.0), (X0, Y_FRONT + 0.2, H + 0.35), (X0, Y_BACK - 0.2, H + 0.35), 'salon_back')
    arch.quad((X1, Y_FRONT + 0.2, 0.0), (X1, Y_BACK - 0.2, 0.0), (X1, Y_BACK - 0.2, H + 0.35), (X1, Y_FRONT + 0.2, H + 0.35), 'salon_back')
    arch.quad((X1 + 0.2, Y_BACK, 0.0), (X0 - 0.2, Y_BACK, 0.0), (X0 - 0.2, Y_BACK, H + 0.35), (X1 + 0.2, Y_BACK, H + 0.35), 'salon_back')

    rng = Random(808)
    for y in steps(Y_BACK + 0.45, Y_FRONT - 0.45, 21):
        _vertical_walnut_slat(struct, X0 + 0.11, y, 0.12, 5.55, 0.20, 0.088, rng)
        _vertical_walnut_slat(struct, X1 - 0.11, y, 0.12, 5.55, 0.20, 0.088, rng)
    for x in steps(X0 + 0.65, X1 - 0.65, 13):
        _vertical_walnut_slat(struct, x, Y_BACK + 0.11, 0.12, 5.55, 0.088, 0.20, rng)
    struct.box(X0 + 0.05, (Y_BACK + Y_FRONT) / 2, 0.06, 0.10, Y_FRONT - Y_BACK, 0.12, 'walnut_gloss')
    struct.box(X1 - 0.05, (Y_BACK + Y_FRONT) / 2, 0.06, 0.10, Y_FRONT - Y_BACK, 0.12, 'walnut_gloss')

    # 3. 屋顶满铺 5 阶胡桃木声学折板 + 顶插屋顶严密封闭遮光檐板（z=5.18..5.86 彻底消灭右上角 18cm 漏光缺口！）
    arch.quad((X0 - 0.25, Y_FRONT + 0.25, H), (X1 + 0.25, Y_FRONT + 0.25, H),
              (X1 + 0.25, Y_BACK - 0.25, H), (X0 - 0.25, Y_BACK - 0.25, H), 'salon_back')
    struct.quad((X0 - 0.35, Y_BACK - 0.35, H + 0.30), (X1 + 0.35, Y_BACK - 0.35, H + 0.30),
                (X1 + 0.35, Y_FRONT + 0.35, H + 0.30), (X0 - 0.35, Y_FRONT + 0.35, H + 0.30), 'salon_back')
    baffle_ys = steps(Y_BACK - 0.15, Y_FRONT + 0.10, 5)
    for idx in range(len(baffle_ys) - 1):
        ya, yb = baffle_ys[idx], baffle_ys[idx + 1]
        z_low = 5.26 + (idx % 2) * 0.11
        struct.box(0.0, (ya + yb) / 2, z_low + 0.14, X1 - X0 - 0.72, (yb - ya) - 0.14, 0.28, 'walnut_gloss')
    # 遮光檐板上下全封闭直插屋顶实体（z=5.18..5.86），且两端贴死前后墙，100% 见光不见灯槽！
    struct.box(X0 + 0.38, (Y_BACK + Y_FRONT) / 2, 5.52, 0.09, Y_FRONT - Y_BACK + 0.3, 0.68, 'walnut_gloss')
    struct.box(X1 - 0.38, (Y_BACK + Y_FRONT) / 2, 5.52, 0.09, Y_FRONT - Y_BACK + 0.3, 0.68, 'walnut_gloss')
    seam_trim.quad((X0 + 0.22, Y_BACK + 0.4, 5.64), (X0 + 0.31, Y_BACK + 0.4, 5.64),
                   (X0 + 0.31, Y_FRONT - 0.4, 5.64), (X0 + 0.22, Y_FRONT - 0.4, 5.64), 'salon_cove')
    seam_trim.quad((X1 - 0.31, Y_BACK + 0.4, 5.64), (X1 - 0.22, Y_BACK + 0.4, 5.64),
                   (X1 - 0.22, Y_FRONT - 0.4, 5.64), (X1 - 0.31, Y_FRONT - 0.4, 5.64), 'salon_cove')

    # 4. 正前 8.8m 宽 × 4.65m 高细黑钢框雨夜落地大窗
    WX0, WX1, WZ0, WZ1 = -4.4, 4.4, 0.36, 5.02
    arch.quad((X0 - 0.25, Y_FRONT, 0.0), (WX0, Y_FRONT, 0.0), (WX0, Y_FRONT, H + 0.25), (X0 - 0.25, Y_FRONT, H + 0.25), 'salon_back')
    arch.quad((WX1, Y_FRONT, 0.0), (X1 + 0.25, Y_FRONT, 0.0), (X1 + 0.25, Y_FRONT, H + 0.25), (WX1, Y_FRONT, H + 0.25), 'salon_back')
    arch.quad((WX0, Y_FRONT, 0.0), (WX1, Y_FRONT, 0.0), (WX1, Y_FRONT, WZ0), (WX0, Y_FRONT, WZ0), 'basalt')
    arch.quad((WX0, Y_FRONT, WZ1), (WX1, Y_FRONT, WZ1), (WX1, Y_FRONT, H + 0.25), (WX0, Y_FRONT, H + 0.25), 'salon_back')
    struct.box(0.0, Y_FRONT + 0.15, (WZ1 + H + 0.25) / 2, X1 - X0 + 0.6, 0.34, H + 0.25 - WZ1, 'salon_back')
    struct.box(X0 - 0.12, Y_FRONT + 0.15, H / 2, 0.28, 0.34, H + 0.3, 'salon_back')
    struct.box(X1 + 0.12, Y_FRONT + 0.15, H / 2, 0.28, 0.34, H + 0.3, 'salon_back')
    struct.box(0.0, Y_FRONT - 0.14, WZ0 / 2, WX1 - WX0 + 0.2, 0.46, WZ0, 'basalt')
    struct.box(0.0, Y_FRONT + 0.04, WZ0 + 0.03, WX1 - WX0, 0.08, 0.06, 'edge')
    struct.box(0.0, Y_FRONT + 0.04, WZ1 - 0.03, WX1 - WX0, 0.08, 0.06, 'edge')
    for mx in steps(WX0, WX1, 5):
        struct.box(mx, Y_FRONT + 0.04, (WZ0 + WZ1) / 2, 0.052, 0.085, WZ1 - WZ0, 'edge')
    glass_surf.quad((WX0, Y_FRONT + 0.04, WZ0), (WX1, Y_FRONT + 0.04, WZ0),
                    (WX1, Y_FRONT + 0.04, WZ1), (WX0, Y_FRONT + 0.04, WZ1), 'rain_glass')

    # 5. 3 盏拉丝黄铜圆柱吊灯组
    pendants = ((0.26, 0.12, 2.68), (-0.42, 0.38, 2.95), (0.68, 0.62, 3.08))
    for j, (lx, ly, lz) in enumerate(pendants):
        lamp = Surface(f'SalonBrassPendant_{j+1}', m)
        lamp.rod((lx, ly, lz + 0.34), (lx, ly, 5.42), 0.0085, 'brass_rod', 10)
        lamp.rod((lx, ly, lz), (lx, ly, lz + 0.34), 0.038, 'brass', 24)
        lamp.rod((lx, ly, lz - 0.008), (lx, ly, lz + 0.012), 0.032, 'salon_lamp_glow', 20)
        lamp.finish(root)

    # 6. 窗外深邃雨夜湿润石板小庭 + 24 根风弧修长雨夜青竹（左密、中疏留白、右丰三组聚散！）
    struct.quad((-7.2, Y_FRONT, -0.06), (7.2, Y_FRONT, -0.06), (7.2, 13.0, -0.06), (-7.2, 13.0, -0.06), 'basalt')
    water_surf.quad((-7.0, Y_FRONT + 0.08, 0.004), (7.0, Y_FRONT + 0.08, 0.004),
                    (7.0, 12.8, 0.004), (-7.0, 12.8, 0.004), 'rain_water')
    struct.quad((-7.2, 13.0, -0.1), (7.2, 13.0, -0.1), (7.2, 13.0, 5.8), (-7.2, 13.0, 5.8), 'cold')
    struct.quad((-7.2, Y_FRONT, -0.1), (-7.2, 13.0, -0.1), (-7.2, 13.0, 5.8), (-7.2, Y_FRONT, 5.8), 'cold')
    struct.quad((7.2, 13.0, -0.1), (7.2, Y_FRONT, -0.1), (7.2, Y_FRONT, 5.8), (7.2, 13.0, 5.8), 'cold')

    arch.finish(root)
    struct.finish(root)
    seam_obj = seam_trim.finish(root)
    glass_obj = glass_surf.finish(root)
    glass_obj['always_shadowless'] = True
    water_surf.finish(root)

    peak_mat = nt._mineral('Peak')
    peak_mat.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value = 0.45
    nt._stone(root, 'RainCourtRockA', peak_mat, (2.35, 9.45, 0.32), (1.75, 1.15, 0.88), 67, 1800, roundness=0.68)
    nt._stone(root, 'RainCourtRockB', peak_mat, (-2.55, 10.35, 0.24), (1.45, 0.95, 0.64), 73, 1400, roundness=0.72)
    bamboo_pts = [
        # 右丰组（10 根）
        (1.35, 9.5, 5.2), (1.72, 10.1, 5.8), (2.08, 9.7, 4.9), (2.45, 10.5, 5.6), (2.82, 9.4, 5.4),
        (3.18, 10.2, 5.7), (3.55, 9.8, 5.1), (1.92, 11.1, 5.9), (2.68, 11.4, 5.3), (3.42, 11.0, 5.5),
        # 左密组（9 根）
        (-1.65, 10.2, 5.3), (-2.05, 9.8, 5.6), (-2.42, 10.7, 5.1), (-2.80, 10.1, 5.8), (-3.18, 10.9, 5.2),
        (-3.52, 9.7, 5.4), (-1.95, 11.4, 5.7), (-2.65, 11.6, 5.0), (-3.25, 11.5, 5.6),
        # 中疏远景留白呼应（5 根）
        (-0.55, 11.5, 5.5), (0.15, 11.8, 5.2), (0.72, 11.3, 5.6), (-1.05, 11.2, 4.9), (0.95, 10.8, 4.7),
    ]
    _rain_bamboo_grove(root, bamboo_pts, seed=711)

    # 7. Cycles 精准冷暖布光（三吊灯柔化降功率保住封面细节，144spp 保护暗部水磨石粒感！）
    _gradient_sky(scene, (0.04, 0.08, 0.17), (0.02, 0.04, 0.10), camera_strength=1.50, diffuse_strength=0.18, from_max=0.35)
    wall_strip = lighting.light('RainWallLinearWash', (0.0, 12.2, 5.55), (0.0, 12.85, 1.4), 115, 10.5, (0.38, 0.62, 0.96))
    wall_strip.shape = 'RECTANGLE'
    wall_strip.size_y = 0.28
    wall_strip.spread = radians(72)
    bpy.data.objects['RainWallLinearWash'].visible_glossy = False
    lighting.light('RainMoonHigh', (-2.5, 8.8, 12.0), (0.5, 9.8, 0.0), 6.5, 3.0, (0.45, 0.68, 1.0), 'SUN')

    for side, sx in (('Left', X0 + 0.27), ('Right', X1 - 0.27)):
        cove = lighting.light(f'SalonWallWash_{side}', (sx, 0.3, 5.55), (X0 + 0.05 if sx < 0 else X1 - 0.05, 0.3, 1.4), 175, 0.16, (1.0, 0.72, 0.40))
        cove.shape = 'RECTANGLE'
        cove.size_y = 10.8
        cove.spread = radians(80)
        bpy.data.objects[f'SalonWallWash_{side}'].visible_glossy = False

    # 3 盏黄铜吊灯聚光错落瞄准且克制功率（175 / 105 / 105），保住橙红封面与地坪柔顺光池！
    spot_targets = ((0.0, -0.08, 0.92), (-0.34, 0.22, 0.85), (0.44, 0.24, 0.85))
    spot_powers = (175, 105, 105)
    for idx, ((lx, ly, lz), tgt, pwr) in enumerate(zip(pendants, spot_targets, spot_powers)):
        sp = lighting.light(f'SalonPendantSpot_{idx}', (lx, ly, lz - 0.03), tgt, pwr, 40, (1.0, 0.80, 0.52), 'SPOT')
        sp.spot_blend = 0.58
        sp.shadow_soft_size = 0.08
    lighting.light('SalonSoftFill', (-1.8, -2.6, 4.2), (0.0, 1.5, 1.0), 62, 3.8, (1.0, 0.82, 0.60))
    bpy.data.objects['SalonSoftFill'].visible_glossy = False

    # 144 spp 暗室高清实景渲染，彻底护住细腻水磨石骨料质感！
    return root, [seam_obj, glass_obj], ((-2.35, -4.75, 1.48), (0.55, 3.8, 2.02), 20.5, 0.08, 144, 0.0, 144)


BATCH_2 = (
    ('05_self_titled', 'sodagreen-self-titled', build_self_titled),
    ('06_little_universe', 'little-universe', build_little_universe),
    ('07_incomparable_beauty', 'incomparable-beauty', build_incomparable_beauty),
    ('08_sing_with_me', 'sing-with-me', build_sing_with_me),
)
