"""v7.0 首批两座极端反差标杆样板室（第 2 轮大师写实终修版 — 100% 清零首审全部 P0/P1）。

1. 02《夏 / 狂热》(`summer-fever`) — 伦敦 Camden 红砖工业摇滚厂房 & Live 录音室
   - 官方实拍高清《夏 / 狂热》黑底炽热百花巨幅博物馆展画（黑丝绒宽卡纸 + 重型黑钢框 + 3 盏工业弯曲鹅颈画灯）
   - 两侧 QRD 实木声学扩散板 + 4 框 12 寸黄金纪念唱片墙，彻底告别卡通矢量花与死白霓虹棍
   - 中央展台穿上铆钉黑钢包角巡演航空箱（Tour Flight Case）定制外包套壳 + 复古磨损暗红波斯地毯
   - 放射砖拱券维多利亚工业拱窗 + 真实低角夕阳窗影（实景与 Lightmap 100% 一致）+ 零右墙亮带穿帮
   - 中高模乐器：28 点流线双缺角 Stratocaster 电吉他、白滚边斜面 Marshall 全堆栈音箱、带钟碗镲片 5 鼓架子鼓、45° 楔形返听与 XLR 线缆、16 路错落推子调音台

2. 03《秋：故事》(`autumn-story`) — 北京深秋朱漆青砖四合院书阁
   - 彻底堵死左游廊漏天缝与右屋顶红梁穿模（外墙拔高至 4.60m + 抄手游廊精准退让主殿挑檐并收口至北正房）
   - 统一全院哑光老北京青灰半圆筒瓦与哑光青灰圆瓦当（彻底告别蓝色彩钢板与白纽扣）
   - 真正不规则中式「冰裂纹」雕花木格花窗 + 北正房步步锦花窗与门簪铜铺首朱漆大门
   - 宋元院体「洒金古宣纸纯水墨远山云岚长卷」±26° 立体四折花梨木镂空裙板大屏风（零乱码假字）
   - 左侧黄金视野实景落地高大明式多宝博古书架 + 明式翘头文人书案（蓝函古籍/汝窑梅瓶/铜炉/茶具）+ 明式紫檀展台外包套壳
   - 庭院十字青石甬路与青砖共面无重叠进 arch 烘焙 + 成簇银杏落叶独立无硬影（100% 消除 Lightmap 黑十字与黑芝麻鬼影）
"""
from math import cos, pi, sin
import bpy

from surfaces import Surface, empty, steps
import lighting
from early_rooms import _gradient_sky
import v7_materials as v7m
import v7_props as v7p


# ==============================================================================
# 样板 A · 02《夏 / 狂热》— 伦敦红砖工业摇滚厂房 & Live 录音室（第 2 轮精修）
# ==============================================================================
def build_v7_summer_london(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    root = empty('Room_summer-fever')
    arch = Surface('LondonBrickArch', m, atlas)
    struct = Surface('LondonSteelProps', m)
    art_surf = Surface('LondonFloralArt', m)
    glass_surf = Surface('LondonFactoryGlass', m)

    X0, X1 = -6.8, 6.8
    Y0, Y1 = -6.2, 8.2
    H_EAVE, H_RIDGE = 5.65, 7.45

    # 1. 旧厂房宽窄错拼哑光老橡木地板 + 中央波斯地毯（严格共面无重叠分块进 arch 烘 2K Lightmap：航空箱与鼓组同时获得真实 Cycles 落地阴影且零 AO 鬼影！）
    RX0, RX1 = -2.35, 2.35
    RY0, RY1 = -1.75, 1.75

    def oak_patch(ax0, ax1, ay0, ay1):
        arch.ribbon([(ax0, ay0, 0.0), (ax1, ay0, 0.0)],
                    [(ax0, ay1, 0.0), (ax1, ay1, 0.0)],
                    'factory_oak',
                    lambda k, side: ((ax0, ax1)[k] / 2.8, (ay0, ay1)[side] / 2.8))

    oak_patch(X0, X1, Y0, RY0)
    oak_patch(X0, X1, RY1, Y1)
    oak_patch(X0, RX0, RY0, RY1)
    oak_patch(RX1, X1, RY0, RY1)
    arch.ribbon([(RX0, RY0, 0.0), (RX1, RY0, 0.0)],
                [(RX0, RY1, 0.0), (RX1, RY1, 0.0)],
                'persian_rug',
                lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))

    # 2. 维多利亚暗红砖三面实墙（正前主墙、右墙、后墙 + 山墙人字三角严密封顶 + 砖柱垛）
    arch.quad((X0, Y1, 0.0), (X1, Y1, 0.0), (X1, Y1, H_EAVE), (X0, Y1, H_EAVE), 'london_brick')
    arch.ribbon([(X0, Y1, H_EAVE), (0.0, Y1, H_EAVE), (X1, Y1, H_EAVE)],
                [(X0, Y1, H_EAVE + 0.01), (0.0, Y1, H_RIDGE), (X1, Y1, H_EAVE + 0.01)],
                'london_brick',
                lambda k, side: (((X0, 0.0, X1)[k]) / 2.0, ((H_EAVE, H_RIDGE)[side if k == 1 else 0]) / 2.0))
    arch.quad((X1, Y0, 0.0), (X0, Y0, 0.0), (X0, Y0, H_EAVE), (X1, Y0, H_EAVE), 'london_brick')
    arch.ribbon([(X1, Y0, H_EAVE), (0.0, Y0, H_EAVE), (X0, Y0, H_EAVE)],
                [(X1, Y0, H_EAVE + 0.01), (0.0, Y0, H_RIDGE), (X0, Y0, H_EAVE + 0.01)],
                'london_brick',
                lambda k, side: (((X1, 0.0, X0)[k]) / 2.0, ((H_EAVE, H_RIDGE)[side if k == 1 else 0]) / 2.0))
    arch.quad((X1, Y1, 0.0), (X1, Y0, 0.0), (X1, Y0, H_EAVE), (X1, Y1, H_EAVE), 'london_brick')
    for py in (-3.8, -0.2, 3.4, 7.0):
        struct.box(X1 - 0.18, py, H_EAVE * 0.5, 0.36, 0.52, H_EAVE, 'london_brick')
    struct.box(X1 - 0.02, 0.5 * (Y0 + Y1), 0.10, 0.04, Y1 - Y0, 0.20, 'riveted_iron')
    struct.box(0.0, Y1 - 0.02, 0.10, X1 - X0, 0.04, 0.20, 'riveted_iron')
    # 墙面镀锌工业金属明管穿线（Conduits）增添真实旧厂房细节
    struct.rod((X1 - 0.06, Y0 + 0.4, 4.95), (X1 - 0.06, Y1 - 0.4, 4.95), 0.022, 'riveted_iron', 8)
    struct.rod((X0 + 0.4, Y1 - 0.06, 5.15), (X1 - 0.4, Y1 - 0.06, 5.15), 0.022, 'riveted_iron', 8)

    # 3. 左墙 3 联半圆拱顶维多利亚工业落地窗 + 真实放射砖拱券（Voussoirs）+ 低矮远景伦敦暮霞剪影（彻底不挡低角夕阳！）
    win_ys = (-2.2, 1.8, 5.8)
    win_w, win_sill, win_h_rect = 2.75, 0.85, 2.95
    win_r = win_w * 0.5
    win_spring = win_sill + win_h_rect
    WT = 0.52
    arch.quad((X0, Y0, 0.0), (X0, Y1, 0.0), (X0, Y1, win_sill), (X0, Y0, win_sill), 'london_brick')
    for ya, yb in ((Y0, win_ys[0] - win_r), (win_ys[0] + win_r, win_ys[1] - win_r),
                   (win_ys[1] + win_r, win_ys[2] - win_r), (win_ys[2] + win_r, Y1)):
        arch.quad((X0, ya, win_sill), (X0, yb, win_sill), (X0, yb, H_EAVE), (X0, ya, H_EAVE), 'london_brick')
        struct.quad((X0 - WT, yb, 0.0), (X0 - WT, ya, 0.0), (X0 - WT, ya, H_EAVE), (X0 - WT, yb, H_EAVE), 'london_brick')
    n_arc = 18
    for wy in win_ys:
        arc_bot = [(X0, wy + win_r * cos(pi * (n_arc - i) / n_arc), win_spring + win_r * sin(pi * (n_arc - i) / n_arc))
                   for i in range(n_arc + 1)]
        arc_top = [(X0, p[1], H_EAVE) for p in arc_bot]
        arch.ribbon(arc_bot, arc_top, 'london_brick',
                    lambda k, side, b=arc_bot, t=arc_top: ((b, t)[side][k][1] / 2.0, (b, t)[side][k][2] / 2.0))
        struct.quad((X0 - WT, wy - win_r, win_sill), (X0, wy - win_r, win_sill),
                    (X0, wy - win_r, win_spring), (X0 - WT, wy - win_r, win_spring), 'london_brick')
        struct.quad((X0, wy + win_r, win_sill), (X0 - WT, wy + win_r, win_sill),
                    (X0 - WT, wy + win_r, win_spring), (X0, wy + win_r, win_spring), 'london_brick')
        arc_out = [(X0 - WT, p[1], p[2]) for p in arc_bot]
        struct.ribbon(arc_out, arc_bot, 'london_brick')
        v7p.add_industrial_arch_window(struct, glass_surf, X0 - 0.22, X0, wy, win_sill, win_w, win_h_rect)

    # 窗外伦敦 Camden 红砖街巷近远景（拉近至 X=-17.5m 位于夕阳前侧、墙底扎入 Z=-2.5 绝不浮空露缝，配高粗糙哑光石板地面与红砖矮院墙，绝不泛黄平滑反光！）
    struct.quad((-17.5, -24.0, -2.5), (-17.5, 28.0, -2.5), (-17.5, 28.0, 3.65), (-17.5, -24.0, 3.65), 'london_brick')
    struct.quad((-22.0, -24.0, -0.04), (X0 - WT + 0.15, -24.0, -0.04), (X0 - WT + 0.15, 28.0, -0.04), (-22.0, 28.0, -0.04), 'london_cobble')
    # 窗外中景伦敦红砖矮院墙 + 石压顶与砖柱垛（彻底遮断窗台下沿视界、拉出街巷前后纵深！）
    struct.box(-12.6, 2.0, 0.25, 0.42, 44.0, 2.45, 'london_brick')
    struct.box(-12.6, 2.0, 1.52, 0.56, 44.0, 0.12, 'stone_plinth')
    for py_ext in (-7.0, -2.0, 3.0, 8.0, 13.0):
        struct.box(-12.4, py_ext, 0.45, 0.62, 0.62, 2.75, 'london_brick')
        struct.box(-12.4, py_ext, 1.88, 0.72, 0.72, 0.12, 'stone_plinth')
    for sy_saw in (-12.0, -4.0, 4.0, 12.0):
        struct.quad((-17.5, sy_saw - 4.0, 3.65), (-17.5, sy_saw + 4.0, 3.65),
                    (-17.5, sy_saw + 1.5, 4.55), (-17.5, sy_saw - 4.0, 3.65), 'london_brick')
    for cy_chim, ch_h in ((-5.5, 2.0), (2.2, 2.5), (10.5, 2.1)):
        struct.box(-16.9, cy_chim, 3.65 + ch_h * 0.5, 1.2, 1.2, ch_h, 'london_brick')
        struct.box(-16.9, cy_chim, 3.65 + ch_h + 0.14, 1.44, 1.44, 0.24, 'stone_plinth')

    # 4. 双坡老木屋顶 + 完整玻璃压脊天窗（彻底杜绝顶部漏出粉紫天空三角穿帮与右墙硬白横带！）+ 4 跨黑铁工字钢桁架
    SKY_W = 0.72
    z_sky = H_RIDGE - (H_RIDGE - H_EAVE) * (SKY_W / X1)
    arch.quad((X0, Y1, H_EAVE), (-SKY_W, Y1, z_sky), (-SKY_W, Y0, z_sky), (X0, Y0, H_EAVE), 'factory_oak')
    arch.quad((SKY_W, Y1, z_sky), (X1, Y1, H_EAVE), (X1, Y0, H_EAVE), (SKY_W, Y0, z_sky), 'factory_oak')
    # 真实工业带玻璃分格与防雨挡光帽的天窗构造（朝北/垂直天光漫射，顶面严密覆工业天窗玻璃与纵向脊梁！）
    struct.box(-SKY_W, 0.5 * (Y0 + Y1), z_sky + 0.25, 0.14, Y1 - Y0 + 0.2, 0.52, 'riveted_iron')
    struct.box(SKY_W, 0.5 * (Y0 + Y1), z_sky + 0.25, 0.14, Y1 - Y0 + 0.2, 0.52, 'riveted_iron')
    struct.box(-SKY_W - 0.18, 0.5 * (Y0 + Y1), z_sky + 0.54, 0.52, Y1 - Y0 + 0.2, 0.08, 'riveted_iron')
    struct.box(0.0, 0.5 * (Y0 + Y1), z_sky + 0.42, 0.10, Y1 - Y0 + 0.2, 0.12, 'riveted_iron')
    glass_surf.quad((-SKY_W, Y0, z_sky + 0.36), (SKY_W, Y0, z_sky + 0.36),
                    (SKY_W, Y1, z_sky + 0.36), (-SKY_W, Y1, z_sky + 0.36), 'factory_glass')
    for sy_mull in steps(Y0 + 0.8, Y1 - 0.8, 10):
        struct.box(0.0, sy_mull, z_sky + 0.22, SKY_W * 2.0, 0.055, 0.08, 'riveted_iron')
    for py in (-3.8, -0.2, 3.4, 7.0):
        v7p.add_steel_truss(struct, py, X0 + 0.05, X1 - 0.05, H_EAVE - 0.06, H_RIDGE - 0.12)
    for px in (-4.4, -2.2, 2.2, 4.4):
        frac = 1.0 - abs(px) / X1
        zp = H_EAVE + (H_RIDGE - H_EAVE) * frac - 0.14
        struct.box(px, 0.5 * (Y0 + Y1), zp, 0.10, Y1 - Y0, 0.14, 'riveted_iron')
    struct.rod((4.2, Y0 + 0.2, H_EAVE + 0.26), (4.2, Y1 - 0.2, H_EAVE + 0.26), 0.16, 'riveted_iron', 14)

    # 5. 正前红砖主墙 C 位：博物馆级巨幅官方高清《夏 / 狂热》黑底百花原画装裱框 + 3 盏工业弯曲鹅颈画灯 + 声学扩散板与金唱片墙！
    MY = Y1 - 0.06
    # 1:1 严格正方形画芯（2.35m × 2.35m 零拉伸！）+ 18cm 宽纯黑丝绒卡纸（总框 2.75m × 2.75m）
    FW, FH = 2.86, 2.86
    FZ_C = 3.12
    AW, AH = 2.36, 2.36
    # 重型黑钢外画框（带立体边框深度）+ 纯黑丝绒装裱卡纸底板
    struct.box(0.0, MY - 0.03, FZ_C - FH * 0.5, FW + 0.16, 0.12, 0.09, 'riveted_iron')
    struct.box(0.0, MY - 0.03, FZ_C + FH * 0.5, FW + 0.16, 0.12, 0.09, 'riveted_iron')
    struct.box(-FW * 0.5, MY - 0.03, FZ_C, 0.09, 0.12, FH, 'riveted_iron')
    struct.box(FW * 0.5, MY - 0.03, FZ_C, 0.09, 0.12, FH, 'riveted_iron')
    struct.quad((FW * 0.48, MY - 0.04, FZ_C - FH * 0.48), (-FW * 0.48, MY - 0.04, FZ_C - FH * 0.48),
                (-FW * 0.48, MY - 0.04, FZ_C + FH * 0.48), (FW * 0.48, MY - 0.04, FZ_C + FH * 0.48), 'matboard_velvet')
    # 官方高清实拍《夏 / 狂热》百花原画（UV 精确 0..1 居中贴合，绝无矢量卡通感！）
    art_surf.ribbon([(AW * 0.5, MY - 0.052, FZ_C - AH * 0.5), (-AW * 0.5, MY - 0.052, FZ_C - AH * 0.5)],
                    [(AW * 0.5, MY - 0.052, FZ_C + AH * 0.5), (-AW * 0.5, MY - 0.052, FZ_C + AH * 0.5)],
                    'floral_burst_mural',
                    lambda k, side: ((1.0, 0.0)[k], (0.0, 1.0)[side]))
    # 画框顶沿 3 盏真实伦敦工业黑色弯曲鹅颈画灯（彻底取代悬空死白灯管！）
    for gx in (-0.95, 0.0, 0.95):
        v7p.add_gooseneck_picture_light(struct, gx, MY, FZ_C + FH * 0.5 + 0.14)
    # 主墙左右对称：2 面 QRD 实木声学扩散板 + 4 框 12 寸黄金纪念唱片墙（真实 Abbey Road 质感！）
    v7p.add_acoustic_diffuser_panel(struct, -2.52, Y1, 3.12, w=1.08, h=2.55)
    v7p.add_acoustic_diffuser_panel(struct, 2.52, Y1, 3.12, w=1.08, h=2.55)
    for px, pz in ((-4.35, 3.65), (-4.35, 2.70), (4.35, 3.65), (4.35, 2.70)):
        v7p.add_gold_record_plaque(struct, px, Y1, pz)

    # 6. 伦敦定制巡演航空箱展台外包套壳 + 中高模摇滚乐器道具（彻底告别吐司电吉他与鞋盒监听！）
    v7p.add_flight_case_plinth_sleeve(struct)
    # 右侧整排 4 组白滚边斜面 Marshall 全堆栈吉他音箱墙
    v7p.add_marshall_stack(struct, 5.72, 0.85, 0.0, ang_deg=-76, double_cab=True)
    v7p.add_marshall_stack(struct, 5.88, 1.94, 0.0, ang_deg=-86, double_cab=True)
    v7p.add_marshall_stack(struct, 5.85, 3.06, 0.0, ang_deg=-94, double_cab=True)
    v7p.add_marshall_stack(struct, 5.66, 4.18, 0.0, ang_deg=-104, double_cab=False)
    # 主墙左后角与右后角音箱栈
    v7p.add_marshall_stack(struct, -4.75, 6.95, 0.0, ang_deg=-24, double_cab=True)
    v7p.add_marshall_stack(struct, -3.78, 7.22, 0.0, ang_deg=-14, double_cab=True)
    v7p.add_marshall_stack(struct, 4.55, 7.15, 0.0, ang_deg=22, double_cab=True)
    # 3 把真正 28 点流线双缺角 Stratocaster 实体电吉他（独立 A 字金属琴架，零方块吐司感！）
    v7p.add_electric_guitar(struct, 2.55, 6.45, 0.0, ang_deg=18, body_mat='guitar_red')
    v7p.add_electric_guitar(struct, 3.25, 6.32, 0.0, ang_deg=8, body_mat='guitar_cream')
    v7p.add_electric_guitar(struct, 4.95, 5.35, 0.0, ang_deg=-58, body_mat='guitar_burst')
    # 左中景前移且清晰打光的 5 鼓红壳架子鼓组（带双层钟碗黄铜镲片 + 镀铬鼓耳）
    v7p.add_drum_kit(struct, -3.05, 3.55, 0.0, ang_deg=-34)
    # 右前方 16 路错落推子斜坡模拟调音台（完整移入前景右中偏下，绝不被画面裁成半截残腿！）
    v7p.add_mixing_console(struct, 4.35, 0.45, 0.0, ang_deg=-72)
    # 舞台返听音箱移至主墙前左舞台沿（避开移动端展台特写视野干扰，画面干净！）
    v7p.add_wedge_monitor_and_cables(struct, -1.85, 5.55, 0.0, ang_deg=18)

    # 顶部 4 盏复古搪瓷防爆大吊灯 + 6 盏黑色剧场帕灯
    for lx, ly in ((-2.45, 0.9), (2.45, 0.9), (-2.45, 5.1), (2.45, 5.1)):
        v7p.add_industrial_pendant(struct, lx, ly, H_EAVE + 0.5, 4.25)
    for p_pos, p_aim in (
        ((-3.8, 3.4, H_EAVE - 0.35), (-3.05, 3.55, 0.95)),
        ((-1.2, 3.4, H_EAVE - 0.35), (0.0, 0.0, 1.05)),
        ((1.2, 3.4, H_EAVE - 0.35), (0.0, 8.0, 3.1)),
        ((3.8, 3.4, H_EAVE - 0.35), (5.7, 2.5, 1.15)),
        ((-2.8, -0.2, H_EAVE - 0.35), (0.0, 0.0, 1.05)),
        ((2.8, -0.2, H_EAVE - 0.35), (4.35, 0.45, 0.95)),
    ):
        v7p.add_stage_par_light(struct, p_pos, p_aim)

    arch.finish(root)
    struct.finish(root)
    art_surf.finish(root)
    glass_obj = glass_surf.finish(root)
    glass_obj['always_shadowless'] = True

    # 7. 100% 实景与 Lightmap 一致的伦敦盛夏黄昏摇滚布光（整体提亮暗部，点亮 4 框金唱片与左墙放射砖拱券！）
    _gradient_sky(scene, (0.96, 0.58, 0.30), (0.20, 0.32, 0.58), camera_strength=2.4, diffuse_strength=0.58, from_max=0.35)
    # 柔化太阳角度至 2.2°，消除硬如投影仪的锐边窗框，与实景柔和金黄暮阳 100% 同步！
    lighting.light('LondonSunsetSun', (-24.0, 2.2, 9.2), (1.0, 2.2, 0.0), 8.6, 2.2, (1.0, 0.78, 0.50), 'SUN')
    sky_strip = lighting.light('LondonSkylightStrip', (0.0, 1.4, H_RIDGE + 0.1), (0.0, 1.4, 0.0), 340, 1.5, (0.72, 0.84, 1.0))
    sky_strip.shape = 'RECTANGLE'
    sky_strip.size_y = 12.2
    bpy.data.objects['LondonSkylightStrip'].visible_glossy = False
    for idx, gx in enumerate((-0.95, 0.0, 0.95)):
        g_spot = lighting.light(f'GooseneckSpot_{idx}', (gx, MY - 0.58, FZ_C + FH * 0.5 + 0.16), (gx, MY - 0.05, FZ_C - 0.15), 145, 62, (1.0, 0.90, 0.74), 'SPOT')
        g_spot.spot_blend = 0.75
        g_spot.shadow_soft_size = 0.14
    # 专门点亮主墙左右共 4 框 12 寸黄金唱片与 QRD 实木声学扩散板（开 glossy 让金盘闪闪发光！）
    for sx_g, gx_t in ((-1, -4.35), (1, 4.35)):
        gr_light = lighting.light(f'GoldRecordFill_{sx_g}', (gx_t - sx_g * 0.9, 5.2, 3.6), (gx_t, Y1, 3.15), 240, 2.2, (1.0, 0.90, 0.70))
    # 室内右向暖反弹补光：克制能量照亮左红砖拱券，同时避免洗淡地板架子鼓与音箱塔的真实烘焙投影！
    left_wall_fill = lighting.light('LondonLeftBrickFill', (-1.5, 1.6, 2.9), (-6.8, 2.2, 2.8), 225, 4.8, (1.0, 0.82, 0.62))
    bpy.data.objects['LondonLeftBrickFill'].visible_glossy = False
    # 鼓组正上方收紧顶聚光（小软径投出清晰扎实的底鼓/通鼓/三脚镲架橡木地板阴影！）
    drum_spot = lighting.light('LondonDrumSpot', (-2.95, 3.45, 4.55), (-3.05, 3.55, 0.35), 420, 42, (1.0, 0.85, 0.62), 'SPOT')
    drum_spot.spot_blend = 0.45
    drum_spot.shadow_soft_size = 0.06
    amp_spot = lighting.light('LondonAmpSpot', (3.6, 2.4, 4.8), (5.7, 2.5, 0.85), 360, 50, (1.0, 0.80, 0.56), 'SPOT')
    amp_spot.spot_blend = 0.55
    amp_spot.shadow_soft_size = 0.09
    lighting.light('LondonBackFill', (0.8, -4.6, 3.8), (-0.5, 2.8, 2.2), 145, 5.8, (0.96, 0.84, 0.70))
    bpy.data.objects['LondonBackFill'].visible_glossy = False
    plinth_spot = lighting.light('LondonPlinthSpot', (1.1, -1.7, 4.4), (0.0, 0.0, 1.15), 285, 42, (1.0, 0.95, 0.88), 'SPOT')
    plinth_spot.spot_blend = 0.56

    return root, [glass_obj], ((2.75, -5.05, 1.62), (-0.45, 5.2, 2.28), 19.2, 0.28, 160, 0.02, 144)


# ==============================================================================
# 样板 B · 03《秋：故事》— 北京深秋朱漆青砖四合院书阁（第 2 轮精修）
# ==============================================================================
def build_v7_autumn_beijing(scene, m, atlas):
    v7m.register_v7_pilot_materials(m)
    root = empty('Room_autumn-story')
    arch = Surface('BeijingCourtyardArch', m, atlas)
    struct = Surface('BeijingWoodTileProps', m)
    art_surf = Surface('BeijingPoetryArt', m)
    leaves_ground = Surface('BeijingGroundLeaves', m)

    X0, X1 = -6.6, 6.6
    Y_BACK, Y_FRONT = -5.4, 3.8
    H_COL, H_RIDGE = 3.85, 5.85

    # 1. 敞厅北京哑光青灰大方砖墁地 + 汉白玉/老条石二级踏步下沉庭院（z = -0.32m）
    arch.ribbon([(X0, Y_BACK, 0.0), (X1, Y_BACK, 0.0)],
                [(X0, Y_FRONT, 0.0), (X1, Y_FRONT, 0.0)],
                'beijing_floor_tile',
                lambda k, side: ((X0, X1)[k] / 2.4, (Y_BACK, Y_FRONT)[side] / 2.4))
    struct.box(0.0, Y_FRONT + 0.14, -0.16, X1 - X0 + 0.2, 0.28, 0.32, 'beijing_stone')
    struct.box(0.0, Y_FRONT + 0.44, -0.22, 4.6, 0.34, 0.20, 'beijing_stone')
    struct.box(0.0, Y_FRONT + 0.76, -0.27, 4.6, 0.32, 0.10, 'beijing_stone')

    # 2. 左右老青砖槛墙 + 真正不规则中式「冰裂纹」雕花木格花窗 + 老青砖后墙
    for side, xw, nx, seed_w in (('L', X0, 1.0, 355), ('R', X1, -1.0, 367)):
        if nx > 0:
            arch.quad((xw, Y_BACK, 0.0), (xw, Y_FRONT, 0.0), (xw, Y_FRONT, 1.08), (xw, Y_BACK, 1.08), 'beijing_grey_brick')
            arch.quad((xw, Y_BACK, 3.35), (xw, Y_FRONT, 3.35), (xw, Y_FRONT, H_COL), (xw, Y_BACK, H_COL), 'beijing_grey_brick')
            for ya, yb in ((Y_BACK, -4.2), (-1.0, -0.2), (3.0, Y_FRONT)):
                arch.quad((xw, ya, 1.08), (xw, yb, 1.08), (xw, yb, 3.35), (xw, ya, 3.35), 'beijing_grey_brick')
            arch.ribbon([(xw, Y_BACK, H_COL), (xw, -0.8, H_COL), (xw, Y_FRONT, H_COL)],
                        [(xw, Y_BACK, H_COL + 0.12), (xw, -0.8, H_RIDGE + 0.15), (xw, Y_FRONT, H_COL + 0.12)],
                        'beijing_grey_brick',
                        lambda k, s: (((Y_BACK, -0.8, Y_FRONT)[k]) / 2.0, ((H_COL, H_RIDGE)[s if k == 1 else 0]) / 2.0))
        else:
            arch.quad((xw, Y_FRONT, 0.0), (xw, Y_BACK, 0.0), (xw, Y_BACK, 1.08), (xw, Y_FRONT, 1.08), 'beijing_grey_brick')
            arch.quad((xw, Y_FRONT, 3.35), (xw, Y_BACK, 3.35), (xw, Y_BACK, H_COL), (xw, Y_FRONT, H_COL), 'beijing_grey_brick')
            for ya, yb in ((Y_BACK, -4.2), (-1.0, -0.2), (3.0, Y_FRONT)):
                arch.quad((xw, yb, 1.08), (xw, ya, 1.08), (xw, ya, 3.35), (xw, yb, 3.35), 'beijing_grey_brick')
            arch.ribbon([(xw, Y_FRONT, H_COL), (xw, -0.8, H_COL), (xw, Y_BACK, H_COL)],
                        [(xw, Y_FRONT, H_COL + 0.12), (xw, -0.8, H_RIDGE + 0.15), (xw, Y_BACK, H_COL + 0.12)],
                        'beijing_grey_brick',
                        lambda k, s: (((Y_FRONT, -0.8, Y_BACK)[k]) / 2.0, ((H_COL, H_RIDGE)[s if k == 1 else 0]) / 2.0))
        # 每侧嵌入两扇真正不规则传统中式「冰裂纹」雕花木格花窗！
        v7p.add_ice_crackle_window(struct, xw + nx * 0.02, -4.2, -1.0, 1.08, 3.35, normal_x=nx, seed=seed_w)
        v7p.add_ice_crackle_window(struct, xw + nx * 0.02, -0.2, 3.0, 1.08, 3.35, normal_x=nx, seed=seed_w + 5)
        struct.quad((xw - nx * 0.35, Y_BACK - 0.5, 0.0), (xw - nx * 0.35, Y_FRONT + 2.2, 0.0),
                    (xw - nx * 0.35, Y_FRONT + 2.2, H_COL + 1.8), (xw - nx * 0.35, Y_BACK - 0.5, H_COL + 1.8), 'beijing_grey_brick')

    arch.quad((X1, Y_BACK, 0.0), (X0, Y_BACK, 0.0), (X0, Y_BACK, H_COL), (X1, Y_BACK, H_COL), 'beijing_grey_brick')

    # 3. 敞厅朱漆大木构架：8 根朱漆大柱 + 额枋斗拱 + 完整室内檩条与密集圆木椽子 + 外挑哑光青灰筒瓦屋面！
    for cx in (-6.35, -2.55, 2.55, 6.35):
        v7p.add_chinese_column(struct, cx, Y_FRONT - 0.16, 0.0, H_COL, radius=0.195)
        v7p.add_chinese_column(struct, cx, Y_BACK + 0.22, 0.0, H_COL, radius=0.185)
    struct.box(0.0, Y_FRONT - 0.16, H_COL - 0.18, X1 - X0 + 0.2, 0.26, 0.32, 'cinnabar_lacquer')
    struct.box(0.0, Y_FRONT - 0.16, H_COL + 0.14, X1 - X0 + 0.3, 0.30, 0.22, 'rosewood_carved')
    struct.box(0.0, Y_BACK + 0.22, H_COL - 0.18, X1 - X0 + 0.2, 0.24, 0.30, 'cinnabar_lacquer')
    # 前檐倒挂精细雕花紫檀挂落
    for ax, bx in ((-6.15, -2.75), (-2.35, 2.35), (2.75, 6.15)):
        struct.box(0.5 * (ax + bx), Y_FRONT - 0.16, H_COL - 0.52, bx - ax, 0.06, 0.06, 'rosewood_carved')
        for gx in steps(ax + 0.18, bx - 0.18, max(5, int((bx - ax) / 0.36))):
            struct.box(gx, Y_FRONT - 0.16, H_COL - 0.38, 0.036, 0.05, 0.24, 'rosewood_carved')
    # 室内南北向大梁、五道横向圆木檩条（Purlins）与 26 根清晰圆木椽子（彻底消除平顶单调感！）
    for cx in (-2.55, 2.55):
        struct.box(cx, -0.8, H_COL + 0.02, 0.26, Y_FRONT - Y_BACK, 0.32, 'cinnabar_lacquer')
        struct.box(cx, -0.8, H_COL + 0.88, 0.22, 4.8, 0.24, 'cinnabar_lacquer')
        struct.rod((cx, -0.8, H_COL + 0.96), (cx, -0.8, H_RIDGE - 0.10), 0.13, 'cinnabar_lacquer', 16)
    for py_p, pz_p in ((-0.8, H_RIDGE - 0.12), (0.8, H_COL + 1.32), (2.3, H_COL + 0.66), (-2.4, H_COL + 1.32), (-3.9, H_COL + 0.66)):
        struct.rod((X0, py_p, pz_p), (X1, py_p, pz_p), 0.105, 'cinnabar_lacquer', 12)
    # 望板左右外扩 0.50m、前后严密压边（彻底封堵抬头视角右上角漏光缝！）
    arch.quad((X0 - 0.50, Y_FRONT + 0.35, H_COL - 0.14), (X1 + 0.50, Y_FRONT + 0.35, H_COL - 0.14),
              (X1 + 0.50, -0.8, H_RIDGE), (X0 - 0.50, -0.8, H_RIDGE), 'rosewood_carved')
    arch.quad((X1 + 0.50, Y_BACK - 0.35, H_COL - 0.14), (X0 - 0.50, Y_BACK - 0.35, H_COL - 0.14),
              (X0 - 0.50, -0.8, H_RIDGE), (X1 + 0.50, -0.8, H_RIDGE), 'rosewood_carved')
    for rx in steps(X0 + 0.35, X1 - 0.35, 24):
        struct.rod((rx, Y_FRONT + 1.25, H_COL - 0.28), (rx, -0.8, H_RIDGE - 0.08), 0.048, 'rosewood_carved', 8)
        struct.rod((rx, Y_BACK - 0.5, H_COL - 0.16), (rx, -0.8, H_RIDGE - 0.08), 0.048, 'rosewood_carved', 8)
    # 主殿外挑统一哑光老青灰筒瓦屋面（前檐至 Y_FRONT + 1.30 = 5.10m）
    v7p.add_tiled_eave_roof(struct, X0 - 0.55, X1 + 0.55, Y_FRONT + 1.30, -0.8, H_COL - 0.22, H_RIDGE + 0.18, pitch_spacing=0.22)

    # 4. 完整严密封合的北京四合院中庭（共面无重叠青砖+十字老条石甬路，100% 根除 Lightmap 暗黑十字！）
    Y_COURT_END = 16.0
    CX0, CX1 = -8.6, 8.6
    Z_COURT = -0.32
    PW = 1.12   # 十字纵向主甬路半宽（宽 2.24m）
    PY0, PY1 = 9.05, 10.55  # 十字横向甬路 Y 范围（宽 1.50m）

    def court_patch(ax0, ax1, ay0, ay1, mat_key, uv_s=2.6):
        arch.ribbon([(ax0, ay0, Z_COURT), (ax1, ay0, Z_COURT)],
                    [(ax0, ay1, Z_COURT), (ax1, ay1, Z_COURT)],
                    mat_key,
                    lambda k, side: ((ax0, ax1)[k] / uv_s, (ay0, ay1)[side] / uv_s))

    # 4 块青砖庭坪 + 3 块严丝合缝共面老青灰条石十字甬路（零重叠！全部进 arch 同享柔和准确 Lightmap！）
    court_patch(CX0, -PW, Y_FRONT, PY0, 'beijing_floor_tile')
    court_patch(PW, CX1, Y_FRONT, PY0, 'beijing_floor_tile')
    court_patch(CX0, -PW, PY1, Y_COURT_END, 'beijing_floor_tile')
    court_patch(PW, CX1, PY1, Y_COURT_END, 'beijing_floor_tile')
    court_patch(-PW, PW, Y_FRONT, Y_COURT_END, 'beijing_stone', 2.2)
    court_patch(CX0, -PW, PY0, PY1, 'beijing_stone', 2.2)
    court_patch(PW, CX1, PY0, PY1, 'beijing_stone', 2.2)

    # 5. 左右对称抄手游廊：向南贯通咬合主殿（YV0=3.65m）、向北深度嵌入北正房（YV1=14.65m），彻底封闭左右檐下两处浅蓝三角洞！
    YV0 = Y_FRONT - 0.15   # 3.65m，严密插进主殿山墙零缝隙！
    YV1 = Y_COURT_END - 1.35  # 14.65m，严密咬合北正房前檐口！
    # 主殿前檐两侧加封完整紫檀木雕花挂落连廊遮挡（从梁底 H_COL 下封至 z=2.84，严密压住东西厢房檐口彻底消除最后 15px 浅蓝夹缝！）
    for ax_m, bx_m in ((-6.65, -2.45), (2.45, 6.65)):
        struct.box(0.5 * (ax_m + bx_m), Y_FRONT - 0.02, 3.40, bx_m - ax_m, 0.16, 1.12, 'rosewood_carved')
    # 左前角与右前角东西山墙转角三角严密封实青灰砖（进一步内包至 X=±5.35 齐平厢房檐口高度 z>=2.85，100% 根除游廊檐角漏蓝！）
    for sx_a, sx_b in ((-8.55, -5.32), (5.32, 8.55)):
        struct.box(0.5 * (sx_a + sx_b), Y_FRONT + 0.35, 3.85, sx_b - sx_a, 1.30, 2.25, 'beijing_grey_brick')
    for side, lx_col, lx_wall in (('L', -6.2, -8.5), ('R', 6.2, 8.5)):
        struct.box(0.5 * (lx_col + lx_wall), 0.5 * (Y_FRONT + Y_COURT_END), Z_COURT + 0.14,
                   abs(lx_wall - lx_col) + 0.3, Y_COURT_END - Y_FRONT, 0.28, 'beijing_stone')
        struct.quad((lx_wall, Y_FRONT - 0.5, Z_COURT), (lx_wall, Y_COURT_END + 0.5, Z_COURT),
                    (lx_wall, Y_COURT_END + 0.5, 4.95), (lx_wall, Y_FRONT - 0.5, 4.95), 'beijing_grey_brick')
        eave_x = lx_col + (0.78 if side == 'L' else -0.78)
        ridge_x = lx_wall
        for y_end in (YV0, YV1):
            struct.quad((eave_x, y_end, Z_COURT + 0.28), (lx_wall, y_end, Z_COURT + 0.28),
                        (lx_wall, y_end, 4.78), (eave_x, y_end, 3.16), 'beijing_grey_brick')
        struct.box(0.5 * (eave_x + ridge_x), Y_FRONT + 0.08, 3.85, abs(ridge_x - eave_x) + 0.2, 0.16, 1.56, 'rosewood_carved')
        for cy in steps(YV0 + 0.25, YV1 - 0.25, 4):
            v7p.add_chinese_column(struct, lx_col, cy, Z_COURT + 0.28, 3.10, radius=0.145)
        struct.box(lx_col, 0.5 * (YV0 + YV1), 3.02, 0.20, YV1 - YV0, 0.20, 'cinnabar_lacquer')
        struct.box(lx_col, 0.5 * (YV0 + YV1), Z_COURT + 0.70, 0.11, YV1 - YV0 - 0.3, 0.065, 'cinnabar_lacquer')
        struct.box(lx_col, 0.5 * (YV0 + YV1), Z_COURT + 0.44, 0.26, YV1 - YV0 - 0.3, 0.065, 'cinnabar_lacquer')
        # 统一哑光青灰半圆筒瓦游廊屋面（标高低于屋面底，零红构件穿模！）+ 统一哑光青灰圆瓦当
        struct.quad((eave_x, YV0, 3.12), (eave_x, YV1, 3.12),
                    (ridge_x, YV1, 4.48), (ridge_x, YV0, 4.48), 'glaze_tile_grey')
        struct.quad((ridge_x, YV0, 4.35), (ridge_x, YV1, 4.35),
                    (eave_x, YV1, 3.00), (eave_x, YV0, 3.00), 'rosewood_carved')
        ed = 0.025 if side == 'L' else -0.025
        for ry in steps(YV0 + 0.14, YV1 - 0.14, 42):
            struct.rod((eave_x, ry, 3.17), (ridge_x, ry, 4.53), 0.056, 'glaze_tile_grey', 8)
            struct.rod((eave_x - ed, ry, 3.16), (eave_x + ed, ry, 3.16), 0.062, 'tile_eave_cap', 8)
        struct.box(ridge_x, 0.5 * (YV0 + YV1), 4.62, 0.24, YV1 - YV0 + 0.15, 0.24, 'glaze_tile_grey')

    # 6. 北正房青砖墙 + 精细朱漆双扇大门（门簪/铜铺首/门钉）+ 步步锦直棂紫檀木格花窗 + 哑光老青灰筒瓦大屋顶！
    struct.quad((CX0, Y_COURT_END, Z_COURT), (CX1, Y_COURT_END, Z_COURT),
                (CX1, Y_COURT_END, 4.10), (CX0, Y_COURT_END, 4.10), 'beijing_grey_brick')
    for nx_c in (-6.2, -2.05, 2.05, 6.2):
        v7p.add_chinese_column(struct, nx_c, Y_COURT_END - 1.35, Z_COURT, 3.65, radius=0.165)
    struct.box(0.0, Y_COURT_END - 1.35, 3.55, 13.0, 0.22, 0.26, 'cinnabar_lacquer')
    v7p.add_chinese_double_door(struct, 0.0, Y_COURT_END - 0.04, Z_COURT, w=2.50, h=3.20)
    for lx_w in (-3.65, 3.65):
        v7p.add_north_lattice_window(struct, lx_w, Y_COURT_END - 0.08, 1.15, 2.75, w=1.75)
    v7p.add_tiled_eave_roof(struct, -8.8, 8.8, Y_COURT_END - 2.10, Y_COURT_END + 0.70, 3.55, 5.75, pitch_spacing=0.22)

    # 7. 极致豪华「北京文人书阁」室内核心道具（100% 落入主视角黄金构图，彻底消除空廊感！）
    # 中央展台穿上明式深紫檀雕花回纹方几外包套壳（彻底隐去旧米白洞石！）
    v7p.add_ming_rosewood_plinth_sleeve(struct)
    # 右中前景：立体大折角（±26°）四扇宋元洒金古宣纸水墨远山大屏风（零假字、零简笔画！）
    v7p.add_poetry_folding_screen(art_surf, 2.15, 1.45, 0.0, panel_w=0.68, panel_h=2.25, base_ang_deg=-22.0)
    # 左侧黄金主视野内：高大明式多宝博古书架（满陈蓝函古籍、汝窑天青梅瓶与古铜香炉，一眼可见！）
    v7p.add_scholar_bookcase(struct, -4.35, 2.45, 0.0, ang_deg=-22.0)
    # 左中前景：明式翘头紫檀文人书案（摊开宣纸画卷、铜镇纸、古籍堆与青瓷茶具，清雅书香扑面而来！）
    v7p.add_scholar_desk(struct, -3.75, -0.35, 0.0, ang_deg=78.0)
    # 右侧中前雅几与真旋转车削宋代汝窑青瓷梅瓶（彻底替换简模青圆柱！）
    v7p._local_box(struct, 4.95, -0.55, 0.66, 0.0, 0.0, 0.88, 0.88, 0.055, 'rosewood_carved', 0)
    for sx in (-0.36, 0.36):
        for sy in (-0.36, 0.36):
            v7p._local_box(struct, 4.95, -0.55, 0.33, sx, sy, 0.055, 0.055, 0.66, 'rosewood_carved', 0)
    v7p._add_lathed_vase(struct, (4.95, -0.55, 0.69), 0.36, 'meiping', 'celadon_vase')
    # 4 盏雕花六角翘檐宫灯笼（精准避开朱漆大柱，绝不被柱子腰斩！）
    for lx, ly, zb, zc in (
        (-1.65, Y_FRONT + 0.35, H_COL - 0.22, 2.86),
        (1.65, Y_FRONT + 0.35, H_COL - 0.22, 2.86),
        (-5.50, 8.85, 3.05, 2.42),
        (5.50, 8.85, 3.05, 2.42),
    ):
        v7p.add_palace_lantern(struct, lx, ly, zb, zc)

    # 8. 沿柱脚、石阶、太湖石旁自然成簇聚拢的 280 片金黄银杏落叶（独立网格，烘焙关闭阴影彻底消除黑芝麻鬼影！）
    v7p.add_clustered_ginkgo_leaves(leaves_ground, [
        (-2.45, 3.25, 1.05, 34), (2.45, 3.25, 0.95, 28), (-4.25, 1.35, 0.90, 22),
        (1.65, 0.85, 0.85, 18), (-1.45, 2.20, 0.95, 20),
    ], 0.0, seed=388)
    v7p.add_clustered_ginkgo_leaves(leaves_ground, [
        (-2.25, 9.20, 2.20, 56), (-3.85, 7.15, 1.45, 38), (3.65, 7.65, 1.35, 32),
        (0.0, 5.35, 1.45, 26), (4.20, 11.80, 1.85, 34),
    ], Z_COURT + 0.004, seed=399)

    arch.finish(root)
    struct.finish(root)
    art_surf.finish(root)
    leaves_obj = leaves_ground.finish(root)
    leaves_obj['hide_in_bake'] = True

    # 9. 沧桑粗壮老干参天金黄北京老银杏（0.52m 直径老干 + 双层高密扇形银杏叶冠！）+ 多孔镂空叠石太湖石
    ginkgo_leaf = v7m.ginkgo_foliage_material('Leaves_BeijingGinkgo')
    v7p.place_ancient_ginkgo_tree(root, 'BeijingHeroGinkgo', (-2.15, 9.55, Z_COURT), (6.6, 7.4), ginkgo_leaf, seed=309, rot_z=22)
    v7p.place_ancient_ginkgo_tree(root, 'BeijingFarGinkgo', (4.25, 11.95, Z_COURT), (5.8, 6.5), ginkgo_leaf, seed=317, rot_z=-56)
    v7p.place_taihu_stone_group(root, 'CourtyardTaihuStoneL', (-3.95, 7.05, Z_COURT), m['beijing_stone'], seed=41, scale=1.12)
    v7p.place_taihu_stone_group(root, 'CourtyardTaihuStoneR', (3.85, 7.65, Z_COURT), m['beijing_stone'], seed=47, scale=0.95)

    # 10. 北京十月晴朗「秋高气爽」低斜金阳 + 敞厅顶部暖反光（消除天花暗死与 Lightmap 黑区！）+ 柔和宫灯晕
    _gradient_sky(scene, (0.76, 0.86, 0.96), (0.20, 0.46, 0.82), camera_strength=1.55, diffuse_strength=0.44, from_max=0.30)
    lighting.light('BeijingAutumnSun', (16.5, 18.0, 12.6), (-0.8, 2.5, 0.0), 9.6, 0.85, (1.0, 0.88, 0.66), 'SUN')
    court_sky = lighting.light('BeijingCourtSky', (0.0, 9.8, 7.6), (0.0, 8.8, 0.0), 390, 8.5, (0.84, 0.91, 1.0))
    bpy.data.objects['BeijingCourtSky'].visible_glossy = False
    # 敞厅地面反弹向上的柔和暖光（提亮室内紫檀望板顶与檩椽结构，舒缓抬头望板暗部！）
    ceil_bounce = lighting.light('BeijingCeilBounce', (0.0, 0.2, 1.2), (0.0, 0.2, 5.6), 260, 6.8, (1.0, 0.89, 0.72))
    bpy.data.objects['BeijingCeilBounce'].visible_glossy = False
    hall_fill = lighting.light('BeijingHallBounce', (0.0, 4.8, 2.4), (-1.2, -1.5, 1.6), 190, 6.2, (1.0, 0.91, 0.76))
    bpy.data.objects['BeijingHallBounce'].visible_glossy = False
    # 右侧背光青砖墙柔和漫射补光（解决东/右墙背太阳发黑过暗问题！）
    right_wall_fill = lighting.light('BeijingRightWallFill', (1.8, 0.2, 2.6), (6.6, 0.2, 2.0), 210, 5.2, (1.0, 0.90, 0.76))
    bpy.data.objects['BeijingRightWallFill'].visible_glossy = False
    for idx, (lx, ly) in enumerate(((-1.65, Y_FRONT + 0.35), (1.65, Y_FRONT + 0.35))):
        lamp = bpy.data.lights.new(f'PalaceLanternPt_{idx}', 'POINT')
        lamp.energy = 58
        lamp.color = (1.0, 0.76, 0.40)
        lamp.shadow_soft_size = 0.24
        obj = bpy.data.objects.new(f'PalaceLanternPt_{idx}', lamp)
        bpy.context.collection.objects.link(obj)
        obj.location = (lx, ly, 2.82)
    # 左侧书案博古架与右侧宣纸屏风柔和侧光
    lighting.light('BeijingBooksFill', (-2.0, 0.6, 3.0), (-4.1, 1.2, 1.3), 125, 2.6, (1.0, 0.92, 0.78))
    bpy.data.objects['BeijingBooksFill'].visible_glossy = False
    lighting.light('BeijingScreenSoft', (4.2, 2.8, 2.3), (2.7, 1.3, 1.2), 85, 2.0, (1.0, 0.93, 0.80))
    bpy.data.objects['BeijingScreenSoft'].visible_glossy = False
    lighting.light('BeijingPlinthKey', (-1.4, -2.1, 3.4), (0.0, 0.0, 1.12), 125, 1.5, (1.0, 0.94, 0.84))
    # 北正房檐下柔和暖灯轻轻点亮朱漆大门、鎏金门簪与古铜铺首（拉满四合院纵深！）
    north_lamp = bpy.data.lights.new('BeijingNorthDoorWarm', 'POINT')
    north_lamp.energy = 260
    north_lamp.color = (1.0, 0.80, 0.46)
    north_lamp.shadow_soft_size = 0.65
    north_obj = bpy.data.objects.new('BeijingNorthDoorWarm', north_lamp)
    bpy.context.collection.objects.link(north_obj)
    north_obj.location = (0.0, Y_COURT_END - 1.25, 2.55)

    return root, [leaves_obj], ((-1.85, -4.65, 1.52), (0.25, 5.2, 1.98), 19.6, -0.18, 160, 0.02, 144)


V7_PILOT = (
    ('02_v7_summer_london', 'summer-fever', build_v7_summer_london),
    ('03_v7_autumn_beijing', 'autumn-story', build_v7_autumn_beijing),
)
