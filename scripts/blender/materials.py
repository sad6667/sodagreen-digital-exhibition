"""东方美术馆的六种平铺饰面。UVMap 的 U 轴沿层理，V 轴跨层。"""

from pathlib import Path

import bpy
import numpy as np


_SIZE = 1024
_CACHE = Path(__file__).resolve().parent / "cache" / "pbr"
_U = np.arange(_SIZE, dtype=np.float32)[None, :] / _SIZE
_V = _U.T


def _unit(x):
    return np.clip(x, 0, 1)


def _smooth(x):
    return x * x * (3 - 2 * x)


def _noise(seed, nx, ny=None, v=_V):
    """周期格点插值。允许对跨层坐标作连续扭曲，所有边界仍按周期采样。"""
    ny = ny or nx
    lattice = np.random.default_rng(seed).standard_normal((ny, nx), dtype=np.float32)
    x, y = _U * nx, v * ny
    i, j = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32)
    fx = _smooth(x - i.astype(np.float32))
    fy = _smooth(y - j.astype(np.float32))
    # 先插值整行，这样扭曲坐标也只需沿 V 轴重采样。
    rows = lattice[:, i[0] % nx] * (1 - fx) + lattice[:, (i[0] + 1) % nx] * fx
    index = np.arange(_SIZE)
    return rows[j % ny, index] * (1 - fy) + rows[(j + 1) % ny, index] * fy


def _rgb(base, value, tint=(1.0, 1.0, 1.0)):
    return (np.asarray(base, np.float32) + value[..., None] * np.asarray(tint, np.float32)) / 255


def _fissures(field, width):
    # 用局部坡度估算到裂隙中心的距离，避免平缓处的矿脉膨胀成色块。
    dx, dy = _slope(field)
    distance = np.abs(field) / np.sqrt(dx * dx + dy * dy + 1e-8)
    return _unit(width + .5 - distance)


def _travertine():
    # 1.35 m 直纹切面。乳白钙质层间夹有断续的细缝，孔洞沿疏松层聚集。
    v = (_V + .003 * _noise(1, 3, 4) + .0016 * _noise(2, 6, 9)
         + .0008 * _noise(3, 19, 28) + .00035 * _noise(4, 73, 84))
    strata = _noise(5, 4, 27, v)
    silt = _noise(6, 6, 116, v)
    grain = _noise(7, 31, 382, v)
    speck = _noise(8, 570, 840)
    chalk = _unit(.6 * strata + .46 * silt + .08 * grain)
    loose = _unit(.28 - .37 * strata + .26 * silt + .22 * grain)
    grooves = _unit(-_noise(9, 24, 293, v) - .72) * loose
    pockets = _unit(_noise(10, 88, 489, v) + .3 * speck - 1.16) * loose
    tone = (3.3 * strata + 4.4 * silt + 3.9 * grain + 3 * speck + 5 * chalk
            + 3.2 * _noise(11, 14) - 26 * pockets - 23 * grooves)
    roughness = .46 + .025 * strata - .04 * chalk + .16 * pockets + .08 * grooves
    relief = .065 * grain + .03 * silt - .36 * pockets - .52 * grooves + .015 * speck
    return _rgb((216, 202, 182), tone, (.89, 1, 1.08)), roughness, relief


def _cement(board=False):
    # 2.4 m 清水面。对拉孔、模板缝在建筑网格上，贴图只含浮浆、水痕与细气孔。
    slurry = (_noise(20, 5, 6) + .68 * _noise(21, 13, 17)
              + .47 * _noise(22, 38) + .36 * _noise(23, 85))
    fines = _noise(24, 330)
    sand = _noise(25, 875)
    drips = _unit((_noise(26, 98, 4) + .65 * _noise(33, 25, 3) - .6) * .75)
    bubbles = _unit((_noise(27, 510) + .49 * sand + .18 * slurry - 2.04) * 1.6)
    tone = 6.2 * slurry + 4.5 * fines + 5 * sand - 17 * drips - 65 * bubbles
    roughness = .65 + .041 * slurry + .025 * fines + .12 * bubbles - .085 * drips
    relief = .026 * fines + .017 * sand - .71 * bubbles
    if board:
        # 15 cm 横板在湿水泥上留下木纹和轻微的吸水色差。
        board_index = np.floor(_V * 16).astype(np.int32)
        variation = np.random.default_rng(28).uniform(-1, 1, 16).astype(np.float32)
        v = _V + .004 * _noise(29, 3, 12) + .001 * _noise(30, 9, 24)
        imprint = _noise(31, 5, 210, v) + .63 * _noise(32, 27, 452, v)
        tone += 6 * imprint + 9 * variation[board_index] - 6
        roughness += .036 * imprint
        relief += .077 * imprint
    return _rgb((181, 178, 171), tone), roughness, relief


def _earth():
    # 3.8 m 夯土，每次铺土量不同。浅砂、褐色骨料与压实土层交替。
    v = (_V + .015 * _noise(40, 3, 4) + .005 * _noise(41, 10, 9)
         + .0012 * _noise(42, 37, 53) + .0005 * _noise(43, 350))
    edges = np.array([0, .13, .18, .27, .34, .37, .54, .61, .67, .79, .82, .93, 1])
    shades = np.array([2, 19, -12, 2, 15, -1, -15, 16, 0, 19, -10, 5], np.float32)
    index = np.searchsorted(edges, v % 1, side="right") - 1
    layer = shades[index]
    gravel = _noise(44, 258, 305)
    sand = _noise(45, 760)
    coarse = _unit(-layer * .06 + .23 + .25 * _noise(46, 10, 14))
    chips = _unit((-gravel - .48 * sand + .55 * coarse - 1.73) * 1.3)
    tone = .78 * layer + 6 * _noise(47, 19, 26) + 10 * sand + 8 * gravel - 39 * chips
    roughness = .77 + .082 * coarse + .023 * gravel
    relief = .01 * layer + (.09 + .088 * coarse) * gravel + .066 * sand - .36 * chips
    return _rgb((177, 162, 141), tone, (.92, 1, 1.04)), roughness, relief


def _basalt():
    # 1.35 m 深黑石材，白色矿脉窄且断续。
    v = _V + .034 * _noise(50, 3, 4) + .012 * _noise(51, 11, 16) + .003 * _noise(52, 88)
    seam = _fissures(_noise(53, 3, 8, v), 1)
    grit = _noise(54, 542)
    vein = seam * _unit(.52 + _noise(55, 23) + .36 * grit)
    crystal = _unit((grit - 1.84) * 1.3)
    bed = _noise(56, 12, 34, v)
    tone = 3.4 * bed + 4.6 * grit + 2.5 * _noise(57, 94) + 43 * vein + 22 * crystal
    return _rgb((39, 40, 40), tone), .39 + .041 * bed + .06 * crystal, .031 * grit + .06 * vein


def _walnut():
    # 0.8 m 烟熏胡桃木。细导管跟随年轮的弯曲方向。
    v = _V + .023 * _noise(60, 2, 5) + .003 * _noise(61, 4, 17)
    grain = _noise(62, 3, 110, v)
    fiber = _noise(63, 9, 360, v)
    vessel = _unit(-_noise(64, 79, 609, v) - 1.16)
    tone = (11 * _noise(65, 3, 13, v) + 9 * grain + 6.5 * fiber
            + 2.4 * _noise(66, 244, 715) - 24 * vessel)
    roughness = .36 + .029 * grain + .08 * vessel
    relief = .02 * grain + .023 * fiber - .117 * vessel
    return _rgb((105, 68, 46), tone, (1.09, .86, .68)), roughness, relief


def _slope(height):
    return tuple((np.roll(height, 1, axis) - np.roll(height, -1, axis)) * .5 for axis in (1, 0))


def _normal(height):
    # 高程以纹素为单位，环绕差分得到 OpenGL 切线空间法线。
    dx, dy = _slope(height)
    vector = np.stack((dx, dy, np.ones_like(dx)), axis=-1)
    return .5 + .5 * vector / np.sqrt(1 + dx * dx + dy * dy)[..., None]


def _save(path, pixels):
    # 色值已按 sRGB 编码。以数据像素写盘，载入时再给 BaseColor 标明 sRGB。
    image = bpy.data.images.new(path.stem, width=_SIZE, height=_SIZE, alpha=False, is_data=True)
    try:
        rgba = np.ones((_SIZE, _SIZE, 4), np.float32)
        rgba[:, :, :3] = _unit(pixels)
        image.pixels.foreach_set(rgba.ravel())
        image.filepath_raw = str(path)
        image.file_format = "PNG"
        image.save()
    finally:
        bpy.data.images.remove(image)


def _material(key, recipe):
    paths = [_CACHE / f"{key}_{kind}.png" for kind in ("BaseColor", "Roughness", "Normal")]
    if any(not p.exists() or p.stat().st_mtime_ns < Path(__file__).stat().st_mtime_ns for p in paths):
        base, roughness, height = recipe()
        _save(paths[0], base)
        _save(paths[1], roughness[..., None])
        _save(paths[2], _normal(height))

    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    uv = nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    uv.location = (-970, 200)
    normal = nodes.new("ShaderNodeNormalMap")
    normal.uv_map = uv.uv_map
    normal.location = (-365, -430)
    link(normal.outputs["Normal"], shader.inputs["Normal"])
    targets = (shader.inputs["Base Color"], shader.inputs["Roughness"], normal.inputs["Color"])
    for i, (path, target) in enumerate(zip(paths, targets)):
        texture = nodes.new("ShaderNodeTexImage")
        texture.location = (-730, 240 - 335 * i)
        texture.image = bpy.data.images.load(str(path), check_existing=True)
        texture.image.colorspace_settings.name = "sRGB" if i == 0 else "Non-Color"
        link(uv.outputs["UV"], texture.inputs["Vector"])
        link(texture.outputs["Color"], target)
    return mat


def build():
    """返回可直接分配给建筑与展台网格的 glTF 标准 PBR 材质。"""
    _CACHE.mkdir(parents=True, exist_ok=True)
    recipes = {
        "travertine": _travertine, "concrete": _cement, "board": lambda: _cement(board=True),
        "earth": _earth, "basalt": _basalt, "walnut": _walnut,
    }
    return {key: _material(key, recipe) for key, recipe in recipes.items()}
