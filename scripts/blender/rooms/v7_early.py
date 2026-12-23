"""v7.0 第 2 批（05–08 早期四专）电影级实景片场独立展室构建器：
- 05《苏打绿（同名）》(`sodagreen-self-titled`)：复古大学社团 / 台北绿意青春排练室 × 贴纸木箱实体展台
- 06《小宇宙》(`little-universe`)：复古蒸汽朋克天文台 × 星图档案库 × 黄铜星仪台实体展台
- 07《无与伦比的美丽》(`incomparable-beauty`)：油画感莫奈睡莲玻璃花房 × 巨型白昼满月 × 铸铁雕花花几实体展台（严禁绵羊与毛线）
- 08《陪我歌唱》(`sing-with-me`)：保留 8.8 分深胡桃木声学雨夜琴房骨架 × 豪华增配立式钢琴、暖背光黑胶唱片柜、焦糖真皮沙发、真空管功放 × 深胡桃木琴柜实体展台
"""
from math import cos, pi, radians, sin
from random import Random
import bpy

from surfaces import Surface, empty, polar, steps
from finishes import basic, tinted, TINTS
import nature_trees as nt
import lighting
from seasons_rooms import _calm_water
from early_rooms import (
    _gradient_sky,
    _lush_green_foliage,
    _place_fern_cluster,
    _place_rich_tree,
    _rain_bamboo_grove,
    _slender_fern_foliage,
    _terrazzo_material,
    _vertical_walnut_slat,
)
import v7_materials as v7m
import v7_props as v7p


def _coplanar_floor_with_rug(arch, x0, x1, y0, y1, rx0, rx1, ry0, ry1, floor_mat, rug_mat):
    """共面无重叠铺设地板与中央地毯（同进 arch 烘焙 2K Lightmap，100% 根除 AO 黑框与浮贴感）。"""
    # 四周 4 块共面木/石地板
    arch.quad((x0, y0, 0.0), (x1, y0, 0.0), (x1, ry0, 0.0), (x0, ry0, 0.0), floor_mat)
    arch.quad((x0, ry1, 0.0), (x1, ry1, 0.0), (x1, y1, 0.0), (x0, y1, 0.0), floor_mat)
    arch.quad((x0, ry0, 0.0), (rx0, ry0, 0.0), (rx0, ry1, 0.0), (x0, ry1, 0.0), floor_mat)
    arch.quad((rx1, ry0, 0.0), (x1, ry0, 0.0), (x1, ry1, 0.0), (rx1, ry1, 0.0), floor_mat)
    # 中央共面 1:1 UV 地毯
    arch.ribbon([(rx0, ry0, 0.0), (rx1, ry0, 0.0)], [(rx0, ry1, 0.0), (rx1, ry1, 0.0)],
                rug_mat, lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))


# ==============================================================================
# 05 · 苏打绿（同名） — 复古大学社团 / 台北绿意青春排练室
# ==============================================================================
def build_v7_self_titled(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    v7m.register_v7_seasons_materials(m)
    v7m.register_v7_early_materials(m)

    root = empty('Room_sodagreen-self-titled')
    root['custom_plinth'] = True
    arch = Surface('CampusArch', m, atlas)
    struct = Surface('CampusStruct', m)
    glass_surf = Surface('CampusGlass', m)

    X0, X1 = -6.0, 6.0
    Y0, Y1 = -5.8, 6.4
    H = 4.95
    PAD = 0.45

    # 1. 共面老橡木长条地板 + 中央复古苏打绿条纹地毯（进 arch 烘 2K Lightmap）
    _coplanar_floor_with_rug(arch, X0, X1, Y0, Y1, -2.35, 2.35, -1.85, 1.95, 'campus_oak_floor', 'campus_green_rug')

    # 2. 四壁暖白复古红砖墙 + 1.15m 高实木护墙板（左墙留两扇大老木百叶落地窗）
    # 北主墙（正前）、东墙（右侧）、南后墙
    arch.quad((X0, Y1, 0.0), (X1, Y1, 0.0), (X1, Y1, H), (X0, Y1, H), 'campus_white_brick')
    arch.quad((X1, Y1, 0.0), (X1, Y0, 0.0), (X1, Y0, H), (X1, Y1, H), 'campus_white_brick')
    arch.quad((X1, Y0, 0.0), (X0, Y0, 0.0), (X0, Y0, H), (X1, Y0, H), 'campus_white_brick')

    # 左西墙：开两扇宽 2.2m 老木百叶窗 y ∈ [-1.6, 0.6] 与 y ∈ [2.2, 4.4], z ∈ [0.72, 3.85]
    W_Z0, W_Z1 = 0.72, 3.85
    w_spans = [(-1.6, 0.6), (2.2, 4.4)]
    # 下墙裙与上过梁
    arch.quad((X0, Y0, 0.0), (X0, Y1, 0.0), (X0, Y1, W_Z0), (X0, Y0, W_Z0), 'campus_white_brick')
    arch.quad((X0, Y0, W_Z1), (X0, Y1, W_Z1), (X0, Y1, H), (X0, Y0, H), 'campus_white_brick')
    # 窗间墙垛
    for ya, yb in ((Y0, -1.6), (0.6, 2.2), (4.4, Y1)):
        arch.quad((X0, ya, W_Z0), (X0, yb, W_Z0), (X0, yb, W_Z1), (X0, ya, W_Z1), 'campus_white_brick')
    for wy0, wy1 in w_spans:
        v7p.add_wooden_louver_window(struct, glass_surf, X0 - 0.04, 0.5 * (wy0 + wy1), W_Z0, W_Z1, wy1 - wy0)

    # 室内原木护墙板与踢脚线（压低贴墙，不遮挡海报）
    struct.box(0.0, Y1 - 0.03, 0.56, X1 - X0, 0.06, 1.12, 'campus_wainscot')
    struct.box(X1 - 0.03, 0.5 * (Y0 + Y1), 0.56, 0.06, Y1 - Y0, 1.12, 'campus_wainscot')
    struct.box(0.0, Y0 + 0.03, 0.56, X1 - X0, 0.06, 1.12, 'campus_wainscot')
    struct.box(X0 + 0.03, 0.5 * (Y0 + Y1), 0.36, 0.06, Y1 - Y0, 0.72, 'campus_wainscot')

    # 3. 法线朝内且外扩压边的木质屋顶天花 + 5 道复古松木桁架横梁 + 3 盏工业吊灯
    arch.quad((X0 - PAD, Y1 + PAD, H), (X1 + PAD, Y1 + PAD, H),
              (X1 + PAD, Y0 - PAD, H), (X0 - PAD, Y0 - PAD, H), 'campus_wainscot')
    struct.quad((X0 - PAD, Y0 - PAD, H + 0.25), (X1 + PAD, Y0 - PAD, H + 0.25),
                (X1 + PAD, Y1 + PAD, H + 0.25), (X0 - PAD, Y1 + PAD, H + 0.25), 'campus_wainscot')
    beam_surf = Surface('CampusCeilingBeams', m)
    for by in steps(Y0 + 1.2, Y1 - 1.2, 4):
        beam_surf.box(0.0, by, H - 0.14, X1 - X0 + 0.1, 0.20, 0.28, 'campus_wainscot')
    beam_obj = beam_surf.finish(root)
    beam_obj['hide_in_bake'] = True
    for lx, ly in ((-2.4, 2.2), (0.0, 0.2), (2.4, 2.2)):
        v7p.add_industrial_pendant(struct, lx, ly, H, 3.25)

    # 4. 正前北墙：大幅复古演出海报拼接墙 + 官方高清《苏打绿》木框专辑原画 + 校园墨绿黑板
    # 左侧演出海报墙（x ∈ [-4.9, -0.7], z ∈ [1.55, 3.65]）
    struct.box(-2.8, Y1 - 0.04, 2.60, 4.30, 0.05, 2.20, 'campus_wainscot')
    struct.ribbon([(-4.88, Y1 - 0.072, 1.56), (-0.72, Y1 - 0.072, 1.56)],
                  [(-4.88, Y1 - 0.072, 3.64), (-0.72, Y1 - 0.072, 3.64)],
                  'self_titled_posters', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    # 中右：原木相框装裱官方高清《苏打绿》专辑原画（x ∈ [0.15, 1.95], z ∈ [1.75, 3.55]）
    struct.box(1.05, Y1 - 0.04, 2.65, 1.94, 0.06, 1.94, 'campus_wainscot')
    struct.ribbon([(0.16, Y1 - 0.078, 1.76), (1.94, Y1 - 0.078, 1.76)],
                  [(0.16, Y1 - 0.078, 3.54), (1.94, Y1 - 0.078, 3.54)],
                  'self_titled_cover_art', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    # 东右墙：校园墨绿排练黑板（精确 UV 映射手写粉笔歌单 campus_chalkboard.png！）
    struct.box(X1 - 0.05, 1.6, 2.45, 0.06, 3.40, 1.75, 'campus_wainscot')
    struct.ribbon([(X1 - 0.088, 3.22, 1.66), (X1 - 0.088, -0.02, 1.66)],
                  [(X1 - 0.088, 3.22, 3.24), (X1 - 0.088, -0.02, 3.24)],
                  'chalkboard_green', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    struct.box(X1 - 0.14, 1.6, 1.58, 0.12, 3.30, 0.06, 'campus_wainscot')

    # 5. 标志陈设：荧光绿苏打水玻璃门冰柜、乐队排练器材、吉他群、话筒架与乐谱架
    v7p.add_soda_fridge(struct, glass_surf, 4.35, 5.25, 0.0, ang_deg=-24.0)
    v7p.add_marshall_stack(struct, -3.75, 5.15, 0.0, ang_deg=18.0, double_cab=False)
    v7p.add_electric_guitar(struct, -2.55, 5.10, 0.0, ang_deg=14.0, body_mat='guitar_cream')
    v7p.add_electric_guitar(struct, -1.85, 5.20, 0.0, ang_deg=-8.0, body_mat='guitar_burst')
    v7p.add_mic_stand_and_amp(struct, 1.35, 4.65, 0.0, ang_deg=-15.0)
    v7p.add_music_stand(struct, -0.55, 4.45, 0.0, ang_deg=12.0)
    # 贴纸木箱定制实体展台（精准坐落原点）
    v7p.add_sticker_crate_plinth(struct)

    # 6. 左窗外台北校园阳光绿意（扎实接地 z = -2.5 防底缝穿帮）
    struct.quad((X0 - 14.0, -14.0, -0.15), (X0 - 0.1, -14.0, -0.15),
                (X0 - 0.1, 14.0, -0.15), (X0 - 14.0, 14.0, -0.15), 'taitung_grass')
    struct.quad((X0 - 14.0, -14.0, -2.5), (X0 - 14.0, 14.0, -2.5),
                (X0 - 14.0, 14.0, 9.5), (X0 - 14.0, -14.0, 9.5), 'taitung_near_hill')
    campus_leaf = _lush_green_foliage('Leaves_CampusFoliage', [(52, 134, 68), (82, 166, 86), (40, 108, 56)], sss=0.35)
    _place_rich_tree(root, 'CampusTreeA', (X0 - 3.6, 3.2, -0.1), (4.6, 5.2), campus_leaf, seed=51, rot_z=22)
    _place_rich_tree(root, 'CampusTreeB', (X0 - 3.8, -0.8, -0.1), (4.2, 4.8), campus_leaf, seed=53, rot_z=-35)

    arch.finish(root)
    struct.finish(root)
    glass_obj = glass_surf.finish(root)
    glass_obj['always_shadowless'] = True

    # 7. 台北午后暖阳布光（严控室内灯光距天花 >= 1.5m 防插穿亮斑）
    _gradient_sky(scene, (0.76, 0.88, 0.96), (0.30, 0.62, 0.92), camera_strength=1.6, diffuse_strength=0.45, from_max=0.32)
    lighting.light('CampusSun', (-20.0, -4.5, 11.5), (1.0, 1.5, 0.0), 8.2, 0.85, (1.0, 0.92, 0.76), 'SUN')
    lighting.light('CampusWindowFill', (X0 - 1.4, 1.4, 2.5), (2.0, 1.4, 1.2), 260, 4.2, (1.0, 0.96, 0.88))
    bpy.data.objects['CampusWindowFill'].visible_glossy = False
    lighting.light('CampusWarmKey', (-1.5, -2.2, 3.35), (0.0, 0.0, 1.0), 135, 1.8, (1.0, 0.94, 0.84))
    bpy.data.objects['CampusWarmKey'].visible_glossy = False
    lighting.light('CampusFridgeGlow', (3.75, 4.55, 1.35), (4.35, 5.25, 1.20), 14, 0.85, (0.48, 0.96, 0.68))
    bpy.data.objects['CampusFridgeGlow'].visible_glossy = False

    extra = (
        ('05_self_titled_side', (-4.2, -3.6, 1.72), (2.2, 3.8, 1.75), 22.0),
    )
    return root, [glass_obj, beam_obj], ((-2.15, -4.65, 1.56), (0.45, 2.6, 1.72), 20.5, -0.14, 128, 0.02, 96, extra)


# ==============================================================================
# 06 · 小宇宙 — 复古蒸汽朋克天文台 × 星图档案库
# ==============================================================================
def build_v7_little_universe(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    v7m.register_v7_seasons_materials(m)
    v7m.register_v7_early_materials(m)

    root = empty('Room_little-universe')
    root['custom_plinth'] = True
    arch = Surface('AstroArch', m, atlas)
    struct = Surface('AstroStruct', m)
    glass_surf = Surface('AstroGlass', m)

    R = 7.6
    H_WALL = 4.65
    H_DOME = 7.85
    R_OCU = 1.95

    # 1. 深胡桃木古典人字拼圆盘地板（进 arch 烘 2K Lightmap）
    ang72 = steps(0, 360, 72)[:-1]
    arch.planar_fan([polar(t, R + 0.12, 0.0)[:2] for t in ang72], 0.0, 'herringbone_walnut', center=(0.0, 0.0))
    # 地板嵌入黄铜罗盘星轨同心圆环
    struct.deck(0, 360, 2.10, 2.15, 0.002, 'astro_brass', 72)
    struct.deck(0, 360, 4.60, 4.65, 0.002, 'astro_brass', 72)

    # 2. 四象限深靛蓝古典灰泥弧墙 + 铜肋观测穹顶（正面与顶部大观星窗）
    for q in range(4):
        arch.wall(q * 90.0, (q + 1) * 90.0, R, 0.0, H_WALL, 'astro_navy_plaster', 18)
    # 穹顶弧壁（4 象限 × 5 层高密 UV，留顶部 R_OCU 观星天窗）
    dome_steps = 5
    prof = []
    for k in range(dome_steps + 1):
        t = k / dome_steps
        rad = R + (R_OCU - R) * (t ** 0.90)
        z = H_WALL + (H_DOME - H_WALL) * sin(t * pi * 0.5)
        prof.append((rad, z))
    for q in range(4):
        q_angs = steps(q * 90.0, (q + 1) * 90.0, 18)
        for k in range(dome_steps):
            r0, z0 = prof[k]
            r1, z1 = prof[k + 1]
            arch.ribbon([polar(a, r0, z0) for a in q_angs], [polar(a, r1, z1) for a in q_angs], 'astro_navy_plaster')
    # 12 道拉丝古铜穹顶弧肋 + 顶部黄铜观测天窗环 + 单通道玻璃
    for i in range(12):
        a = i * 30.0
        for k in range(dome_steps):
            p0 = polar(a, prof[k][0] - 0.04, prof[k][1])
            p1 = polar(a, prof[k + 1][0] - 0.04, prof[k + 1][1])
            struct.rod(p0, p1, 0.055, 'astro_copper', 8)
    struct.deck(0, 360, R - 0.16, R + 0.04, H_WALL, 'astro_brass', 72)
    struct.deck(0, 360, R_OCU - 0.06, R_OCU + 0.14, H_DOME, 'astro_brass', 48)
    # 天窗完全敞开通透仰望深空星空（彻底移除反光玻璃盖板，100% 根除天窗镜面反射室内书架的 P0 穿帮！）

    # 3. 环绕式深桃花心木星图档案书架（覆盖左右与后弧段，带旋转滑动黄铜书梯）
    v7p.add_curved_archive_bookshelf(struct, R - 0.04, 24.0, 118.0, 0.0, 3.85, with_ladder=True, seed=601)
    v7p.add_curved_archive_bookshelf(struct, R - 0.04, 242.0, 336.0, 0.0, 3.85, with_ladder=True, seed=602)
    v7p.add_curved_archive_bookshelf(struct, R - 0.04, 134.0, 226.0, 0.0, 3.85, with_ladder=False, seed=603)

    # 4. 正前大幅古典星图挂画（居中悬于北弧壁，角度 [-18°, +18°]）
    struct.box(0.0, R - 0.14, 2.55, 3.45, 0.08, 1.80, 'astro_mahogany')
    struct.ribbon([(-1.66, R - 0.19, 1.72), (1.66, R - 0.19, 1.72)],
                  [(-1.66, R - 0.19, 3.38), (1.66, R - 0.19, 3.38)],
                  'cosmos_star_chart', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))

    # 5. 核心视觉焦点：穹顶下巨型多层同心旋转黄铜星象仪 + 悬浮发光宇宙星系玻璃球
    v7p.add_grand_armillary_orrery(struct, root, m, 0.0, 0.35, 4.45, H_DOME, radius=1.85)
    # 观测望远镜（右前）+ 星图长桌与绿玻璃银行家台灯（左前）+ 黄铜星仪实体展台（原点）
    v7p.add_brass_telescope(struct, 2.95, 3.15, 0.0, ang_deg=-26.0)
    v7p.add_chart_table_and_lamp(struct, -3.25, 2.85, 0.0, ang_deg=32.0)
    v7p.add_brass_orrery_plinth(struct)

    arch.finish(root)
    struct.finish(root)
    glass_obj = glass_surf.finish(root)
    glass_obj['always_shadowless'] = True

    # 6. 深邃夜空 × 暖金穹顶洗墙灯 × 望远镜轮廓光 × 星图画灯交响布光（全关 visible_camera/glossy 防反光穿帮）
    _gradient_sky(scene, (0.06, 0.14, 0.30), (0.015, 0.04, 0.12), camera_strength=2.4, diffuse_strength=0.38, from_max=0.45)
    lighting.light('AstroMoonSun', (3.0, 4.0, 16.0), (0.0, 0.0, 0.0), 7.8, 1.2, (0.76, 0.88, 1.0), 'SUN')
    lighting.light('AstroOculusFill', (0.0, 0.0, H_DOME - 1.5), (0.0, 0.0, 0.0), 230, 3.2, (0.68, 0.84, 1.0))
    lighting.light('AstroWarmKey', (-1.5, -2.4, 3.8), (0.0, 0.0, 1.05), 185, 1.4, (1.0, 0.90, 0.72))
    lighting.light('AstroChartLamp', (-3.0, 2.8, 1.8), (-3.25, 2.85, 0.78), 72, 0.65, (1.0, 0.84, 0.56))
    lighting.light('AstroOrreryRim', (2.6, -1.8, 4.8), (0.0, 0.35, 4.45), 145, 1.6, (1.0, 0.84, 0.56))
    # 4 盏沿书架顶朝上柔和洗亮铜肋穹顶内壁的暖金暗灯（彻底告别穹顶死黑！）
    for k_d, (dx, dy) in enumerate(((4.2, 4.2), (-4.2, 4.2), (4.2, -4.2), (-4.2, -4.2))):
        lighting.light(f'AstroDomeWash_{k_d}', (dx, dy, H_WALL - 0.15), (dx * 0.45, dy * 0.45, H_DOME), 95, 2.2, (1.0, 0.82, 0.56))
    # 望远镜轮廓聚光 + 正前星图暖白画灯
    lighting.light('AstroScopeRim', (2.1, 1.8, 3.2), (2.95, 3.15, 1.55), 110, 0.9, (1.0, 0.88, 0.68))
    lighting.light('AstroChartWallKey', (0.0, 5.4, 3.9), (0.0, R - 0.2, 2.55), 85, 1.4, (1.0, 0.92, 0.76))
    for lname in ('AstroOculusFill', 'AstroWarmKey', 'AstroChartLamp', 'AstroOrreryRim',
                  'AstroDomeWash_0', 'AstroDomeWash_1', 'AstroDomeWash_2', 'AstroDomeWash_3',
                  'AstroScopeRim', 'AstroChartWallKey'):
        lobj = bpy.data.objects[lname]
        lobj.visible_camera = False
        lobj.visible_glossy = False

    extra = (
        ('06_little_universe_dome', (-2.4, -5.2, 1.35), (0.0, 0.6, 3.65), 16.5),
    )
    return root, [], ((-2.15, -5.25, 1.54), (0.25, 1.8, 2.35), 18.0, 0.16, 136, 0.04, 108, extra)


# ==============================================================================
# 07 · 无与伦比的美丽 — 油画感莫奈睡莲玻璃花房（严禁含绵羊与毛线）
# ==============================================================================
def build_v7_incomparable_beauty(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    v7m.register_v7_seasons_materials(m)
    v7m.register_v7_early_materials(m)
    m['lily_water'] = _calm_water('RoomLilyWater', (0.26, 0.46, 0.38), 0.014, 0.016, 0.86)

    root = empty('Room_incomparable-beauty')
    root['custom_plinth'] = True
    arch = Surface('MonetArch', m, atlas)
    struct = Surface('MonetStruct', m)
    glass_surf = Surface('MonetGlass', m)
    water_surf = Surface('MonetWater', m)

    X0, X1 = -6.4, 6.4
    Y0, Y1 = -5.8, 8.2
    H_EAVE, H_RIDGE = 4.60, 6.85
    # 室内睡莲水景池：y ∈ [2.55, 7.65], x ∈ [-5.2, 5.2]
    PX0, PX1, PY0, PY1 = -5.2, 5.2, 2.55, 7.65

    # 1. 法式浅暖石砖干地坪（绕开水景池，共面无重叠进 arch 烘焙）
    arch.quad((X0, Y0, 0.0), (X1, Y0, 0.0), (X1, PY0, 0.0), (X0, PY0, 0.0), 'monet_stone_tile')
    arch.quad((X0, PY0, 0.0), (PX0, PY0, 0.0), (PX0, Y1, 0.0), (X0, Y1, 0.0), 'monet_stone_tile')
    arch.quad((PX1, PY0, 0.0), (X1, PY0, 0.0), (X1, Y1, 0.0), (PX1, Y1, 0.0), 'monet_stone_tile')
    arch.quad((PX0, PY1, 0.0), (PX1, PY1, 0.0), (PX1, Y1, 0.0), (PX0, Y1, 0.0), 'monet_stone_tile')
    # 睡莲池青石压边、池底与静谧反光水面
    struct.box(0.0, PY0 - 0.08, 0.04, PX1 - PX0 + 0.32, 0.16, 0.12, 'monet_stone_tile')
    struct.box(0.0, PY1 + 0.08, 0.04, PX1 - PX0 + 0.32, 0.16, 0.12, 'monet_stone_tile')
    struct.box(PX0 - 0.08, 0.5 * (PY0 + PY1), 0.04, 0.16, PY1 - PY0, 0.12, 'monet_stone_tile')
    struct.box(PX1 + 0.08, 0.5 * (PY0 + PY1), 0.04, 0.16, PY1 - PY0, 0.12, 'monet_stone_tile')
    struct.quad((PX0, PY0, -0.34), (PX1, PY0, -0.34), (PX1, PY1, -0.34), (PX0, PY1, -0.34), 'lily_pool_bed')
    water_surf.quad((PX0, PY0, -0.04), (PX1, PY0, -0.04), (PX1, PY1, -0.04), (PX0, PY1, -0.04), 'lily_water')

    # 2. 维多利亚墨绿铸铁弧拱玻璃花房主体骨架（低矮矮墙 + 密排弧拱铸铁桁架 + 单通道玻璃）
    # 0.65m 高古典矮石墙裙
    for wx, y_a, y_b in ((X0, Y0, Y1), (X1, Y0, Y1)):
        struct.box(wx, 0.5 * (y_a + y_b), 0.32, 0.24, y_b - y_a, 0.64, 'monet_stone_tile')
    struct.box(0.0, Y1, 0.32, X1 - X0, 0.24, 0.64, 'monet_stone_tile')
    struct.box(0.0, Y0, 0.32, X1 - X0, 0.24, 0.64, 'monet_stone_tile')

    # 7 道维多利亚墨绿铸铁弧拱大桁架（横跨 X0..X1）
    n_arch = 16
    half_span = (X1 - X0) * 0.5
    arch_ys = steps(Y0 + 0.2, Y1 - 0.2, 6)
    for ay in arch_ys:
        struct.rod((X0, ay, 0.64), (X0, ay, H_EAVE), 0.075, 'iron_sage_green', 10)
        struct.rod((X1, ay, 0.64), (X1, ay, H_EAVE), 0.075, 'iron_sage_green', 10)
        pts = [(-half_span * cos(pi * i / n_arch), ay, H_EAVE + (H_RIDGE - H_EAVE) * sin(pi * i / n_arch)) for i in range(n_arch + 1)]
        for i in range(n_arch):
            struct.rod(pts[i], pts[i + 1], 0.062, 'iron_sage_green', 8)
            # 轻盈内弦双弧肋
            p_in0 = (pts[i][0] * 0.96, ay, pts[i][2] - 0.22)
            p_in1 = (pts[i + 1][0] * 0.96, ay, pts[i + 1][2] - 0.22)
            struct.rod(p_in0, p_in1, 0.024, 'iron_sage_green', 6)
            if i % 2 == 0:
                struct.rod(pts[i], p_in0, 0.018, 'iron_sage_green', 6)
    # 纵向铸铁檩条与窗棂 + 单通道高透花房玻璃
    for k in range(0, n_arch + 1, 2):
        rx = -half_span * cos(pi * k / n_arch)
        rz = H_EAVE + (H_RIDGE - H_EAVE) * sin(pi * k / n_arch)
        struct.rod((rx, Y0, rz), (rx, Y1, rz), 0.036, 'iron_sage_green', 8)
    for vz in (1.9, 3.25, H_EAVE):
        struct.rod((X0, Y0, vz), (X0, Y1, vz), 0.034, 'iron_sage_green', 8)
        struct.rod((X1, Y0, vz), (X1, Y1, vz), 0.034, 'iron_sage_green', 8)
        struct.rod((X0, Y1, vz), (X1, Y1, vz), 0.034, 'iron_sage_green', 8)
    for mx in steps(X0 + 1.2, X1 - 1.2, 5):
        struct.rod((mx, Y1, 0.64), (mx, Y1, H_EAVE + (H_RIDGE - H_EAVE) * sin(pi * (mx - X0) / (X1 - X0))), 0.034, 'iron_sage_green', 8)
    # 敞亮通透维多利亚铸铁骨架玻璃花房（不铺半截灰雾玻璃片，100% 根除立面截断线与横切满月的 P0 穿帮！）

    # 3. 莫奈睡莲水景（8 簇错落睡莲浮叶与粉白莲花）+ 水畔法式铸铁雕花花茶凉亭 + 铸铁花几实体展台
    lily_spots = [
        (-3.2, 3.6, 1.15, 'lily_bloom_pink', 71),
        (-1.4, 4.4, 1.05, 'lily_bloom_cream', 72),
        (0.5, 3.8, 1.20, 'lily_bloom_pink', 73),
        (2.3, 4.9, 1.00, 'lily_bloom_cream', 74),
        (-2.4, 6.2, 1.10, 'lily_bloom_cream', 75),
        (0.2, 6.5, 1.25, 'lily_bloom_pink', 76),
        (3.4, 6.1, 1.05, 'lily_bloom_pink', 77),
        (-0.8, 5.2, 0.95, 'lily_bloom_cream', 78),
    ]
    for lx, ly, sc, bmat, sd in lily_spots:
        v7p.add_water_lily_cluster(struct, lx, ly, -0.04, scale=sc, bloom_mat=bmat, seed=sd)
    v7p.add_french_tea_gazebo(struct, 3.55, 0.55, 0.0, rad=1.42, h_col=2.45)
    v7p.add_cast_iron_flower_plinth(struct)

    # 4. 室内外油画感繁花瀑布、垂藤与巨型悬浮白昼满月（枝条 >=0.022m 防花叶浮空）
    flower_mat = v7m.monet_flowers_foliage_material('Leaves_MonetFlowers')
    green_mat = _lush_green_foliage('Leaves_MonetGreenery', [(62, 132, 74), (96, 162, 92), (48, 108, 62)], sss=0.36)
    fern_mat = _slender_fern_foliage('Leaves_MonetFern', [(54, 122, 68), (82, 152, 86), (42, 98, 56)])
    # 沿真实铸铁檐梁 (x=±6.4, z=4.60) 与北端弧拱梁 (y=8.0) 生发垂落繁花藤瀑（先铺横攀枝紧贴铸铁梁再垂落，100% 零浮空！）
    rng = Random(707)
    vines, blooms = nt._Batch(), nt._Batch()
    # 沿东西檐梁与北端横梁铺设连续粗藤蔓主干（完全紧贴铸铁骨架）
    vines.branch([nt.V((X0 + 0.04, -2.5, H_EAVE)), nt.V((X0 + 0.04, 2.5, H_EAVE)), nt.V((X0 + 0.04, 7.6, H_EAVE))], 0.036, 0.028, 6, 4)
    vines.branch([nt.V((X1 - 0.04, 1.5, H_EAVE)), nt.V((X1 - 0.04, 5.0, H_EAVE)), nt.V((X1 - 0.04, 7.6, H_EAVE))], 0.036, 0.028, 6, 4)
    vines.branch([nt.V((-4.5, Y1 - 0.04, H_EAVE)), nt.V((0.0, Y1 - 0.04, H_EAVE)), nt.V((4.5, Y1 - 0.04, H_EAVE))], 0.036, 0.028, 6, 4)
    for vx, vy, z_top, drop in (
        (X0 + 0.06, -1.2, H_EAVE, 1.85), (X0 + 0.06, 2.2, H_EAVE, 2.15), (X0 + 0.06, 5.2, H_EAVE, 2.30),
        (X1 - 0.06, 3.2, H_EAVE, 2.10), (X1 - 0.06, 6.0, H_EAVE, 2.00),
        (-3.6, Y1 - 0.06, H_EAVE, 1.80), (3.6, Y1 - 0.06, H_EAVE, 1.75),
    ):
        pts = [(vx + rng.uniform(-0.08, 0.08), vy + rng.uniform(-0.08, 0.08), z_top - t * drop) for t in steps(0.0, 1.0, 7)]
        pts[0] = (vx, vy, z_top + 0.03)  # 根部严密咬合铸铁横梁
        vines.branch([nt.V(p) for p in pts], 0.028, 0.018, 6, 4)
        for p in pts[1:]:
            for _ in range(10):
                ang = rng.uniform(0, 2 * pi)
                sz = rng.uniform(0.24, 0.42)
                axis = nt.V((cos(ang) * 0.65, sin(ang) * 0.65, rng.uniform(-0.65, 0.25))).normalized() * sz
                blooms.leaf(nt.V(p) + nt.V((rng.uniform(-0.10, 0.10), rng.uniform(-0.10, 0.10), rng.uniform(-0.08, 0.08))),
                            axis, sz * 0.85, rng.randrange(3), rng.uniform(-0.8, 0.8))
    vines.finish('MonetHangingVines', root, nt._bark(False), True)
    blooms.finish('MonetFlowerCascade', root, flower_mat)

    # 水畔羽状蕨丛 + 窗外郁郁葱葱莫奈油画花园（彻底覆盖死灰空地！）
    for fx, fy, r_f, sd in ((-5.5, 1.8, 0.95, 711), (-5.4, 4.6, 1.05, 712), (5.5, 4.2, 1.0, 713), (-4.2, 7.8, 1.1, 714)):
        _place_fern_cluster(root, f'MonetFern_{sd}', (fx, fy, 0.02), fern_mat, radius=r_f, fronds=34, seed=sd)
    struct.quad((-32.0, -18.0, -0.18), (32.0, -18.0, -0.18), (32.0, 36.0, -0.18), (-32.0, 36.0, -0.18), 'monet_meadow')
    _place_rich_tree(root, 'MonetExtTreeL', (-8.4, 10.6, -0.1), (7.2, 7.8), green_mat, seed=721, rot_z=18)
    _place_rich_tree(root, 'MonetExtTreeR', (8.6, 11.2, -0.1), (7.4, 8.0), green_mat, seed=722, rot_z=-42)
    _place_rich_tree(root, 'MonetExtTreeFL', (-10.2, 4.5, -0.1), (6.0, 6.6), green_mat, seed=725, rot_z=52)
    _place_rich_tree(root, 'MonetExtTreeFR', (10.2, 5.2, -0.1), (6.2, 6.8), green_mat, seed=726, rot_z=-28)
    _place_rich_tree(root, 'MonetExtBlossomL', (-4.6, 13.4, -0.1), (5.6, 5.8), flower_mat, seed=723, rot_z=30)
    _place_rich_tree(root, 'MonetExtBlossomR', (4.8, 13.8, -0.1), (5.4, 5.6), flower_mat, seed=724, rot_z=-20)
    _place_rich_tree(root, 'MonetExtShrubC', (0.2, 13.2, -0.1), (4.8, 3.2), green_mat, seed=727, rot_z=12)

    # 巨型完美圆润莫奈油画白昼满月（独立高分段、关闭阴影接收/投射、完整落于高空不被任何梁横切！）
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=3.35, location=(0.45, 25.5, 7.65))
    moon = bpy.context.active_object
    moon.name = 'DaylightFullMoon'
    moon.data.materials.append(m['daylight_moon_glow'])
    moon.data.shade_smooth()
    moon.visible_shadow = False
    moon.parent = root

    arch.finish(root)
    struct.finish(root)
    water_surf.finish(root)

    # 5. 莫奈油画暖光晴朗天穹 + 低角度金色花园暖阳
    _gradient_sky(scene, (0.94, 0.88, 0.84), (0.48, 0.72, 0.92), camera_strength=1.55, diffuse_strength=0.46, from_max=0.34)
    lighting.light('MonetSun', (16.0, 12.0, 10.5), (-0.5, 1.5, 0.0), 8.2, 1.1, (1.0, 0.90, 0.74), 'SUN')
    lighting.light('MonetSkyFill', (0.0, 1.2, H_RIDGE + 1.2), (0.0, 1.5, 0.0), 175, 6.5, (0.94, 0.96, 0.92))
    bpy.data.objects['MonetSkyFill'].visible_glossy = False
    bpy.data.objects['MonetSkyFill'].visible_camera = False
    lighting.light('MonetPlinthKey', (-1.8, -2.5, 4.2), (0.0, 0.0, 1.0), 125, 1.8, (1.0, 0.94, 0.82))
    bpy.data.objects['MonetPlinthKey'].visible_glossy = False
    bpy.data.objects['MonetPlinthKey'].visible_camera = False

    extra = (
        ('07_incomparable_beauty_side', (-4.2, -3.4, 1.72), (1.8, 4.6, 1.95), 20.0),
    )
    return root, [], ((-2.35, -4.65, 1.56), (0.35, 3.8, 2.25), 19.5, -0.14, 128, 0.03, 96, extra)


# ==============================================================================
# 08 · 陪我歌唱 — 深胡桃木声学雨夜琴房（保留 8.8 分骨架 + 豪华精装）
# ==============================================================================
def build_v7_sing_with_me(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    v7m.register_v7_seasons_materials(m)
    v7m.register_v7_early_materials(m)

    root = empty('Room_sing-with-me')
    root['custom_plinth'] = True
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
    w_bsdf.inputs['Coat Weight'].default_value = 0.06
    w_bsdf.inputs['Coat Roughness'].default_value = 0.38
    m['walnut_gloss'] = walnut_gloss

    rain_glass = basic('SalonLowEGlass', (0.76, 0.86, 0.96), 0.04, 0.0)
    rg_bsdf = rain_glass.node_tree.nodes.get('Principled BSDF')
    rg_bsdf.inputs['Transmission Weight'].default_value = 0.94
    rg_bsdf.inputs['IOR'].default_value = 1.50
    m['rain_glass'] = rain_glass

    X0, X1 = -5.6, 5.6
    Y_BACK, Y_FRONT = -5.8, 6.4
    H = 5.8

    # 1. 保留 8.8 分深暖灰水磨石地坪 + 10mm 拉丝暗黄铜嵌线
    arch.ribbon([(X0 - 0.15, Y_BACK - 0.15, 0.0), (X1 + 0.15, Y_BACK - 0.15, 0.0)],
                [(X0 - 0.15, Y_FRONT + 0.15, 0.0), (X1 + 0.15, Y_FRONT + 0.15, 0.0)],
                'salon_floor',
                lambda k, side: (((X0 - 0.15, X1 + 0.15)[k]) / 2.2, ((Y_BACK - 0.15, Y_FRONT + 0.15)[side]) / 2.2))
    for x in (-2.8, 0.0, 2.8):
        seam_trim.quad((x - 0.005, Y_BACK, 0.0010), (x + 0.005, Y_BACK, 0.0010),
                       (x + 0.005, Y_FRONT, 0.0010), (x - 0.005, Y_FRONT, 0.0010), 'brass_rod')
    for y in (-2.8, 0.2, 3.2):
        seam_trim.quad((X0, y - 0.005, 0.0010), (X1, y - 0.005, 0.0010),
                       (X1, y + 0.005, 0.0010), (X0, y + 0.005, 0.0010), 'brass_rod')

    # 2. 保留深胡桃木声学竖格栅与 5 阶声学折板吊顶（零右上角漏光）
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

    arch.quad((X0 - 0.25, Y_FRONT + 0.25, H), (X1 + 0.25, Y_FRONT + 0.25, H),
              (X1 + 0.25, Y_BACK - 0.25, H), (X0 - 0.25, Y_BACK - 0.25, H), 'salon_back')
    struct.quad((X0 - 0.35, Y_BACK - 0.35, H + 0.30), (X1 + 0.35, Y_BACK - 0.35, H + 0.30),
                (X1 + 0.35, Y_FRONT + 0.35, H + 0.30), (X0 - 0.35, Y_FRONT + 0.35, H + 0.30), 'salon_back')
    baffle_ys = steps(Y_BACK - 0.15, Y_FRONT + 0.10, 5)
    for idx in range(len(baffle_ys) - 1):
        ya, yb = baffle_ys[idx], baffle_ys[idx + 1]
        z_low = 5.26 + (idx % 2) * 0.11
        struct.box(0.0, (ya + yb) / 2, z_low + 0.14, X1 - X0 - 0.72, (yb - ya) - 0.14, 0.28, 'walnut_gloss')
    struct.box(X0 + 0.38, (Y_BACK + Y_FRONT) / 2, 5.52, 0.09, Y_FRONT - Y_BACK + 0.3, 0.68, 'walnut_gloss')
    struct.box(X1 - 0.38, (Y_BACK + Y_FRONT) / 2, 5.52, 0.09, Y_FRONT - Y_BACK + 0.3, 0.68, 'walnut_gloss')
    seam_trim.quad((X0 + 0.22, Y_BACK + 0.4, 5.64), (X0 + 0.31, Y_BACK + 0.4, 5.64),
                   (X0 + 0.31, Y_FRONT - 0.4, 5.64), (X0 + 0.22, Y_FRONT - 0.4, 5.64), 'salon_cove')
    seam_trim.quad((X1 - 0.31, Y_BACK + 0.4, 5.64), (X1 - 0.22, Y_BACK + 0.4, 5.64),
                   (X1 - 0.22, Y_FRONT - 0.4, 5.64), (X1 - 0.31, Y_FRONT - 0.4, 5.64), 'salon_cove')

    # 3. 正前 8.8m 宽雨夜落地大窗 + 3 盏黄铜圆柱吊灯 + 窗外 24 根修长雨夜青竹
    WX0, WX1, WZ0, WZ1 = -4.4, 4.4, 0.36, 5.02
    arch.quad((X0 - 0.25, Y_FRONT, 0.0), (WX0, Y_FRONT, 0.0), (WX0, Y_FRONT, H + 0.25), (X0 - 0.25, Y_FRONT, H + 0.25), 'salon_back')
    arch.quad((WX1, Y_FRONT, 0.0), (X1 + 0.25, Y_FRONT, 0.0), (X1 + 0.25, Y_FRONT, H + 0.25), (WX1, Y_FRONT, H + 0.25), 'salon_back')
    arch.quad((WX0, Y_FRONT, 0.0), (WX1, Y_FRONT, 0.0), (WX1, Y_FRONT, WZ0), (WX0, Y_FRONT, WZ0), 'basalt')
    arch.quad((WX0, Y_FRONT, WZ1), (WX1, Y_FRONT, WZ1), (WX1, Y_FRONT, H + 0.25), (WX0, Y_FRONT, H + 0.25), 'salon_back')
    struct.box(0.0, Y_FRONT - 0.14, WZ0 / 2, WX1 - WX0 + 0.2, 0.46, WZ0, 'basalt')
    struct.box(0.0, Y_FRONT + 0.04, WZ0 + 0.03, WX1 - WX0, 0.08, 0.06, 'edge')
    struct.box(0.0, Y_FRONT + 0.04, WZ1 - 0.03, WX1 - WX0, 0.08, 0.06, 'edge')
    for mx in steps(WX0, WX1, 5):
        struct.box(mx, Y_FRONT + 0.04, (WZ0 + WZ1) / 2, 0.052, 0.085, WZ1 - WZ0, 'edge')
    glass_surf.quad((WX0, Y_FRONT + 0.04, WZ0), (WX1, Y_FRONT + 0.04, WZ0),
                    (WX1, Y_FRONT + 0.04, WZ1), (WX0, Y_FRONT + 0.04, WZ1), 'rain_glass')

    pendants = ((0.26, 0.12, 2.68), (-0.42, 0.38, 2.95), (0.68, 0.62, 3.08))
    for j, (lx, ly, lz) in enumerate(pendants):
        lamp = Surface(f'SalonBrassPendant_{j+1}', m)
        lamp.rod((lx, ly, lz + 0.34), (lx, ly, 5.42), 0.0085, 'brass_rod', 10)
        lamp.rod((lx, ly, lz), (lx, ly, lz + 0.34), 0.038, 'brass', 24)
        lamp.rod((lx, ly, lz - 0.008), (lx, ly, lz + 0.012), 0.032, 'salon_lamp_glow', 20)
        lamp.finish(root)

    struct.quad((-7.4, Y_FRONT, -0.06), (7.4, Y_FRONT, -0.06), (7.4, 13.2, -0.06), (-7.4, 13.2, -0.06), 'basalt')
    water_surf.quad((-7.2, Y_FRONT + 0.08, 0.004), (7.2, Y_FRONT + 0.08, 0.004),
                    (7.2, 13.0, 0.004), (-7.2, 13.0, 0.004), 'rain_water')
    struct.quad((-7.4, 13.2, -0.1), (7.4, 13.2, -0.1), (7.4, 13.2, 5.8), (-7.4, 13.2, 5.8), 'cold')
    struct.quad((-7.4, Y_FRONT, -0.1), (-7.4, 13.2, -0.1), (-7.4, 13.2, 5.8), (-7.4, Y_FRONT, 5.8), 'cold')
    struct.quad((7.4, 13.2, -0.1), (7.4, Y_FRONT, -0.1), (7.4, Y_FRONT, 5.8), (7.4, 13.2, 5.8), 'cold')

    # 4. v7.0 豪华精装新增：高精度黑色烤漆立式钢琴、整墙暖背光黑胶唱片柜、焦糖真皮沙发与发光真空管功放、乐谱架、深胡桃木琴柜实体展台
    v7p.add_upright_piano(struct, -3.55, 3.65, 0.0, ang_deg=56.0)
    v7p.add_music_stand(struct, -2.10, 4.35, 0.0, ang_deg=28.0)
    v7p.add_vinyl_record_cabinet(struct, X1 - 0.24, 1.45, 0.0, length=4.4, height=2.25, normal_x=-1.0, seed=808)
    v7p.add_caramel_sofa_and_tube_amp(struct, 3.15, 2.35, 0.0, ang_deg=-78.0)
    v7p.add_walnut_piano_cabinet_plinth(struct)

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
        (1.35, 9.5, 5.2), (1.72, 10.1, 5.8), (2.08, 9.7, 4.9), (2.45, 10.5, 5.6), (2.82, 9.4, 5.4),
        (3.18, 10.2, 5.7), (3.55, 9.8, 5.1), (1.92, 11.1, 5.9), (2.68, 11.4, 5.3), (3.42, 11.0, 5.5),
        (-1.65, 10.2, 5.3), (-2.05, 9.8, 5.6), (-2.42, 10.7, 5.1), (-2.80, 10.1, 5.8), (-3.18, 10.9, 5.2),
        (-3.52, 9.7, 5.4), (-1.95, 11.4, 5.7), (-2.65, 11.6, 5.0), (-3.25, 11.5, 5.6),
        (-0.55, 11.5, 5.5), (0.15, 11.8, 5.2), (0.72, 11.3, 5.6), (-1.05, 11.2, 4.9), (0.95, 10.8, 4.7),
    ]
    _rain_bamboo_grove(root, bamboo_pts, seed=711)

    # 5. Cycles 精准冷暖布光（窗外冷蓝夜雨庭 × 室内 2700K 暖金吊灯、钢琴微光与黑胶柜背光）
    _gradient_sky(scene, (0.04, 0.08, 0.17), (0.02, 0.04, 0.10), camera_strength=1.50, diffuse_strength=0.18, from_max=0.35)
    wall_strip = lighting.light('RainWallLinearWash', (0.0, 12.2, 5.55), (0.0, 12.85, 1.4), 125, 10.5, (0.38, 0.62, 0.96))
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

    for idx, ((lx, ly, lz), tgt, pwr) in enumerate(zip(pendants, ((0.0, -0.08, 0.92), (-0.34, 0.22, 0.85), (0.44, 0.24, 0.85)), (195, 120, 120))):
        sp = lighting.light(f'SalonPendantSpot_{idx}', (lx, ly, lz - 0.03), tgt, pwr, 46, (1.0, 0.82, 0.54), 'SPOT')
        sp.spot_blend = 0.62
        sp.shadow_soft_size = 0.08
    # 立式钢琴专属暖金轮廓射灯 + 沙发胆机柔光 + 全部室内灯光强制关闭 Camera/Glossy/Transmission（100% 根除落地窗白色 UFO 反射！）
    ps = lighting.light('SalonPianoLight', (-2.4, 2.2, 3.6), (-3.55, 3.65, 0.92), 180, 48, (1.0, 0.86, 0.66), 'SPOT')
    ps.spot_blend = 0.55
    lighting.light('SalonSofaLight', (2.6, 1.8, 3.5), (3.4, 2.2, 0.85), 95, 1.4, (1.0, 0.82, 0.56))
    lighting.light('SalonSoftFill', (-1.8, -2.6, 4.1), (0.0, 1.5, 1.0), 75, 3.8, (1.0, 0.82, 0.60))
    for lname in ('SalonPendantSpot_0', 'SalonPendantSpot_1', 'SalonPendantSpot_2',
                  'SalonPianoLight', 'SalonSofaLight', 'SalonSoftFill',
                  'SalonWallWash_Left', 'SalonWallWash_Right', 'RainWallLinearWash'):
        lobj = bpy.data.objects[lname]
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False

    extra = (
        ('08_sing_with_me_side', (3.6, -4.4, 1.62), (-2.2, 3.4, 1.45), 21.0),
    )
    return root, [seam_obj, glass_obj], ((-2.35, -4.75, 1.50), (0.45, 3.6, 1.95), 20.0, 0.10, 144, 0.0, 128, extra)


V7_EARLY = (
    ('05_self_titled', 'sodagreen-self-titled', build_v7_self_titled),
    ('06_little_universe', 'little-universe', build_v7_little_universe),
    ('07_incomparable_beauty', 'incomparable-beauty', build_v7_incomparable_beauty),
    ('08_sing_with_me', 'sing-with-me', build_v7_sing_with_me),
)
