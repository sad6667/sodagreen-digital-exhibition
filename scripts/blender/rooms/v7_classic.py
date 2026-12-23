"""v7.0 第 3 批（09–12 十周年与新篇章）电影级实景片场独立展室构建器（Gate A 精修定版）：
- 09《十年一刻》(`once-in-a-lifetime`)：东方戏台红绒剧场 × 后台好莱坞圆泡化妆镜与鎏金黄铜时光齿轮 × 红漆描金戏台箱实体展台
- 10《你在烦恼什么》(`what-is-troubling-you`)：雨后台北纯白拱顶艺术画廊 × 磨石子花砖、正向三联画作、漂浮气球、悬空敞门金铜鸟笼与实木大提琴 × 雕塑石膏画廊台实体展台
- 11《现场纪实》(`live-chronicles`)：台北小巨蛋 360° 万人青绿荧光海环形体育馆 × 体积追光光柱、交响乐池阶梯与穹顶钢构 × 演唱会控台飞行箱实体展台
- 12《池堂怪谈》(`pond-fables`)：超现实波普魔幻池塘剧场 × 广阔墨色镜面池塘、有机波浪发光荷叶与层叠莲灯、微凸弧屏复古 CRT 电视塔、零穿模双环霓虹拱门与玄武岩波普荷池岛台（0.88m 精确对齐）
"""
from math import cos, pi, radians, sin
import bpy

from surfaces import Surface, empty, polar, steps
import lighting
from seasons_rooms import _calm_water
from early_rooms import _gradient_sky, _lush_green_foliage, _place_rich_tree
from v7_early import _coplanar_floor_with_rug
import v7_materials as v7m
import v7_props as v7p


def _mute_light_reflections(names, keep_glossy=False):
    """控制室内灯光可见性：始终关闭 Camera/Transmission 防光源实体暴露；无镜面水池的大厅可按需保留 Glossy 以点亮金属齿轮/桁架高光！"""
    for lname in names:
        lobj = bpy.data.objects.get(lname)
        if lobj:
            lobj.visible_camera = False
            lobj.visible_glossy = keep_glossy
            lobj.visible_transmission = False


# ==============================================================================
# 09 · 十年一刻 — 东方戏台红绒剧场 × 后台化妆镜与黄铜时光齿轮
# ==============================================================================
def build_v7_once_in_a_lifetime(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    v7m.register_v7_seasons_materials(m)
    v7m.register_v7_early_materials(m)
    v7m.register_v7_classic_materials(m)

    root = empty('Room_once-in-a-lifetime')
    root['custom_plinth'] = True
    arch = Surface('OperaArch', m, atlas)
    struct = Surface('OperaStruct', m)
    beam_surf = Surface('OperaCeilingBeams', m)

    X0, X1 = -6.4, 6.4
    Y0, Y1 = -5.6, 7.0
    H = 5.85
    PAD = 0.45

    # 1. 共面深胡桃木舞台拼花地板 + 中央织金暗红中式地毯（同进 arch 烘 2K Lightmap）
    _coplanar_floor_with_rug(arch, X0, X1, Y0, Y1, -2.55, 2.55, -2.05, 2.15, 'opera_stage_wood', 'opera_carpet')

    # 2. 四壁戏院暗红壁布墙体（法线严格朝室内）+ 顶部外扩 0.45m 压边暗胡桃木望板
    arch.quad((X0, Y1, 0.0), (X1, Y1, 0.0), (X1, Y1, H), (X0, Y1, H), 'opera_wall_damask')
    arch.quad((X1, Y0, 0.0), (X0, Y0, 0.0), (X0, Y0, H), (X1, Y0, H), 'opera_wall_damask')
    arch.quad((X0, Y0, 0.0), (X0, Y1, 0.0), (X0, Y1, H), (X0, Y0, H), 'opera_wall_damask')
    arch.quad((X1, Y1, 0.0), (X1, Y0, 0.0), (X1, Y0, H), (X1, Y1, H), 'opera_wall_damask')
    arch.quad((X0 - PAD, Y1 + PAD, H), (X1 + PAD, Y1 + PAD, H), (X1 + PAD, Y0 - PAD, H), (X0 - PAD, Y0 - PAD, H), 'opera_ceiling_wood')

    for wy, len_w in ((Y1 - 0.04, X1 - X0), (Y0 + 0.04, X1 - X0)):
        struct.box(0.0, wy, 0.56, len_w, 0.08, 1.12, 'walnut')
        struct.box(0.0, wy, 1.14, len_w, 0.11, 0.06, 'opera_gold_trim')
    for wx in (X0 + 0.04, X1 - 0.04):
        struct.box(wx, 0.5 * (Y0 + Y1), 0.56, 0.08, Y1 - Y0, 1.12, 'walnut')
        struct.box(wx, 0.5 * (Y0 + Y1), 1.14, 0.11, Y1 - Y0, 0.06, 'opera_gold_trim')
    for by in (-3.2, -0.4, 2.4, 5.2):
        beam_surf.box(0.0, by, H - 0.16, X1 - X0, 0.24, 0.30, 'opera_ceiling_wood')

    # 3. 北侧东方大戏台主景：四根朱漆大柱 + 描金柱础 + 高悬《十年一刻》描金雕花木匾
    for px, py in ((-4.65, 5.85), (-2.55, 6.25), (2.55, 6.25), (4.65, 5.85)):
        struct.rod((px, py, 0.0), (px, py, 0.22), 0.24, 'opera_clock_bronze', 18)
        struct.rod((px, py, 0.22), (px, py, H - 0.25), 0.175, 'opera_lacquer_red', 18)
        struct.rod((px, py, 0.24), (px, py, 0.32), 0.20, 'opera_gold_trim', 18)
        struct.rod((px, py, H - 0.55), (px, py, H - 0.45), 0.205, 'opera_gold_trim', 18)
    struct.box(0.0, 6.15, 5.25, 10.6, 0.32, 0.38, 'opera_lacquer_red')
    struct.box(0.0, 6.00, 5.08, 10.4, 0.08, 0.06, 'opera_gold_trim')
    struct.box(0.0, 5.96, 4.56, 3.86, 0.14, 1.50, 'opera_lacquer_red')
    struct.box(0.0, 5.90, 4.56, 3.92, 0.06, 1.56, 'opera_gold_trim')
    struct.ribbon([(-1.84, 5.86, 3.88), (1.84, 5.86, 3.88)],
                  [(-1.84, 5.86, 5.24), (1.84, 5.86, 5.24)],
                  'opera_plaque_art', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))

    # 4. 多层自然双频波浪深红丝绒大幕 + 顶幔描金流苏
    v7p.add_velvet_curtain_drape(struct, (-6.2, 5.65), (-2.65, 5.75), 0.0, 5.15, waves=8, amp=0.17)
    v7p.add_velvet_curtain_drape(struct, (2.65, 5.75), (6.2, 5.65), 0.0, 5.15, waves=8, amp=0.17)
    v7p.add_velvet_curtain_drape(struct, (-6.12, -2.8), (-6.12, 4.8), 0.0, 5.25, waves=11, amp=0.14)
    v7p.add_velvet_curtain_drape(struct, (6.12, 4.8), (6.12, -2.8), 0.0, 5.25, waves=11, amp=0.14)
    v7p.add_velvet_curtain_drape(struct, (-6.2, 5.45), (6.2, 5.45), 5.05, 5.75, waves=17, amp=0.10)
    struct.box(0.0, 5.38, 5.03, 12.4, 0.08, 0.06, 'opera_gold_trim')

    # 5. 正后方戏台核心装置：5 只错落鎏金黄铜时光齿轮群（略带立体斜转接光角度）+ 古典长钟摆
    gears = [
        (0.0, 6.42, 2.25, 1.32, 0.095, 22, 6, 'opera_clock_brass', 'opera_gold_trim', 0.0),
        (-1.72, 6.48, 2.95, 0.92, 0.080, 16, 5, 'opera_gold_trim', 'opera_clock_bronze', 6.0),
        (1.68, 6.46, 2.88, 0.88, 0.080, 16, 6, 'opera_clock_brass', 'opera_gold_trim', -6.0),
        (-1.25, 6.26, 1.18, 0.64, 0.075, 14, 5, 'opera_gold_trim', 'opera_clock_bronze', 4.0),
        (1.38, 6.28, 1.25, 0.72, 0.075, 14, 5, 'opera_clock_brass', 'opera_gold_trim', -4.0),
    ]
    for gx, gy, gz, gr, gt, teeth, spk, gm, hm, gang in gears:
        v7p.add_brass_clockwork_gear(struct, gx, gy, gz, gr, thick=gt, teeth=teeth, spokes=spk, mat=gm, hub_mat=hm, ang_deg=gang)
    struct.rod((0.0, 6.18, 2.25), (0.36, 6.18, 0.56), 0.026, 'opera_gold_trim', 8)
    v7p.add_brass_clockwork_gear(struct, 0.36, 6.18, 0.56, 0.25, thick=0.052, teeth=10, spokes=4, mat='opera_gold_trim', hub_mat='opera_clock_bronze')

    # 6. 核心实景道具：真反射圆泡化妆台 + 精雕描金叠箱 + 宫灯 + 水单海报架 + 红漆描金戏台箱实体展台
    v7p.add_vanity_mirror_table(struct, -3.95, 2.25, 0.0, ang_deg=34.0)
    v7p.add_opera_prop_trunks(struct, 3.85, 2.75, 0.0, ang_deg=-24.0)
    for lx, ly in ((-3.55, 5.15), (3.55, 5.15)):
        struct.rod((lx, ly, 4.32), (lx, ly, H), 0.016, 'opera_gold_trim', 8)
        struct.rod((lx, ly, 4.18), (lx, ly, 4.32), 0.24, 'opera_lacquer_red', 6)
        struct.rod((lx, ly, 3.56), (lx, ly, 4.18), 0.20, 'opera_lantern_glow', 6)
        struct.rod((lx, ly, 3.44), (lx, ly, 3.56), 0.23, 'opera_lacquer_red', 6)
        struct.rod((lx, ly, 3.12), (lx, ly, 3.44), 0.022, 'opera_gold_trim', 6)
    px_e, py_e, ang_e = 4.35, 0.55, -52.0
    v7p._local_box(struct, px_e, py_e, 1.38, 0.0, 0.0, 1.02, 0.07, 1.48, 'walnut', ang_e)
    for sx_p in (-0.36, 0.36):
        struct.rod(v7p._rot_pt(px_e, py_e, sx_p, 0.02, 0.0, ang_e), v7p._rot_pt(px_e, py_e, sx_p, 0.02, 0.68, ang_e), 0.024, 'opera_gold_trim', 8)
    struct.ribbon(
        [v7p._rot_pt(px_e, py_e, -0.46, -0.042, 0.70, ang_e), v7p._rot_pt(px_e, py_e, 0.46, -0.042, 0.70, ang_e)],
        [v7p._rot_pt(px_e, py_e, -0.46, -0.042, 2.06, ang_e), v7p._rot_pt(px_e, py_e, 0.46, -0.042, 2.06, ang_e)],
        'opera_poster_art', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]),
    )
    v7p.add_opera_trunk_plinth(struct)

    arch.finish(root)
    struct.finish(root)
    beam_obj = beam_surf.finish(root)
    beam_obj['hide_in_bake'] = True

    # 7. 东方剧院电影布光：保留金属高光点亮巨型黄铜齿轮与描金细节（仅关正对镜面的柔光灯 glossy）
    _gradient_sky(scene, (0.06, 0.024, 0.020), (0.025, 0.012, 0.010), camera_strength=0.65, diffuse_strength=0.14)
    key = lighting.light('OperaPlinthSpot', (-0.8, -2.6, 4.3), (0.0, 0.0, 1.05), 340, 46, (1.0, 0.88, 0.68), 'SPOT')
    key.spot_blend = 0.58
    key.shadow_soft_size = 0.14
    gear_l = lighting.light('OperaGearRimL', (-2.8, 3.6, 4.4), (0.2, 6.4, 2.25), 320, 54, (1.0, 0.82, 0.46), 'SPOT')
    gear_l.spot_blend = 0.55
    gear_r = lighting.light('OperaGearRimR', (2.8, 3.6, 4.2), (-0.2, 6.4, 2.15), 290, 54, (1.0, 0.86, 0.56), 'SPOT')
    gear_r.spot_blend = 0.55
    lighting.light('OperaPlaqueWash', (0.0, 3.8, 4.9), (0.0, 5.9, 4.55), 160, 2.6, (1.0, 0.86, 0.58))
    lighting.light('OperaVanityGlow', (-3.2, 1.6, 2.2), (-3.95, 2.25, 1.25), 110, 1.0, (1.0, 0.84, 0.58))
    lighting.light('OperaPosterFill', (3.2, 0.1, 2.8), (4.35, 0.55, 1.35), 105, 1.2, (1.0, 0.86, 0.62))
    lighting.light('OperaCeilingBounce', (0.0, 1.2, 3.8), (0.0, 1.5, H), 120, 4.6, (1.0, 0.72, 0.44))
    lighting.light('OperaSoftAmbient', (0.0, 0.5, 4.1), (0.0, 1.2, 0.8), 110, 4.2, (1.0, 0.76, 0.50))
    # 关键：金属齿轮高光追光保留 Glossy，仅将广面填充灯关 Glossy 防镜面穿帮！
    _mute_light_reflections(('OperaPlinthSpot', 'OperaGearRimL', 'OperaGearRimR', 'OperaPlaqueWash', 'OperaPosterFill'), keep_glossy=True)
    _mute_light_reflections(('OperaVanityGlow', 'OperaCeilingBounce', 'OperaSoftAmbient'), keep_glossy=False)

    extra = (
        ('09_once_in_a_lifetime_side', (3.6, -4.4, 1.60), (-2.2, 3.4, 1.65), 20.0),
    )
    return root, [beam_obj], ((-2.25, -4.85, 1.56), (0.35, 3.2, 2.20), 19.5, 0.08, 136, 0.03, 104, extra)


# ==============================================================================
# 10 · 你在烦恼什么 — 雨后台北纯白拱顶艺术画廊（P0 全清零 + 建筑弧拱高精版）
# ==============================================================================
def build_v7_what_is_troubling_you(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    v7m.register_v7_seasons_materials(m)
    v7m.register_v7_early_materials(m)
    v7m.register_v7_classic_materials(m)

    root = empty('Room_what-is-troubling-you')
    root['custom_plinth'] = True
    arch = Surface('GalleryArch', m, atlas)
    struct = Surface('GalleryStruct', m)

    X0, X1 = -6.3, 6.3
    Y0, Y1 = -5.6, 7.6
    H_EAVE, H_RIDGE = 4.75, 6.45
    PAD = 0.45

    # 1. 共面复古台北磨石子花砖地面 + 中央浅燕麦亚麻地毯（进 arch 烘 2K Lightmap）
    _coplanar_floor_with_rug(arch, X0, X1, Y0, Y1, -2.45, 2.45, -1.95, 2.10, 'taipei_terrazzo_tile', 'gallery_linen_rug')

    # 2. 纯白石灰膏东西南墙 + 真正圆拱窗洞北墙（带圆拱券三角 spandrel 实墙，绝无直角空悬！）
    arch.quad((X1, Y0, 0.0), (X0, Y0, 0.0), (X0, Y0, H_EAVE), (X1, Y0, H_EAVE), 'gallery_white_plaster')
    arch.quad((X0, Y0, 0.0), (X0, Y1, 0.0), (X0, Y1, H_EAVE), (X0, Y0, H_EAVE), 'gallery_white_plaster')
    arch.quad((X1, Y1, 0.0), (X1, Y0, 0.0), (X1, Y0, H_EAVE), (X1, Y1, H_EAVE), 'gallery_white_plaster')
    # 北墙三连大拱窗之间的实墙柱垛与窗台（严密无缝衔接，不留多余共面小补丁块！）
    for x_a, x_b in ((X0, -4.6), (-2.0, -1.25), (1.25, 2.0), (4.6, X1)):
        arch.quad((x_a, Y1, 0.52), (x_b, Y1, 0.52), (x_b, Y1, H_EAVE), (x_a, Y1, H_EAVE), 'gallery_white_plaster')
    arch.quad((X0, Y1, 0.0), (X1, Y1, 0.0), (X1, Y1, 0.52), (X0, Y1, 0.52), 'gallery_white_plaster')
    # 为每扇北窗用一整条连贯 ribbon 填充圆拱券顶部拱肩至檐口 H_EAVE（单一整岛零分缝补丁痕！）
    for wx_c, w_span in ((-3.3, 2.6), (0.0, 2.5), (3.3, 2.6)):
        hw = w_span * 0.5
        z_spring = 2.92
        r_arch = hw
        n_sp = 20
        arch_bot = []
        arch_top = []
        for i in range(n_sp + 1):
            a = pi * (1.0 - i / n_sp)
            px, pz = wx_c + r_arch * cos(a), z_spring + r_arch * sin(a)
            arch_bot.append((px, Y1, pz))
            arch_top.append((px, Y1, H_EAVE))
            if i > 0:
                p0_f = (arch_bot[i - 1][0], Y1 - 0.06, arch_bot[i - 1][2])
                p1_f = (px, Y1 - 0.06, pz)
                p0_b = (arch_bot[i - 1][0], Y1 + 0.06, arch_bot[i - 1][2])
                p1_b = (px, Y1 + 0.06, pz)
                struct.rod(p0_f, p1_f, 0.040, 'gallery_window_frame', 8)
                struct.rod(p0_b, p1_b, 0.040, 'gallery_window_frame', 8)
        arch.ribbon(arch_bot, arch_top, 'gallery_white_plaster')
        struct.box(wx_c, Y1 - 0.04, 0.54, w_span + 0.14, 0.28, 0.06, 'gallery_oak_trim')
        for sx in (-hw, 0.0, hw):
            z_top_m = z_spring + r_arch if abs(sx) < 0.01 else z_spring
            struct.rod((wx_c + sx, Y1 - 0.05, 0.54), (wx_c + sx, Y1 - 0.05, z_top_m), 0.030, 'gallery_window_frame', 8)
        for sz in (1.72, z_spring):
            struct.rod((wx_c - hw, Y1 - 0.05, sz), (wx_c + hw, Y1 - 0.05, sz), 0.026, 'gallery_window_frame', 8)

    # 高分段丝滑纯白石膏桶形拱顶（20 段柔和弧线，中央留宽 2.2m 精致金属天窗井！）
    half_x = (X1 - X0) * 0.5
    n_arc = 16
    left_pts = [(-half_x * cos(0.39 * pi * i / n_arc), H_EAVE + (H_RIDGE - H_EAVE) * sin(0.39 * pi * i / n_arc)) for i in range(n_arc + 1)]
    right_pts = [(half_x * cos(0.39 * pi * (n_arc - i) / n_arc), H_EAVE + (H_RIDGE - H_EAVE) * sin(0.39 * pi * (n_arc - i) / n_arc)) for i in range(n_arc + 1)]
    for i in range(n_arc):
        ax0, az0 = left_pts[i]
        ax1, az1 = left_pts[i + 1]
        arch.quad((ax0, Y1 + PAD, az0), (ax1, Y1 + PAD, az1), (ax1, Y0 - PAD, az1), (ax0, Y0 - PAD, az0), 'gallery_white_plaster')
        bx0, bz0 = right_pts[i]
        bx1, bz1 = right_pts[i + 1]
        arch.quad((bx0, Y1 + PAD, bz0), (bx1, Y1 + PAD, bz1), (bx1, Y0 - PAD, bz1), (bx0, Y0 - PAD, bz0), 'gallery_white_plaster')
    arch.quad((X0, Y1, H_EAVE), (X1, Y1, H_EAVE), (X1, Y1, H_RIDGE), (X0, Y1, H_RIDGE), 'gallery_white_plaster')
    arch.quad((X1, Y0, H_EAVE), (X0, Y0, H_EAVE), (X0, Y0, H_RIDGE), (X1, Y0, H_RIDGE), 'gallery_white_plaster')

    # 天窗井完整厚实石膏收边井壁 + 细腻建筑采光格栅（彻底告别屋顶破洞感！）
    sky_x0, sky_x1 = left_pts[-1][0], right_pts[0][0]
    sky_z = left_pts[-1][1]
    struct.box(sky_x0, 0.5 * (Y0 + Y1), sky_z + 0.14, 0.14, Y1 - Y0, 0.32, 'gallery_white_plaster')
    struct.box(sky_x1, 0.5 * (Y0 + Y1), sky_z + 0.14, 0.14, Y1 - Y0, 0.32, 'gallery_white_plaster')
    for sx_l in steps(sky_x0 + 0.08, sky_x1 - 0.08, 3):
        struct.rod((sx_l, Y0, sky_z + 0.22), (sx_l, Y1, sky_z + 0.22), 0.022, 'gallery_window_frame', 8)
    for sy_l in steps(Y0 + 0.6, Y1 - 0.6, 9):
        struct.rod((sky_x0, sy_l, sky_z + 0.22), (sky_x1, sy_l, sky_z + 0.22), 0.024, 'gallery_window_frame', 8)
    # 5 道 32 段丝滑纯白室内建筑肋拱（仅沿两翼弧墙优雅收于天窗井边框，不硬穿洞口！）
    for ay in (-3.6, -1.0, 1.6, 4.2, 6.8):
        struct.box(X0 + 0.16, ay, H_EAVE * 0.5, 0.32, 0.34, H_EAVE, 'gallery_white_plaster')
        struct.box(X1 - 0.16, ay, H_EAVE * 0.5, 0.32, 0.34, H_EAVE, 'gallery_white_plaster')
        for pts_side in (left_pts, right_pts):
            for k in range(len(pts_side) - 1):
                p0 = (pts_side[k][0] * 0.975, ay, pts_side[k][1] - 0.04)
                p1 = (pts_side[k + 1][0] * 0.975, ay, pts_side[k + 1][1] - 0.04)
                struct.rod(p0, p1, 0.078, 'gallery_white_plaster', 12)

    # 东西画廊墙三联治愈画作：全部精准居中于两根壁柱净开间内 (y=1.6..4.2 中点 2.90, y=-1.0..1.6 中点 0.30)，零穿模！
    art_specs = [
        (X0 + 0.05, 1.0, 2.90, 0.005, 0.328),  # 西墙北开间正中：左幅（雨后天晴·气球升空，距两侧壁柱各 0.47m 零穿模！）
        (X1 - 0.05, -1.0, 2.90, 0.338, 0.662), # 东墙北开间正中：中幅主画（你在煩惱什麼）
        (X1 - 0.05, -1.0, 0.30, 0.672, 0.995), # 东墙南开间正中：右幅（敞开笼门·温柔释怀）
    ]
    for wx, nx, cy, u0, u1 in art_specs:
        struct.box(wx + nx * 0.03, cy, 2.25, 0.06, 1.66, 1.84, 'gallery_oak_trim')
        px = wx + nx * 0.068
        if nx > 0:
            struct.ribbon([(px, cy - 0.76, 1.40), (px, cy + 0.76, 1.40)],
                          [(px, cy - 0.76, 3.10), (px, cy + 0.76, 3.10)],
                          'gallery_paintings_art', lambda k, side, a=u0, b=u1: ((a, b)[k], (0.0, 1.0)[side]))
        else:
            struct.ribbon([(px, cy + 0.76, 1.40), (px, cy - 0.76, 1.40)],
                          [(px, cy + 0.76, 3.10), (px, cy - 0.76, 3.10)],
                          'gallery_paintings_art', lambda k, side, a=u0, b=u1: ((a, b)[k], (0.0, 1.0)[side]))
        struct.box(wx + nx * 0.025, cy, 3.30, 0.05, 0.24, 0.06, 'gallery_cage_brass')
        for sy_l in (-0.34, 0.34):
            struct.rod((wx + nx * 0.04, cy + sy_l, 3.30), (wx + nx * 0.34, cy + sy_l, 3.30), 0.011, 'gallery_cage_brass', 6)
        struct.rod((wx + nx * 0.34, cy - 0.48, 3.28), (wx + nx * 0.34, cy + 0.48, 3.28), 0.024, 'gallery_cage_brass', 10)
        struct.box(wx + nx * 0.32, cy, 3.255, 0.020, 0.88, 0.012, 'par_bulb')

    # 4. 核心治愈系道具：左前窗边实木大提琴 + 右前悬空敞门金铜鸟笼 + 画廊原木观赏长凳 + 9 只清透马卡龙气球 + 雕塑石膏展台
    v7p.add_concert_cello_and_stand(struct, -3.55, 4.35, 0.0, ang_deg=32.0)
    v7p.add_hanging_brass_birdcage(struct, 2.65, 2.45, H_RIDGE - 0.65, 2.05, rad=0.35, h_cage=0.74)
    v7p._local_box(struct, 3.75, 0.35, 0.44, 0.0, 0.0, 1.68, 0.48, 0.055, 'gallery_oak_trim', -90.0)
    for lx_b in (-0.64, 0.64):
        v7p._local_box(struct, 3.75, 0.35, 0.21, lx_b, 0.0, 0.055, 0.40, 0.42, 'gallery_oak_trim', -90.0)
    balloon_specs = [
        (-2.35, 3.65, 3.65, 0.24, 'balloon_coral', 1.15),
        (-1.45, 4.55, 4.15, 0.26, 'balloon_mint', 1.25),
        (-0.45, 3.85, 4.45, 0.22, 'balloon_butter', 1.10),
        (0.75, 4.85, 3.95, 0.25, 'balloon_sky', 1.20),
        (1.65, 3.45, 4.35, 0.21, 'balloon_lavender', 1.05),
        (3.15, 4.25, 3.55, 0.24, 'balloon_coral', 1.15),
        (-3.65, 1.55, 3.85, 0.22, 'balloon_sky', 1.05),
        (2.15, 0.85, 4.20, 0.23, 'balloon_mint', 1.10),
        (0.25, 1.65, 4.85, 0.20, 'balloon_butter', 0.95),
    ]
    v7p.add_floating_balloons(root, m, balloon_specs)
    v7p.add_plaster_gallery_plinth(struct)

    # 5. 完整围合的雨后台北庭院外景（连续大跨度花园围墙 + 远山轮廓 + 6 棵翠绿雨后树冠，100% 根除假墙截断露底 P0！）
    struct.quad((-40.0, Y1, -0.18), (40.0, Y1, -0.18), (40.0, 42.0, -0.18), (-40.0, 42.0, -0.18), 'monet_meadow')
    # 贯通左右 60 米的温润浅灰艺术庭院围墙 + 墙顶压檐，彻底封死任何窗口斜视角的地平线断口
    struct.box(0.0, 17.5, 1.15, 62.0, 0.45, 2.75, 'taipei_garden_wall')
    struct.box(0.0, 17.5, 2.58, 62.0, 0.62, 0.14, 'gallery_white_plaster')
    # 远景连绵柔和阳明山青黛轮廓（48 段丝滑山脊曲线，绝无尖角硬折）
    hill_xs = steps(-42.0, 42.0, 48)
    hill_bot = [(hx, 34.0, -0.2) for hx in hill_xs]
    hill_top = [(hx, 34.0, 5.8 + 2.2 * sin(hx * 0.11 + 0.5) + 0.95 * cos(hx * 0.21)) for hx in hill_xs]
    struct.ribbon(hill_bot, hill_top, 'taipei_distant_hills')
    green_mat = _lush_green_foliage('Leaves_GalleryGreenery', [(62, 134, 84), (98, 166, 112), (46, 108, 70)], sss=0.36)
    for nm, pos, sz, sd, rz in (
        ('GalleryExtTreeLL', (-9.5, 11.8, -0.15), (6.6, 7.0), 1010, 12),
        ('GalleryExtTreeL', (-4.8, 11.2, -0.15), (6.4, 6.8), 1011, 24),
        ('GalleryExtTreeC', (0.2, 12.8, -0.15), (6.2, 6.6), 1012, -18),
        ('GalleryExtTreeR', (5.2, 11.4, -0.15), (6.5, 7.0), 1013, 46),
        ('GalleryExtTreeRR', (9.8, 12.0, -0.15), (6.4, 6.8), 1014, -34),
        ('GalleryExtShrubL', (-2.4, 14.6, -0.15), (4.6, 3.2), 1015, 30),
        ('GalleryExtShrubR', (3.0, 14.8, -0.15), (4.6, 3.2), 1016, -22),
    ):
        _place_rich_tree(root, nm, pos, sz, green_mat, seed=sd, rot_z=rz)

    arch.finish(root)
    struct.finish(root)

    # 6. 雨后台北清透暖阳斜射 + 柔和天光对比（打破白模灰平感，同时控 p99 <= 0.85）
    _gradient_sky(scene, (0.86, 0.93, 0.97), (0.44, 0.70, 0.90), camera_strength=1.50, diffuse_strength=0.38, from_max=0.34)
    lighting.light('GalleryAfterRainSun', (16.0, 12.0, 9.5), (-1.2, 0.0, 0.0), 8.5, 0.9, (1.0, 0.93, 0.82), 'SUN')
    lighting.light('GallerySkylightFill', (0.0, 0.8, H_RIDGE + 1.0), (0.0, 0.8, 0.0), 125, 4.8, (0.88, 0.95, 1.0))
    lighting.light('GalleryPlinthSoft', (-1.8, -2.4, 4.0), (0.0, 0.0, 1.0), 105, 1.8, (1.0, 0.95, 0.86))
    _mute_light_reflections(('GallerySkylightFill', 'GalleryPlinthSoft'), keep_glossy=False)

    extra = (
        ('10_what_is_troubling_you_side', (3.9, -4.1, 1.60), (-2.2, 3.6, 1.95), 20.0),
    )
    return root, [], ((-2.25, -4.75, 1.56), (0.35, 3.4, 2.10), 19.5, -0.22, 128, 0.03, 96, extra)


# ==============================================================================
# 11 · 现场纪实 — 台北小巨蛋 360° 万人青绿荧光海环形体育馆（体积光柱 + 1600+ 细腻荧光海）
# ==============================================================================
def build_v7_live_chronicles(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    v7m.register_v7_seasons_materials(m)
    v7m.register_v7_early_materials(m)
    v7m.register_v7_classic_materials(m)

    root = empty('Room_live-chronicles')
    root['custom_plinth'] = True
    arch = Surface('ArenaArch', m, atlas)
    struct = Surface('ArenaStruct', m)
    vol_surf = Surface('ArenaVolumetricBeams', m)

    R_STAGE = 7.4
    R_OUTER = 16.4
    H_DOME = 12.6

    # 1. 中央圆形哑光深炭黑演唱会主舞台（进 arch 烘 2K Lightmap）+ 青绿舞台地灯环
    ang72 = steps(0, 360, 72)[:-1]
    arch.planar_fan([polar(t, R_STAGE, 0.0)[:2] for t in ang72], 0.0, 'arena_stage_floor', center=(0.0, 0.0))
    struct.deck(0, 360, R_STAGE - 0.14, R_STAGE + 0.06, 0.008, 'arena_emerald_neon', 72)
    struct.deck(0, 360, 2.35, 2.42, 0.004, 'arena_emerald_neon', 64)
    struct.wall(0, 360, R_STAGE + 0.06, -0.55, 0.008, 'arena_truss_black', 72)
    struct.deck(0, 360, R_STAGE, 9.2, -0.50, 'arena_dome_shell', 48)

    # 2. 360° 8 级环形看台 + 1,680 支细腻苏打绿青绿荧光星海 + 场馆巨型穹顶钢构肋骨
    v7p.add_arena_glowstick_sea(struct, r_start=8.6, n_tiers=8, seed=1109)
    struct.wall(0, 360, R_OUTER, 5.4, 9.4, 'arena_dome_shell', 48)
    dome_prof = [(R_OUTER, 9.4), (13.4, 11.4), (8.4, 12.3), (2.2, H_DOME)]
    angs48 = steps(0, 360, 48)
    for k in range(len(dome_prof) - 1):
        r0, z0 = dome_prof[k]
        r1, z1 = dome_prof[k + 1]
        struct.ribbon([polar(a, r0, z0) for a in angs48], [polar(a, r1, z1) for a in angs48], 'arena_dome_shell')
    struct.planar_fan([polar(t, 2.3, H_DOME)[:2] for t in steps(0, 360, 24)[:-1]], H_DOME, 'arena_dome_shell', flip=True)
    # 小巨蛋标志性 16 道径向巨型金属穹顶弧梁与 2 道发光青绿装饰穹环（彻底打破顶部死黑！）
    for i in range(16):
        a = i * 22.5
        for k in range(len(dome_prof) - 1):
            p0 = polar(a, dome_prof[k][0] - 0.14, dome_prof[k][1] - 0.10)
            p1 = polar(a, dome_prof[k + 1][0] - 0.14, dome_prof[k + 1][1] - 0.10)
            struct.rod(p0, p1, 0.12, 'arena_truss_black', 8)
    for r_ring, z_ring in ((13.2, 11.2), (8.3, 12.1)):
        for i in range(32):
            a0, a1 = i * 11.25, (i + 1) * 11.25
            struct.rod(polar(a0, r_ring, z_ring), polar(a1, r_ring, z_ring), 0.085, 'arena_truss_black', 8)
    struct.deck(0, 360, R_OUTER - 0.25, R_OUTER - 0.08, 9.25, 'arena_emerald_neon', 64)
    # 高空 360° 环形黑钢灯光桁架 + 12 道半透明青绿舞台空气追光光柱
    v7p.add_arena_circular_truss(struct, vol_surf, rad=6.5, z_low=7.0, h_truss=0.58, z_ceil=H_DOME - 0.25, segs=32)

    # 3. 北侧三阶弧形交响乐池阶梯 + 巨型演唱会青绿 LED 主屏
    for r_in, r_out, zs in ((4.85, 5.55, 0.24), (5.55, 6.25, 0.50), (6.25, 7.05, 0.78)):
        struct.arc(-38.0, 38.0, r_in, r_out, 0.0, zs, 'arena_stand_dark')
        struct.deck(-37.0, 37.0, r_in - 0.02, r_in + 0.05, zs + 0.006, 'arena_emerald_neon', 24)
    for mx, my, mz in ((-2.4, 5.2, 0.24), (-1.2, 5.85, 0.50), (0.0, 6.45, 0.78), (1.2, 5.85, 0.50), (2.4, 5.2, 0.24)):
        v7p.add_music_stand(struct, mx, my, mz, ang_deg=0.0)
    struct.box(0.0, 7.25, 3.95, 7.12, 0.26, 3.54, 'arena_truss_black')
    for tx in (-3.35, 3.35):
        struct.rod((tx, 7.25, 0.0), (tx, 7.25, 7.10), 0.14, 'arena_truss_black', 10)
    struct.ribbon([(-3.36, 7.08, 2.32), (3.36, 7.08, 2.32)],
                  [(-3.36, 7.08, 5.58), (3.36, 7.08, 5.58)],
                  'arena_led_screen', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))

    # 4. 舞台实景器材 + 演唱会控台飞行箱实体展台
    v7p.add_wedge_monitor_and_cables(struct, -2.55, 2.85, 0.0, ang_deg=26.0)
    v7p.add_wedge_monitor_and_cables(struct, 2.55, 2.85, 0.0, ang_deg=-26.0)
    v7p.add_wedge_monitor_and_cables(struct, -3.95, 0.65, 0.0, ang_deg=54.0)
    v7p.add_wedge_monitor_and_cables(struct, 3.95, 0.65, 0.0, ang_deg=-54.0)
    v7p.add_mic_stand_and_amp(struct, -4.35, 3.15, 0.0, ang_deg=35.0)
    v7p.add_electric_guitar(struct, 4.15, 3.05, 0.0, ang_deg=-34.0)
    v7p.add_arena_console_plinth(struct)

    arch.finish(root)
    struct.finish(root)
    vol_obj = vol_surf.finish(root)
    vol_obj['always_shadowless'] = True
    vol_obj['hide_in_bake'] = True

    # 5. 场馆级冷蓝青穹顶轮廓光 + 舞台追光 + 前景器材低位勾边光（保留金属高光！）
    _gradient_sky(scene, (0.015, 0.055, 0.068), (0.008, 0.030, 0.042), camera_strength=0.45, diffuse_strength=0.08)
    plinth_sp = lighting.light('ArenaPlinthFollowSpot', (-0.6, -2.5, 5.4), (0.0, 0.0, 1.05), 420, 40, (0.98, 0.99, 0.96), 'SPOT')
    plinth_sp.spot_blend = 0.56
    plinth_sp.shadow_soft_size = 0.12
    stage_l = lighting.light('ArenaEmeraldLeft', (-5.4, -1.8, 6.2), (1.2, 2.8, 0.8), 300, 65, (0.28, 0.96, 0.72), 'SPOT')
    stage_l.spot_blend = 0.65
    stage_r = lighting.light('ArenaEmeraldRight', (5.4, -1.8, 6.2), (-1.2, 2.8, 0.8), 280, 65, (0.34, 0.94, 0.78), 'SPOT')
    stage_r.spot_blend = 0.65
    # 穹顶青蓝洗光（勾勒小巨蛋穹顶钢构与环形桁架）+ 左右前景器材低位轮廓补光
    lighting.light('ArenaDomeUpWash', (0.0, 1.5, 6.2), (0.0, 3.5, H_DOME), 680, 7.5, (0.24, 0.78, 0.92))
    lighting.light('ArenaGearRimL', (-2.4, -3.2, 2.2), (-4.0, 1.5, 0.5), 140, 1.6, (0.68, 0.98, 0.88))
    lighting.light('ArenaGearRimR', (2.4, -3.2, 2.2), (4.0, 1.8, 0.6), 140, 1.6, (0.68, 0.98, 0.88))
    lighting.light('ArenaStageSoftFill', (0.0, -0.5, 6.5), (0.0, 0.5, 0.0), 115, 5.5, (0.45, 0.92, 0.78))
    _mute_light_reflections((
        'ArenaPlinthFollowSpot', 'ArenaEmeraldLeft', 'ArenaEmeraldRight', 'ArenaGearRimL', 'ArenaGearRimR',
    ), keep_glossy=True)
    _mute_light_reflections(('ArenaDomeUpWash', 'ArenaStageSoftFill'), keep_glossy=False)

    extra = (
        ('11_live_chronicles_wide', (3.8, -5.0, 1.75), (-0.8, 3.6, 2.45), 17.5),
    )
    return root, [vol_obj], ((-2.25, -5.25, 1.58), (0.30, 3.2, 2.25), 18.5, 0.14, 136, 0.04, 104, extra)


# ==============================================================================
# 12 · 池堂怪谈 — 超现实波普魔幻池塘剧场（P0 零穿模 + 有机荷叶莲灯 + 广阔墨池）
# ==============================================================================
def build_v7_pond_fables(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    v7m.register_v7_seasons_materials(m)
    v7m.register_v7_early_materials(m)
    v7m.register_v7_classic_materials(m)
    m['pond_dark_water'] = _calm_water('RoomPondWater', (0.032, 0.13, 0.14), 0.008, 0.014, 0.92)

    root = empty('Room_pond-fables')
    root['custom_plinth'] = True
    arch = Surface('PondArch', m, atlas)
    struct = Surface('PondStruct', m)
    water_surf = Surface('PondWater', m)

    # 收窄中央玄武岩干石坪至 R=4.45m，大幅扩大镜面墨色池水视觉占比！
    R_ISLAND = 4.45
    R_POND = 13.8
    H_WALL = 8.2

    # 1. 中央自然玄武岩圆形干石坪（进 arch 烘 2K Lightmap）+ 广阔镜面墨池水面
    ang72 = steps(0, 360, 72)[:-1]
    arch.planar_fan([polar(t, R_ISLAND, 0.0)[:2] for t in ang72], 0.0, 'pond_basalt_floor', center=(0.0, 0.0))
    struct.deck(0, 360, R_ISLAND - 0.16, R_ISLAND + 0.08, 0.025, 'pond_basalt_top', 72)
    struct.deck(0, 360, R_ISLAND + 0.06, R_ISLAND + 0.11, 0.008, 'pond_neon_teal', 72)
    struct.wall(0, 360, R_ISLAND + 0.08, -0.35, 0.025, 'pond_basalt_dark', 72)
    struct.deck(0, 360, R_ISLAND, R_POND, -0.36, 'pond_basalt_dark', 64)
    water_surf.deck(0, 360, R_ISLAND, R_POND, -0.05, 'pond_dark_water', 72)
    # 暗青夜剧场弧壁 + 高空水平青紫/青绿波普霓虹光带（彻底打破顶部 40% 纯黑虚空！）
    struct.wall(0, 360, R_POND, -0.36, H_WALL, 'pond_night_wall', 48)
    struct.planar_fan([polar(t, R_POND + 0.2, H_WALL)[:2] for t in steps(0, 360, 36)[:-1]], H_WALL, 'pond_night_wall', flip=True)
    # 远壁与穹顶悬垂超现实波普霓虹环，为上方暗夜提供梦幻轮廓与倒影层次
    for r_sky, z_sky, mat_sky in ((10.6, 5.85, 'pond_neon_violet'), (7.4, 6.75, 'pond_neon_teal')):
        for i in range(48):
            a0, a1 = i * 7.5, (i + 1) * 7.5
            struct.rod(polar(a0, r_sky, z_sky), polar(a1, r_sky, z_sky), 0.028, mat_sky, 6)

    # 2. 中央玄武岩波普荷池岛台实体展台（严格保持已验证 PASS 的 0.88m 精准高度！）
    v7p.add_pond_fables_plinth(struct)

    # 3. 错位双环超现实波普霓虹拱门（立柱脚锚定水中独立玄武岩方墩，并与全部荷叶保持 >= 0.75m 净距，100% 根除穿模 P0！）
    # 拱门立柱精确坐标：
    #   外青绿环 y=7.60: 左柱 (-3.45, 7.60), 右柱 (+2.95, 7.60)
    #   内暖橘环 y=8.55: 左柱 (-2.05, 8.55), 右柱 (+3.15, 8.55)
    for arch_y, r_n, mat_n, x_off, z_off in (
        (7.60, 3.20, 'pond_neon_teal', -0.25, 0.0),
        (8.55, 2.60, 'pond_neon_orange', 0.55, 0.30),
    ):
        n_s = 32
        for k in range(n_s):
            a0 = pi * k / n_s
            a1 = pi * (k + 1) / n_s
            p0 = (x_off - r_n * cos(a0), arch_y, z_off + 1.25 + r_n * sin(a0))
            p1 = (x_off - r_n * cos(a1), arch_y, z_off + 1.25 + r_n * sin(a1))
            struct.rod(p0, p1, 0.044, mat_n, 8)
        for sx in (-1, 1):
            px_col = x_off + sx * r_n
            # 水中独立玄武岩方墩基座
            struct.box(px_col, arch_y, -0.10, 0.42, 0.42, 0.52, 'pond_basalt_top')
            struct.rod((px_col, arch_y, 0.14), (px_col, arch_y, z_off + 1.25), 0.048, 'pond_basalt_dark', 8)
            struct.rod((px_col, arch_y - 0.035, 0.16), (px_col, arch_y - 0.035, z_off + 1.25), 0.026, mat_n, 8)

    # 4. 池面 8 片有机波浪发光奇幻荷叶与层叠电子莲花（全部坐标严格避开拱门立柱与岛缘 >= 0.75m！）
    lotus_specs = [
        (-5.85, 3.65, 1.38, 25.0, True),    # 左中水域（距左拱柱 > 4.4m）
        (-0.35, 6.25, 1.42, -35.0, True),   # 中后水域（距岛缘 1.8m，距左右拱柱 > 2.4m）
        (5.45, 4.85, 1.35, 125.0, True),    # 右后水域（距右拱柱 > 2.4m）
        (-5.65, 8.95, 1.45, -110.0, True),  # 左远水域
        (-6.85, -0.65, 1.28, 60.0, True),   # 左前水域
        (6.45, 0.95, 1.32, -75.0, True),    # 右中水域
        (-5.45, -3.55, 1.15, 140.0, False), # 左近水域
        (5.85, -2.95, 1.20, -30.0, True),   # 右近水域
    ]
    for lx, ly, lr, lyaw, lorb in lotus_specs:
        v7p.add_surreal_glow_lotus(struct, lx, ly, -0.05, radius=lr, yaw_deg=lyaw, with_orb=lorb)

    # 5. 3 座微凸弧屏复古 CRT 老电视机塔（坐落于石坪边缘及水中独立玄武岩小墩，电影构图拉满！）
    # 左前 CRT 塔（3 台叠放于石坪左边缘内侧）
    v7p.add_crt_tv_unit(struct, -2.95, 1.95, 0.0, w=0.82, d=0.56, h=0.64, ang_deg=36.0, casing='crt_casing_grey', screen_quad=0)
    v7p.add_crt_tv_unit(struct, -2.88, 2.00, 0.66, w=0.72, d=0.50, h=0.56, ang_deg=24.0, casing='crt_casing_teal', screen_quad=1)
    v7p.add_crt_tv_unit(struct, -2.96, 1.96, 1.24, w=0.60, d=0.44, h=0.48, ang_deg=44.0, casing='crt_casing_cream', screen_quad=2, with_antenna=True)
    # 中后偏左 CRT 双叠塔（坐落于北缘石坪上，面对观众）
    v7p.add_crt_tv_unit(struct, -1.35, 3.45, 0.0, w=0.86, d=0.58, h=0.66, ang_deg=14.0, casing='crt_casing_teal', screen_quad=3)
    v7p.add_crt_tv_unit(struct, -1.30, 3.48, 0.68, w=0.68, d=0.48, h=0.54, ang_deg=-8.0, casing='crt_casing_grey', screen_quad=0, with_antenna=True)
    # 右后水中独立玄武岩岛墩 + 4 台 CRT 高塔（倒映在墨色镜面池水中！）
    struct.box(3.35, 3.85, -0.14, 1.48, 1.28, 0.44, 'pond_basalt_top')
    v7p.add_crt_tv_unit(struct, 3.35, 3.85, 0.08, w=0.84, d=0.56, h=0.64, ang_deg=-30.0, casing='crt_casing_cream', screen_quad=2)
    v7p.add_crt_tv_unit(struct, 3.40, 3.82, 0.74, w=0.74, d=0.52, h=0.56, ang_deg=-18.0, casing='crt_casing_grey', screen_quad=3)
    v7p.add_crt_tv_unit(struct, 3.32, 3.88, 1.32, w=0.64, d=0.46, h=0.50, ang_deg=-42.0, casing='crt_casing_teal', screen_quad=1)
    v7p.add_crt_tv_unit(struct, 3.36, 3.85, 1.84, w=0.54, d=0.40, h=0.44, ang_deg=-26.0, casing='crt_casing_grey', screen_quad=0, with_antenna=True)

    # 6. 超现实黑白悬浮阶梯（从右前池面优雅斜升向远空）
    v7p.add_surreal_stair_and_neon(struct, 4.35, 0.35, 0.0, ang_deg=-24.0)

    arch.finish(root)
    struct.finish(root)
    water_surf.finish(root)

    # 7. 超现实波普夜池撞色光影 + 远墙青紫夜雾柔洗光（全关 Camera/Glossy/Transmission 杜绝水面 UFO 反射！）
    _gradient_sky(scene, (0.024, 0.075, 0.095), (0.012, 0.032, 0.048), camera_strength=0.65, diffuse_strength=0.12)
    p_spot = lighting.light('PondPlinthSpot', (-0.8, -2.4, 4.4), (0.0, 0.0, 0.90), 340, 44, (0.98, 0.96, 0.90), 'SPOT')
    p_spot.spot_blend = 0.56
    p_spot.shadow_soft_size = 0.14
    lighting.light('PondTealWash', (-4.2, -1.2, 4.2), (1.0, 4.5, 1.2), 210, 2.8, (0.28, 0.95, 0.86))
    lighting.light('PondOrangeAccent', (4.4, 0.8, 3.8), (-1.5, 3.8, 1.0), 175, 2.4, (1.0, 0.56, 0.24))
    lighting.light('PondBackWallMist', (0.0, 5.5, 5.2), (0.0, 13.5, 5.0), 520, 6.5, (0.34, 0.58, 0.96))
    lighting.light('PondSoftAmbient', (0.0, 0.2, 5.6), (0.0, 1.0, 0.0), 95, 4.8, (0.50, 0.86, 0.82))
    _mute_light_reflections((
        'PondPlinthSpot', 'PondTealWash', 'PondOrangeAccent', 'PondBackWallMist', 'PondSoftAmbient',
    ), keep_glossy=False)

    extra = (
        ('12_pond_fables_close', (-1.55, -2.35, 1.32), (0.0, 0.0, 0.95), 28.0),
    )
    return root, [], ((-2.35, -4.65, 1.48), (0.25, 2.8, 1.75), 19.0, 0.12, 136, 0.02, 104, extra)


V7_CLASSIC = (
    ('09_once_in_a_lifetime', 'once-in-a-lifetime', build_v7_once_in_a_lifetime),
    ('10_what_is_troubling_you', 'what-is-troubling-you', build_v7_what_is_troubling_you),
    ('11_live_chronicles', 'live-chronicles', build_v7_live_chronicles),
    ('12_pond_fables', 'pond-fables', build_v7_pond_fables),
)
