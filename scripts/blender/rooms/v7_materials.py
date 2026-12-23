"""v7.0 十二流派电影实景片场专属高精 PBR 材质与艺术贴图库（第 2 轮大师写实精修版）。

支持：
- 优先加载 Nano Banana 电影级美术原画（scripts/blender/cache/v7_art/）；
- 伦敦红砖厂房：维多利亚古红砖、宽窄哑光旧橡木地板、磨损复古暗红波斯地毯、菱格音箱网布；
- 北京四合院：老青灰砖、哑光古方砖墁地、哑光老陶筒瓦（告别彩钢板反光）、风化青灰老条石、
  温润古朱漆、深紫檀雕花木、柔暖桑皮窗纸、高精双裂扇形金黄银杏叶图集。
"""
from math import cos, pi, sin
from pathlib import Path
import bpy
import numpy as np

import materials as base_mat
import surfaces
import nature_trees as nt
from finishes import basic

_CACHE = Path(__file__).resolve().parent.parent / 'cache' / 'v7_pbr'
_ART_DIR = Path(__file__).resolve().parent.parent / 'cache' / 'v7_art'
_SIZE = 1024
_U = np.arange(_SIZE, dtype=np.float32)[None, :] / _SIZE
_V = _U.T


def _unit(x):
    return np.clip(x, 0.0, 1.0)


def _save_png(path: Path, pixels: np.ndarray, alpha=False):
    h, w = pixels.shape[:2]
    img = bpy.data.images.new(path.stem, width=w, height=h, alpha=alpha, is_data=True)
    try:
        if alpha:
            rgba = _unit(pixels).astype(np.float32)
        else:
            rgba = np.ones((h, w, 4), np.float32)
            if pixels.ndim == 2:
                rgba[:, :, :3] = _unit(pixels)[..., None]
            else:
                rgba[:, :, :3] = _unit(pixels)
        img.pixels.foreach_set(rgba.ravel())
        img.filepath_raw = str(path)
        img.file_format = 'PNG'
        img.save()
    finally:
        bpy.data.images.remove(img)


def _pbr_material(key, recipe, scale=2.0, coat=0.0, coat_rough=0.25, normal_strength=1.0, flat_bake=False):
    _CACHE.mkdir(parents=True, exist_ok=True)
    surfaces.SCALE[key] = scale
    paths = [_CACHE / f'{key}_{k}.png' for k in ('BaseColor', 'Roughness', 'Normal')]
    src_mtime = Path(__file__).stat().st_mtime_ns
    if any(not p.exists() or p.stat().st_mtime_ns < src_mtime for p in paths):
        col, rough, height = recipe()
        _save_png(paths[0], col)
        _save_png(paths[1], rough)
        _save_png(paths[2], base_mat._normal(height))

    mat = bpy.data.materials.new(f'V7_{key}')
    mat.use_nodes = True
    if flat_bake:
        mat['bake_flat_normal'] = True
    tree = mat.node_tree
    nodes, link = tree.nodes, tree.links.new
    bsdf = nodes.get('Principled BSDF')
    if coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = coat_rough
    uv = nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    nmap = nodes.new('ShaderNodeNormalMap')
    nmap.uv_map = 'UVMap'
    nmap.inputs['Strength'].default_value = normal_strength
    link(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    for idx, (path, target) in enumerate(zip(paths, (bsdf.inputs['Base Color'], bsdf.inputs['Roughness'], nmap.inputs['Color']))):
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(str(path), check_existing=True)
        tex.image.colorspace_settings.name = 'sRGB' if idx == 0 else 'Non-Color'
        link(uv.outputs['UV'], tex.inputs['Vector'])
        link(tex.outputs['Color'], target)
    return mat


def _external_or_fallback_art(key, filename, fallback_recipe, rough=0.42, emission_strength=0.0, coat=0.0):
    """优先加载高精美术原画（v7_art/<filename>），缺省时回退程序化贴图。"""
    _ART_DIR.mkdir(parents=True, exist_ok=True)
    art_path = _ART_DIR / filename
    if not art_path.exists():
        _CACHE.mkdir(parents=True, exist_ok=True)
        art_path = _CACHE / f'{key}_Fallback.png'
        src_mtime = Path(__file__).stat().st_mtime_ns
        if not art_path.exists() or art_path.stat().st_mtime_ns < src_mtime:
            _save_png(art_path, fallback_recipe())

    mat = bpy.data.materials.new(f'V7_{key}')
    mat.use_nodes = True
    tree = mat.node_tree
    nodes, link = tree.nodes, tree.links.new
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = rough
    if coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.22
    uv = nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(art_path), check_existing=True)
    tex.image.colorspace_settings.name = 'sRGB'
    tex.extension = 'CLIP'
    link(uv.outputs['UV'], tex.inputs['Vector'])
    link(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if emission_strength > 0:
        link(tex.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat


# ==============================================================================
# 伦敦红砖工业摇滚厂房专属 PBR 配方
# ==============================================================================
def _recipe_london_brick():
    rows, cols = 16, 6
    row_f = _V * rows
    row_i = np.floor(row_f).astype(np.int32)
    u_shift = (_U * cols + (row_i % 2) * 0.5) % cols
    col_i = np.floor(u_shift).astype(np.int32)
    fu = u_shift - col_i
    fv = row_f - row_i

    rng = np.random.default_rng(202)
    brick_shade = rng.uniform(-1.0, 1.0, (rows, cols)).astype(np.float32)
    brick_warm = rng.uniform(-1.0, 1.0, (rows, cols)).astype(np.float32)
    brick_soot = (rng.random((rows, cols)) < 0.24).astype(np.float32) * rng.uniform(0.35, 0.95, (rows, cols)).astype(np.float32)

    jitter = 0.013 * base_mat._noise(203, 36, 48)
    mortar_u = np.minimum(fu, 1.0 - fu) + jitter
    mortar_v = np.minimum(fv, 1.0 - fv) + jitter * 1.4
    is_brick = _unit(np.minimum((mortar_u - 0.025) / 0.014, (mortar_v - 0.068) / 0.032))

    clay_coarse = base_mat._noise(204, 24, 32)
    clay_fine = base_mat._noise(205, 180, 220)
    pits = _unit(-base_mat._noise(206, 280, 320) - 1.12)
    efflorescence = _unit(base_mat._noise(207, 6, 8) * 0.65 + base_mat._noise(208, 24) * 0.35 - 0.70)

    s_val = brick_shade[row_i % rows, col_i % cols]
    w_val = brick_warm[row_i % rows, col_i % cols]
    soot_val = brick_soot[row_i % rows, col_i % cols]

    r = 0.42 + 0.095 * s_val + 0.04 * w_val + 0.035 * clay_coarse + 0.022 * clay_fine - 0.14 * soot_val - 0.12 * pits
    g = 0.19 + 0.048 * s_val - 0.015 * w_val + 0.020 * clay_coarse + 0.015 * clay_fine - 0.07 * soot_val - 0.06 * pits
    b = 0.135 + 0.035 * s_val - 0.015 * w_val + 0.015 * clay_coarse + 0.012 * clay_fine - 0.045 * soot_val - 0.04 * pits
    brick_rgb = np.stack((r, g, b), axis=-1)
    brick_rgb = brick_rgb * (1.0 - 0.30 * efflorescence[..., None]) + np.array([0.70, 0.66, 0.62], np.float32) * (0.30 * efflorescence[..., None])

    mortar_n = base_mat._noise(209, 240)
    mortar_rgb = np.stack((0.30 + 0.032 * mortar_n, 0.28 + 0.030 * mortar_n, 0.26 + 0.028 * mortar_n), axis=-1)
    col = mortar_rgb * (1.0 - is_brick[..., None]) + brick_rgb * is_brick[..., None]

    rough = 0.90 * (1.0 - is_brick) + _unit(0.76 + 0.07 * clay_coarse + 0.09 * pits + 0.05 * soot_val) * is_brick
    height = 0.54 * is_brick + 0.065 * clay_coarse * is_brick + 0.03 * clay_fine - 0.20 * pits * is_brick
    return _unit(col), _unit(rough), height


def _recipe_factory_oak():
    # 2.8m 旧厂房哑光油蜡宽窄错拼老橡木地板（细腻木缝 + 真实踩踏哑光磨损，绝不塑料！）
    boards = 10
    bf = _V * boards
    bi = np.floor(bf).astype(np.int32)
    fv = bf - bi
    rng = np.random.default_rng(215)
    offsets = rng.uniform(0.0, 1.0, boards).astype(np.float32)
    u_b = (_U * 1.5 + offsets[bi % boards]) % 1.0
    end_seam = np.minimum(u_b, 1.0 - u_b)
    side_seam = np.minimum(fv, 1.0 - fv)
    plank_mask = _unit(np.minimum((side_seam - 0.008) / 0.010, (end_seam - 0.003) / 0.004))

    plank_id = (bi * 11 + np.floor(_U * 1.5 + offsets[bi % boards]).astype(np.int32)) % 29
    tone_var = rng.uniform(-1.0, 1.0, 29).astype(np.float32)[plank_id]

    v_warp = _V + 0.020 * base_mat._noise(216, 3, 6) + 0.005 * base_mat._noise(217, 11, 21)
    grain = base_mat._noise(218, 4, 150, v_warp)
    fiber = base_mat._noise(219, 18, 420, v_warp)
    wear = _unit(base_mat._noise(220, 5, 6) * 0.55 + 0.5)
    scuff = _unit(base_mat._noise(221, 32, 8) - 0.45)

    r = 0.27 + 0.052 * tone_var + 0.032 * grain + 0.016 * fiber + 0.024 * scuff
    g = 0.175 + 0.036 * tone_var + 0.022 * grain + 0.011 * fiber + 0.018 * scuff
    b = 0.115 + 0.022 * tone_var + 0.014 * grain + 0.007 * fiber + 0.012 * scuff
    wood = np.stack((r, g, b), axis=-1)
    seam_rgb = np.array([0.095, 0.072, 0.056], np.float32)
    col = seam_rgb * (1.0 - plank_mask[..., None]) + wood * plank_mask[..., None]

    # 真实陈旧哑光木地板粗糙度（0.48..0.68），彻底消除塑料反光
    rough = 0.78 * (1.0 - plank_mask) + _unit(0.48 + 0.15 * wear + 0.05 * grain + 0.06 * scuff) * plank_mask
    height = 0.16 * plank_mask + 0.026 * grain * plank_mask + 0.014 * fiber * plank_mask
    return _unit(col), _unit(rough), height


def _recipe_persian_rug():
    """1024×1024 伦敦录音室低饱和复古做旧暗酒红波斯织物地毯（柔和暗纹、细腻经纬肌理、无廉价黄黑点！）。"""
    u = _U * 2.0 - 1.0  # -1..1
    v = _V * 2.0 - 1.0
    au, av = np.abs(u), np.abs(v)
    edge = np.maximum(au, av)

    # 细腻羊毛绒头与经纬织造微纹
    weave_x = np.sin(_U * 2 * pi * 280)
    weave_y = np.sin(_V * 2 * pi * 280)
    pile = 0.5 + 0.5 * (weave_x * weave_y)
    # 多八度自然做旧褪色云斑（模拟数十年踩踏磨白与旧染不均）
    fade_n = _unit(0.45 + 0.35 * base_mat._noise(231, 4, 5) + 0.28 * base_mat._noise(232, 13, 15) + 0.14 * base_mat._noise(233, 38, 42))
    motif_n = base_mat._noise(234, 18, 24) * 0.5 + base_mat._noise(235, 42, 54) * 0.5

    # 克制高级的复古波斯低饱和色板（完全不刺眼、不抢主角 C 位！）
    burgundy = np.array([0.23, 0.068, 0.062], np.float32)   # 暗茜草酒红底
    slate_navy = np.array([0.085, 0.095, 0.130], np.float32) # 烟灰藏青
    antique_gold = np.array([0.38, 0.28, 0.165], np.float32) # 陈旧古金驼色
    warm_taupe = np.array([0.46, 0.40, 0.33], np.float32)    # 做旧泛白暖驼
    charcoal_ink = np.array([0.075, 0.045, 0.045], np.float32)

    col = np.broadcast_to(burgundy, (_SIZE, _SIZE, 3)).copy()

    # 1. 细腻全铺暗纹卷草底花（赫拉提 Herati 微花菱网，极具真实波斯手工地毯密度！）
    herati_wave = np.sin(u * pi * 22 + 0.6 * np.sin(v * pi * 16)) * np.sin(v * pi * 22 + 0.6 * np.sin(u * pi * 16))
    herati_fine = np.cos((u + v) * pi * 34) * np.cos((u - v) * pi * 34)
    col = np.where((herati_wave > 0.36)[..., None], col * 0.62 + antique_gold * 0.38, col)
    col = np.where((herati_fine > 0.62)[..., None], col * 0.68 + slate_navy * 0.32, col)
    col = np.where(((herati_wave < -0.45) & (motif_n > 0.1))[..., None], col * 0.72 + warm_taupe * 0.28, col)

    # 2. 典雅细多层传统边框（藏青宽边内织古金藤蔓细纹，绝无大黄黑圆点！）
    b_guard_in = (edge > 0.72) & (edge <= 0.755)
    b_main = (edge > 0.755) & (edge < 0.905)
    b_guard_out = (edge >= 0.905) & (edge < 0.94)
    b_selvedge = edge >= 0.94

    col[b_guard_in] = warm_taupe * 0.62 + antique_gold * 0.38
    col[b_main] = slate_navy
    # 主边框内精细藤蔓缠枝与小莲花（高频细密，远看融合为高级古毯肌理！）
    vine = np.sin((u + v) * pi * 28) * np.sin((u - v) * pi * 28)
    petal_ring = (np.abs(np.sin(u * pi * 18) * np.sin(v * pi * 18)) > 0.54)
    col[b_main & (vine > 0.28)] = antique_gold * 0.72 + warm_taupe * 0.28
    col[b_main & petal_ring] = burgundy * 0.68 + antique_gold * 0.32
    col[b_guard_out] = antique_gold * 0.60 + burgundy * 0.40
    # 细微暗线分割
    fine_lines = (np.abs(edge - 0.72) < 0.005) | (np.abs(edge - 0.755) < 0.005) | (np.abs(edge - 0.905) < 0.005) | (np.abs(edge - 0.94) < 0.005)
    col[fine_lines] = charcoal_ink
    col[b_selvedge] = warm_taupe * 0.55 + charcoal_ink * 0.45

    # 3. 柔和古典波斯八角星花中心徽章（带有机波形花边，告别像素硬直菱形！）
    theta = np.arctan2(v, u)
    r_ell = np.sqrt((u * 1.18) ** 2 + (v * 0.88) ** 2)
    scallop = 0.042 * np.cos(theta * 8.0) + 0.018 * np.cos(theta * 16.0)
    med_outer = (r_ell + scallop) < 0.40
    med_rim = (r_ell + scallop >= 0.37) & (r_ell + scallop < 0.405)
    med_inner = (r_ell + scallop * 0.7) < 0.20
    med_filigree = med_outer & ((np.cos(theta * 12.0) * np.sin(r_ell * 46.0)) > 0.34)
    col[med_outer] = slate_navy * 0.78 + burgundy * 0.22
    col[med_filigree] = antique_gold * 0.75 + warm_taupe * 0.25
    col[med_inner] = burgundy * 1.05
    col[med_inner & (np.abs(herati_fine) > 0.48)] = antique_gold * 0.72 + warm_taupe * 0.28
    col[med_rim] = antique_gold * 0.82 + charcoal_ink * 0.18

    # 4. 柔和自然旧化褪色与羊毛织造光影肌理（压轻发黄污斑，保持波斯中心徽章与卷草纹锐利清晰！）
    col = col * (0.88 + 0.16 * pile[..., None])
    col = col * (1.0 - 0.14 * fade_n[..., None]) + warm_taupe * (0.09 * fade_n[..., None])
    col *= 0.90

    rough = _unit(0.86 + 0.06 * fade_n - 0.04 * pile)
    height = 0.22 * pile + 0.04 * (edge < 0.94).astype(np.float32) + 0.02 * motif_n
    return _unit(col), rough, height


def _recipe_speaker_grille():
    s = 512
    u = np.arange(s, dtype=np.float32)[None, :] / s
    v = u.T
    d1 = np.sin((u + v) * 2 * pi * 64)
    d2 = np.sin((u - v) * 2 * pi * 64)
    weave = 0.5 + 0.5 * (d1 * d2)
    # 沉稳深炭黑金属编织网罩（彻底告别返听音箱斜面发浅灰白水泥感！）
    base = 0.032 + 0.028 * weave
    col = np.stack((base * 1.03, base, base * 0.96), axis=-1)
    rough = 0.72 - 0.16 * weave
    height = 0.24 * weave
    return _unit(col), _unit(rough), height


# ==============================================================================
# 北京深秋朱漆青砖四合院书阁专属 PBR 配方
# ==============================================================================
def _recipe_beijing_grey_brick():
    rows, cols = 18, 6
    row_f = _V * rows
    row_i = np.floor(row_f).astype(np.int32)
    u_shift = (_U * cols + (row_i % 2) * 0.5) % cols
    col_i = np.floor(u_shift).astype(np.int32)
    fu, fv = u_shift - col_i, row_f - row_i

    rng = np.random.default_rng(303)
    shade = rng.uniform(-1.0, 1.0, (rows, cols)).astype(np.float32)
    warm = rng.uniform(-1.0, 1.0, (rows, cols)).astype(np.float32)
    jitter = 0.008 * base_mat._noise(304, 34, 42)
    is_brick = _unit(np.minimum((np.minimum(fu, 1.0 - fu) + jitter - 0.018) / 0.011,
                                (np.minimum(fv, 1.0 - fv) + jitter * 1.3 - 0.052) / 0.025))

    grain = base_mat._noise(305, 36, 44)
    fine = base_mat._noise(306, 220, 260)
    s_v = shade[row_i % rows, col_i % cols]
    w_v = warm[row_i % rows, col_i % cols]

    base_v = 0.34 + 0.058 * s_v + 0.024 * grain + 0.015 * fine
    brick = np.stack((base_v + 0.008 * w_v, base_v + 0.004 * w_v, base_v + 0.014 - 0.006 * w_v), axis=-1)
    mortar = np.full((_SIZE, _SIZE, 3), [0.54, 0.53, 0.51], np.float32) + 0.022 * fine[..., None]
    col = mortar * (1.0 - is_brick[..., None]) + brick * is_brick[..., None]

    rough = 0.90 * (1.0 - is_brick) + _unit(0.80 + 0.06 * grain) * is_brick
    height = 0.40 * is_brick + 0.032 * grain * is_brick + 0.018 * fine
    return _unit(col), _unit(rough), height


def _recipe_beijing_floor_tile():
    # 2.4m 北京哑光古方砖墁地（彻底告别现代抛光瓷砖反光与死黑粗缝！）
    n = 4
    uf, vf = _U * n, _V * n
    ui, vi = np.floor(uf).astype(np.int32), np.floor(vf).astype(np.int32)
    fu, fv = uf - ui, vf - vi
    is_tile = _unit(np.minimum((np.minimum(fu, 1.0 - fu) - 0.008) / 0.008,
                               (np.minimum(fv, 1.0 - fv) - 0.008) / 0.008))

    rng = np.random.default_rng(311)
    t_var = rng.uniform(-1.0, 1.0, (n, n)).astype(np.float32)[vi % n, ui % n]
    mottle = base_mat._noise(312, 10, 10)
    grit = base_mat._noise(313, 180, 180)
    dust = _unit(base_mat._noise(314, 16, 16) * 0.5 + 0.35)

    g = 0.34 + 0.040 * t_var + 0.025 * mottle + 0.014 * grit
    tile = np.stack((g + 0.012 * dust, g + 0.009 * dust, g + 0.012 - 0.006 * dust), axis=-1)
    grout = np.full((_SIZE, _SIZE, 3), [0.24, 0.235, 0.225], np.float32)
    col = grout * (1.0 - is_tile[..., None]) + tile * is_tile[..., None]

    rough = 0.88 * (1.0 - is_tile) + _unit(0.66 + 0.09 * mottle + 0.08 * dust) * is_tile
    height = 0.16 * is_tile + 0.024 * mottle * is_tile + 0.014 * grit
    return _unit(col), _unit(rough), height


def _recipe_beijing_stone():
    # 哑光风化老北京青灰条石（十字甬路与石柱础专用，绝不直射过曝死白！）
    mottle = base_mat._noise(317, 8, 8) + 0.45 * base_mat._noise(318, 28, 28)
    grit = base_mat._noise(319, 220, 220)
    v = 0.42 + 0.042 * mottle + 0.018 * grit
    col = np.stack((v + 0.006, v + 0.005, v), axis=-1)
    rough = _unit(0.76 + 0.08 * mottle + 0.04 * grit)
    height = 0.04 * mottle + 0.02 * grit
    return _unit(col), rough, height


def _recipe_matte_clay_tile():
    # 哑光老北京青灰陶筒瓦（横向搭接瓦片阶梯 + 自然炭灰窑变，彻底告别蓝色彩钢板！）
    laps = 12
    vf = _V * laps
    vi = np.floor(vf).astype(np.int32)
    fv = vf - vi
    lap_step = _unit((fv - 0.05) / 0.05)
    rng = np.random.default_rng(325)
    row_var = rng.uniform(-1.0, 1.0, laps).astype(np.float32)[vi % laps]
    weather = base_mat._noise(326, 12, 16)
    grit = base_mat._noise(327, 160, 160)
    g = 0.21 + 0.028 * row_var + 0.024 * weather + 0.012 * grit - 0.05 * (1.0 - lap_step)
    col = np.stack((g, g + 0.004, g + 0.009), axis=-1)
    rough = _unit(0.80 + 0.08 * weather + 0.04 * grit)
    height = 0.35 * fv + 0.04 * weather
    return _unit(col), rough, height


def _recipe_cinnabar_lacquer():
    # 温润传统北京大漆朱红木柱（细腻顺直木纹 + 克制半哑包浆，绝无塑料感！）
    u_w = _U + 0.010 * base_mat._noise(321, 5, 3)
    grain = base_mat._noise(322, 120, 4, u_w)
    age = base_mat._noise(323, 10, 12)
    r = 0.39 + 0.024 * grain + 0.022 * age
    g = 0.088 + 0.010 * grain + 0.009 * age
    b = 0.068 + 0.008 * grain + 0.007 * age
    col = np.stack((r, g, b), axis=-1)
    rough = _unit(0.49 + 0.065 * age + 0.025 * grain)
    height = 0.020 * grain + 0.012 * age
    return _unit(col), rough, height


def _recipe_rosewood_carved():
    v = _V + 0.018 * base_mat._noise(331, 2, 5)
    grain = base_mat._noise(332, 3, 120, v)
    fiber = base_mat._noise(333, 12, 360, v)
    r = 0.24 + 0.036 * grain + 0.018 * fiber
    g = 0.118 + 0.020 * grain + 0.010 * fiber
    b = 0.074 + 0.013 * grain + 0.007 * fiber
    col = np.stack((r, g, b), axis=-1)
    rough = _unit(0.48 + 0.065 * grain)
    height = 0.024 * grain + 0.014 * fiber
    return _unit(col), rough, height


def _cover_art_material(key, cover_filename, rough=0.34, emission_strength=0.12, coat=0.18):
    """直接以无拉伸高保真方式装裱展馆官方高清专辑原画（public/covers/<filename>）。"""
    root_dir = Path(__file__).resolve().parent.parent.parent.parent
    cover_path = root_dir / 'public' / 'covers' / cover_filename
    mat = bpy.data.materials.new(f'V7_{key}')
    mat.use_nodes = True
    tree = mat.node_tree
    nodes, link = tree.nodes, tree.links.new
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = rough
    if coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.24
    uv = nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(cover_path), check_existing=True)
    tex.image.colorspace_settings.name = 'sRGB'
    tex.extension = 'CLIP'
    link(uv.outputs['UV'], tex.inputs['Vector'])
    link(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if emission_strength > 0:
        link(tex.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat


def _recipe_song_ink_landscape():
    """1024×1024 宋元院体「洒金古宣纸纯水墨远山云岚长卷」（零假汉字、零简笔画、高级故宫留白意境！）。"""
    s = 1024
    y, x = np.mgrid[:s, :s].astype(np.float32) / s  # y=0 底, y=1 顶
    # 1. 温润陈旧泛金手工宣纸纤维底纹（横竖细纤维 + 柔和茶色古旧晕染）
    fiber = base_mat._noise(341, 6, 128) * 0.55 + base_mat._noise(342, 96, 12) * 0.45
    stain = base_mat._noise(343, 4, 4) * 0.65 + base_mat._noise(344, 11, 11) * 0.35
    paper = np.zeros((s, s, 3), np.float32)
    paper[..., 0] = 0.87 + 0.022 * fiber + 0.032 * stain
    paper[..., 1] = 0.80 + 0.020 * fiber + 0.028 * stain
    paper[..., 2] = 0.66 + 0.016 * fiber + 0.024 * stain

    # 2. 五重宋画米芾云山水墨叠峦（由远及近，多八度自然山脊起伏 + 湿润水墨笔晕 + 山脚云岚留白！）
    u_x = x[0, :]
    layers = [
        # (基线高, 起伏幅, 频率, 相位, 墨色RGB, 最大不透明度, 雾底高度)
        (0.56, 0.14, 1.35, 0.4, (0.58, 0.57, 0.53), 0.34, 0.38),
        (0.45, 0.13, 1.85, 2.1, (0.45, 0.44, 0.41), 0.46, 0.27),
        (0.35, 0.11, 2.30, 3.8, (0.33, 0.33, 0.31), 0.60, 0.18),
        (0.25, 0.095, 2.85, 0.9, (0.23, 0.23, 0.21), 0.72, 0.10),
        (0.16, 0.075, 3.40, 5.1, (0.15, 0.15, 0.14), 0.82, 0.03),
    ]
    ink_wash_n = base_mat._noise(345, 16, 16) * 0.55 + base_mat._noise(346, 48, 48) * 0.45
    for idx, (base_h, amp, freq, phase, rgb, max_a, mist_y) in enumerate(layers):
        # 构造连续自然起伏山脊轮廓
        ridge_1d = (base_h
                    + amp * np.sin(u_x * pi * freq + phase) * (0.55 + 0.45 * np.sin(u_x * pi * 0.95 + 0.3))
                    + amp * 0.42 * np.cos(u_x * pi * freq * 2.15 - phase * 0.7)
                    + amp * 0.18 * np.sin(u_x * pi * freq * 4.7 + idx * 1.9)
                    + amp * 0.07 * np.cos(u_x * pi * freq * 9.3 + idx))
        ridge = ridge_1d[None, :] + 0.012 * ink_wash_n
        # 山脊上方锐润柔和过渡，下方自然消融于云雾留白
        below = _unit((ridge - y) / 0.018)
        depth_in = _unit((ridge - y) / 0.18)
        mist_fade = _unit((y - mist_y) / 0.13)
        # 山脊线笔触浓墨 + 内部淡墨晕染肌理
        ridge_edge = np.exp(-((np.maximum(0.0, ridge - y) / 0.045) ** 2)) * 0.35
        alpha = below * mist_fade * max_a * (0.62 + 0.38 * ridge_edge + 0.16 * ink_wash_n)
        alpha = np.clip(alpha, 0.0, 0.92)
        # 近山微染极克制青绿/秋赭石矿物色
        tint = np.array(rgb, np.float32) + np.array([0.04, 0.025, -0.01], np.float32) * (1.0 - depth_in[..., None]) * (0.25 if idx >= 2 else 0.0)
        paper = paper * (1.0 - alpha[..., None]) + tint * alpha[..., None]

    # 3. 淡淡金秋云霞暖晕（上部留白处极温柔古金泛光）
    sky_glow = np.exp(-(((x - 0.68) / 0.32) ** 2 + ((y - 0.76) / 0.22) ** 2)) * 0.14
    paper += np.array([0.16, 0.10, -0.02], np.float32) * sky_glow[..., None]

    # 4. 传统宫廷古宣纸「洒金」微细碎金箔点点（绝非杂点，极其典雅！）
    rng = np.random.default_rng(348)
    for _ in range(180):
        fx = int(rng.integers(24, s - 24))
        fy = int(rng.integers(24, s - 24))
        fw = int(rng.integers(2, 6))
        fh = int(rng.integers(2, 5))
        paper[fy:fy + fh, fx:fx + fw] = paper[fy:fy + fh, fx:fx + fw] * 0.42 + np.array([0.88, 0.72, 0.30], np.float32) * 0.58

    # 5. 左下留白处一枚极其工整雅致的朱砂小篆印章（严禁任何随机假字！）
    sx, sy, sw = 0.095, 0.72, 0.022
    seal_outer = (np.abs(x - sx) < sw) & (np.abs(y - sy) < sw)
    seal_inner = (np.abs(x - sx) < sw * 0.76) & (np.abs(y - sy) < sw * 0.76)
    seal_grid = seal_inner & ((np.abs(np.sin((x - sx) * 280)) < 0.26) | (np.abs(np.sin((y - sy) * 280)) < 0.26))
    paper[seal_outer] = np.array([0.70, 0.13, 0.09], np.float32)
    paper[seal_grid] = np.array([0.89, 0.82, 0.68], np.float32)

    # 6. 古典极细双线织锦装裱内边
    edge = np.maximum(np.abs(x - 0.5), np.abs(y - 0.5)) * 2.0
    paper[edge > 0.962] = paper[edge > 0.962] * 0.78 + np.array([0.52, 0.44, 0.30], np.float32) * 0.22
    paper[(edge > 0.944) & (edge < 0.952)] = np.array([0.46, 0.36, 0.22], np.float32)
    return _unit(paper)


def ginkgo_foliage_material(name='Leaves_BeijingGinkgo'):
    """高精真实双裂扇形金黄银杏叶图集（带放射叶脉与深浅秋金透光 SSS）。"""
    size = 256
    y, x = (np.mgrid[:size, :size] + 0.5) / size
    x -= 0.5
    palette = [(232, 174, 32), (246, 198, 48), (198, 134, 22)]
    tiles = []
    for variant in range(3):
        tile = np.zeros((size, size, 4), float)
        stem = (y > 0.02) & (y < 0.24) & (np.abs(x) < 0.015)
        tile[stem, :3] = np.asarray(palette[variant]) * 0.62
        tile[stem, 3] = 255
        dy = y - 0.20
        dx = x
        r = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dx, np.maximum(1e-5, dy))
        max_ang = 1.06 - 0.06 * variant
        notch = 0.12 * np.exp(-((ang / 0.11) ** 2))
        ripple = 0.028 * np.sin(ang * 14.0 + variant * 1.5)
        r_max = 0.68 - notch + ripple
        mask = (dy > 0.0) & (np.abs(ang) < max_ang) & (r < r_max)
        veins = 0.12 * (np.cos(ang * 38.0) ** 2)
        shade = 0.74 + 0.32 * (r / 0.68) + veins
        tile[mask, :3] = np.asarray(palette[variant]) * shade[mask, None]
        tile[mask, 3] = 255
        tiles.append(tile)
    mat = nt._material(name, np.concatenate(tiles, axis=1), 0.46, clip=True)
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Subsurface Weight'].default_value = 0.38
    bsdf.inputs['Subsurface Scale'].default_value = 0.035
    return mat


def _recipe_xuan_window():
    """柔和温润桑皮窗纸（带细腻植物纤维、窗格边缘柔和暗晕与上部天光暖透渐变，告别扁平纯白块！）。"""
    fiber = base_mat._noise(361, 10, 140) * 0.55 + base_mat._noise(362, 120, 16) * 0.45
    cloud = base_mat._noise(363, 4, 5) * 0.65 + base_mat._noise(364, 14, 14) * 0.35
    # 上部透入自然秋阳天光略暖亮，下部渐柔沉稳
    grad_v = 0.86 + 0.18 * _V
    r = (0.84 + 0.028 * cloud + 0.018 * fiber) * grad_v
    g = (0.75 + 0.024 * cloud + 0.015 * fiber) * grad_v
    b = (0.58 + 0.018 * cloud + 0.012 * fiber) * grad_v
    col = np.stack((r, g, b), axis=-1)
    rough = _unit(0.84 + 0.05 * fiber)
    height = 0.03 * fiber + 0.02 * cloud
    return _unit(col), rough, height


def register_v7_pilot_materials(m):
    """注册 v7 首批两座标杆室全部第 2 轮大师级材质。"""
    # 1. 伦敦红砖工业摇滚厂房
    m['london_brick'] = _pbr_material('london_brick', _recipe_london_brick, scale=2.0, normal_strength=0.95)
    m['factory_oak'] = _pbr_material('factory_oak', _recipe_factory_oak, scale=2.8, normal_strength=0.58, flat_bake=True)
    m['persian_rug'] = _pbr_material('persian_rug', _recipe_persian_rug, scale=4.0, normal_strength=0.45, flat_bake=True)
    m['speaker_grille'] = _pbr_material('speaker_grille', _recipe_speaker_grille, scale=0.42, normal_strength=0.78)
    m['floral_burst_mural'] = _cover_art_material('floral_burst_mural', 'summer-fever.jpg', rough=0.30, emission_strength=0.14, coat=0.22)
    m['matboard_velvet'] = basic('V7_MatboardVelvet', (0.022, 0.022, 0.025), 0.88, 0.0)
    m['gold_record'] = basic('V7_GoldRecord', (0.96, 0.74, 0.22), 0.18, 0.96)
    m['wood_diffuser'] = basic('V7_WoodDiffuser', (0.32, 0.20, 0.11), 0.52, 0.0)
    m['riveted_iron'] = basic('V7_RivetedIron', (0.068, 0.072, 0.078), 0.36, 0.88)
    m['amp_tolex'] = basic('V7_AmpTolex', (0.044, 0.044, 0.048), 0.58, 0.06)
    m['amp_piping'] = basic('V7_AmpPiping', (0.86, 0.84, 0.78), 0.45, 0.0)
    m['amp_gold'] = basic('V7_AmpGold', (0.84, 0.64, 0.26), 0.26, 0.88)
    m['chrome_metal'] = basic('V7_Chrome', (0.86, 0.88, 0.90), 0.14, 0.96)
    m['flight_alu'] = basic('V7_FlightAlu', (0.78, 0.80, 0.82), 0.22, 0.93)
    m['drum_shell_red'] = basic('V7_DrumRed', (0.52, 0.065, 0.055), 0.16, 0.18)
    m['drum_head'] = basic('V7_DrumHead', (0.88, 0.84, 0.76), 0.64, 0.0)
    m['guitar_red'] = basic('V7_GuitarRed', (0.58, 0.06, 0.055), 0.14, 0.12)
    m['guitar_cream'] = basic('V7_GuitarCream', (0.88, 0.83, 0.70), 0.16, 0.06)
    m['guitar_burst'] = basic('V7_GuitarBurst', (0.58, 0.24, 0.05), 0.15, 0.10)
    m['cable_rubber'] = basic('V7_CableRubber', (0.035, 0.035, 0.038), 0.68, 0.0)
    m['london_cobble'] = basic('V7_LondonCobble', (0.12, 0.115, 0.115), 0.94, 0.0)
    m['neon_red'] = basic('V7_NeonRed', (0.98, 0.18, 0.08), 0.2, 0.0, emission=6.5)
    m['neon_amber'] = basic('V7_NeonAmber', (1.0, 0.62, 0.20), 0.2, 0.0, emission=4.8)
    m['par_bulb'] = basic('V7_ParBulb', (1.0, 0.78, 0.44), 0.15, 0.0, emission=8.5)
    m['factory_glass'] = basic('SalonLowEGlass', (0.90, 0.86, 0.82), 0.08, 0.0)
    fg = m['factory_glass'].node_tree.nodes.get('Principled BSDF')
    fg.inputs['Transmission Weight'].default_value = 0.88
    fg.inputs['IOR'].default_value = 1.48

    # 2. 北京深秋朱漆青砖四合院书阁
    m['beijing_grey_brick'] = _pbr_material('beijing_grey_brick', _recipe_beijing_grey_brick, scale=2.0, normal_strength=0.88)
    m['beijing_floor_tile'] = _pbr_material('beijing_floor_tile', _recipe_beijing_floor_tile, scale=2.4, normal_strength=0.52, flat_bake=True)
    m['beijing_stone'] = _pbr_material('beijing_stone', _recipe_beijing_stone, scale=2.2, normal_strength=0.48, flat_bake=True)
    m['glaze_tile_grey'] = _pbr_material('glaze_tile_grey', _recipe_matte_clay_tile, scale=1.4, normal_strength=0.72)
    m['tile_eave_cap'] = basic('V7_TileEaveCap', (0.28, 0.29, 0.30), 0.76, 0.0)
    m['cinnabar_lacquer'] = _pbr_material('cinnabar_lacquer', _recipe_cinnabar_lacquer, scale=1.8, coat=0.06, coat_rough=0.48, normal_strength=0.40)
    m['rosewood_carved'] = _pbr_material('rosewood_carved', _recipe_rosewood_carved, scale=1.4, coat=0.06, coat_rough=0.46, normal_strength=0.45)
    m['xuan_paper_poetry'] = _external_or_fallback_art(
        'xuan_paper_poetry', 'beijing_ginkgo_scroll.png', _recipe_song_ink_landscape,
        rough=0.78, emission_strength=0.08,
    )
    m['xuan_window'] = _pbr_material('xuan_window', _recipe_xuan_window, scale=1.8, normal_strength=0.25)
    xw_bsdf = m['xuan_window'].node_tree.nodes.get('Principled BSDF')
    xw_bsdf.inputs['Emission Color'].default_value = (0.94, 0.84, 0.64, 1.0)
    xw_bsdf.inputs['Emission Strength'].default_value = 0.16
    m['stone_plinth'] = m['beijing_stone']
    m['celadon_vase'] = basic('V7_Celadon', (0.50, 0.66, 0.60), 0.11, 0.0)
    cel = m['celadon_vase'].node_tree.nodes.get('Principled BSDF')
    cel.inputs['Coat Weight'].default_value = 0.78
    cel.inputs['Coat Roughness'].default_value = 0.08
    cel.inputs['IOR'].default_value = 1.54
    m['bronze_dark'] = basic('V7_BronzeDark', (0.34, 0.24, 0.14), 0.34, 0.86)
    m['book_indigo'] = basic('V7_BookIndigo', (0.10, 0.16, 0.30), 0.78, 0.0)
    m['book_ochre'] = basic('V7_BookOchre', (0.56, 0.40, 0.19), 0.76, 0.0)
    m['lantern_silk'] = basic('V7_LanternSilk', (0.98, 0.70, 0.28), 0.62, 0.0, emission=1.75)
    m['lantern_tassel'] = basic('V7_LanternTassel', (0.62, 0.08, 0.07), 0.74, 0.0)
    m['ginkgo_leaf_gold'] = basic('V7_GinkgoGround', (0.82, 0.58, 0.11), 0.60, 0.0)
    m['ginkgo_leaf_amber'] = basic('V7_GinkgoGroundAmber', (0.68, 0.36, 0.09), 0.62, 0.0)
    return m


# ==============================================================================
# 01《春·日光》台东复古木造慢车月台 & 阳光花棚专属 PBR 配方
# ==============================================================================
def _recipe_hinoki_wood():
    """台湾桧木原色温润直纹实木（月台屋架、花棚木柱、长椅条板专用）。"""
    v = _V + 0.015 * base_mat._noise(401, 3, 6)
    grain = base_mat._noise(402, 5, 130, v)
    fiber = base_mat._noise(403, 16, 360, v)
    knot = np.exp(-((((_U - 0.34) * 5.2) ** 2 + ((_V - 0.62) * 14.0) ** 2))) * 0.45
    r = 0.56 + 0.055 * grain + 0.022 * fiber - 0.12 * knot
    g = 0.39 + 0.042 * grain + 0.016 * fiber - 0.09 * knot
    b = 0.23 + 0.026 * grain + 0.010 * fiber - 0.06 * knot
    col = np.stack((r, g, b), axis=-1)
    rough = _unit(0.54 + 0.08 * grain + 0.04 * fiber)
    height = 0.032 * grain + 0.016 * fiber - 0.04 * knot
    return _unit(col), rough, height


def _recipe_hinoki_weatherboard():
    """台东老站横拼雨淋木板墙（自然横向搭接阴影与日晒暖蜜色变化）。"""
    boards = 12
    vf = _V * boards
    vi = np.floor(vf).astype(np.int32)
    fv = vf - vi
    lap = _unit((fv - 0.045) / 0.035)
    rng = np.random.default_rng(405)
    b_var = rng.uniform(-1.0, 1.0, boards).astype(np.float32)[vi % boards]
    grain = base_mat._noise(406, 6, 160, _V)
    age = base_mat._noise(407, 10, 14)
    r = (0.48 + 0.048 * b_var + 0.030 * grain + 0.025 * age) * (0.68 + 0.32 * lap)
    g = (0.34 + 0.036 * b_var + 0.022 * grain + 0.018 * age) * (0.68 + 0.32 * lap)
    b = (0.20 + 0.024 * b_var + 0.014 * grain + 0.012 * age) * (0.68 + 0.32 * lap)
    col = np.stack((r, g, b), axis=-1)
    rough = _unit(0.64 + 0.08 * age + 0.04 * grain)
    height = 0.34 * fv + 0.03 * grain
    return _unit(col), rough, height


def _recipe_terrazzo_platform():
    """台东怀旧暖米灰磨石子月台地坪（黄铜细嵌条方格 + 彩色天然小石米骨料，绝非平淡混凝土！）。"""
    n = 3
    uf, vf = _U * n, _V * n
    fu, fv = uf - np.floor(uf), vf - np.floor(vf)
    brass_seam = (np.minimum(fu, 1.0 - fu) < 0.007) | (np.minimum(fv, 1.0 - fv) < 0.007)
    base_n = base_mat._noise(411, 8, 8) * 0.55 + base_mat._noise(412, 24, 24) * 0.45
    fleck_a = _unit(base_mat._noise(413, 95, 95) - 0.58) * 2.2
    fleck_b = _unit(-base_mat._noise(414, 130, 130) - 0.60) * 2.2
    fleck_c = _unit(base_mat._noise(415, 175, 175) - 0.66) * 2.4
    r = 0.68 + 0.034 * base_n + 0.09 * fleck_a - 0.14 * fleck_b + 0.12 * fleck_c
    g = 0.64 + 0.032 * base_n + 0.07 * fleck_a - 0.13 * fleck_b + 0.06 * fleck_c
    b = 0.56 + 0.028 * base_n + 0.03 * fleck_a - 0.11 * fleck_b - 0.02 * fleck_c
    col = np.stack((r, g, b), axis=-1)
    col[brass_seam] = np.array([0.56, 0.44, 0.24], np.float32)
    rough = _unit(0.56 + 0.07 * base_n - 0.06 * fleck_a)
    rough[brass_seam] = 0.36
    height = 0.03 * base_n + 0.02 * fleck_a - 0.04 * brass_seam.astype(np.float32)
    return _unit(col), rough, height


def _recipe_taitung_red_brick():
    """台东日晒暖赭红陶砖（月台边缘警戒砖带与墙裙专用）。"""
    rows, cols = 12, 6
    rf, cf = _V * rows, _U * cols
    ri = np.floor(rf).astype(np.int32)
    u_s = (cf + (ri % 2) * 0.5) % cols
    ci = np.floor(u_s).astype(np.int32)
    fu, fv = u_s - ci, rf - ri
    rng = np.random.default_rng(421)
    sh = rng.uniform(-1.0, 1.0, (rows, cols)).astype(np.float32)[ri % rows, ci % cols]
    is_b = _unit(np.minimum((np.minimum(fu, 1.0 - fu) - 0.022) / 0.015,
                            (np.minimum(fv, 1.0 - fv) - 0.055) / 0.030))
    clay = base_mat._noise(422, 36, 36)
    grit = base_mat._noise(423, 180, 180)
    brick = np.stack((0.52 + 0.065 * sh + 0.03 * clay + 0.015 * grit,
                      0.27 + 0.038 * sh + 0.02 * clay + 0.010 * grit,
                      0.18 + 0.025 * sh + 0.014 * clay + 0.008 * grit), axis=-1)
    mortar = np.full((_SIZE, _SIZE, 3), [0.56, 0.52, 0.46], np.float32) + 0.02 * grit[..., None]
    col = mortar * (1.0 - is_b[..., None]) + brick * is_b[..., None]
    rough = 0.88 * (1.0 - is_b) + _unit(0.74 + 0.06 * clay) * is_b
    height = 0.35 * is_b + 0.04 * clay * is_b
    return _unit(col), rough, height


def _recipe_woven_rattan_mat():
    """台东暖色手工编织蔺草/藤席地垫（共面嵌入月台中央承托复古旅行箱展台）。"""
    u = _U * 2.0 - 1.0
    v = _V * 2.0 - 1.0
    edge = np.maximum(np.abs(u), np.abs(v))
    wx = np.sin(_U * 2 * pi * 96)
    wy = np.sin(_V * 2 * pi * 96)
    twill = 0.5 + 0.5 * np.sin((_U * 96 + _V * 48) * 2 * pi)
    weave = 0.55 * (0.5 + 0.5 * wx * wy) + 0.45 * twill
    var = base_mat._noise(428, 12, 16)
    col = np.stack((0.64 + 0.08 * weave + 0.035 * var,
                    0.53 + 0.07 * weave + 0.030 * var,
                    0.35 + 0.05 * weave + 0.022 * var), axis=-1)
    # 复古深橄榄绿棉布包边
    border = edge > 0.90
    trim = (edge > 0.86) & (edge <= 0.90)
    col[border] = np.array([0.19, 0.31, 0.22], np.float32) * (0.90 + 0.15 * weave[border, None])
    col[trim] = np.array([0.48, 0.32, 0.16], np.float32)
    rough = _unit(0.82 - 0.06 * weave)
    height = 0.18 * weave + 0.05 * border.astype(np.float32)
    return _unit(col), rough, height


def _recipe_ballast_gravel():
    """铁道碎石道砟（高粗糙深灰褐天然碎石颗粒，彻底消除平滑路基反光）。"""
    coarse = base_mat._noise(431, 42, 42)
    med = base_mat._noise(432, 110, 110)
    fine = base_mat._noise(433, 240, 240)
    speck = _unit(coarse * 0.45 + med * 0.35 + fine * 0.20 + 0.5)
    r = 0.18 + 0.14 * speck + 0.025 * coarse
    g = 0.175 + 0.13 * speck + 0.020 * coarse
    b = 0.165 + 0.12 * speck + 0.015 * coarse
    col = np.stack((r, g, b), axis=-1)
    rough = _unit(0.92 + 0.06 * fine)
    height = 0.45 * speck + 0.18 * med
    return _unit(col), rough, height


def _recipe_taitung_station_sign():
    """1024×512 台东复古慢车手绘木站牌（蓝白边框 + 台东海岸山海日出 + 春花枝蔓 + 清晰数字 01，零乱码假字！）。"""
    w, h = 1024, 512
    y, x = np.mgrid[:h, :w].astype(np.float32)
    u = x / w
    v = y / h  # v=0 底, v=1 顶
    # 奶油米白复古搪瓷/手绘木板底色 + 细腻旧化笔触
    grain = base_mat._noise(441, 8, 24)[:h, :w]
    col = np.zeros((h, w, 3), np.float32)
    col[..., 0] = 0.94 + 0.02 * grain
    col[..., 1] = 0.90 + 0.02 * grain
    col[..., 2] = 0.81 + 0.018 * grain
    # 经典台铁深孔雀蓝双框线与下部站台色带
    b_outer = (u < 0.03) | (u > 0.97) | (v < 0.06) | (v > 0.94)
    b_inner = ((u > 0.045) & (u < 0.058) & (v > 0.09) & (v < 0.91)) | \
              ((u > 0.942) & (u < 0.955) & (v > 0.09) & (v < 0.91)) | \
              ((v > 0.09) & (v < 0.115) & (u > 0.045) & (u < 0.955)) | \
              ((v > 0.885) & (v < 0.91) & (u > 0.045) & (u < 0.955))
    blue = np.array([0.11, 0.25, 0.44], np.float32)
    sage = np.array([0.33, 0.50, 0.36], np.float32)
    coral = np.array([0.86, 0.42, 0.38], np.float32)
    sun_gold = np.array([0.96, 0.72, 0.28], np.float32)
    col[b_outer | b_inner] = blue
    # 下部暖春台东山海插画带（v ∈ [0.115, 0.46]）
    ridge_far = 0.34 + 0.07 * np.sin(u * pi * 2.4 + 0.4) + 0.03 * np.cos(u * pi * 5.2)
    ridge_near = 0.25 + 0.05 * np.sin(u * pi * 3.1 - 0.8)
    inside = (u > 0.06) & (u < 0.94) & (v > 0.115) & (v < 0.885)
    # 旭日暖阳圆盘
    sun_d = np.hypot((u - 0.50) * 2.0, (v - 0.56))
    col[inside & (sun_d < 0.18)] = sun_gold
    # 放射日光细线（12 道清新阳光射线）
    ang = np.arctan2(v - 0.56, (u - 0.50) * 2.0)
    rays = inside & (sun_d >= 0.21) & (sun_d < 0.34) & (np.abs(np.sin(ang * 6.0)) < 0.16) & (v > 0.38)
    col[rays] = sun_gold * 0.92 + np.array([0.04, 0.02, 0.0], np.float32)
    # 远山与近翠丘 + 海岸波纹
    col[inside & (v < ridge_far)] = np.array([0.48, 0.62, 0.56], np.float32)
    col[inside & (v < ridge_near)] = sage
    wave = 0.165 + 0.012 * np.sin(u * pi * 18.0)
    col[inside & (v < wave)] = np.array([0.24, 0.46, 0.62], np.float32)
    # 左右对称复古双箭号铁道方向指示（标准几何箭头，极清晰！）
    for sx, dir_s in ((0.20, -1.0), (0.80, 1.0)):
        shaft = (np.abs(v - 0.68) < 0.024) & (np.abs(u - sx) < 0.08)
        tip_x = sx + dir_s * 0.08
        dx = (tip_x - u) * dir_s
        head = (dx >= 0.0) & (dx < 0.045) & (np.abs(v - 0.68) < dx * 1.45)
        col[shaft | head] = blue
    # 左右春樱五瓣小花点缀
    for fx, fy in ((0.16, 0.48), (0.84, 0.48), (0.24, 0.52), (0.76, 0.52)):
        fd = np.hypot((u - fx) * 2.0, v - fy)
        fa = np.arctan2(v - fy, (u - fx) * 2.0)
        petal_r = 0.045 + 0.016 * np.cos(fa * 5.0)
        col[inside & (fd < petal_r)] = coral
        col[inside & (fd < 0.015)] = sun_gold
    return _unit(col)


def spring_blossom_foliage_material(name='Leaves_SpringBlossom'):
    """台东春日繁花图集（粉白樱花簇 + 翠绿春芽 + 标志性《春·日光》红竹嫩叶，双面透光 SSS）。"""
    size = 256
    y, x = (np.mgrid[:size, :size] + 0.5) / size
    x -= 0.5
    tiles = []
    for variant in range(3):
        tile = np.zeros((size, size, 4), float)
        if variant in (0, 1):
            # 粉白/暖桃五瓣春花（带金黄花蕊）
            r = np.hypot(x, y - 0.50)
            a = np.arctan2(x, y - 0.50) + variant * 0.42
            p = (a + pi / 5.0) % (2.0 * pi / 5.0) - pi / 5.0
            edge = 0.46 - 0.34 * (np.abs(p) / 0.63) ** 3.0 - 0.048 * np.exp(-np.abs(p) * 20.0)
            tone = np.array([255, 224, 232] if variant == 0 else [255, 245, 238], float)
            mask = r < edge
            shade = 0.88 + 0.24 * r + 0.03 * np.sin(36.0 * p)
            tile[mask, :3] = tone * shade[mask, None]
            tile[mask, 3] = 255
            core = r < 0.115
            tile[core, :3] = np.array([242, 168, 128], float)
            tile[core, 3] = 255
            stamen = (np.abs(np.sin(9.0 * a)) < 0.20) & (r < 0.19)
            tile[stamen, :3] = np.array([255, 228, 120], float)
            tile[stamen, 3] = 255
        else:
            # 标志性台东日光红竹叶 + 嫩春绿叶组合（三叶成簇）
            for ang_l, rgb_l in ((-0.52, (198, 74, 58)), (0.0, (112, 152, 76)), (0.55, (186, 86, 62))):
                u = x * cos(ang_l) - (y - 0.14) * sin(ang_l)
                v = (x * sin(ang_l) + (y - 0.14) * cos(ang_l)) / 0.78
                half = np.maximum(0.0, np.sin(np.clip(v, 0.0, 1.0) * pi)) ** 0.85 * 0.13
                mask = (v > 0.0) & (v < 1.0) & (np.abs(u) < half)
                vein = 0.18 * np.exp(-np.abs(u) * 180.0)
                tile[mask, :3] = np.asarray(rgb_l, float) * (0.78 + 0.30 * v[mask, None] + vein[mask, None])
                tile[mask, 3] = 255
        tiles.append(tile)
    mat = nt._material(name, np.concatenate(tiles, axis=1), 0.48, clip=True)
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Subsurface Weight'].default_value = 0.36
    bsdf.inputs['Subsurface Scale'].default_value = 0.03
    return mat


# ==============================================================================
# 04《冬 未了》柏林新古典主义金箔管风琴交响音乐大厅专属 PBR 配方
# ==============================================================================
def _recipe_herringbone_walnut():
    """柏林音乐厅人字拼深胡桃木地板（经典 45° 人字斜拼 + 温润半哑光漆面，告别塑料反光）。"""
    # 旋转 45° 形成经典人字交错木条格
    u_r = (_U + _V) * 6.0
    v_r = (_U - _V) * 6.0
    iu = np.floor(u_r).astype(np.int32)
    iv = np.floor(v_r).astype(np.int32)
    fu = u_r - iu
    fv = v_r - iv
    # 按奇偶带交替横竖长条（长宽比 4:1）
    parity = (iu + iv) & 1
    along = np.where(parity == 0, fu, fv)
    across = np.where(parity == 0, (v_r * 4.0) % 1.0, (u_r * 4.0) % 1.0)
    plank_id = np.where(parity == 0, iu * 17 + np.floor(v_r * 4.0).astype(np.int32),
                        iv * 19 + np.floor(u_r * 4.0).astype(np.int32)) % 31
    rng = np.random.default_rng(451)
    tone = rng.uniform(-1.0, 1.0, 31).astype(np.float32)[plank_id]
    seam = _unit(np.minimum((np.minimum(along, 1.0 - along) - 0.015) / 0.014,
                            (np.minimum(across, 1.0 - across) - 0.035) / 0.028))
    grain = base_mat._noise(452, 8, 120)
    fine = base_mat._noise(453, 40, 260)
    r = 0.25 + 0.042 * tone + 0.025 * grain + 0.012 * fine
    g = 0.145 + 0.028 * tone + 0.016 * grain + 0.008 * fine
    b = 0.092 + 0.018 * tone + 0.010 * grain + 0.005 * fine
    wood = np.stack((r, g, b), axis=-1)
    grout = np.array([0.075, 0.048, 0.032], np.float32)
    col = grout * (1.0 - seam[..., None]) + wood * seam[..., None]
    rough = 0.72 * (1.0 - seam) + _unit(0.46 + 0.08 * grain + 0.04 * fine) * seam
    height = 0.14 * seam + 0.024 * grain * seam
    return _unit(col), rough, height


def _recipe_ivory_plaster():
    """柏林新古典象牙白石灰石膏护墙（柔和手工抹灰温润肌理，绝不惨白过曝！）。"""
    broad = base_mat._noise(461, 6, 6) * 0.55 + base_mat._noise(462, 18, 18) * 0.45
    fine = base_mat._noise(463, 140, 140)
    r = 0.84 + 0.026 * broad + 0.012 * fine
    g = 0.81 + 0.024 * broad + 0.011 * fine
    b = 0.74 + 0.020 * broad + 0.010 * fine
    col = np.stack((r, g, b), axis=-1)
    rough = _unit(0.66 + 0.07 * broad + 0.04 * fine)
    height = 0.035 * broad + 0.018 * fine
    return _unit(col), rough, height


def _recipe_crimson_carpet():
    """柏林音乐厅皇家暗红丝绒中轴地毯（左右对称金线古典回纹边框 + 细密丝绒毛感）。"""
    # _U 横跨地毯宽度（0..1），_V 沿地毯纵向延伸
    dist_edge = np.broadcast_to(np.minimum(_U, 1.0 - _U), (_SIZE, _SIZE))
    pile = 0.5 + 0.5 * np.sin(_U * 2 * pi * 240) * np.sin(_V * 2 * pi * 240)
    sheen = base_mat._noise(466, 8, 14) * 0.6 + base_mat._noise(467, 28, 36) * 0.4
    crimson = np.array([0.34, 0.052, 0.064], np.float32)
    gold = np.array([0.74, 0.56, 0.24], np.float32)
    deep = np.array([0.19, 0.028, 0.038], np.float32)
    col = np.broadcast_to(crimson, (_SIZE, _SIZE, 3)).copy()
    # 细腻中心暗纹织花（低对比丝绒提花）
    damask = np.sin(_U * pi * 14) * np.sin(_V * pi * 14)
    col = np.where((damask > 0.42)[..., None], col * 0.86 + deep * 0.14, col)
    # 两侧古典金色织锦边带与细双金线
    gold_band = (dist_edge > 0.055) & (dist_edge < 0.095)
    motif = gold_band & ((np.sin(_V * 2 * pi * 18) * np.sin(dist_edge * 2 * pi * 42)) > 0.12)
    thin_gold = (np.abs(dist_edge - 0.042) < 0.005) | (np.abs(dist_edge - 0.108) < 0.005)
    col[gold_band] = deep
    col[motif | thin_gold] = gold
    col *= (0.90 + 0.14 * pile[..., None] + 0.05 * sheen[..., None])
    rough = _unit(0.84 + 0.06 * sheen - 0.05 * pile)
    height = 0.16 * pile + 0.04 * (motif | thin_gold).astype(np.float32)
    return _unit(col), rough, height


def register_v7_seasons_materials(m):
    """注册 01《春·日光》与 04《冬 未了》专属第 1 批 v7 材质库。"""
    # 01 台东复古木造慢车月台
    m['hinoki_wood'] = _pbr_material('hinoki_wood', _recipe_hinoki_wood, scale=1.8, coat=0.05, coat_rough=0.45, normal_strength=0.48)
    m['hinoki_wall'] = _pbr_material('hinoki_wall', _recipe_hinoki_weatherboard, scale=2.0, normal_strength=0.72)
    m['terrazzo_platform'] = _pbr_material('terrazzo_platform', _recipe_terrazzo_platform, scale=2.2, normal_strength=0.42, flat_bake=True)
    m['taitung_red_brick'] = _pbr_material('taitung_red_brick', _recipe_taitung_red_brick, scale=1.8, normal_strength=0.82, flat_bake=True)
    m['woven_rattan'] = _pbr_material('woven_rattan', _recipe_woven_rattan_mat, scale=3.2, normal_strength=0.48, flat_bake=True)
    m['ballast_gravel'] = _pbr_material('ballast_gravel', _recipe_ballast_gravel, scale=2.4, normal_strength=0.92, flat_bake=True)
    m['spring_cover_art'] = _cover_art_material('spring_cover_art', 'spring-daylight.jpg', rough=0.34, emission_strength=0.10, coat=0.12)
    m['station_sign_art'] = _external_or_fallback_art(
        'station_sign_art', 'taitung_station_sign.png', _recipe_taitung_station_sign, rough=0.48, emission_strength=0.05,
    )
    m['trunk_stickers'] = _external_or_fallback_art(
        'trunk_stickers', 'taitung_trunk_stickers.png', _recipe_taitung_station_sign, rough=0.56, emission_strength=0.0,
    )
    m['train_blue'] = basic('V7_TrainBlue', (0.095, 0.225, 0.395), 0.36, 0.18)
    m['train_cream'] = basic('V7_TrainCream', (0.88, 0.85, 0.77), 0.42, 0.06)
    m['train_roof_grey'] = basic('V7_TrainRoofGrey', (0.30, 0.32, 0.34), 0.72, 0.12)
    m['train_seat_green'] = basic('V7_TrainSeatGreen', (0.14, 0.34, 0.24), 0.62, 0.0)
    m['train_interior_wall'] = basic('V7_TrainInteriorWall', (0.84, 0.80, 0.70), 0.68, 0.0)
    m['rail_steel'] = basic('V7_RailSteel', (0.36, 0.34, 0.32), 0.28, 0.90)
    m['sleeper_wood'] = basic('V7_SleeperWood', (0.16, 0.12, 0.09), 0.86, 0.0)
    m['wrought_iron'] = basic('V7_WroughtIron', (0.085, 0.092, 0.095), 0.42, 0.84)
    m['clock_face'] = basic('V7_ClockFace', (0.93, 0.90, 0.82), 0.46, 0.0, emission=0.12)
    m['leather_caramel'] = basic('V7_LeatherCaramel', (0.44, 0.21, 0.09), 0.50, 0.04)
    m['leather_olive'] = basic('V7_LeatherOlive', (0.22, 0.28, 0.17), 0.56, 0.02)
    m['guitar_spruce'] = basic('V7_GuitarSpruce', (0.76, 0.56, 0.32), 0.36, 0.02)
    m['guitar_mahogany'] = basic('V7_GuitarMahogany', (0.34, 0.14, 0.07), 0.42, 0.04)
    m['taitung_grass'] = basic('V7_TaitungGrass', (0.30, 0.44, 0.22), 0.92, 0.0)
    m['taitung_near_hill'] = basic('V7_TaitungNearHill', (0.26, 0.42, 0.30), 0.94, 0.0)
    m['taitung_far_mountain'] = basic('V7_TaitungFarMtn', (0.44, 0.58, 0.64), 0.95, 0.0)
    m['warm_bulb'] = basic('V7_WarmBulb', (1.0, 0.82, 0.48), 0.22, 0.0, emission=2.6)
    m['platform_glass'] = basic('SalonLowEGlass', (0.92, 0.96, 0.98), 0.07, 0.0)
    pg = m['platform_glass'].node_tree.nodes.get('Principled BSDF')
    pg.inputs['Transmission Weight'].default_value = 0.88
    pg.inputs['IOR'].default_value = 1.48

    # 04 柏林新古典主义金箔管风琴交响音乐大厅
    m['herringbone_walnut'] = _pbr_material('herringbone_walnut', _recipe_herringbone_walnut, scale=2.6, coat=0.05, coat_rough=0.44, normal_strength=0.48, flat_bake=True)
    m['ivory_plaster'] = _pbr_material('ivory_plaster', _recipe_ivory_plaster, scale=2.8, normal_strength=0.36)
    m['crimson_carpet'] = _pbr_material('crimson_carpet', _recipe_crimson_carpet, scale=4.2, normal_strength=0.44, flat_bake=True)
    # 皇家深酒红天鹅绒（压深明度与饱和度 + Sheen 柔绒反射，彻底告别粉色塑料板！）
    m['velvet_crimson'] = basic('V7_VelvetCrimson', (0.15, 0.018, 0.024), 0.90, 0.0)
    vc = m['velvet_crimson'].node_tree.nodes.get('Principled BSDF')
    vc.inputs['Sheen Weight'].default_value = 0.55
    vc.inputs['Sheen Roughness'].default_value = 0.48
    m['antique_gold_leaf'] = basic('V7_AntiqueGoldLeaf', (0.86, 0.65, 0.23), 0.22, 0.94)
    m['organ_pipe_brass'] = basic('V7_OrganPipeBrass', (0.84, 0.68, 0.32), 0.20, 0.96)
    m['organ_pipe_pewter'] = basic('V7_OrganPipePewter', (0.76, 0.78, 0.80), 0.24, 0.94)
    m['organ_back_dark'] = basic('V7_OrganBackDark', (0.095, 0.058, 0.038), 0.58, 0.0)
    m['piano_ebony'] = basic('V7_PianoEbony', (0.025, 0.026, 0.030), 0.16, 0.08)
    pe_bsdf = m['piano_ebony'].node_tree.nodes.get('Principled BSDF')
    pe_bsdf.inputs['Coat Weight'].default_value = 0.35
    pe_bsdf.inputs['Coat Roughness'].default_value = 0.12
    m['piano_ivory'] = basic('V7_PianoIvory', (0.94, 0.92, 0.86), 0.32, 0.0)
    m['cello_amber'] = basic('V7_CelloAmber', (0.48, 0.17, 0.055), 0.30, 0.04)
    m['timpani_copper'] = basic('V7_TimpaniCopper', (0.74, 0.35, 0.15), 0.22, 0.92)
    m['drum_head'] = basic('V7_DrumHead', (0.88, 0.84, 0.76), 0.64, 0.0)
    m['sheet_music'] = _external_or_fallback_art(
        'sheet_music', 'berlin_sheet_music.png', _recipe_xuan_window, rough=0.84, emission_strength=0.0,
    )
    m['crystal_glass'] = basic('V7_CrystalGlass', (0.95, 0.97, 1.0), 0.05, 0.12, emission=0.08)
    cg = m['crystal_glass'].node_tree.nodes.get('Principled BSDF')
    cg.inputs['Coat Weight'].default_value = 0.88
    cg.inputs['Coat Roughness'].default_value = 0.04
    m['chandelier_bulb'] = basic('V7_ChandelierBulb', (1.0, 0.78, 0.42), 0.18, 0.0, emission=2.4)
    m['frosted_lamp_glass'] = basic('V7_FrostedLampGlass', (1.0, 0.88, 0.68), 0.38, 0.0, emission=1.45)
    m['winter_snow_ext'] = basic('V7_WinterSnowExt', (0.82, 0.88, 0.96), 0.88, 0.0)
    m['berlin_ext_wall'] = basic('V7_BerlinExtWall', (0.24, 0.29, 0.38), 0.86, 0.0)
    m['berlin_roof_slate'] = basic('V7_BerlinRoofSlate', (0.14, 0.18, 0.25), 0.78, 0.05)
    m['winter_glass'] = basic('Clerestory', (0.86, 0.93, 1.0), 0.07, 0.0)
    wg = m['winter_glass'].node_tree.nodes.get('Principled BSDF')
    wg.inputs['Transmission Weight'].default_value = 0.90
    wg.inputs['IOR'].default_value = 1.48
    return m


# ==============================================================================
# 第 2 批（05–08 早期四专）专属 PBR 材质配方
# ==============================================================================
def _recipe_campus_oak():
    """05 台北大学社团排练室暖蜂蜜色老木长条地板（自然木纹 + 哑光使用痕）。"""
    boards = 10
    bf = _V * boards
    bi = np.floor(bf).astype(np.int32)
    fv = bf - bi
    rng = np.random.default_rng(505)
    offs = rng.uniform(0.0, 1.0, boards).astype(np.float32)
    u_b = (_U * 1.6 + offs[bi % boards]) % 1.0
    seam = _unit(np.minimum((np.minimum(fv, 1.0 - fv) - 0.008) / 0.010,
                            (np.minimum(u_b, 1.0 - u_b) - 0.003) / 0.005))
    pid = (bi * 13 + np.floor(_U * 1.6 + offs[bi % boards]).astype(np.int32)) % 29
    tvar = rng.uniform(-1.0, 1.0, 29).astype(np.float32)[pid]
    vw = _V + 0.016 * base_mat._noise(506, 3, 6)
    grain = base_mat._noise(507, 5, 140, vw)
    fiber = base_mat._noise(508, 18, 380, vw)
    r = 0.44 + 0.055 * tvar + 0.032 * grain + 0.014 * fiber
    g = 0.30 + 0.040 * tvar + 0.022 * grain + 0.010 * fiber
    b = 0.175 + 0.025 * tvar + 0.014 * grain + 0.006 * fiber
    wood = np.stack((r, g, b), axis=-1)
    grout = np.array([0.14, 0.10, 0.07], np.float32)
    col = grout * (1.0 - seam[..., None]) + wood * seam[..., None]
    rough = 0.78 * (1.0 - seam) + _unit(0.50 + 0.10 * grain + 0.05 * fiber) * seam
    height = 0.14 * seam + 0.024 * grain * seam
    return _unit(col), rough, height


def _recipe_campus_white_brick():
    """05 复古刷白红砖墙（暖白刷漆下透出细微暖砖肌理与自然砖缝）。"""
    rows, cols = 16, 6
    rf, cf = _V * rows, _U * cols
    ri = np.floor(rf).astype(np.int32)
    us = (cf + (ri % 2) * 0.5) % cols
    ci = np.floor(us).astype(np.int32)
    fu, fv = us - ci, rf - ri
    rng = np.random.default_rng(511)
    sh = rng.uniform(-1.0, 1.0, (rows, cols)).astype(np.float32)[ri % rows, ci % cols]
    is_b = _unit(np.minimum((np.minimum(fu, 1.0 - fu) - 0.022) / 0.014,
                            (np.minimum(fv, 1.0 - fv) - 0.060) / 0.030))
    clay = base_mat._noise(512, 28, 36)
    fine = base_mat._noise(513, 160, 180)
    r = 0.78 + 0.036 * sh + 0.022 * clay + 0.012 * fine
    g = 0.75 + 0.034 * sh + 0.020 * clay + 0.011 * fine
    b = 0.68 + 0.028 * sh + 0.016 * clay + 0.010 * fine
    brick = np.stack((r, g, b), axis=-1)
    mortar = np.full((_SIZE, _SIZE, 3), [0.60, 0.58, 0.53], np.float32) + 0.018 * fine[..., None]
    col = mortar * (1.0 - is_b[..., None]) + brick * is_b[..., None]
    rough = 0.90 * (1.0 - is_b) + _unit(0.76 + 0.07 * clay) * is_b
    height = 0.42 * is_b + 0.04 * clay * is_b
    return _unit(col), rough, height


def _recipe_campus_green_rug():
    """05 排练室复古苏打绿条纹平织棉麻地毯（低饱和复古橄榄青绿 + 米白暗条纹）。"""
    u = _U * 2.0 - 1.0
    v = _V * 2.0 - 1.0
    edge = np.maximum(np.abs(u), np.abs(v))
    weave = 0.5 + 0.5 * np.sin(_U * 2 * pi * 200) * np.sin(_V * 2 * pi * 200)
    var = base_mat._noise(518, 10, 12)
    base_g = np.array([0.14, 0.30, 0.22], np.float32)
    cream = np.array([0.74, 0.69, 0.56], np.float32)
    mustard = np.array([0.62, 0.46, 0.18], np.float32)
    col = np.broadcast_to(base_g, (_SIZE, _SIZE, 3)).copy()
    stripe_a = np.broadcast_to((np.abs(v) > 0.68) & (np.abs(v) < 0.78), (_SIZE, _SIZE))
    stripe_b = np.broadcast_to((np.abs(v) > 0.81) & (np.abs(v) < 0.85), (_SIZE, _SIZE))
    stripe_c = np.broadcast_to((np.abs(u) > 0.84) & (np.abs(u) < 0.90), (_SIZE, _SIZE))
    col[stripe_a | stripe_c] = cream * 0.82 + base_g * 0.18
    col[stripe_b] = mustard
    col[edge > 0.93] = base_g * 0.65
    col = col * (0.88 + 0.16 * weave[..., None] + 0.04 * var[..., None])
    rough = _unit(0.86 - 0.05 * weave)
    height = 0.18 * weave
    return _unit(col), rough, height


def _recipe_astro_navy_plaster():
    """06 天文台深靛蓝古典灰泥弧墙（温润午夜蓝带微雾云斑，告别死黑）。"""
    broad = base_mat._noise(601, 5, 5) * 0.6 + base_mat._noise(602, 16, 16) * 0.4
    fine = base_mat._noise(603, 140, 140)
    r = 0.105 + 0.018 * broad + 0.008 * fine
    g = 0.165 + 0.024 * broad + 0.010 * fine
    b = 0.285 + 0.032 * broad + 0.014 * fine
    col = np.stack((r, g, b), axis=-1)
    rough = _unit(0.68 + 0.08 * broad + 0.04 * fine)
    height = 0.04 * broad + 0.018 * fine
    return _unit(col), rough, height


def _recipe_astro_mahogany():
    """06 天文台档案书架与观测台深桃花心木（温润深红棕直纹 + 克制哑光）。"""
    vw = _V + 0.014 * base_mat._noise(611, 3, 6)
    grain = base_mat._noise(612, 4, 130, vw)
    fiber = base_mat._noise(613, 16, 340, vw)
    r = 0.24 + 0.038 * grain + 0.016 * fiber
    g = 0.115 + 0.020 * grain + 0.009 * fiber
    b = 0.072 + 0.012 * grain + 0.006 * fiber
    col = np.stack((r, g, b), axis=-1)
    rough = _unit(0.49 + 0.07 * grain)
    height = 0.024 * grain + 0.012 * fiber
    return _unit(col), rough, height


def _recipe_monet_stone_tile():
    """07 莫奈花房法式浅暖米灰天然石砖地坪（轻微青苔晕染 + 哑光石纹）。"""
    n = 4
    uf, vf = _U * n, _V * n
    ui, vi = np.floor(uf).astype(np.int32), np.floor(vf).astype(np.int32)
    fu, fv = uf - ui, vf - vi
    is_t = _unit(np.minimum((np.minimum(fu, 1.0 - fu) - 0.010) / 0.010,
                            (np.minimum(fv, 1.0 - fv) - 0.010) / 0.010))
    rng = np.random.default_rng(701)
    tvar = rng.uniform(-1.0, 1.0, (n, n)).astype(np.float32)[vi % n, ui % n]
    mottle = base_mat._noise(702, 10, 10)
    grit = base_mat._noise(703, 160, 160)
    moss = _unit(base_mat._noise(704, 12, 12) - 0.45) * (1.0 - is_t * 0.65)
    r = 0.74 + 0.042 * tvar + 0.028 * mottle + 0.014 * grit - 0.10 * moss
    g = 0.70 + 0.038 * tvar + 0.026 * mottle + 0.014 * grit + 0.01 * moss
    b = 0.60 + 0.032 * tvar + 0.022 * mottle + 0.012 * grit - 0.08 * moss
    tile = np.stack((r, g, b), axis=-1)
    grout = np.full((_SIZE, _SIZE, 3), [0.46, 0.45, 0.38], np.float32)
    col = grout * (1.0 - is_t[..., None]) + tile * is_t[..., None]
    rough = 0.88 * (1.0 - is_t) + _unit(0.64 + 0.08 * mottle) * is_t
    height = 0.16 * is_t + 0.024 * mottle * is_t
    return _unit(col), rough, height


def monet_flowers_foliage_material(name='Leaves_MonetFlowers'):
    """07 莫奈油画感繁花瀑布图集（柔粉玫瑰/淡紫绣球/奶油白花簇，双面透光 SSS）。"""
    size = 256
    y, x = (np.mgrid[:size, :size] + 0.5) / size
    x -= 0.5
    palettes = [
        ((242, 174, 194), (255, 224, 232)),  # 莫奈粉玫瑰
        ((190, 172, 232), (226, 214, 248)),  # 淡紫丁香/绣球
        ((252, 234, 196), (255, 248, 228)),  # 奶油白花簇
    ]
    tiles = []
    for variant in range(3):
        tile = np.zeros((size, size, 4), float)
        c_deep, c_hi = palettes[variant]
        # 5 朵错落小花聚成丰盈油画花团
        centers = [(0.0, 0.52, 0.25), (-0.22, 0.42, 0.20), (0.22, 0.44, 0.20),
                   (-0.14, 0.68, 0.19), (0.16, 0.66, 0.19)]
        for cx, cy, rad in centers:
            r = np.hypot(x - cx, y - cy)
            a = np.arctan2(x - cx, y - cy) + variant * 0.5
            edge = rad * (0.86 + 0.18 * np.cos(a * 5.0))
            mask = r < edge
            t = np.clip(r / max(1e-4, rad), 0.0, 1.0)
            rgb = np.asarray(c_deep) * (1.0 - 0.55 * t[..., None]) + np.asarray(c_hi) * (0.55 * t[..., None])
            tile[mask, :3] = rgb[mask]
            tile[mask, 3] = 255
            core = r < rad * 0.22
            tile[core, :3] = np.array([246, 206, 112], float)
            tile[core, 3] = 255
        tiles.append(tile)
    mat = nt._material(name, np.concatenate(tiles, axis=1), 0.52, clip=True)
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Subsurface Weight'].default_value = 0.38
    bsdf.inputs['Subsurface Scale'].default_value = 0.03
    return mat


def register_v7_early_materials(m):
    """注册第 2 批（05–08 早期四专）全部 v7.0 专属高精 PBR 与美术贴图材质。"""
    # 05 台北绿意青春排练室
    m['campus_oak_floor'] = _pbr_material('campus_oak_floor', _recipe_campus_oak, scale=2.6, normal_strength=0.52, flat_bake=True)
    m['campus_white_brick'] = _pbr_material('campus_white_brick', _recipe_campus_white_brick, scale=2.0, normal_strength=0.86)
    m['campus_green_rug'] = _pbr_material('campus_green_rug', _recipe_campus_green_rug, scale=3.6, normal_strength=0.45, flat_bake=True)
    m['self_titled_posters'] = _external_or_fallback_art(
        'self_titled_posters', 'self_titled_poster_wall.png', _recipe_xuan_window, rough=0.62, emission_strength=0.04,
    )
    m['self_titled_crate_art'] = _external_or_fallback_art(
        'self_titled_crate_art', 'self_titled_crate_stickers.png', _recipe_xuan_window, rough=0.58, emission_strength=0.0,
    )
    m['soda_fridge_header'] = _external_or_fallback_art(
        'soda_fridge_header', 'soda_fridge_header.png', _recipe_xuan_window, rough=0.34, emission_strength=0.72,
    )
    m['self_titled_cover_art'] = _cover_art_material('self_titled_cover_art', 'sodagreen-self-titled.jpg', rough=0.34, emission_strength=0.10, coat=0.12)
    m['campus_wainscot'] = m.get('hinoki_wood') or _pbr_material('hinoki_wood', _recipe_hinoki_wood, scale=1.8, coat=0.04, coat_rough=0.46, normal_strength=0.46)
    m['fridge_white'] = basic('V7_FridgeWhite', (0.86, 0.88, 0.84), 0.30, 0.10)
    m['fridge_inner_green'] = basic('V7_FridgeInnerGreen', (0.20, 0.68, 0.42), 0.35, 0.0, emission=0.58)
    m['soda_bottle_green'] = basic('V7_SodaBottleGreen', (0.05, 0.44, 0.18), 0.14, 0.06, emission=0.0)
    m['chalkboard_green'] = _external_or_fallback_art(
        'chalkboard_green', 'campus_chalkboard.png', _recipe_xuan_window, rough=0.86, emission_strength=0.0,
    )
    m['campus_crate_wood'] = basic('V7_CampusCrateWood', (0.50, 0.35, 0.20), 0.64, 0.0)
    m['campus_glass'] = basic('SalonLowEGlass', (0.90, 0.96, 0.94), 0.06, 0.0)
    cg05 = m['campus_glass'].node_tree.nodes.get('Principled BSDF')
    cg05.inputs['Transmission Weight'].default_value = 0.90
    cg05.inputs['IOR'].default_value = 1.48

    # 06 复古蒸汽朋克天文台 × 星图档案库
    m['astro_navy_plaster'] = _pbr_material('astro_navy_plaster', _recipe_astro_navy_plaster, scale=2.8, normal_strength=0.38)
    m['astro_mahogany'] = _pbr_material('astro_mahogany', _recipe_astro_mahogany, scale=1.6, coat=0.05, coat_rough=0.46, normal_strength=0.45)
    m['cosmos_star_chart'] = _external_or_fallback_art(
        'cosmos_star_chart', 'cosmos_star_chart.png', _recipe_xuan_window, rough=0.46, emission_strength=0.14,
    )
    m['astro_brass'] = basic('V7_AstroBrass', (0.84, 0.64, 0.24), 0.24, 0.92)
    m['astro_copper'] = basic('V7_AstroCopper', (0.72, 0.38, 0.20), 0.28, 0.90)
    m['astro_bronze'] = basic('V7_AstroBronze', (0.32, 0.23, 0.14), 0.38, 0.84)
    m['galaxy_orb_glow'] = basic('V7_GalaxyOrbGlow', (0.14, 0.42, 0.78), 0.22, 0.18, emission=0.95)
    m['galaxy_core_gold'] = basic('V7_GalaxyCoreGold', (0.94, 0.70, 0.28), 0.24, 0.78, emission=0.45)
    m['banker_lamp_green'] = basic('V7_BankerLampGreen', (0.14, 0.48, 0.26), 0.22, 0.0, emission=0.85)
    m['astro_book_red'] = basic('V7_AstroBookRed', (0.22, 0.075, 0.068), 0.76, 0.0)
    m['astro_book_green'] = basic('V7_AstroBookGreen', (0.085, 0.165, 0.125), 0.78, 0.0)
    m['astro_book_tan'] = basic('V7_AstroBookTan', (0.36, 0.27, 0.17), 0.74, 0.0)
    m['astro_book_dark'] = basic('V7_AstroBookDark', (0.13, 0.11, 0.10), 0.76, 0.0)
    m['astro_glass'] = basic('Clerestory', (0.78, 0.88, 1.0), 0.06, 0.0)
    ag06 = m['astro_glass'].node_tree.nodes.get('Principled BSDF')
    ag06.inputs['Transmission Weight'].default_value = 0.92
    ag06.inputs['IOR'].default_value = 1.48

    # 07 莫奈睡莲玻璃花房
    m['monet_stone_tile'] = _pbr_material('monet_stone_tile', _recipe_monet_stone_tile, scale=2.4, normal_strength=0.46, flat_bake=True)
    m['iron_sage_green'] = basic('V7_IronSageGreen', (0.14, 0.25, 0.19), 0.42, 0.76)
    m['iron_sage_dark'] = basic('V7_IronSageDark', (0.09, 0.16, 0.12), 0.48, 0.78)
    m['lily_pool_bed'] = basic('V7_LilyPoolBed', (0.11, 0.20, 0.16), 0.86, 0.0)
    m['lily_pad_green'] = basic('V7_LilyPadGreen', (0.18, 0.38, 0.20), 0.48, 0.0)
    m['lily_bloom_pink'] = basic('V7_LilyBloomPink', (0.94, 0.72, 0.80), 0.56, 0.0)
    m['lily_bloom_cream'] = basic('V7_LilyBloomCream', (0.97, 0.94, 0.86), 0.54, 0.0)
    m['lily_stamen_gold'] = basic('V7_LilyStamenGold', (0.95, 0.76, 0.22), 0.50, 0.0)
    m['daylight_moon_glow'] = _external_or_fallback_art(
        'daylight_moon_glow', 'monet_full_moon.png', _recipe_xuan_window, rough=0.65, emission_strength=1.22,
    )
    m['rattan_chair'] = basic('V7_RattanChair', (0.64, 0.50, 0.32), 0.68, 0.0)
    m['linen_cushion'] = basic('V7_LinenCushion', (0.90, 0.86, 0.78), 0.84, 0.0)
    m['porcelain_white'] = basic('V7_PorcelainWhite', (0.94, 0.92, 0.88), 0.16, 0.04)
    m['monet_meadow'] = basic('V7_MonetMeadow', (0.34, 0.52, 0.28), 0.92, 0.0)
    m['conservatory_glass'] = basic('SalonLowEGlass', (0.96, 0.98, 0.96), 0.02, 0.0)
    cg07 = m['conservatory_glass'].node_tree.nodes.get('Principled BSDF')
    cg07.inputs['Transmission Weight'].default_value = 0.96
    cg07.inputs['IOR'].default_value = 1.06
    cg07.inputs['Specular IOR Level'].default_value = 0.12

    # 08 深胡桃木雨夜琴房豪华精装补充材质
    m['leather_caramel_sofa'] = basic('V7_LeatherCaramelSofa', (0.38, 0.18, 0.08), 0.40, 0.04)
    lcs = m['leather_caramel_sofa'].node_tree.nodes.get('Principled BSDF')
    lcs.inputs['Coat Weight'].default_value = 0.12
    lcs.inputs['Coat Roughness'].default_value = 0.32
    m['pillow_cream'] = basic('V7_PillowCream', (0.82, 0.76, 0.66), 0.88, 0.0)
    m['pillow_sage'] = basic('V7_PillowSage', (0.20, 0.32, 0.25), 0.88, 0.0)
    m['tube_amp_glow'] = basic('V7_TubeAmpGlow', (1.0, 0.34, 0.05), 0.18, 0.0, emission=3.2)
    m['tube_chassis'] = basic('V7_TubeChassis', (0.14, 0.145, 0.16), 0.32, 0.82)
    m['shelf_warm_glow'] = basic('V7_ShelfWarmGlow', (1.0, 0.76, 0.42), 0.24, 0.0, emission=2.6)
    m['vinyl_spine_a'] = basic('V7_VinylSpineA', (0.48, 0.18, 0.15), 0.66, 0.0)
    m['vinyl_spine_b'] = basic('V7_VinylSpineB', (0.16, 0.34, 0.26), 0.66, 0.0)
    m['vinyl_spine_c'] = basic('V7_VinylSpineC', (0.56, 0.46, 0.24), 0.66, 0.0)
    m['vinyl_spine_d'] = basic('V7_VinylSpineD', (0.18, 0.24, 0.36), 0.66, 0.0)
    m['vinyl_cover_1'] = _cover_art_material('vinyl_cover_1', 'sing-with-me.jpg', rough=0.38, emission_strength=0.06, coat=0.10)
    m['vinyl_cover_2'] = _cover_art_material('vinyl_cover_2', 'spring-daylight.jpg', rough=0.38, emission_strength=0.06, coat=0.10)
    m['vinyl_cover_3'] = _cover_art_material('vinyl_cover_3', 'summer-fever.jpg', rough=0.38, emission_strength=0.06, coat=0.10)
    m['vinyl_cover_4'] = _cover_art_material('vinyl_cover_4', 'autumn-story.jpg', rough=0.38, emission_strength=0.06, coat=0.10)
    # 提升立式钢琴高光黑烤漆质感
    if 'piano_ebony' in m:
        pe = m['piano_ebony'].node_tree.nodes.get('Principled BSDF')
        pe.inputs['Roughness'].default_value = 0.07
        pe.inputs['Coat Weight'].default_value = 0.92
        pe.inputs['Coat Roughness'].default_value = 0.04
    return m


# ==============================================================================
# 第 3 批（09–12 十周年与新篇章）高精 PBR 材质与离线艺术贴图注册
# ==============================================================================
def _recipe_opera_stage_wood():
    """09 东方戏台深胡桃木舞台长条木地板（细腻木纹 + 哑光漆感，避免反白）。"""
    rows = 12
    row_id = np.floor(_V * rows).astype(np.int32)
    off = ((row_id * 37) % 11) / 11.0
    pu = (_U * 2.0 + off) % 1.0
    pv = (_V * rows) % 1.0
    seam = ((pv < 0.025) | (pv > 0.975) | (pu < 0.008) | (pu > 0.992)).astype(np.float32)
    grain = 0.5 + 0.5 * np.sin((_V * rows * 5.2 + np.sin(_U * 9.0 + row_id) * 0.45) * 2.0 * pi)
    tone = ((row_id * 17 + np.floor(_U * 2.0 + off).astype(np.int32) * 29) % 7) / 7.0
    base = np.zeros((_SIZE, _SIZE, 3), dtype=np.float32)
    base[..., 0] = 0.145 + 0.036 * tone + 0.018 * grain - 0.07 * seam
    base[..., 1] = 0.082 + 0.020 * tone + 0.010 * grain - 0.04 * seam
    base[..., 2] = 0.056 + 0.012 * tone + 0.006 * grain - 0.03 * seam
    rough = _unit(0.46 + 0.12 * grain + 0.25 * seam)
    height = _unit(0.55 + 0.14 * grain - 0.38 * seam)
    return _unit(base), rough, height


def _recipe_opera_carpet():
    """09 戏台暗红织金中式回纹地毯（压深稳重暗酒红 + 边缘描金框，零塑料感）。"""
    du = np.minimum(_U, 1.0 - _U)
    dv = np.minimum(_V, 1.0 - _V)
    edge = np.minimum(du, dv)
    gold_border = (((edge > 0.055) & (edge < 0.082)) | ((edge > 0.102) & (edge < 0.114))).astype(np.float32)
    motif = 0.5 + 0.5 * np.sin(_U * 26.0 * pi) * np.sin(_V * 26.0 * pi)
    weave = 0.5 + 0.5 * np.sin(_U * 220.0 * pi) * np.sin(_V * 220.0 * pi)
    base = np.zeros((_SIZE, _SIZE, 3), dtype=np.float32)
    base[..., 0] = 0.26 + 0.05 * motif + 0.02 * weave
    base[..., 1] = 0.042 + 0.014 * motif + 0.008 * weave
    base[..., 2] = 0.046 + 0.012 * motif + 0.006 * weave
    base[..., 0] = base[..., 0] * (1.0 - gold_border) + 0.64 * gold_border
    base[..., 1] = base[..., 1] * (1.0 - gold_border) + 0.46 * gold_border
    base[..., 2] = base[..., 2] * (1.0 - gold_border) + 0.16 * gold_border
    rough = _unit(0.84 + 0.08 * weave - 0.16 * gold_border)
    height = _unit(0.45 + 0.18 * weave + 0.12 * gold_border)
    return _unit(base), rough, height


def _recipe_taipei_terrazzo_tile():
    """10 台北艺术画廊复古浅灰白磨石子花砖（细腻彩色碎石骨料对比 + 柔和勾缝，明亮温润不显灰平）。"""
    grid = 5
    gu = (_U * grid) % 1.0
    gv = (_V * grid) % 1.0
    grout = ((gu < 0.012) | (gu > 0.988) | (gv < 0.012) | (gv > 0.988)).astype(np.float32)
    rng = np.random.default_rng(1010)
    base = np.full((_SIZE, _SIZE, 3), [0.83, 0.81, 0.77], dtype=np.float32)
    # 散布清晰柔和的台北磨石子薄荷灰/暖杏/墨青/白米骨料碎石
    speck = np.zeros((_SIZE, _SIZE), dtype=np.float32)
    palette = [(0.42, 0.56, 0.54), (0.76, 0.62, 0.48), (0.93, 0.92, 0.88), (0.34, 0.42, 0.46), (0.78, 0.56, 0.52)]
    for idx, col in enumerate(palette):
        step_sz = 8 if idx < 2 else 4
        mask = rng.random((_SIZE // step_sz, _SIZE // step_sz)) < (0.048 if idx < 3 else 0.032)
        mask = np.repeat(np.repeat(mask, step_sz, axis=0), step_sz, axis=1)
        for c in range(3):
            base[..., c] = np.where(mask, col[c], base[..., c])
        speck = np.maximum(speck, mask.astype(np.float32))
    base = base * (1.0 - 0.14 * grout[..., None])
    rough = _unit(0.28 + 0.14 * speck + 0.34 * grout)
    height = _unit(0.55 + 0.10 * speck - 0.30 * grout)
    return _unit(base), rough, height


def _recipe_gallery_linen_rug():
    """10 台北纯白艺术画廊温润浅燕麦手工亚麻地毯。"""
    du = np.minimum(_U, 1.0 - _U)
    dv = np.minimum(_V, 1.0 - _V)
    edge = np.minimum(du, dv)
    band = ((edge > 0.05) & (edge < 0.085)).astype(np.float32)
    weave = 0.5 + 0.5 * np.sin(_U * 190.0 * pi) * np.sin(_V * 140.0 * pi)
    base = np.zeros((_SIZE, _SIZE, 3), dtype=np.float32)
    base[..., 0] = 0.74 - 0.08 * band + 0.025 * weave
    base[..., 1] = 0.71 - 0.06 * band + 0.022 * weave
    base[..., 2] = 0.65 - 0.05 * band + 0.020 * weave
    rough = _unit(0.88 + 0.06 * weave)
    height = _unit(0.50 + 0.18 * weave)
    return _unit(base), rough, height


def _recipe_arena_stage_floor():
    """11 台北小巨蛋主舞台深炭黑防滑细纹拼装舞台板。"""
    grid = 8
    gu = (_U * grid) % 1.0
    gv = (_V * grid) % 1.0
    seam = ((gu < 0.012) | (gu > 0.988) | (gv < 0.012) | (gv > 0.988)).astype(np.float32)
    micro = 0.5 + 0.5 * np.sin(_U * 160.0 * pi) * np.sin(_V * 160.0 * pi)
    base = np.zeros((_SIZE, _SIZE, 3), dtype=np.float32)
    base[..., 0] = 0.042 + 0.008 * micro - 0.015 * seam
    base[..., 1] = 0.052 + 0.010 * micro - 0.018 * seam
    base[..., 2] = 0.056 + 0.010 * micro - 0.018 * seam
    rough = _unit(0.40 + 0.10 * micro + 0.24 * seam)
    height = _unit(0.52 + 0.08 * micro - 0.25 * seam)
    return _unit(base), rough, height


def _recipe_pond_basalt_floor():
    """12 池堂怪谈自然火山玄武岩石板（去死板网格，强粗粝气孔岩石凹凸肌理，展台与干岛通用）。"""
    rng = np.random.default_rng(1204)
    n1 = np.sin(_U * 22.0 * pi + np.cos(_V * 19.0 * pi)) * 0.5 + 0.5
    n2 = np.sin(_U * 68.0 * pi - _V * 54.0 * pi) * 0.5 + 0.5
    pores = (rng.random((_SIZE // 4, _SIZE // 4)) < 0.09).astype(np.float32)
    pores = np.repeat(np.repeat(pores, 4, axis=0), 4, axis=1)
    # 极细微大块自然石板缝（2x2 大板）
    gu = (_U * 2.0) % 1.0
    gv = (_V * 2.0) % 1.0
    seam = ((gu < 0.006) | (gu > 0.994) | (gv < 0.006) | (gv > 0.994)).astype(np.float32)
    grain = 0.65 * n1 + 0.35 * n2
    base = np.zeros((_SIZE, _SIZE, 3), dtype=np.float32)
    base[..., 0] = 0.056 + 0.026 * grain - 0.022 * pores - 0.024 * seam
    base[..., 1] = 0.074 + 0.032 * grain - 0.026 * pores - 0.026 * seam
    base[..., 2] = 0.080 + 0.032 * grain - 0.026 * pores - 0.026 * seam
    rough = _unit(0.44 + 0.22 * grain + 0.24 * pores)
    height = _unit(0.56 + 0.22 * grain - 0.36 * pores - 0.28 * seam)
    return _unit(base), rough, height


def register_v7_classic_materials(m):
    """注册第 3 批（09–12 十周年与新篇章）全部 v7.0 专属高精 PBR 与美术贴图材质。"""
    # 09 东方戏台红绒剧场 × 后台化妆镜与黄铜时光齿轮
    m['opera_stage_wood'] = _pbr_material('opera_stage_wood', _recipe_opera_stage_wood, scale=2.6, normal_strength=0.45, flat_bake=True)
    m['opera_carpet'] = _pbr_material('opera_carpet', _recipe_opera_carpet, scale=1.0, normal_strength=0.38, flat_bake=True)
    m['opera_wall_damask'] = basic('V7_OperaWallDamask', (0.14, 0.048, 0.044), 0.78, 0.0)
    m['opera_ceiling_wood'] = basic('V7_OperaCeilingWood', (0.095, 0.052, 0.036), 0.74, 0.0)
    # 深红丝绒大幕（压深明度 + Sheen 柔光，绝不泛塑料亮红！）
    m['opera_velvet_crimson'] = basic('V7_OperaVelvetCrimson', (0.24, 0.024, 0.028), 0.88, 0.0)
    ov = m['opera_velvet_crimson'].node_tree.nodes.get('Principled BSDF')
    if 'Sheen Weight' in ov.inputs:
        ov.inputs['Sheen Weight'].default_value = 0.72
        ov.inputs['Sheen Roughness'].default_value = 0.56
    # 温润东方大漆红（控 Coat <= 0.06 防反白）
    m['opera_lacquer_red'] = basic('V7_OperaLacquerRed', (0.34, 0.042, 0.038), 0.38, 0.02)
    olr = m['opera_lacquer_red'].node_tree.nodes.get('Principled BSDF')
    olr.inputs['Coat Weight'].default_value = 0.06
    olr.inputs['Coat Roughness'].default_value = 0.34
    m['opera_gold_trim'] = basic('V7_OperaGoldTrim', (0.92, 0.70, 0.24), 0.19, 0.96)
    m['opera_clock_brass'] = basic('V7_OperaClockBrass', (0.88, 0.64, 0.20), 0.21, 0.96)
    m['opera_clock_bronze'] = basic('V7_OperaClockBronze', (0.52, 0.34, 0.14), 0.28, 0.92)
    m['vanity_bulb_glow'] = basic('V7_VanityBulbGlow', (1.0, 0.82, 0.50), 0.14, 0.0, emission=2.8)
    m['vanity_mirror'] = basic('V7_VanityMirror', (0.86, 0.84, 0.80), 0.025, 1.0)
    m['opera_lantern_glow'] = basic('V7_OperaLanternGlow', (1.0, 0.56, 0.22), 0.55, 0.0, emission=2.4)
    m['opera_plaque_art'] = _external_or_fallback_art(
        'opera_plaque_art', 'opera_plaque_09.png', _recipe_xuan_window, rough=0.38, emission_strength=0.14, coat=0.05,
    )
    m['opera_poster_art'] = _external_or_fallback_art(
        'opera_poster_art', 'opera_poster_09.png', _recipe_xuan_window, rough=0.56, emission_strength=0.04,
    )

    # 10 雨后台北纯白拱顶艺术画廊
    m['taipei_terrazzo_tile'] = _pbr_material('taipei_terrazzo_tile', _recipe_taipei_terrazzo_tile, scale=2.2, coat=0.22, coat_rough=0.24, normal_strength=0.44, flat_bake=True)
    m['gallery_linen_rug'] = _pbr_material('gallery_linen_rug', _recipe_gallery_linen_rug, scale=1.0, normal_strength=0.34, flat_bake=True)
    m['gallery_white_plaster'] = basic('V7_GalleryWhitePlaster', (0.86, 0.85, 0.82), 0.72, 0.0)
    m['gallery_plinth_plaster'] = basic('V7_GalleryPlinthPlaster', (0.88, 0.87, 0.84), 0.60, 0.0)
    m['gallery_oak_trim'] = basic('V7_GalleryOakTrim', (0.62, 0.47, 0.31), 0.44, 0.0)
    m['gallery_window_frame'] = basic('V7_GalleryWindowFrame', (0.20, 0.25, 0.27), 0.32, 0.72)
    m['gallery_string_silk'] = basic('V7_GalleryStringSilk', (0.74, 0.74, 0.72), 0.62, 0.0)
    m['gallery_cage_brass'] = basic('V7_GalleryCageBrass', (0.88, 0.68, 0.28), 0.20, 0.94)
    for bkey, bcol in (
        ('balloon_coral', (0.94, 0.50, 0.44)),
        ('balloon_mint', (0.38, 0.80, 0.66)),
        ('balloon_butter', (0.95, 0.80, 0.40)),
        ('balloon_sky', (0.48, 0.74, 0.90)),
        ('balloon_lavender', (0.74, 0.62, 0.88)),
    ):
        bm = basic(f'V7_{bkey}', bcol, 0.16, 0.02)
        bbsdf = bm.node_tree.nodes.get('Principled BSDF')
        bbsdf.inputs['Coat Weight'].default_value = 0.65
        bbsdf.inputs['Coat Roughness'].default_value = 0.10
        if 'Subsurface Weight' in bbsdf.inputs:
            bbsdf.inputs['Subsurface Weight'].default_value = 0.24
        m[bkey] = bm
    m['gallery_paintings_art'] = _external_or_fallback_art(
        'gallery_paintings_art', 'gallery_paintings_10.png', _recipe_xuan_window, rough=0.62, emission_strength=0.05,
    )
    m['taipei_garden_wall'] = basic('V7_TaipeiGardenWall', (0.64, 0.66, 0.64), 0.78, 0.0)
    m['taipei_distant_hills'] = basic('V7_TaipeiDistantHills', (0.42, 0.54, 0.56), 0.88, 0.0)

    # 11 台北小巨蛋 360° 万人青绿荧光海环形体育馆
    m['arena_stage_floor'] = _pbr_material('arena_stage_floor', _recipe_arena_stage_floor, scale=2.4, normal_strength=0.38, flat_bake=True)
    m['arena_stand_dark'] = basic('V7_ArenaStandDark', (0.045, 0.068, 0.080), 0.76, 0.12)
    m['arena_dome_shell'] = basic('V7_ArenaDomeShell', (0.032, 0.056, 0.070), 0.74, 0.22)
    m['arena_truss_black'] = basic('V7_ArenaTrussBlack', (0.14, 0.17, 0.19), 0.28, 0.88)
    m['arena_emerald_neon'] = basic('V7_ArenaEmeraldNeon', (0.12, 0.92, 0.62), 0.16, 0.0, emission=2.8)
    # 严格调回苏打绿青绿星海色温（避免过曝死白）
    m['arena_glow_a'] = basic('V7_ArenaGlowA', (0.06, 0.84, 0.52), 0.22, 0.0, emission=2.1)
    m['arena_glow_b'] = basic('V7_ArenaGlowB', (0.18, 0.92, 0.68), 0.22, 0.0, emission=2.4)
    m['arena_glow_c'] = basic('V7_ArenaGlowC', (0.44, 0.96, 0.80), 0.22, 0.0, emission=2.0)
    m['arena_spot_beam'] = basic('V7_ArenaSpotBeam', (0.64, 1.0, 0.88), 0.14, 0.0, emission=4.2)
    # 演唱会高空双轴渐变柔和体积光柱贴图（横向 sin^3.5 柔边 + 纵向末端平滑归零，Cycles 与 glTF/Three.js 100% 一致无硬边！）
    beam_path = _CACHE / 'arena_beam_soft.png'
    bu = np.linspace(0.0, 1.0, 256, dtype=np.float32)[None, :]
    bv = np.linspace(0.0, 1.0, 256, dtype=np.float32)[:, None]
    edge_fade = np.power(np.maximum(0.0, np.sin(pi * bu)), 3.6)
    # 注意图像行 0 在底 (v=0 为远端), 行 255 在顶 (v=1 为灯口)
    tip_in = np.clip((1.0 - bv) / 0.08, 0.0, 1.0)
    tail_out = np.power(np.clip(bv, 0.0, 1.0), 2.5)
    alpha_beam = _unit(edge_fade * tip_in * tail_out * 0.22)
    rgba_beam = np.zeros((256, 256, 4), dtype=np.float32)
    rgba_beam[..., 0] = 0.28
    rgba_beam[..., 1] = 0.96
    rgba_beam[..., 2] = 0.76
    rgba_beam[..., 3] = alpha_beam
    _save_png(beam_path, rgba_beam, alpha=True)
    beam_mat = bpy.data.materials.new('V7_ArenaVolumetricCone')
    beam_mat.use_nodes = True
    beam_mat.blend_method = 'BLEND'
    bt = beam_mat.node_tree
    bn, bl = bt.nodes, bt.links.new
    bb = bn.get('Principled BSDF')
    bb.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    bb.inputs['Roughness'].default_value = 1.0
    bb.inputs['Emission Strength'].default_value = 1.55
    buv = bn.new('ShaderNodeUVMap')
    buv.uv_map = 'UVMap'
    btex = bn.new('ShaderNodeTexImage')
    btex.image = bpy.data.images.load(str(beam_path), check_existing=True)
    btex.image.colorspace_settings.name = 'sRGB'
    btex.extension = 'CLIP'
    bl(buv.outputs['UV'], btex.inputs['Vector'])
    bl(btex.outputs['Color'], bb.inputs['Emission Color'])
    bl(btex.outputs['Alpha'], bb.inputs['Alpha'])
    m['arena_vol_cone'] = beam_mat
    m['arena_led_screen'] = _external_or_fallback_art(
        'arena_led_screen', 'arena_led_screen_11.png', _recipe_xuan_window, rough=0.28, emission_strength=1.18,
    )
    m['arena_case_badge'] = _external_or_fallback_art(
        'arena_case_badge', 'arena_case_badge_11.png', _recipe_xuan_window, rough=0.36, emission_strength=0.14,
    )

    # 12 池堂怪谈 超现实波普魔幻池塘剧场
    m['pond_basalt_floor'] = _pbr_material('pond_basalt_floor', _recipe_pond_basalt_floor, scale=2.0, normal_strength=0.72, flat_bake=True)
    m['pond_basalt_top'] = _pbr_material('pond_basalt_top', _recipe_pond_basalt_floor, scale=1.35, normal_strength=0.68)
    m['pond_basalt_dark'] = basic('V7_PondBasaltDark', (0.036, 0.050, 0.056), 0.56, 0.10)
    m['pond_night_wall'] = basic('V7_PondNightWall', (0.036, 0.072, 0.088), 0.84, 0.0)
    m['pond_stair_white'] = basic('V7_PondStairWhite', (0.76, 0.80, 0.78), 0.56, 0.0)
    m['pond_lotus_leaf'] = basic('V7_PondLotusLeaf', (0.06, 0.34, 0.25), 0.38, 0.02, emission=0.10)
    plb = m['pond_lotus_leaf'].node_tree.nodes.get('Principled BSDF')
    plb.inputs['Coat Weight'].default_value = 0.24
    plb.inputs['Coat Roughness'].default_value = 0.28
    m['pond_lotus_vein'] = basic('V7_PondLotusVein', (0.22, 0.94, 0.80), 0.26, 0.0, emission=1.75)
    m['pond_lotus_petal'] = basic('V7_PondLotusPetal', (1.0, 0.56, 0.28), 0.30, 0.0, emission=1.85)
    m['pond_lotus_core'] = basic('V7_PondLotusCore', (1.0, 0.84, 0.46), 0.18, 0.0, emission=3.4)
    m['pond_neon_teal'] = basic('V7_PondNeonTeal', (0.20, 0.96, 0.86), 0.14, 0.0, emission=3.6)
    m['pond_neon_orange'] = basic('V7_PondNeonOrange', (1.0, 0.46, 0.16), 0.14, 0.0, emission=3.6)
    m['pond_neon_violet'] = basic('V7_PondNeonViolet', (0.52, 0.34, 0.96), 0.18, 0.0, emission=2.2)
    m['crt_casing_grey'] = basic('V7_CRTCasingGrey', (0.18, 0.20, 0.21), 0.42, 0.12)
    m['crt_casing_teal'] = basic('V7_CRTCasingTeal', (0.12, 0.24, 0.25), 0.40, 0.14)
    m['crt_casing_cream'] = basic('V7_CRTCasingCream', (0.64, 0.60, 0.52), 0.44, 0.05)
    m['crt_screen_art'] = _external_or_fallback_art(
        'crt_screen_art', 'pond_crt_screens_12.png', _recipe_xuan_window, rough=0.14, emission_strength=1.12, coat=0.45,
    )
    return m
