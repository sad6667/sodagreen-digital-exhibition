"""v7.0 第 2 轮大师级中高模片场道具与传统古建/工业建筑构件库（彻底根除低模方块感）。

核心升级：
- 伦敦厂房：放射状半圆红砖拱券（Brick Voussoirs）、28 点流线双缺角实体电吉他（Stratocaster 轮廓+护板+拾音器+21品指板+6弦钮琴头）、
  白滚边斜面 Marshall 全堆栈音箱、带钟碗镲片与鼓耳的 5 鼓架子鼓、真 45° 斜角楔形舞台返听音箱与盘绕 XLR 音频线、
  真斜坡 16 路推子模拟调音台、复古工业鹅颈画灯。
- 北京四合院：真正不规则中式「冰裂纹」雕花木格窗、步步锦直棂花窗、带门簪/铜铺首/门槛的朱漆大门、
  哑光青灰圆筒瓦垄+统一云纹瓦当、大折角镂空雕花四扇宣纸水墨屏风、六角翘檐雕花宫灯、
  粗壮沧桑老干参天金黄银杏、多孔组合太湖石、自然聚簇银杏落叶。
"""
from math import cos, degrees, pi, radians, sin, sqrt
from random import Random
import bpy
import numpy as np
from mathutils import Vector as V

from surfaces import Surface, empty, steps
import nature_trees as nt


def _rot_pt(cx, cy, lx, ly, lz, ang_deg):
    a = radians(ang_deg)
    ca, sa = cos(a), sin(a)
    return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, lz)


def _local_box(surf, cx, cy, z, lx, ly, w, d, h, key, ang_deg=0.0):
    px, py, pz = _rot_pt(cx, cy, lx, ly, z, ang_deg)
    surf.box(px, py, pz, w, d, h, key, angle=-ang_deg)


# ==============================================================================
# 伦敦工业摇滚厂房精细建筑构件与中高模乐器
# ==============================================================================
def add_steel_truss(surf, y, x0, x1, z_eave, z_ridge, key='riveted_iron'):
    xm = 0.5 * (x0 + x1)
    span = x1 - x0
    surf.box(xm, y, z_eave, span, 0.14, 0.16, key)
    surf.box(xm, y, z_eave + 0.09, span, 0.24, 0.032, key)
    surf.box(xm, y, z_eave - 0.09, span, 0.24, 0.032, key)
    surf.rod((x0, y, z_eave), (xm, y, z_ridge), 0.11, key, 8)
    surf.rod((x1, y, z_eave), (xm, y, z_ridge), 0.11, key, 8)
    xs = steps(x0 + 1.1, x1 - 1.1, 6)
    tops = []
    for x in xs:
        frac = 1.0 - abs(x - xm) / max(0.01, span * 0.5)
        zt = z_eave + (z_ridge - z_eave) * frac
        tops.append((x, zt))
        surf.rod((x, y, z_eave), (x, y, zt), 0.045, key, 6)
    for i in range(len(tops) - 1):
        xa, za = tops[i]
        xb, zb = tops[i + 1]
        if xa < xm:
            surf.rod((xa, y, z_eave), (xb, y, zb), 0.034, key, 6)
        else:
            surf.rod((xa, y, za), (xb, y, z_eave), 0.034, key, 6)


def add_industrial_arch_window(surf, glass_surf, x_wall, x_inner_face, yc, z_sill, w, h_rect, key_frame='riveted_iron', key_glass='factory_glass'):
    """维多利亚半圆拱顶工业黑铁落地窗 + 真实放射砌筑红砖拱券（Brick Voussoirs）与石窗台。"""
    r = w * 0.5
    z_spring = z_sill + h_rect
    # 1. 室内砖墙面半圆放射砖拱券（17 块楔形红砖 + 顶部突出的拱心石 Keystone！）
    n_v = 17
    r_in_v, r_out_v = r + 0.01, r + 0.28
    for i in range(n_v):
        a0 = pi * (i / n_v)
        a1 = pi * ((i + 1) / n_v)
        am = 0.5 * (a0 + a1)
        is_key = (i == n_v // 2)
        ro = r_out_v + (0.06 if is_key else 0.0)
        depth = 0.07 if is_key else 0.038
        xa = x_inner_face
        xb = x_inner_face + depth
        p0 = (xa, yc + r_in_v * cos(a0), z_spring + r_in_v * sin(a0))
        p1 = (xa, yc + r_in_v * cos(a1), z_spring + r_in_v * sin(a1))
        p2 = (xa, yc + ro * cos(a1), z_spring + ro * sin(a1))
        p3 = (xa, yc + ro * cos(a0), z_spring + ro * sin(a0))
        q0 = (xb, p0[1], p0[2])
        q1 = (xb, p1[1], p1[2])
        q2 = (xb, p2[1], p2[2])
        q3 = (xb, p3[1], p3[2])
        mat_v = 'stone_plinth' if is_key else 'london_brick'
        surf.quad(q0, q1, q2, q3, mat_v)
        surf.quad(p0, p1, q1, q0, mat_v)
        surf.quad(p3, q3, q2, p2, mat_v)
    # 2. 厚重老石窗台板与外框立柱
    surf.box(x_inner_face - 0.16, yc, z_sill - 0.04, 0.62, w + 0.34, 0.11, 'stone_plinth')
    surf.box(x_wall, yc - r, z_sill + h_rect * 0.5, 0.14, 0.08, h_rect, key_frame)
    surf.box(x_wall, yc + r, z_sill + h_rect * 0.5, 0.14, 0.08, h_rect, key_frame)
    surf.box(x_wall, yc, z_sill + 0.04, 0.14, w, 0.08, key_frame)
    # 细密黑钢工业窗格（3 竖 × 4 横 + 半圆放射扇骨）
    for dy in steps(-r * 0.55, r * 0.55, 2):
        h_top = z_spring + sqrt(max(0.0, r * r - dy * dy))
        surf.box(x_wall, yc + dy, 0.5 * (z_sill + h_top), 0.055, 0.032, h_top - z_sill, key_frame)
    for dz in steps(z_sill + 0.65, z_spring, 4):
        surf.box(x_wall, yc, dz, 0.055, w, 0.032, key_frame)
    n_arc = 18
    arc_pts = [(x_wall, yc + r * cos(pi * i / n_arc), z_spring + r * sin(pi * i / n_arc)) for i in range(n_arc + 1)]
    for i in range(n_arc):
        surf.rod(arc_pts[i], arc_pts[i + 1], 0.05, key_frame, 6)
    for ang_deg in (30, 60, 90, 120, 150):
        rad = radians(ang_deg)
        surf.rod((x_wall, yc, z_spring), (x_wall, yc + r * cos(rad), z_spring + r * sin(rad)), 0.018, key_frame, 6)
    # 透明玻璃片
    glass_surf.quad((x_wall, yc - r, z_sill), (x_wall, yc + r, z_sill),
                    (x_wall, yc + r, z_spring), (x_wall, yc - r, z_spring), key_glass)
    for i in range(n_arc):
        glass_surf.quad((x_wall, yc, z_spring), arc_pts[i], arc_pts[i + 1], (x_wall, yc, z_spring + 0.002), key_glass)


def add_gooseneck_picture_light(surf, x, y_wall, z_mount):
    """伦敦复古工业黑色弯曲鹅颈画灯（真实弧形金属弯管 + 抛物面遮光罩 + 温暖发光内芯）。"""
    # 墙面圆法兰座
    surf.rod((x, y_wall, z_mount), (x, y_wall - 0.04, z_mount), 0.065, 'riveted_iron', 12)
    # 优雅抛物弯曲鹅颈管
    neck = [(x, y_wall - 0.03 - 0.56 * t, z_mount + 0.24 * sin(t * pi * 0.85) - 0.06 * t) for t in steps(0.0, 1.0, 8)]
    for i in range(len(neck) - 1):
        surf.rod(neck[i], neck[i + 1], 0.014, 'riveted_iron', 8)
    tip = neck[-1]
    # 朝向画面的斜扣黑金属抛物面灯罩
    aim_dir = V((0.0, 0.52, -0.85)).normalized()
    p_top = V(tip) - aim_dir * 0.02
    p_mid = V(tip) + aim_dir * 0.12
    p_rim = V(tip) + aim_dir * 0.20
    surf.rod(p_top, p_mid, 0.055, 'riveted_iron', 14)
    surf.rod(p_mid, p_rim, 0.135, 'riveted_iron', 16)
    surf.rod(p_mid + aim_dir * 0.02, p_mid + aim_dir * 0.06, 0.052, 'par_bulb', 12)


def add_marshall_stack(surf, cx, cy, z0, ang_deg=0.0, double_cab=True):
    """高精度复古 Marshall 摇滚全堆栈音箱（白滚边压条 + 经典斜面上箱体 + 10 颗立柱旋钮金面板）。"""
    w, d = 0.78, 0.38
    h_cab = 0.76

    def draw_cab(zc, angled=False):
        # 主体黑皮革箱体（上箱体后倾微斜经典轮廓）
        _local_box(surf, cx, cy, zc + h_cab * 0.5, 0.0, 0.0, w, d, h_cab, 'amp_tolex', ang_deg)
        # 四周凸出 1.2cm 经典白色滚边压条（White Piping）
        face_y = -d * 0.5 - 0.008
        _local_box(surf, cx, cy, zc + h_cab - 0.032, 0.0, face_y, w - 0.04, 0.014, 0.014, 'amp_piping', ang_deg)
        _local_box(surf, cx, cy, zc + 0.032, 0.0, face_y, w - 0.04, 0.014, 0.014, 'amp_piping', ang_deg)
        _local_box(surf, cx, cy, zc + h_cab * 0.5, -(w * 0.5 - 0.032), face_y, 0.014, 0.014, h_cab - 0.05, 'amp_piping', ang_deg)
        _local_box(surf, cx, cy, zc + h_cab * 0.5, (w * 0.5 - 0.032), face_y, 0.014, 0.014, h_cab - 0.05, 'amp_piping', ang_deg)
        # 凹陷编织网布面
        _local_box(surf, cx, cy, zc + h_cab * 0.5, 0.0, face_y + 0.005, w - 0.09, 0.012, h_cab - 0.09, 'speaker_grille', ang_deg)
        if angled:
            # 标志性斜箱体上沿横白条纹分界线
            _local_box(surf, cx, cy, zc + h_cab * 0.62, 0.0, face_y - 0.003, w - 0.08, 0.010, 0.010, 'amp_piping', ang_deg)
        # 经典细长暗金复古铭牌条（彻底告别刺眼大白块！）
        _local_box(surf, cx, cy, zc + h_cab - 0.14, 0.0, face_y - 0.008, 0.22, 0.010, 0.032, 'amp_gold', ang_deg)
        # 八角镀铬金属护角 + 两侧黑色凹陷提手
        for sx in (-1, 1):
            _local_box(surf, cx, cy, zc + h_cab * 0.5, sx * (w * 0.5 + 0.005), 0.0, 0.025, 0.14, 0.10, 'riveted_iron', ang_deg)
            for sz in (0.035, h_cab - 0.035):
                _local_box(surf, cx, cy, zc + sz, sx * (w * 0.5 - 0.01), -d * 0.5 + 0.01, 0.055, 0.055, 0.055, 'riveted_iron', ang_deg)

    draw_cab(z0, angled=False)
    top_z = z0 + h_cab
    if double_cab:
        draw_cab(top_z, angled=True)
        top_z += h_cab
    # 顶部复古电子管功放头（克制哑光黑金属长面板 + 暗金拉丝控制条 + 8 颗立柱旋钮）
    h_head = 0.28
    _local_box(surf, cx, cy, top_z + h_head * 0.5, 0.0, 0.0, w - 0.04, 0.28, h_head, 'amp_tolex', ang_deg)
    _local_box(surf, cx, cy, top_z + h_head - 0.024, 0.0, -0.146, w - 0.09, 0.010, 0.009, 'amp_gold', ang_deg)
    _local_box(surf, cx, cy, top_z + 0.078, 0.0, -0.145, w - 0.10, 0.012, 0.088, 'amp_gold', ang_deg)
    _local_box(surf, cx, cy, top_z + 0.195, 0.0, -0.148, 0.18, 0.010, 0.026, 'amp_gold', ang_deg)
    for kx in steps(-0.26, 0.16, 7):
        p0 = _rot_pt(cx, cy, kx, -0.148, top_z + 0.078, ang_deg)
        p1 = _rot_pt(cx, cy, kx, -0.172, top_z + 0.078, ang_deg)
        surf.rod(p0, p1, 0.012, 'riveted_iron', 10)
    _local_box(surf, cx, cy, top_z + 0.078, 0.25, -0.155, 0.018, 0.014, 0.028, 'neon_red', ang_deg)


def add_drum_kit(surf, cx, cy, z0, ang_deg=0.0):
    """中高模 5 鼓摇滚架子鼓组（实心前后鼓皮+拾音孔+木压圈+8镀铬鼓耳+带中心钟碗双层拉丝铜镲片+三脚支架）。"""
    def cap_h(lx, ly, lz, radius, mat, facing_neg=True, segs=24):
        c = _rot_pt(cx, cy, lx, ly, lz, ang_deg)
        pts = [_rot_pt(cx, cy, lx + radius * cos(2 * pi * i / segs), ly, lz + radius * sin(2 * pi * i / segs), ang_deg) for i in range(segs)]
        for i in range(segs):
            ni = (i + 1) % segs
            if facing_neg:
                surf.quad(c, pts[ni], pts[i], c, mat)
            else:
                surf.quad(c, pts[i], pts[ni], c, mat)

    def cap_v(lx, ly, lz, radius, mat, segs=20):
        c = _rot_pt(cx, cy, lx, ly, lz, ang_deg)
        pts = [_rot_pt(cx, cy, lx + radius * cos(2 * pi * i / segs), ly + radius * sin(2 * pi * i / segs), lz, ang_deg) for i in range(segs)]
        for i in range(segs):
            ni = (i + 1) % segs
            surf.quad(c, pts[i], pts[ni], c, mat)

    def cyl_h(lx, ly, lz, radius, depth, mat_shell, mat_head):
        p0 = _rot_pt(cx, cy, lx, ly - depth * 0.5, lz, ang_deg)
        p1 = _rot_pt(cx, cy, lx, ly + depth * 0.5, lz, ang_deg)
        surf.rod(p0, p1, radius, mat_shell, 24)
        # 实心前后鼓皮（彻底消除空筒穿透！前鼓皮带经典暗色偏心拾音孔）
        cap_h(lx, ly - depth * 0.49, lz, radius * 0.96, mat_head, facing_neg=True, segs=24)
        cap_h(lx + radius * 0.34, ly - depth * 0.496, lz - radius * 0.24, radius * 0.22, 'matboard_velvet', facing_neg=True, segs=16)
        cap_h(lx, ly + depth * 0.49, lz, radius * 0.96, mat_head, facing_neg=False, segs=24)
        # 前后镀铬双压圈 + 8 颗环绕镀铬鼓耳（Lugs）
        for sy in (-0.49, 0.49):
            surf.rod(_rot_pt(cx, cy, lx, ly + sy * depth - 0.025, lz, ang_deg),
                     _rot_pt(cx, cy, lx, ly + sy * depth + 0.025, lz, ang_deg), radius * 1.035, 'chrome_metal', 24)
        for k in range(8):
            a = k * (2 * pi / 8)
            ux, uz = cos(a) * (radius + 0.015), sin(a) * (radius + 0.015)
            surf.rod(_rot_pt(cx, cy, lx + ux, ly - depth * 0.44, lz + uz, ang_deg),
                     _rot_pt(cx, cy, lx + ux, ly + depth * 0.44, lz + uz, ang_deg), 0.009, 'chrome_metal', 6)

    def cyl_v(lx, ly, z_lo, z_hi, radius, mat_shell, mat_head):
        surf.rod(_rot_pt(cx, cy, lx, ly, z_lo, ang_deg), _rot_pt(cx, cy, lx, ly, z_hi, ang_deg), radius, mat_shell, 20)
        cap_v(lx, ly, z_hi + 0.004, radius * 0.95, mat_head, segs=20)
        surf.rod(_rot_pt(cx, cy, lx, ly, z_hi - 0.022, ang_deg), _rot_pt(cx, cy, lx, ly, z_hi + 0.014, ang_deg), radius * 1.03, 'chrome_metal', 20)
        surf.rod(_rot_pt(cx, cy, lx, ly, z_lo - 0.012, ang_deg), _rot_pt(cx, cy, lx, ly, z_lo + 0.018, ang_deg), radius * 1.03, 'chrome_metal', 20)

    def add_cymbal(bx, by, hz, cr, tilt_x=0.14):
        # 镀铬三脚立杆 + 斜臂
        surf.rod(_rot_pt(cx, cy, bx, by, z0 + 0.04, ang_deg), _rot_pt(cx, cy, bx, by, z0 + hz, ang_deg), 0.015, 'chrome_metal', 10)
        for leg_a in (0, 120, 240):
            lr = radians(leg_a)
            surf.rod(_rot_pt(cx, cy, bx, by, z0 + 0.28, ang_deg),
                     _rot_pt(cx, cy, bx + 0.26 * cos(lr), by + 0.26 * sin(lr), z0, ang_deg), 0.011, 'chrome_metal', 6)
        # 带自然微微拱度与中心钟碗（Bell）凸起的旋转体拉丝黄铜镲片
        rings = [(cr, -0.018), (cr * 0.55, 0.0), (cr * 0.24, 0.012), (cr * 0.14, 0.036), (0.018, 0.040)]
        angs = steps(0, 2 * pi, 24)
        for i in range(len(rings) - 1):
            r0, dz0 = rings[i]
            r1, dz1 = rings[i + 1]
            p_a = [_rot_pt(cx, cy, bx + r0 * cos(a), by + r0 * sin(a), z0 + hz + dz0 + r0 * sin(a) * tilt_x, ang_deg) for a in angs]
            p_b = [_rot_pt(cx, cy, bx + r1 * cos(a), by + r1 * sin(a), z0 + hz + dz1 + r1 * sin(a) * tilt_x, ang_deg) for a in angs]
            surf.ribbon(p_a, p_b, 'amp_gold')
            surf.ribbon(p_b, p_a, 'amp_gold')

    cyl_h(0.0, 0.0, z0 + 0.35, 0.33, 0.48, 'drum_shell_red', 'drum_head')
    # 底鼓左右防滑支腿
    for sx in (-1, 1):
        surf.rod(_rot_pt(cx, cy, sx * 0.31, -0.12, z0 + 0.24, ang_deg),
                 _rot_pt(cx, cy, sx * 0.44, -0.22, z0, ang_deg), 0.011, 'chrome_metal', 6)
    # 军鼓 + 双通鼓 + 落地通鼓
    cyl_v(-0.46, 0.34, z0 + 0.58, z0 + 0.72, 0.19, 'chrome_metal', 'drum_head')
    surf.rod(_rot_pt(cx, cy, -0.46, 0.34, z0, ang_deg), _rot_pt(cx, cy, -0.46, 0.34, z0 + 0.58, ang_deg), 0.014, 'chrome_metal', 8)
    cyl_v(-0.20, 0.04, z0 + 0.70, z0 + 0.92, 0.155, 'drum_shell_red', 'drum_head')
    cyl_v(0.20, 0.04, z0 + 0.68, z0 + 0.92, 0.17, 'drum_shell_red', 'drum_head')
    cyl_v(0.55, 0.36, z0 + 0.24, z0 + 0.68, 0.225, 'drum_shell_red', 'drum_head')
    for dx, dy in ((-0.21, -0.08), (0.21, -0.08), (0.0, 0.21)):
        surf.rod(_rot_pt(cx, cy, 0.55 + dx, 0.36 + dy, z0, ang_deg),
                 _rot_pt(cx, cy, 0.55 + dx, 0.36 + dy, z0 + 0.46, ang_deg), 0.010, 'chrome_metal', 6)
    # Hi-Hat / Crash / Ride 三组真实拱面黄铜镲片
    add_cymbal(-0.74, 0.22, 1.06, 0.19, tilt_x=0.02)
    add_cymbal(-0.54, -0.18, 1.42, 0.26, tilt_x=-0.16)
    add_cymbal(0.70, -0.12, 1.34, 0.29, tilt_x=-0.14)


def add_electric_guitar(surf, cx, cy, z0, ang_deg, body_mat='guitar_red'):
    """单把真·流线双缺角实体电吉他（28 点经典 Stratocaster 葫芦轮廓 + 护板 + 拾音器 + 21品指板 + 6弦钮琴头 + 独立A字琴架）！"""
    # 1. 精致黑色钢管 A 字立式吉他琴架
    _local_box(surf, cx, cy, z0 + 0.02, -0.15, 0.0, 0.026, 0.36, 0.026, 'riveted_iron', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.02, 0.15, 0.0, 0.026, 0.36, 0.026, 'riveted_iron', ang_deg)
    for sx in (-0.15, 0.15):
        surf.rod(_rot_pt(cx, cy, sx, -0.14, z0 + 0.02, ang_deg), _rot_pt(cx, cy, sx * 0.72, 0.10, z0 + 0.42, ang_deg), 0.011, 'riveted_iron', 6)
        surf.rod(_rot_pt(cx, cy, sx, 0.16, z0 + 0.02, ang_deg), _rot_pt(cx, cy, sx * 0.72, 0.10, z0 + 0.42, ang_deg), 0.011, 'riveted_iron', 6)
        surf.rod(_rot_pt(cx, cy, sx, -0.14, z0 + 0.04, ang_deg), _rot_pt(cx, cy, sx, -0.14, z0 + 0.10, ang_deg), 0.012, 'riveted_iron', 6)

    # 2. 经典 Stratocaster 28 点流线双缺角葫芦轮廓（单位：米，局部 X 为宽，Z 为高，微后仰 11° 靠在琴架上！）
    contour = [
        (0.00, 0.00), (0.09, 0.01), (0.155, 0.055), (0.172, 0.13), (0.150, 0.21),
        (0.108, 0.265), (0.098, 0.315), (0.128, 0.365), (0.120, 0.405), (0.088, 0.390),
        (0.052, 0.355), (0.030, 0.375), (-0.030, 0.375), (-0.052, 0.365), (-0.082, 0.435),
        (-0.116, 0.455), (-0.132, 0.420), (-0.125, 0.350), (-0.102, 0.280), (-0.132, 0.215),
        (-0.168, 0.140), (-0.162, 0.060), (-0.095, 0.012),
    ]
    z_base = z0 + 0.065
    thick = 0.044
    tilt = 0.19  # 约 11° 自然微仰靠架

    def g_pt(gx, gz, gy_off):
        return _rot_pt(cx, cy, gx, gy_off + gz * tilt, z_base + gz, ang_deg)

    front_ring = [g_pt(x, z, -thick * 0.5) for x, z in contour]
    back_ring = [g_pt(x, z, thick * 0.5) for x, z in contour]
    # 侧边平滑厚度包带
    surf.ribbon(front_ring + [front_ring[0]], back_ring + [back_ring[0]], body_mat)
    # 前后实体面板（绕中心 (0, 0.19) 三角扇封盖）
    f_center = g_pt(0.0, 0.19, -thick * 0.5)
    b_center = g_pt(0.0, 0.19, thick * 0.5)
    n_c = len(contour)
    for i in range(n_c):
        ni = (i + 1) % n_c
        surf.quad(f_center, front_ring[i], front_ring[ni], f_center, body_mat)
        surf.quad(b_center, back_ring[ni], back_ring[i], b_center, body_mat)

    # 3. 珍珠白不对称经典护板 + 镀铬颤音琴桥 + 3 枚倾斜拾音器 + 3 颗旋钮
    pg_contour = [
        (0.01, 0.12), (0.115, 0.13), (0.13, 0.20), (0.095, 0.28), (0.055, 0.34),
        (-0.042, 0.345), (-0.088, 0.385), (-0.095, 0.32), (-0.065, 0.23), (-0.075, 0.14),
    ]
    pg_f = [g_pt(x, z, -thick * 0.5 - 0.005) for x, z in pg_contour]
    pg_c = g_pt(0.01, 0.23, -thick * 0.5 - 0.005)
    for i in range(len(pg_f)):
        surf.quad(pg_c, pg_f[i], pg_f[(i + 1) % len(pg_f)], pg_c, 'amp_piping')
    # 镀铬琴桥 + 3 枚单线圈拾音器 + 3 颗旋钮
    for pz, pw, pmat in ((0.145, 0.082, 'chrome_metal'), (0.205, 0.074, 'riveted_iron'),
                         (0.258, 0.074, 'riveted_iron'), (0.312, 0.074, 'riveted_iron')):
        surf.rod(g_pt(-pw * 0.5, pz, -thick * 0.5 - 0.012), g_pt(pw * 0.5, pz, -thick * 0.5 - 0.012), 0.011, pmat, 8)
    for kx, kz in ((0.082, 0.175), (0.096, 0.142), (0.068, 0.118)):
        surf.rod(g_pt(kx, kz, -thick * 0.5 - 0.005), g_pt(kx, kz, -thick * 0.5 - 0.022), 0.011, 'amp_piping', 10)

    # 4. 枫木琴颈 + 紫檀指板 + 细白品丝 + 经典弧形 6 弦钮琴头 + 金属琴弦
    for z0_n, z1_n, w0, w1, mat_n in ((0.35, 0.88, 0.056, 0.042, 'walnut'),):
        p_bl = g_pt(-w0 * 0.5, z0_n, -0.014)
        p_br = g_pt(w0 * 0.5, z0_n, -0.014)
        p_tl = g_pt(-w1 * 0.5, z1_n, -0.014)
        p_tr = g_pt(w1 * 0.5, z1_n, -0.014)
        surf.quad(p_bl, p_br, p_tr, p_tl, mat_n)
        surf.rod(g_pt(0.0, z0_n, 0.004), g_pt(0.0, z1_n, 0.004), 0.022, 'guitar_cream', 10)
        # 6 根高反光细琴弦
        for sx in steps(-0.016, 0.016, 5):
            surf.rod(g_pt(sx, 0.145, -thick * 0.5 - 0.018), g_pt(sx * 0.85, 0.90, -0.019), 0.0014, 'chrome_metal', 4)
    # 经典单侧 6 弦钮流线琴头
    surf.rod(g_pt(0.005, 0.88, -0.004), g_pt(0.022, 1.05, -0.004), 0.036, 'guitar_cream', 10)
    for k in range(6):
        tz = 0.90 + k * 0.024
        surf.rod(g_pt(-0.022, tz, -0.004), g_pt(-0.044, tz, -0.004), 0.007, 'chrome_metal', 6)


def add_wedge_monitor_and_cables(surf, cx, cy, z0, ang_deg=0.0):
    """真正的 45° 斜角楔形舞台监听音箱（五边形真实截面）+ 地面自然盘绕的黑色音频线缆！"""
    w = 0.58
    # 侧截面五边形（局部 y 前低后高，面向 -y 朝向展台倾斜 45°！）
    prof = [(-0.22, 0.0), (0.20, 0.0), (0.20, 0.34), (0.04, 0.34), (-0.22, 0.11)]
    l_pts = [_rot_pt(cx, cy, -w * 0.5, py, z0 + pz, ang_deg) for py, pz in prof]
    r_pts = [_rot_pt(cx, cy, w * 0.5, py, z0 + pz, ang_deg) for py, pz in prof]
    surf.ribbon(l_pts + [l_pts[0]], r_pts + [r_pts[0]], 'amp_tolex')
    # 左右端板
    lc = _rot_pt(cx, cy, -w * 0.5, 0.0, z0 + 0.15, ang_deg)
    rc = _rot_pt(cx, cy, w * 0.5, 0.0, z0 + 0.15, ang_deg)
    for i in range(len(prof)):
        ni = (i + 1) % len(prof)
        surf.quad(lc, l_pts[ni], l_pts[i], lc, 'amp_tolex')
        surf.quad(rc, r_pts[i], r_pts[ni], rc, 'amp_tolex')
    # 斜面凹陷深炭灰编织金属网罩（带隐约低音单元暗环细节，告别平滑塑料白板！）
    g0 = _rot_pt(cx, cy, -w * 0.44, -0.205, z0 + 0.125, ang_deg)
    g1 = _rot_pt(cx, cy, w * 0.44, -0.205, z0 + 0.125, ang_deg)
    g2 = _rot_pt(cx, cy, w * 0.44, 0.025, z0 + 0.335, ang_deg)
    g3 = _rot_pt(cx, cy, -w * 0.44, 0.025, z0 + 0.335, ang_deg)
    surf.quad(g0, g1, g2, g3, 'speaker_grille')
    # 地板自然蜿蜒盘绕的略粗黑色 XLR 音频线缆
    cable = [_rot_pt(cx, cy, 0.30 + 0.36 * cos(t * 2.4) + 0.25 * t, 0.05 + 0.42 * sin(t * 2.1), z0 + 0.012, ang_deg)
             for t in steps(0.0, 2.6, 18)]
    for i in range(len(cable) - 1):
        surf.rod(cable[i], cable[i + 1], 0.011, 'cable_rubber', 6)


def add_mixing_console(surf, cx, cy, z0, ang_deg=0.0):
    """高精度复古 16 通道斜坡模拟调音台 + 错落推子帽 + 3 排旋钮矩阵 + 暖背光 VU 表桥 + 监听音箱。"""
    # 钢架斜腿与经典胡桃木侧腮板
    for sx in (-0.86, 0.86):
        for sy in (-0.36, 0.36):
            _local_box(surf, cx, cy, z0 + 0.38, sx, sy, 0.05, 0.05, 0.76, 'riveted_iron', ang_deg)
        # 侧腮木板（前低后高楔形）
        p_side = [(-0.42, 0.76), (0.42, 0.76), (0.42, 1.12), (0.20, 1.12), (0.18, 0.98), (-0.42, 0.85)]
        s_in = [_rot_pt(cx, cy, sx - 0.03, py, z0 + pz, ang_deg) for py, pz in p_side]
        s_out = [_rot_pt(cx, cy, sx + 0.03, py, z0 + pz, ang_deg) for py, pz in p_side]
        surf.ribbon(s_in + [s_in[0]], s_out + [s_out[0]], 'walnut')
    # 黑色斜坡主操作面 + 表桥
    _local_box(surf, cx, cy, z0 + 0.83, 0.0, -0.08, 1.66, 0.62, 0.11, 'amp_tolex', ang_deg)
    _local_box(surf, cx, cy, z0 + 1.01, 0.0, 0.29, 1.66, 0.22, 0.22, 'amp_tolex', ang_deg)
    # 14 路高低错落推子帽 + 3 排旋钮 + 克制柔和的琥珀指针表（告别粗大白琴键！）
    rng = Random(209)
    for fx in steps(-0.70, 0.70, 13):
        _local_box(surf, cx, cy, z0 + 0.892, fx, -0.22, 0.008, 0.14, 0.006, 'riveted_iron', ang_deg)
        fader_y = -0.27 + rng.uniform(0.02, 0.10)
        _local_box(surf, cx, cy, z0 + 0.903, fx, fader_y, 0.020, 0.026, 0.016, 'amp_piping', ang_deg)
        for ky in (-0.06, 0.02, 0.10):
            p0 = _rot_pt(cx, cy, fx, ky, z0 + 0.885, ang_deg)
            p1 = _rot_pt(cx, cy, fx, ky, z0 + 0.912, ang_deg)
            surf.rod(p0, p1, 0.010, 'amp_gold' if ky > 0.05 else 'riveted_iron', 8)
        # 小巧精致温暖 VU 表（缩小尺寸、柔和暗琥珀光绝不死白！）
        _local_box(surf, cx, cy, z0 + 1.03, fx, 0.176, 0.050, 0.010, 0.036, 'amp_gold', ang_deg)
        _local_box(surf, cx, cy, z0 + 1.03, fx, 0.172, 0.038, 0.006, 0.022, 'neon_amber', ang_deg)
    # 左右斜置录音室近场监听音箱
    for sx in (-0.72, 0.72):
        _local_box(surf, cx, cy, z0 + 1.24, sx, 0.28, 0.24, 0.24, 0.34, 'amp_tolex', ang_deg)
        _local_box(surf, cx, cy, z0 + 1.19, sx, 0.155, 0.14, 0.014, 0.14, 'amp_piping', ang_deg)
        _local_box(surf, cx, cy, z0 + 1.32, sx, 0.155, 0.055, 0.014, 0.055, 'chrome_metal', ang_deg)


def add_stage_par_light(surf, pos, aim_pt):
    p = V(pos)
    d = (V(aim_pt) - p).normalized()
    back = p - d * 0.24
    front = p + d * 0.12
    surf.rod(back, front, 0.095, 'riveted_iron', 14)
    surf.rod(front - d * 0.02, front + d * 0.005, 0.078, 'par_bulb', 14)
    surf.rod(p + V((0, 0, 0.10)), p + V((0, 0, 0.32)), 0.014, 'riveted_iron', 6)


def add_industrial_pendant(surf, x, y, z_ceil, z_lamp):
    surf.rod((x, y, z_lamp + 0.18), (x, y, z_ceil), 0.014, 'riveted_iron', 8)
    surf.rod((x, y, z_lamp + 0.16), (x, y, z_lamp + 0.26), 0.08, 'riveted_iron', 16)
    surf.rod((x, y, z_lamp + 0.04), (x, y, z_lamp + 0.16), 0.28, 'riveted_iron', 20)
    surf.rod((x, y, z_lamp - 0.01), (x, y, z_lamp + 0.05), 0.09, 'par_bulb', 14)


def add_flight_case_plinth_sleeve(surf):
    """伦敦摇滚巡演航空箱（Tour Flight Case）实体定制展台——带精准唱盘嵌槽的完整黑哑顶面，前端隐藏旧洞石柜体后零露底、零穿模！"""
    # 外围尺寸与标准展台协调；左半唱盘区留 z=1.014 嵌槽精准承托 WalnutDeck(1.015..1.040)，右半与四边齐平 z=1.039 托住黄铜立架！
    hx, hy, h_top = 0.638, 0.378, 1.039
    # 4 只重型橡胶底脚垫（落地稳固）
    for fx in (-hx + 0.08, hx - 0.08):
        for fy in (-hy + 0.07, hy - 0.07):
            surf.box(fx, fy, 0.012, 0.095, 0.095, 0.024, 'cable_rubber')
    # 四面哑黑重型防刮面板 + 内部封底承载板（彻底封死无漏底）
    surf.box(0.0, -hy, h_top * 0.5, hx * 2.0, 0.024, h_top, 'amp_tolex')
    surf.box(0.0, hy, h_top * 0.5, hx * 2.0, 0.024, h_top, 'amp_tolex')
    surf.box(-hx, 0.0, h_top * 0.5, 0.024, hy * 2.0, h_top, 'amp_tolex')
    surf.box(hx, 0.0, h_top * 0.5, 0.024, hy * 2.0, h_top, 'amp_tolex')
    # 实体哑黑顶板与精准 WalnutDeck 嵌槽（[-0.555, 0.152] × [-0.277, 0.277] 沉至 z=1.014，外缘与右侧画架台面齐平 z=1.039）
    surf.box(0.0, 0.0, 1.003, hx * 2.0, hy * 2.0, 0.022, 'amp_tolex')
    surf.box(0.5 * (0.152 + hx), 0.0, 1.0265, hx - 0.152, hy * 2.0, 0.025, 'amp_tolex')
    surf.box(0.5 * (-hx - 0.555), 0.0, 1.0265, hx - 0.555, hy * 2.0, 0.025, 'amp_tolex')
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (-hy - 0.277), 1.0265, 0.152 + 0.555, hy - 0.277, 0.025, 'amp_tolex')
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (0.277 + hy), 1.0265, 0.152 + 0.555, hy - 0.277, 0.025, 'amp_tolex')
    # 12 条粗犷高光泽拉丝铝合金包边型材
    for sx in (-hx - 0.008, hx + 0.008):
        for sy in (-hy - 0.008, hy + 0.008):
            surf.box(sx, sy, h_top * 0.5, 0.042, 0.042, h_top + 0.004, 'flight_alu')
    for sz in (0.024, h_top - 0.018):
        surf.box(0.0, -hy - 0.008, sz, hx * 2.0 + 0.04, 0.042, 0.042, 'flight_alu')
        surf.box(0.0, hy + 0.008, sz, hx * 2.0 + 0.04, 0.042, 0.042, 'flight_alu')
        surf.box(-hx - 0.008, 0.0, sz, 0.042, hy * 2.0 + 0.04, 0.042, 'flight_alu')
        surf.box(hx + 0.008, 0.0, sz, 0.042, hy * 2.0 + 0.04, 0.042, 'flight_alu')
    # 八角经典防撞金属球形包角（高光镀铬，消除哑光塑料灰）
    for sx in (-hx - 0.016, hx + 0.016):
        for sy in (-hy - 0.016, hy + 0.016):
            for sz in (0.036, h_top - 0.026):
                surf.box(sx, sy, sz, 0.068, 0.068, 0.068, 'chrome_metal')
    # 正背面中腰金属铝饰条 + 2 枚经典镀铬蝴蝶锁扣 + 密集银色圆铆钉阵
    for sy_sign in (-1, 1):
        surf.box(0.0, sy_sign * (hy + 0.012), 0.72, hx * 2.0, 0.016, 0.036, 'flight_alu')
        for lx in (-0.34, 0.34):
            surf.box(lx, sy_sign * (hy + 0.018), 0.72, 0.11, 0.022, 0.12, 'chrome_metal')
            surf.box(lx, sy_sign * (hy + 0.026), 0.72, 0.045, 0.014, 0.055, 'riveted_iron')
        for rx in steps(-hx + 0.08, hx - 0.08, 7):
            for rz in (0.068, 0.968, 0.752, 0.688):
                surf.rod((rx, sy_sign * (hy + 0.012), rz), (rx, sy_sign * (hy + 0.026), rz), 0.013, 'chrome_metal', 8)
                surf.box(rx, sy_sign * (hy + 0.024), rz, 0.022, 0.012, 0.022, 'chrome_metal')
        surf.box(0.0, sy_sign * (hy + 0.016), 0.50, 0.26, 0.012, 0.082, 'amp_gold')
    for sx_sign in (-1, 1):
        surf.box(sx_sign * (hx + 0.016), 0.0, 0.58, 0.024, 0.18, 0.11, 'chrome_metal')
        surf.box(sx_sign * (hx + 0.024), 0.0, 0.58, 0.014, 0.13, 0.032, 'riveted_iron')


def _solid_disc_facing_neg_y(surf, x, y, z, radius, mat, segs=28):
    """实心朝向 -Y 室内相机的圆盘（补齐 Surface.rod 缺失端盖，确保黄金唱片完整发光可见！）。"""
    c = (x, y, z)
    pts = [(x + radius * cos(2 * pi * i / segs), y, z + radius * sin(2 * pi * i / segs)) for i in range(segs)]
    for i in range(segs):
        ni = (i + 1) % segs
        surf.quad(c, pts[ni], pts[i], c, mat)


def add_gold_record_plaque(surf, x, y_wall, zc):
    """伦敦录音室墙面镶框实心 12 寸黄金纪念唱片框（黑木框 + 暗丝绒背板 + 实心镜面金唱片 + 红盘标 + 铜铭牌）。"""
    w, h = 0.60, 0.76
    surf.box(x, y_wall - 0.025, zc, w, 0.045, h, 'riveted_iron')
    surf.quad((x + w * 0.44, y_wall - 0.052, zc - h * 0.44), (x - w * 0.44, y_wall - 0.052, zc - h * 0.44),
              (x - w * 0.44, y_wall - 0.052, zc + h * 0.44), (x + w * 0.44, y_wall - 0.052, zc + h * 0.44), 'matboard_velvet')
    # 实心 12 寸金属黄金唱片圆盘 + 同心微光盘纹环 + 深红中心盘标（彻底修复 rod 无端盖黑空框 bug！）
    _solid_disc_facing_neg_y(surf, x, y_wall - 0.064, zc + 0.08, 0.21, 'gold_record', 32)
    _solid_disc_facing_neg_y(surf, x, y_wall - 0.069, zc + 0.08, 0.13, 'amp_gold', 24)
    _solid_disc_facing_neg_y(surf, x, y_wall - 0.074, zc + 0.08, 0.068, 'drum_shell_red', 24)
    _solid_disc_facing_neg_y(surf, x, y_wall - 0.079, zc + 0.08, 0.012, 'matboard_velvet', 12)
    # 下方金色纪念铭牌
    surf.box(x, y_wall - 0.062, zc - 0.23, 0.26, 0.012, 0.08, 'amp_gold')


def add_acoustic_diffuser_panel(surf, x, y_wall, zc, w=1.15, h=2.45):
    """专业录音室实木高低错落声学扩散板（QRD Wood Diffuser Panel）。"""
    surf.box(x, y_wall - 0.03, zc, w + 0.08, 0.06, h + 0.08, 'riveted_iron')
    rng = Random(int(abs(x * 100 + zc * 37)))
    cols, rows = 7, 14
    cw, ch = w / cols, h / rows
    for i in range(cols):
        for j in range(rows):
            depth = rng.uniform(0.035, 0.135)
            bx = x - w * 0.5 + (i + 0.5) * cw
            bz = zc - h * 0.5 + (j + 0.5) * ch
            surf.box(bx, y_wall - 0.03 - depth * 0.5, bz, cw * 0.88, depth, ch * 0.88,
                     'wood_diffuser' if (i + j) % 3 != 0 else 'walnut')


def add_ming_rosewood_plinth_sleeve(surf):
    """北京四合院明式深紫檀雕花方几实体展台——完整深紫檀案面与内收托泥底框（彻底告别冷灰白石底座与米白洞石顶面露底！）。"""
    hx, hy, h_top = 0.638, 0.378, 1.039
    # 底层沉稳深紫檀内收托泥方座 + 四角暗铜护脚（彻底取代突兀冷灰白石基座！）
    surf.box(0.0, 0.0, 0.024, hx * 2.0 + 0.055, hy * 2.0 + 0.055, 0.048, 'rosewood_carved')
    for sx in (-hx - 0.012, hx + 0.012):
        for sy in (-hy - 0.012, hy + 0.012):
            surf.box(sx, sy, 0.034, 0.066, 0.066, 0.068, 'bronze_dark')
    # 四面紫檀大漆围板
    surf.box(0.0, -hy, h_top * 0.5, hx * 2.0, 0.024, h_top, 'rosewood_carved')
    surf.box(0.0, hy, h_top * 0.5, hx * 2.0, 0.024, h_top, 'rosewood_carved')
    surf.box(-hx, 0.0, h_top * 0.5, 0.024, hy * 2.0, h_top, 'rosewood_carved')
    surf.box(hx, 0.0, h_top * 0.5, 0.024, hy * 2.0, h_top, 'rosewood_carved')
    # 实体深紫檀大漆案面顶板 + 精准唱盘嵌槽（左半 z=1.014 承托 WalnutDeck，右半与四边齐平 z=1.039 托住黄铜画架！）
    surf.box(0.0, 0.0, 1.003, hx * 2.0, hy * 2.0, 0.022, 'rosewood_carved')
    surf.box(0.5 * (0.152 + hx), 0.0, 1.0265, hx - 0.152, hy * 2.0, 0.025, 'rosewood_carved')
    surf.box(0.5 * (-hx - 0.555), 0.0, 1.0265, hx - 0.555, hy * 2.0, 0.025, 'rosewood_carved')
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (-hy - 0.277), 1.0265, 0.152 + 0.555, hy - 0.277, 0.025, 'rosewood_carved')
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (0.277 + hy), 1.0265, 0.152 + 0.555, hy - 0.277, 0.025, 'rosewood_carved')
    # 明式四方浑圆立腿框柱与顶沿微挑案边
    for sx in (-hx - 0.012, hx + 0.012):
        for sy in (-hy - 0.012, hy + 0.012):
            surf.box(sx, sy, h_top * 0.5, 0.056, 0.056, h_top, 'rosewood_carved')
    surf.box(0.0, -hy - 0.022, h_top - 0.028, hx * 2.0 + 0.12, 0.055, 0.056, 'rosewood_carved')
    surf.box(0.0, hy + 0.022, h_top - 0.028, hx * 2.0 + 0.12, 0.055, 0.056, 'rosewood_carved')
    surf.box(-hx - 0.028, 0.0, h_top - 0.028, 0.065, hy * 2.0 + 0.10, 0.056, 'rosewood_carved')
    surf.box(hx + 0.028, 0.0, h_top - 0.028, 0.065, hy * 2.0 + 0.10, 0.056, 'rosewood_carved')
    # 正背面中式古典回纹雕花双框与暗铜拉手铜饰
    for sy_sign in (-1, 1):
        y_f = sy_sign * (hy + 0.016)
        surf.box(0.0, y_f, 0.84, hx * 1.80, 0.018, 0.032, 'cinnabar_lacquer')
        surf.box(0.0, y_f, 0.18, hx * 1.80, 0.018, 0.032, 'cinnabar_lacquer')
        for lx in (-0.42, 0.0, 0.42):
            surf.box(lx, y_f, 0.51, 0.026, 0.018, 0.64, 'cinnabar_lacquer')
        surf.box(0.0, sy_sign * (hy + 0.022), 0.72, 0.18, 0.010, 0.075, 'brass')
        for sx in (-hx + 0.03, hx - 0.03):
            for sz in (0.14, 0.90):
                surf.box(sx, sy_sign * (hy + 0.018), sz, 0.055, 0.012, 0.055, 'brass')


# ==============================================================================
# 北京深秋朱漆青砖四合院书阁精细古建与文人道具（第 2 轮精修）
# ==============================================================================
def add_chinese_column(surf, x, y, z0, z_top, radius=0.19):
    """传统朱漆圆木大柱 + 阶梯汉白玉石鼓镜柱础 + 柱头简化斗拱。"""
    # 方形青石台础 + 古典收分鼓镜石础
    surf.box(x, y, z0 + 0.05, radius * 2.6, radius * 2.6, 0.10, 'beijing_stone')
    surf.rod((x, y, z0 + 0.095), (x, y, z0 + 0.20), radius * 1.28, 'beijing_stone', 22)
    surf.rod((x, y, z0 + 0.195), (x, y, z0 + 0.27), radius * 1.12, 'beijing_stone', 22)
    # 竖向顺直朱漆大柱身
    surf.rod((x, y, z0 + 0.26), (x, y, z_top), radius, 'cinnabar_lacquer', 24)
    # 柱头坐斗与斗拱层
    surf.box(x, y, z_top + 0.07, radius * 2.5, radius * 2.5, 0.14, 'rosewood_carved')
    surf.box(x, y, z_top + 0.19, radius * 3.1, radius * 3.1, 0.12, 'cinnabar_lacquer')


def add_tiled_eave_roof(surf, x0, x1, y_eave, y_ridge, z_eave, z_ridge, pitch_spacing=0.20):
    """统一哑光老北京青灰半圆筒瓦屋面（真实密排筒瓦垄 + 统一哑光青灰圆瓦当 + 清水脊）。"""
    # 哑光老陶瓦底面与深紫檀望板底
    surf.quad((x0, y_eave, z_eave), (x1, y_eave, z_eave),
              (x1, y_ridge, z_ridge), (x0, y_ridge, z_ridge), 'glaze_tile_grey')
    surf.quad((x0, y_ridge, z_ridge - 0.14), (x1, y_ridge, z_ridge - 0.14),
              (x1, y_eave, z_eave - 0.14), (x0, y_eave, z_eave - 0.14), 'rosewood_carved')
    surf.quad((x0, y_eave, z_eave - 0.14), (x1, y_eave, z_eave - 0.14),
              (x1, y_eave, z_eave), (x0, y_eave, z_eave), 'rosewood_carved')
    # 密排真实半圆筒瓦垄 + 哑光青灰圆瓦当（彻底统一全院做法、绝无白纽扣！）
    n_ribs = max(6, int(abs(x1 - x0) / pitch_spacing))
    ey_dir = -1.0 if y_eave < y_ridge else 1.0
    for rx in steps(min(x0, x1) + 0.08, max(x0, x1) - 0.08, n_ribs):
        surf.rod((rx, y_eave, z_eave + 0.055), (rx, y_ridge, z_ridge + 0.055), 0.062, 'glaze_tile_grey', 10)
        surf.rod((rx, y_eave + ey_dir * 0.022, z_eave + 0.050), (rx, y_eave - ey_dir * 0.022, z_eave + 0.050), 0.066, 'tile_eave_cap', 10)
    # 传统老北京清水正脊与两端吻饰
    surf.box(0.5 * (x0 + x1), y_ridge, z_ridge + 0.16, abs(x1 - x0) + 0.12, 0.24, 0.26, 'glaze_tile_grey')
    for ex in (min(x0, x1) + 0.14, max(x0, x1) - 0.14):
        surf.box(ex, y_ridge, z_ridge + 0.36, 0.22, 0.24, 0.28, 'glaze_tile_grey')


def add_ice_crackle_window(surf, x_wall, y0, y1, z0, z1, normal_x=1.0, seed=355):
    """真正传统不规则中式「冰裂纹」雕花木格花窗 + 柔和温润暖黄桑皮纸（绝非现代 3×3 方格！）。"""
    yc, zc = 0.5 * (y0 + y1), 0.5 * (z0 + z1)
    w, h = abs(y1 - y0), z1 - z0
    # 外框紫檀大挺
    surf.box(x_wall, y0 + 0.045, zc, 0.11, 0.09, h, 'rosewood_carved')
    surf.box(x_wall, y1 - 0.045, zc, 0.11, 0.09, h, 'rosewood_carved')
    surf.box(x_wall, yc, z0 + 0.045, 0.11, w, 0.09, 'rosewood_carved')
    surf.box(x_wall, yc, z1 - 0.045, 0.11, w, 0.09, 'rosewood_carved')

    # 不规则古典冰裂纹节点网络（4×3 扰动格点 + 经典交错三角与五边形断裂木棂！）
    rng = Random(seed)
    ny, nz = 5, 4
    grid = []
    for j in range(nz + 1):
        row = []
        for i in range(ny + 1):
            ty, tz = i / ny, j / nz
            py = y0 + 0.06 + ty * (w - 0.12)
            pz = z0 + 0.06 + tz * (h - 0.12)
            if 0 < i < ny:
                py += rng.uniform(-0.14, 0.14) * (w / ny)
            if 0 < j < nz:
                pz += rng.uniform(-0.18, 0.18) * (h / nz)
            row.append((x_wall, py, pz))
        grid.append(row)

    for j in range(nz + 1):
        for i in range(ny + 1):
            if i < ny and 0 < j < nz:
                surf.rod(grid[j][i], grid[j][i + 1], 0.017, 'rosewood_carved', 6)
            if j < nz and 0 < i < ny:
                surf.rod(grid[j][i], grid[j + 1][i], 0.017, 'rosewood_carved', 6)
            if i < ny and j < nz:
                # 交错斜冰裂斜棂，形成典雅不规则多边形裂纹！
                if (i + j) % 2 == 0:
                    surf.rod(grid[j][i], grid[j + 1][i + 1], 0.015, 'rosewood_carved', 6)
                else:
                    surf.rod(grid[j + 1][i], grid[j][i + 1], 0.015, 'rosewood_carved', 6)
    # 温润泛暖黄桑皮窗纸（绝不惨白）
    xp = x_wall - normal_x * 0.022
    if normal_x > 0:
        surf.quad((xp, y0 + 0.05, z0 + 0.05), (xp, y1 - 0.05, z0 + 0.05),
                  (xp, y1 - 0.05, z1 - 0.05), (xp, y0 + 0.05, z1 - 0.05), 'xuan_window')
    else:
        surf.quad((xp, y1 - 0.05, z0 + 0.05), (xp, y0 + 0.05, z0 + 0.05),
                  (xp, y0 + 0.05, z1 - 0.05), (xp, y1 - 0.05, z1 - 0.05), 'xuan_window')


def add_north_lattice_window(surf, xc, y_wall, z0, z1, w=1.65):
    """北正房精细直棂步步锦紫檀木格花窗（彻底消灭惨白大板窗！）。"""
    zc = 0.5 * (z0 + z1)
    h = z1 - z0
    x0, x1 = xc - w * 0.5, xc + w * 0.5
    surf.box(x0, y_wall, zc, 0.09, 0.10, h, 'rosewood_carved')
    surf.box(x1, y_wall, zc, 0.09, 0.10, h, 'rosewood_carved')
    surf.box(xc, y_wall, z0, w, 0.10, 0.09, 'rosewood_carved')
    surf.box(xc, y_wall, z1, w, 0.10, 0.09, 'rosewood_carved')
    # 精细 7 根竖棂 + 5 根横棂形成传统密格木窗
    for vx in steps(x0 + 0.14, x1 - 0.14, 6):
        surf.box(vx, y_wall, zc, 0.028, 0.055, h - 0.08, 'rosewood_carved')
    for vz in steps(z0 + 0.18, z1 - 0.18, 4):
        surf.box(xc, y_wall, vz, w - 0.08, 0.055, 0.028, 'rosewood_carved')
    surf.quad((x0 + 0.04, y_wall + 0.02, z0 + 0.04), (x1 - 0.04, y_wall + 0.02, z0 + 0.04),
              (x1 - 0.04, y_wall + 0.02, z1 - 0.04), (x0 + 0.04, y_wall + 0.02, z1 - 0.04), 'xuan_window')


def add_chinese_double_door(surf, xc, y_wall, z_base, w=2.50, h=3.20):
    """传统老北京四合院朱漆双扇大门（门框、门槛、木板拼缝、4 枚鎏金门簪、一对古铜铺首衔环与门钉）。"""
    # 紫檀大门框与高门槛
    surf.box(xc - w * 0.5 - 0.08, y_wall - 0.08, z_base + h * 0.5, 0.16, 0.24, h, 'rosewood_carved')
    surf.box(xc + w * 0.5 + 0.08, y_wall - 0.08, z_base + h * 0.5, 0.16, 0.24, h, 'rosewood_carved')
    surf.box(xc, y_wall - 0.08, z_base + h + 0.10, w + 0.36, 0.26, 0.20, 'rosewood_carved')
    surf.box(xc, y_wall - 0.08, z_base + 0.10, w + 0.16, 0.22, 0.20, 'rosewood_carved')
    # 4 枚传统方头门簪
    for zx in (-0.88, -0.32, 0.32, 0.88):
        surf.box(xc + zx, y_wall - 0.24, z_base + h + 0.10, 0.15, 0.16, 0.15, 'cinnabar_lacquer')
        surf.box(xc + zx, y_wall - 0.325, z_base + h + 0.10, 0.10, 0.02, 0.10, 'brass')
    # 左右双扇朱漆门板 + 门缝压条 + 横向腰线框
    surf.box(xc, y_wall - 0.04, z_base + h * 0.5, w, 0.10, h, 'cinnabar_lacquer')
    surf.box(xc, y_wall - 0.10, z_base + h * 0.5, 0.045, 0.03, h, 'rosewood_carved')
    for hz in (z_base + 0.85, z_base + 2.35):
        surf.box(xc, y_wall - 0.095, hz, w - 0.06, 0.025, 0.06, 'rosewood_carved')
    # 一对古铜兽面铺首 + 垂环 + 鎏金门钉阵列
    for sx in (-0.36, 0.36):
        surf.rod((xc + sx, y_wall - 0.09, z_base + 1.52), (xc + sx, y_wall - 0.12, z_base + 1.52), 0.11, 'bronze_dark', 14)
        surf.rod((xc + sx, y_wall - 0.12, z_base + 1.42), (xc + sx, y_wall - 0.145, z_base + 1.42), 0.08, 'brass', 14)
    for row_z in (z_base + 1.90, z_base + 2.12, z_base + 2.60, z_base + 2.82):
        for dx in (-0.95, -0.62, -0.28, 0.28, 0.62, 0.95):
            surf.rod((xc + dx, y_wall - 0.09, row_z), (xc + dx, y_wall - 0.115, row_z), 0.020, 'brass', 8)


def add_poetry_folding_screen(surf, x_start, y_start, z0, panel_w=0.68, panel_h=2.25, base_ang_deg=-18.0):
    """立体大折角（±26°）四扇花梨木镂空裙板宣纸银杏水墨大屏风（100% 映射 Nano Banana 大师古画！）。"""
    cur_x, cur_y = x_start, y_start
    z_foot = z0 + 0.12
    for idx in range(4):
        ang = base_ang_deg + (26.0 if idx % 2 == 0 else -26.0)
        a = radians(ang)
        dx, dy = cos(a) * panel_w, sin(a) * panel_w
        nx, ny = -sin(a), cos(a)
        # 雕花紫檀外框 + 下部中式镂空裙板框格
        _local_box(surf, cur_x, cur_y, z0 + panel_h * 0.5, 0.028, 0.0, 0.056, 0.054, panel_h, 'rosewood_carved', ang)
        _local_box(surf, cur_x, cur_y, z0 + panel_h * 0.5, panel_w - 0.028, 0.0, 0.056, 0.054, panel_h, 'rosewood_carved', ang)
        _local_box(surf, cur_x, cur_y, z0 + panel_h - 0.032, panel_w * 0.5, 0.0, panel_w, 0.054, 0.064, 'rosewood_carved', ang)
        _local_box(surf, cur_x, cur_y, z_foot + 0.03, panel_w * 0.5, 0.0, panel_w, 0.052, 0.06, 'rosewood_carved', ang)
        _local_box(surf, cur_x, cur_y, z_foot + 0.30, panel_w * 0.5, 0.0, panel_w, 0.052, 0.06, 'rosewood_carved', ang)
        # 裙板镂空小木棂
        for sk in (0.24, 0.50, 0.76):
            _local_box(surf, cur_x, cur_y, z_foot + 0.165, panel_w * sk, 0.0, 0.03, 0.038, 0.24, 'rosewood_carved', ang)
        # 四联拼接整幅大师级宋元古宣纸金秋银杏长卷（正面 -ny 与背面双贴）
        u0, u1 = idx * 0.25, (idx + 1) * 0.25
        p_bl = (cur_x + dx * 0.07, cur_y + dy * 0.07, z_foot + 0.33)
        p_br = (cur_x + dx * 0.93, cur_y + dy * 0.93, z_foot + 0.33)
        p_tl = (cur_x + dx * 0.07, cur_y + dy * 0.07, z0 + panel_h - 0.065)
        p_tr = (cur_x + dx * 0.93, cur_y + dy * 0.93, z0 + panel_h - 0.065)
        off = 0.012
        f0 = [(p_bl[0] - nx * off, p_bl[1] - ny * off, p_bl[2]), (p_br[0] - nx * off, p_br[1] - ny * off, p_br[2])]
        f1 = [(p_tl[0] - nx * off, p_tl[1] - ny * off, p_tl[2]), (p_tr[0] - nx * off, p_tr[1] - ny * off, p_tr[2])]
        surf.ribbon(f0, f1, 'xuan_paper_poetry', lambda k, side, ua=u0, ub=u1: ((ua, ub)[k], (0.02, 0.98)[side]))
        b0 = [(p_br[0] + nx * off, p_br[1] + ny * off, p_br[2]), (p_bl[0] + nx * off, p_bl[1] + ny * off, p_bl[2])]
        b1 = [(p_tr[0] + nx * off, p_tr[1] + ny * off, p_tr[2]), (p_tl[0] + nx * off, p_tl[1] + ny * off, p_tl[2])]
        surf.ribbon(b0, b1, 'xuan_paper_poetry', lambda k, side, ua=u0, ub=u1: ((ub, ua)[k], (0.02, 0.98)[side]))
        # 黄铜包角与合页
        for hz in (z0 + 0.42, z0 + 1.25, z0 + 1.98):
            if idx > 0:
                surf.box(cur_x, cur_y, hz, 0.042, 0.065, 0.09, 'brass')
        cur_x += dx
        cur_y += dy


def _add_lathed_vase(surf, base_pt, height, style='meiping', mat='celadon_vase', segs=24):
    """真正流畅曲线旋转车削（Lathe）宋代青瓷名器（梅瓶 / 玉壶春瓶 / 宣德炉，彻底消灭乐高直角积木圆柱！）。"""
    bx, by, bz = base_pt
    if style == 'meiping':
        # 经典宋代汝窑天青梅瓶曲线（足圈 → 修长微撇腰 → 丰圆溜肩 → 短细束颈 → 小撇口）
        prof = [
            (0.18, 0.00), (0.20, 0.03), (0.22, 0.16), (0.27, 0.38),
            (0.32, 0.58), (0.33, 0.72), (0.27, 0.84), (0.16, 0.91),
            (0.11, 0.95), (0.145, 1.00), (0.09, 0.99),
        ]
    elif style == 'yuhuchun':
        # 经典玉壶春瓶优雅 S 曲线
        prof = [
            (0.20, 0.00), (0.23, 0.05), (0.33, 0.22), (0.34, 0.38),
            (0.25, 0.56), (0.15, 0.72), (0.13, 0.84), (0.22, 0.96),
            (0.25, 1.00), (0.19, 0.99),
        ]
    else:
        # 经典宣德三足圆腹香炉
        prof = [
            (0.26, 0.00), (0.38, 0.16), (0.48, 0.42), (0.45, 0.68),
            (0.36, 0.84), (0.41, 0.94), (0.38, 1.00), (0.30, 0.96),
        ]
    angs = steps(0, 2 * pi, segs)
    rings = [[(bx + r * height * cos(a), by + r * height * sin(a), bz + t * height) for a in angs] for r, t in prof]
    for i in range(len(rings) - 1):
        surf.ribbon(rings[i], rings[i + 1], mat)


def add_scholar_bookcase(surf, cx, cy, z0, ang_deg=0.0):
    """真正通透纤细的明式高低错落多宝博古架（不对称错层 + 拐子角牙 + 旋转曲线汝窑青瓷，彻底告别宜家九宫格！）。"""
    # 外框纤细紫檀立柱（无死板实木背板，通透可隐约透见身后冰裂纹窗暖光！）
    W, D, H = 1.92, 0.36, 2.28
    hw, hd = W * 0.5, D * 0.5
    for sx in (-hw, hw):
        for sy in (-hd, hd):
            _local_box(surf, cx, cy, z0 + H * 0.5, sx, sy, 0.036, 0.036, H, 'rosewood_carved', ang_deg)
    # 顶底框架与纤细束腰矮柜底座（仅 0.48m 高）
    _local_box(surf, cx, cy, z0 + 0.04, 0.0, 0.0, W + 0.04, D + 0.04, 0.05, 'rosewood_carved', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.48, 0.0, 0.0, W + 0.04, D + 0.04, 0.036, 'rosewood_carved', ang_deg)
    _local_box(surf, cx, cy, z0 + H, 0.0, 0.0, W + 0.08, D + 0.06, 0.042, 'rosewood_carved', ang_deg)
    # 底部双门明式矮柜 + 古铜圆面拉手
    _local_box(surf, cx, cy, z0 + 0.26, 0.0, 0.0, W - 0.06, D - 0.04, 0.40, 'rosewood_carved', ang_deg)
    for hx in (-0.09, 0.09):
        _local_box(surf, cx, cy, z0 + 0.28, hx, -hd + 0.012, 0.038, 0.018, 0.072, 'brass', ang_deg)
    # 不对称高低错落多宝隔板（黄金比例分割，拒绝均等九宫格！）
    # 竖隔板
    for lx, z_lo, z_hi in ((-0.36, 0.48, 1.56), (0.34, 0.48, 1.24), (0.12, 1.24, H), (-0.42, 1.56, H)):
        _local_box(surf, cx, cy, z0 + 0.5 * (z_lo + z_hi), lx, 0.0, 0.028, D - 0.02, z_hi - z_lo, 'rosewood_carved', ang_deg)
    # 错落横搁板
    for lz, xa, xb in ((1.06, -hw, -0.36), (1.56, -hw, 0.12), (0.88, -0.36, 0.34), (1.24, -0.36, hw), (1.76, 0.12, hw)):
        _local_box(surf, cx, cy, z0 + lz, 0.5 * (xa + xb), 0.0, xb - xa, D - 0.02, 0.028, 'rosewood_carved', ang_deg)
    # 纤细优雅明式角牙装饰（Top & Left/Right brackets）
    for ax, az in ((-hw + 0.07, H - 0.07), (hw - 0.07, H - 0.07), (-0.36 + 0.07, 1.56 - 0.07), (0.12 + 0.07, 1.76 - 0.07)):
        _local_box(surf, cx, cy, z0 + az, ax, -hd + 0.02, 0.11, 0.024, 0.024, 'rosewood_carved', ang_deg)
        _local_box(surf, cx, cy, z0 + az - 0.04, ax - 0.04, -hd + 0.02, 0.024, 0.024, 0.09, 'rosewood_carved', ang_deg)
    # 陈设：3 件真旋转车削曲线宋瓷名器（梅瓶/玉壶春/宣德炉）+ 错落堆叠/斜立蓝皮古籍函套
    _add_lathed_vase(surf, _rot_pt(cx, cy, -0.02, 0.0, z0 + 0.895, ang_deg), 0.30, 'meiping', 'celadon_vase')
    _add_lathed_vase(surf, _rot_pt(cx, cy, 0.56, 0.0, z0 + 1.255, ang_deg), 0.34, 'yuhuchun', 'celadon_vase')
    _add_lathed_vase(surf, _rot_pt(cx, cy, -0.66, 0.0, z0 + 1.575, ang_deg), 0.19, 'censer', 'bronze_dark')
    _add_lathed_vase(surf, _rot_pt(cx, cy, 0.58, 0.0, z0 + 0.50, ang_deg), 0.38, 'meiping', 'celadon_vase')
    rng = Random(371)
    # 左下横叠古籍 + 左上立排线装书 + 右上微斜古籍
    for k in range(4):
        _local_box(surf, cx, cy, z0 + 0.52 + k * 0.042, -0.68, 0.0, 0.32, 0.22, 0.038,
                   'book_indigo' if k != 2 else 'book_ochre', ang_deg + (k - 1.5) * 4)
    for gx in steps(-0.82, -0.46, 5):
        bh = rng.uniform(0.24, 0.32)
        _local_box(surf, cx, cy, z0 + 1.075 + bh * 0.5, gx, 0.0, 0.046, 0.20, bh,
                   'book_indigo' if rng.random() < 0.65 else 'book_ochre', ang_deg)
    for gx in steps(0.24, 0.72, 6):
        bh = rng.uniform(0.22, 0.29)
        _local_box(surf, cx, cy, z0 + 1.775 + bh * 0.5, gx, 0.0, 0.046, 0.20, bh,
                   'book_indigo' if rng.random() < 0.62 else 'book_ochre', ang_deg)


def add_scholar_desk(surf, cx, cy, z0, ang_deg=0.0):
    """明式翘头紫檀文人书案（摊开宣纸画卷、铜镇纸、蓝皮古籍、流畅旋转曲面汝窑梅瓶与玉壶春茶具）。"""
    _local_box(surf, cx, cy, z0 + 0.80, 0.0, 0.0, 1.95, 0.66, 0.055, 'rosewood_carved', ang_deg)
    for sx in (-0.98, 0.98):
        _local_box(surf, cx, cy, z0 + 0.85, sx, 0.0, 0.055, 0.66, 0.08, 'rosewood_carved', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.72, 0.0, 0.0, 1.76, 0.54, 0.09, 'rosewood_carved', ang_deg)
    for sx in (-0.82, 0.82):
        for sy in (-0.23, 0.23):
            _local_box(surf, cx, cy, z0 + 0.40, sx, sy, 0.065, 0.065, 0.80, 'rosewood_carved', ang_deg)
        _local_box(surf, cx, cy, z0 + 0.22, sx, 0.0, 0.045, 0.44, 0.045, 'rosewood_carved', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.834, 0.0, -0.02, 0.72, 0.38, 0.006, 'xuan_window', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.844, -0.32, -0.02, 0.032, 0.28, 0.016, 'brass', ang_deg)
    for k, bm in enumerate(('book_indigo', 'book_indigo', 'book_ochre')):
        _local_box(surf, cx, cy, z0 + 0.85 + k * 0.042, -0.64, 0.04, 0.28, 0.20, 0.038, bm, ang_deg + k * 5)
    # 真旋转车削曲面宋瓷梅瓶与古铜香炉（彻底消灭圆柱乐高积木！）
    _add_lathed_vase(surf, _rot_pt(cx, cy, 0.66, 0.06, z0 + 0.825, ang_deg), 0.38, 'meiping', 'celadon_vase')
    _add_lathed_vase(surf, _rot_pt(cx, cy, 0.32, -0.10, z0 + 0.825, ang_deg), 0.14, 'censer', 'bronze_dark')


def add_palace_lantern(surf, x, y, z_beam, z_center):
    """传统雕花六角翘檐宫灯笼（六角翘檐顶盖 + 镂空紫檀架 + 温润柔黄灯罩 + 朱红长流苏）。"""
    surf.rod((x, y, z_center + 0.30), (x, y, z_beam), 0.012, 'brass', 8)
    # 顶部六角宝顶 + 六条优雅翘檐飞角脊！
    surf.rod((x, y, z_center + 0.22), (x, y, z_center + 0.32), 0.14, 'rosewood_carved', 6)
    surf.rod((x, y, z_center + 0.18), (x, y, z_center + 0.24), 0.24, 'rosewood_carved', 6)
    surf.rod((x, y, z_center - 0.24), (x, y, z_center - 0.18), 0.22, 'rosewood_carved', 6)
    surf.rod((x, y, z_center - 0.19), (x, y, z_center + 0.19), 0.165, 'lantern_silk', 6)
    for k in range(6):
        a = radians(k * 60.0)
        ca, sa = cos(a), sin(a)
        # 竖向六棱柱与六角向上飞翘檐角
        surf.rod((x + 0.175 * ca, y + 0.175 * sa, z_center - 0.22),
                 (x + 0.175 * ca, y + 0.175 * sa, z_center + 0.22), 0.015, 'rosewood_carved', 6)
        surf.rod((x + 0.14 * ca, y + 0.14 * sa, z_center + 0.24),
                 (x + 0.29 * ca, y + 0.29 * sa, z_center + 0.30), 0.014, 'brass', 6)
        surf.rod((x + 0.16 * ca, y + 0.16 * sa, z_center - 0.21),
                 (x + 0.25 * ca, y + 0.25 * sa, z_center - 0.26), 0.013, 'brass', 6)
    # 朱红长穗与黄铜穗节
    surf.rod((x, y, z_center - 0.30), (x, y, z_center - 0.22), 0.032, 'brass', 8)
    surf.rod((x, y, z_center - 0.56), (x, y, z_center - 0.30), 0.022, 'lantern_tassel', 8)


def place_ancient_ginkgo_tree(parent, name, location, dimensions, leaf_mat, seed=309, rot_z=0.0):
    """沧桑粗壮北京老银杏古树（底部粗老主干 + 双树冠叠加丰茂金黄扇形叶冠，绝不再像纤细幼苗！）。"""
    wood, leaves = nt._Batch(), nt._Batch()
    rng = Random(seed)
    nt._maple(wood, leaves, rng)
    # 叠加第二组错角枝叶让树冠更丰茂自然
    rng2 = Random(seed + 17)
    w2, l2 = nt._Batch(), nt._Batch()
    nt._maple(w2, l2, rng2)
    ca, sa = cos(radians(125)), sin(radians(125))
    for p in w2.points:
        wood.points.append(V((p.x * ca - p.y * sa, p.x * sa + p.y * ca, p.z * 0.94)))
    wood.faces.extend([tuple(idx + len(wood.points) - len(w2.points) for idx in f) for f in w2.faces])
    wood.uv.extend(w2.uv)
    off_l = len(leaves.points)
    for p in l2.points:
        leaves.points.append(V((p.x * ca - p.y * sa, p.x * sa + p.y * ca, p.z * 0.94)))
    leaves.faces.extend([tuple(idx + off_l for idx in f) for f in l2.faces])
    leaves.uv.extend(l2.uv)

    coords = np.asarray(wood.points + leaves.points)
    sx = dimensions[0] / max(0.01, np.ptp(coords[:, 0]))
    sz = dimensions[1] / max(0.01, coords[:, 2].max())
    scale = V((sx, sx * 0.92, sz))
    for batch in (wood, leaves):
        batch.points = [p * scale for p in batch.points]
    # 额外在底部构筑连续顺滑收分的老银杏主干与分叉根盘（告别圆柱骤变细枝的台阶接缝！）
    trunk_surf = Surface(name + '_OldTrunk', {'bark': nt._bark(True)})
    trunk_surf.rod((0.0, 0.0, -0.10), (0.03, 0.01, 0.85), 0.25, 'bark', 14)
    trunk_surf.rod((0.03, 0.01, 0.78), (0.05, 0.02, 1.55), 0.21, 'bark', 14)
    trunk_surf.rod((0.05, 0.02, 1.48), (0.07, -0.02, 2.25), 0.165, 'bark', 12)
    trunk_surf.rod((0.07, -0.02, 2.15), (0.09, -0.03, 2.85), 0.125, 'bark', 10)
    trunk_surf.rod((0.06, 0.0, 2.10), (-0.52, 0.34, 3.35), 0.105, 'bark', 10)
    trunk_surf.rod((0.06, 0.0, 2.20), (0.58, -0.22, 3.55), 0.105, 'bark', 10)

    root = empty(name, location, parent)
    root.rotation_euler.z = radians(rot_z)
    trunk_surf.finish(root)
    wood.finish(name + '_Branches', root, nt._bark(True), True)
    leaves.finish(name + '_GinkgoCanopy', root, leaf_mat)
    return root


def place_taihu_stone_group(parent, name, location, stone_mat, seed=41, scale=1.0):
    """多孔叠石组合太湖赏石（三石环拱留出「漏透」自然孔洞，青灰哑光绝非焦炭黑块！）。"""
    root = empty(name, location, parent)
    nt._stone(root, name + '_Base', stone_mat, (0.0, 0.0, 0.22 * scale), (0.95 * scale, 0.65 * scale, 0.45 * scale), seed, 1200, roundness=0.52)
    nt._stone(root, name + '_PillarL', stone_mat, (-0.34 * scale, 0.04 * scale, 0.72 * scale), (0.44 * scale, 0.42 * scale, 0.86 * scale), seed + 3, 1200, roundness=0.48)
    nt._stone(root, name + '_PillarR', stone_mat, (0.30 * scale, -0.05 * scale, 0.62 * scale), (0.42 * scale, 0.38 * scale, 0.74 * scale), seed + 7, 1200, roundness=0.50)
    nt._stone(root, name + '_Cap', stone_mat, (0.02 * scale, 0.02 * scale, 1.15 * scale), (0.98 * scale, 0.56 * scale, 0.44 * scale), seed + 11, 1400, roundness=0.46)
    return root


def add_clustered_ginkgo_leaves(surf, clusters, z_ground, seed=388):
    """沿柱脚、墙根、石阶与太湖石旁自然成簇聚拢的金黄银杏落叶群（高密自然堆散，告别均匀玉米碴！）。"""
    rng = Random(seed)
    idx = 0
    for cx, cy, rad, count in clusters:
        for _ in range(count):
            a = rng.uniform(0, 2 * pi)
            r = (rng.random() ** 1.45) * rad
            lx = cx + cos(a) * r
            ly = cy + sin(a) * r
            ang = rng.uniform(0, 2 * pi)
            sz = rng.uniform(0.042, 0.095)
            ca, sa = cos(ang), sin(ang)
            z = z_ground + 0.002 + (idx % 7) * 0.0008
            # 扇形四点轮廓模拟真实落叶形态
            p0 = (lx, ly, z)
            p1 = (lx + sz * (0.85 * ca - 0.55 * sa), ly + sz * (0.85 * sa + 0.55 * ca), z + 0.002)
            p2 = (lx + sz * (0.98 * ca), ly + sz * (0.98 * sa), z + 0.001)
            p3 = (lx + sz * (0.85 * ca + 0.55 * sa), ly + sz * (0.85 * sa - 0.55 * ca), z + 0.002)
            surf.quad(p0, p1, p2, p3, 'ginkgo_leaf_gold' if rng.random() < 0.70 else 'ginkgo_leaf_amber')
            idx += 1


# ==============================================================================
# 通用实心圆盘封盖工具（补齐 Surface.rod 无端盖，严防鼓皮/钟面/音管/车轮空筒！）
# ==============================================================================
def _cap_z(surf, cx, cy, z, radius, mat, up=True, segs=20):
    c = (cx, cy, z)
    pts = [(cx + radius * cos(2 * pi * i / segs), cy + radius * sin(2 * pi * i / segs), z) for i in range(segs)]
    for i in range(segs):
        ni = (i + 1) % segs
        if up:
            surf.quad(c, pts[i], pts[ni], c, mat)
        else:
            surf.quad(c, pts[ni], pts[i], c, mat)


def _cap_x(surf, x, cy, cz, radius, mat, pos_x=True, segs=20):
    c = (x, cy, cz)
    pts = [(x, cy + radius * cos(2 * pi * i / segs), cz + radius * sin(2 * pi * i / segs)) for i in range(segs)]
    for i in range(segs):
        ni = (i + 1) % segs
        if pos_x:
            surf.quad(c, pts[i], pts[ni], c, mat)
        else:
            surf.quad(c, pts[ni], pts[i], c, mat)


# ==============================================================================
# 01《春·日光》台东复古木造慢车月台 & 阳光花棚精细构件与中高模道具
# ==============================================================================
def add_vintage_trunk_plinth(surf):
    """台东复古 1930s 木制旅行行李箱实体展台——顶板严格预留 WalnutDeck 嵌槽(z=1.014)与画架托面(z=1.039)，正面贴高清复古台东车票与邮戳贴纸！"""
    hx, hy, h_top = 0.638, 0.378, 1.039
    # 4 只稳固深木防潮脚垫（箱体抬离地坪 0.055m，让环境漫射光自然渗入箱底，形成柔和自然阴影绝无死黑硬方框！）
    for fx in (-hx + 0.08, hx - 0.08):
        for fy in (-hy + 0.07, hy - 0.07):
            surf.box(fx, fy, 0.028, 0.09, 0.09, 0.056, 'guitar_mahogany')
    # 四面温润台湾桧木箱壁 + 实体顶板与精准 WalnutDeck 嵌槽
    surf.box(0.0, -hy, 0.056 + (h_top - 0.056) * 0.5, hx * 2.0, 0.024, h_top - 0.056, 'hinoki_wood')
    surf.box(0.0, hy, 0.056 + (h_top - 0.056) * 0.5, hx * 2.0, 0.024, h_top - 0.056, 'hinoki_wood')
    surf.box(-hx, 0.0, 0.056 + (h_top - 0.056) * 0.5, 0.024, hy * 2.0, h_top - 0.056, 'hinoki_wood')
    surf.box(hx, 0.0, 0.056 + (h_top - 0.056) * 0.5, 0.024, hy * 2.0, h_top - 0.056, 'hinoki_wood')
    surf.box(0.0, 0.0, 1.003, hx * 2.0, hy * 2.0, 0.022, 'hinoki_wood')
    surf.box(0.5 * (0.152 + hx), 0.0, 1.0265, hx - 0.152, hy * 2.0, 0.025, 'hinoki_wood')
    surf.box(0.5 * (-hx - 0.555), 0.0, 1.0265, hx - 0.555, hy * 2.0, 0.025, 'hinoki_wood')
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (-hy - 0.277), 1.0265, 0.152 + 0.555, hy - 0.277, 0.025, 'hinoki_wood')
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (0.277 + hy), 1.0265, 0.152 + 0.555, hy - 0.277, 0.025, 'hinoki_wood')
    # 焦糖做旧真皮护棱包边 + 经典横竖防撞实木肋条
    for sx in (-hx - 0.008, hx + 0.008):
        for sy in (-hy - 0.008, hy + 0.008):
            surf.box(sx, sy, 0.056 + (h_top - 0.056) * 0.5, 0.044, 0.044, h_top - 0.056, 'leather_caramel')
    for sz in (0.068, 0.42, 0.78, h_top - 0.020):
        surf.box(0.0, -hy - 0.010, sz, hx * 2.0 + 0.04, 0.030, 0.040, 'leather_caramel')
        surf.box(0.0, hy + 0.010, sz, hx * 2.0 + 0.04, 0.030, 0.040, 'leather_caramel')
        surf.box(-hx - 0.010, 0.0, sz, 0.030, hy * 2.0 + 0.04, 0.040, 'leather_caramel')
        surf.box(hx + 0.010, 0.0, sz, 0.030, hy * 2.0 + 0.04, 0.040, 'leather_caramel')
    # 正背面 2 条竖向皮革束带 + 3 枚黄铜复古箱锁搭扣 + 八角黄铜护角 + 真实高精台东复古车票/邮戳贴纸！
    for sy_s in (-1, 1):
        yf = sy_s * (hy + 0.014)
        for bx in (-0.36, 0.36):
            surf.box(bx, yf, 0.535, 0.056, 0.016, h_top - 0.09, 'leather_caramel')
            surf.box(bx, sy_s * (hy + 0.023), 0.78, 0.072, 0.018, 0.078, 'brass')
            surf.box(bx, sy_s * (hy + 0.023), 0.42, 0.066, 0.014, 0.046, 'brass')
        surf.box(0.0, sy_s * (hy + 0.022), 0.78, 0.11, 0.020, 0.125, 'brass')
        surf.box(0.0, sy_s * (hy + 0.032), 0.78, 0.032, 0.008, 0.044, 'wrought_iron')
        # 3 张高清台东慢车车票与复古邮戳贴纸（精确映射 trunk_stickers 图集，绝非纯色塑料块！）
        ys = sy_s * (hy + 0.0155)
        stickers = [
            (-0.14, 0.58, 0.15, 0.21, 0.015, 0.320),
            (0.16, 0.25, 0.15, 0.21, 0.345, 0.655),
            (-0.49, 0.25, 0.13, 0.19, 0.680, 0.985),
        ]
        for sx_p, sz_p, sw, sh, ua, ub in stickers:
            x_l, x_r = sx_p - sw * 0.5, sx_p + sw * 0.5
            z_b, z_t = sz_p - sh * 0.5, sz_p + sh * 0.5
            if sy_s < 0:
                surf.ribbon([(x_l, ys, z_b), (x_r, ys, z_b)], [(x_l, ys, z_t), (x_r, ys, z_t)],
                            'trunk_stickers', lambda k, side, a=ua, b=ub: ((a, b)[k], (0.04, 0.96)[side]))
            else:
                surf.ribbon([(x_r, ys, z_b), (x_l, ys, z_b)], [(x_r, ys, z_t), (x_l, ys, z_t)],
                            'trunk_stickers', lambda k, side, a=ua, b=ub: ((a, b)[k], (0.04, 0.96)[side]))
    for sx in (-hx - 0.014, hx + 0.014):
        for sy in (-hy - 0.014, hy + 0.014):
            for sz in (0.058, h_top - 0.028):
                surf.box(sx, sy, sz, 0.064, 0.064, 0.064, 'brass')
    for sx_s in (-1, 1):
        surf.box(sx_s * (hx + 0.020), 0.0, 0.60, 0.024, 0.22, 0.045, 'leather_caramel')
        for hy_b in (-0.11, 0.11):
            surf.box(sx_s * (hx + 0.018), hy_b, 0.60, 0.032, 0.042, 0.064, 'brass')


def add_hinoki_truss(surf, y, x0, x1, z_eave, z_ridge):
    """台东复古木造老站原色台湾桧木人字屋架（下弦梁 + 双斜梁 + 中柱 + 斜腹杆 + 熟铁拉结夹板）。"""
    xm = 0.5 * (x0 + x1)
    span = x1 - x0
    surf.box(xm, y, z_eave, span, 0.16, 0.20, 'hinoki_wood')
    surf.rod((x0, y, z_eave + 0.02), (xm, y, z_ridge), 0.10, 'hinoki_wood', 6)
    surf.rod((x1, y, z_eave + 0.02), (xm, y, z_ridge), 0.10, 'hinoki_wood', 6)
    # 中央真木垂柱 + 熟铁箍件
    surf.box(xm, y, 0.5 * (z_eave + z_ridge), 0.14, 0.14, z_ridge - z_eave, 'hinoki_wood')
    surf.box(xm, y, z_eave + 0.08, 0.20, 0.18, 0.16, 'wrought_iron')
    surf.box(xm, y, z_ridge - 0.10, 0.22, 0.18, 0.14, 'wrought_iron')
    # 左右人字斜撑
    for sx in (-1, 1):
        qx = xm + sx * span * 0.24
        qz = z_eave + (z_ridge - z_eave) * 0.52
        surf.rod((xm, y, z_eave + 0.12), (qx, y, qz), 0.062, 'hinoki_wood', 6)
        surf.rod((qx, y, z_eave), (qx, y, qz), 0.055, 'hinoki_wood', 6)
        # 节点小铁拉板
        surf.box(x0 if sx < 0 else x1, y, z_eave, 0.22, 0.19, 0.22, 'wrought_iron')


def add_station_clock(surf, x, y, z_beam, z_center):
    """台铁复古双面熟铁挂钟（显式实心奶油白表盘封盖 + 12 刻度点 + 立体时分指针，零空洞穿帮！）。"""
    r = 0.30
    # 顶部熟铁双吊杆与精致铁艺装饰涡卷横臂
    surf.rod((x, y - 0.12, z_center + r), (x, y - 0.12, z_beam), 0.016, 'wrought_iron', 8)
    surf.rod((x, y + 0.12, z_center + r), (x, y + 0.12, z_beam), 0.016, 'wrought_iron', 8)
    surf.box(x, y, z_center + r + 0.08, 0.06, 0.42, 0.04, 'wrought_iron')
    # 厚重熟铁/黄铜双面钟壳
    surf.rod((x, y - 0.085, z_center), (x, y + 0.085, z_center), r + 0.025, 'wrought_iron', 28)
    surf.rod((x, y - 0.095, z_center), (x, y - 0.075, z_center), r + 0.010, 'brass', 28)
    surf.rod((x, y + 0.075, z_center), (x, y + 0.095, z_center), r + 0.010, 'brass', 28)
    # 显式实心前后双表盘（面向 -Y 和 +Y）
    c_f = (x, y - 0.090, z_center)
    c_b = (x, y + 0.090, z_center)
    segs = 28
    pts_f = [(x + (r - 0.01) * cos(2 * pi * i / segs), y - 0.090, z_center + (r - 0.01) * sin(2 * pi * i / segs)) for i in range(segs)]
    pts_b = [(x + (r - 0.01) * cos(2 * pi * i / segs), y + 0.090, z_center + (r - 0.01) * sin(2 * pi * i / segs)) for i in range(segs)]
    for i in range(segs):
        ni = (i + 1) % segs
        surf.quad(c_f, pts_f[ni], pts_f[i], c_f, 'clock_face')
        surf.quad(c_b, pts_b[i], pts_b[ni], c_b, 'clock_face')
    # 前后 12 刻度点 + 立体时针(10点)分针(10分)与中心轴帽
    for sy_face in (-0.098, 0.098):
        for k in range(12):
            ang = radians(k * 30.0)
            tr = r - 0.048
            sz = 0.018 if k % 3 == 0 else 0.011
            surf.box(x + tr * sin(ang), y + sy_face, z_center + tr * cos(ang), sz, 0.010, sz * 1.4, 'wrought_iron')
        # 时针（指向约 10:08 台东晨光时刻）
        surf.rod((x, y + sy_face, z_center), (x - 0.13, y + sy_face, z_center + 0.08), 0.010, 'wrought_iron', 6)
        # 分针
        surf.rod((x, y + sy_face, z_center), (x + 0.14, y + sy_face, z_center + 0.16), 0.007, 'wrought_iron', 6)
        surf.box(x, y + sy_face, z_center, 0.028, 0.016, 0.028, 'brass')


def add_platform_bench(surf, cx, cy, z0, ang_deg=0.0):
    """台东木造老站复古弧面台湾桧木候车长椅（熟铁弯腿 + 弧面木条座板与靠背）。"""
    length = 2.05
    for lx in (-0.86, 0.0, 0.86):
        # 前后熟铁椅腿 + 横梁 + 弧形扶手
        _local_box(surf, cx, cy, z0 + 0.22, lx, -0.22, 0.045, 0.045, 0.44, 'wrought_iron', ang_deg)
        _local_box(surf, cx, cy, z0 + 0.42, lx, 0.20, 0.045, 0.048, 0.84, 'wrought_iron', ang_deg)
        _local_box(surf, cx, cy, z0 + 0.42, lx, -0.01, 0.040, 0.48, 0.042, 'wrought_iron', ang_deg)
        _local_box(surf, cx, cy, z0 + 0.16, lx, -0.01, 0.032, 0.42, 0.032, 'wrought_iron', ang_deg)
        if abs(lx) > 0.5:
            surf.rod(_rot_pt(cx, cy, lx, -0.22, z0 + 0.44, ang_deg),
                     _rot_pt(cx, cy, lx, -0.22, z0 + 0.62, ang_deg), 0.018, 'wrought_iron', 8)
            surf.rod(_rot_pt(cx, cy, lx, -0.22, z0 + 0.62, ang_deg),
                     _rot_pt(cx, cy, lx, 0.20, z0 + 0.66, ang_deg), 0.020, 'hinoki_wood', 8)
    # 5 根座面台湾桧木条板 + 4 根靠背木条板
    for i, sy in enumerate(steps(-0.22, 0.14, 4)):
        dz = 0.012 * sin(i / 4.0 * pi)
        _local_box(surf, cx, cy, z0 + 0.445 + dz, 0.0, sy, length, 0.072, 0.028, 'hinoki_wood', ang_deg)
    for j, sz in enumerate(steps(0.56, 0.86, 3)):
        _local_box(surf, cx, cy, z0 + sz, 0.0, 0.19 + j * 0.014, length, 0.028, 0.074, 'hinoki_wood', ang_deg)


def add_acoustic_guitar_and_luggage(surf, cx, cy, z0, ang_deg=0.0):
    """民谣原声木吉他（24 点流线 8 字琴身 + 水滴护板 + 实心音孔环 + 6 弦钮）+ 复古带锁扣皮箱叠堆 + 黄铜护笼提灯（彻底零穿插！）。"""
    # 1. 下层焦糖棕复古大皮箱 + 8 角黄铜包角 + 皮带扣锁 + 弧形提手
    _local_box(surf, cx, cy, z0 + 0.13, -0.24, 0.04, 0.68, 0.44, 0.26, 'leather_caramel', ang_deg)
    for sx in (-0.22, 0.22):
        _local_box(surf, cx, cy, z0 + 0.13, -0.24 + sx, 0.04, 0.040, 0.458, 0.272, 'guitar_mahogany', ang_deg)
        _local_box(surf, cx, cy, z0 + 0.15, -0.24 + sx, -0.192, 0.056, 0.018, 0.065, 'brass', ang_deg)
    for sx_c in (-0.33, 0.33):
        for sy_c in (-0.21, 0.21):
            for sz_c in (0.025, 0.235):
                _local_box(surf, cx, cy, z0 + sz_c, -0.24 + sx_c, 0.04 + sy_c, 0.048, 0.048, 0.048, 'brass', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.13, -0.24, -0.205, 0.18, 0.028, 0.040, 'leather_caramel', ang_deg)
    # 上层错角橄榄绿复古小皮箱 + 铜扣与包角
    _local_box(surf, cx, cy, z0 + 0.35, -0.28, 0.06, 0.50, 0.34, 0.18, 'leather_olive', ang_deg + 14.0)
    for sx in (-0.15, 0.15):
        _local_box(surf, cx, cy, z0 + 0.35, -0.28 + sx * 0.96, 0.06 + sx * 0.24, 0.036, 0.355, 0.192, 'leather_caramel', ang_deg + 14.0)
        _local_box(surf, cx, cy, z0 + 0.36, -0.28 + sx * 0.96, -0.115 + sx * 0.24, 0.048, 0.016, 0.052, 'brass', ang_deg + 14.0)
    # 2. 老式铁道黄铜护笼提灯（宽底座 + 4 根黄铜竖向防撞笼丝 + 磨砂暖芯 + 顶帽与提环，彻底告别纯白圆柱！）
    lx_l, ly_l, lz_l = _rot_pt(cx, cy, -0.36, -0.02, z0 + 0.44, ang_deg)
    surf.rod((lx_l, ly_l, lz_l), (lx_l, ly_l, lz_l + 0.055), 0.088, 'brass', 16)
    _cap_z(surf, lx_l, ly_l, lz_l + 0.055, 0.088, 'brass', up=True, segs=16)
    surf.rod((lx_l, ly_l, lz_l + 0.055), (lx_l, ly_l, lz_l + 0.21), 0.046, 'warm_bulb', 12)
    surf.rod((lx_l, ly_l, lz_l + 0.21), (lx_l, ly_l, lz_l + 0.265), 0.084, 'brass', 16)
    surf.rod((lx_l, ly_l, lz_l + 0.265), (lx_l, ly_l, lz_l + 0.30), 0.045, 'brass', 14)
    _cap_z(surf, lx_l, ly_l, lz_l + 0.30, 0.045, 'brass', up=True, segs=14)
    for k in range(4):
        a = k * (pi * 0.5) + 0.4
        surf.rod((lx_l + 0.072 * cos(a), ly_l + 0.072 * sin(a), lz_l + 0.05),
                 (lx_l + 0.072 * cos(a), ly_l + 0.072 * sin(a), lz_l + 0.22), 0.006, 'wrought_iron', 6)
    # 顶部圆弧铁丝提环
    surf.rod((lx_l - 0.05, ly_l, lz_l + 0.26), (lx_l - 0.07, ly_l, lz_l + 0.35), 0.006, 'wrought_iron', 6)
    surf.rod((lx_l + 0.05, ly_l, lz_l + 0.26), (lx_l + 0.07, ly_l, lz_l + 0.35), 0.006, 'wrought_iron', 6)
    surf.rod((lx_l - 0.07, ly_l, lz_l + 0.35), (lx_l + 0.07, ly_l, lz_l + 0.35), 0.006, 'wrought_iron', 6)

    # 3. 完整独立斜倚的 24 点真实民谣原声木吉他（正面音孔/护板/琴码/6弦朝向月台与相机，彻底告别背对镜头像光板！）
    contour = [
        (0.00, 0.00), (0.10, 0.012), (0.175, 0.065), (0.198, 0.155), (0.180, 0.245),
        (0.128, 0.305), (0.118, 0.345), (0.145, 0.405), (0.142, 0.465), (0.096, 0.510),
        (0.034, 0.525), (-0.034, 0.525), (-0.096, 0.510), (-0.142, 0.465), (-0.145, 0.405),
        (-0.118, 0.345), (-0.128, 0.305), (-0.180, 0.245), (-0.198, 0.155), (-0.175, 0.065),
        (-0.10, 0.012),
    ]
    gx0, gy0, gz0 = 0.56, -0.02, z0 + 0.02
    thick, tilt = 0.105, 0.20

    def ag_pt(px, pz, py_off):
        return _rot_pt(cx, cy, gx0 + px, gy0 + py_off + pz * tilt, gz0 + pz, ang_deg + 168.0)

    # 独立简易黑铁立架稳托吉他
    surf.rod(ag_pt(-0.12, 0.0, 0.06), ag_pt(-0.12, 0.0, -0.10), 0.010, 'wrought_iron', 6)
    surf.rod(ag_pt(0.12, 0.0, 0.06), ag_pt(0.12, 0.0, -0.10), 0.010, 'wrought_iron', 6)
    surf.rod(ag_pt(0.0, 0.0, 0.16), ag_pt(0.0, 0.42, 0.06), 0.010, 'wrought_iron', 6)

    f_ring = [ag_pt(x, z, -thick * 0.5) for x, z in contour]
    b_ring = [ag_pt(x, z, thick * 0.5) for x, z in contour]
    surf.ribbon(f_ring + [f_ring[0]], b_ring + [b_ring[0]], 'guitar_mahogany')
    fc, bc = ag_pt(0.0, 0.24, -thick * 0.5), ag_pt(0.0, 0.24, thick * 0.5)
    for i in range(len(contour)):
        ni = (i + 1) % len(contour)
        surf.quad(fc, f_ring[i], f_ring[ni], fc, 'guitar_spruce')
        surf.quad(bc, b_ring[ni], b_ring[i], bc, 'guitar_mahogany')
    # 音孔装饰外环 + 实心暗音孔圆盘 + 经典水滴龟甲护板 + 琴码
    hc = ag_pt(0.0, 0.355, -thick * 0.5 - 0.004)
    h_pts_out = [ag_pt(0.062 * cos(2 * pi * i / 20), 0.355 + 0.062 * sin(2 * pi * i / 20), -thick * 0.5 - 0.003) for i in range(20)]
    h_pts_in = [ag_pt(0.048 * cos(2 * pi * i / 20), 0.355 + 0.048 * sin(2 * pi * i / 20), -thick * 0.5 - 0.005) for i in range(20)]
    for i in range(20):
        ni = (i + 1) % 20
        surf.quad(hc, h_pts_out[i], h_pts_out[ni], hc, 'train_cream')
        surf.quad(hc, h_pts_in[i], h_pts_in[ni], hc, 'wrought_iron')
    surf.quad(ag_pt(0.045, 0.33, -thick * 0.5 - 0.004), ag_pt(0.115, 0.29, -thick * 0.5 - 0.004),
              ag_pt(0.125, 0.20, -thick * 0.5 - 0.004), ag_pt(0.055, 0.24, -thick * 0.5 - 0.004), 'guitar_mahogany')
    surf.rod(ag_pt(-0.072, 0.165, -thick * 0.5 - 0.008), ag_pt(0.072, 0.165, -thick * 0.5 - 0.008), 0.012, 'guitar_mahogany', 8)
    # 琴颈、指板、6 根琴弦与双侧 3+3 镀铬弦钮琴头
    surf.quad(ag_pt(-0.028, 0.42, -thick * 0.5 - 0.007), ag_pt(0.028, 0.42, -thick * 0.5 - 0.007),
              ag_pt(0.022, 0.94, -thick * 0.5 - 0.007), ag_pt(-0.022, 0.94, -thick * 0.5 - 0.007), 'guitar_mahogany')
    surf.rod(ag_pt(0.0, 0.50, -0.025), ag_pt(0.0, 0.95, -0.025), 0.024, 'hinoki_wood', 8)
    surf.rod(ag_pt(0.0, 0.94, -0.028), ag_pt(0.0, 1.11, -0.036), 0.038, 'guitar_mahogany', 8)
    for k_t in range(3):
        tz = 0.98 + k_t * 0.040
        for sx_t in (-1, 1):
            surf.rod(ag_pt(sx_t * 0.026, tz, -0.032), ag_pt(sx_t * 0.058, tz, -0.032), 0.007, 'brass', 6)
    for sx_s in steps(-0.016, 0.016, 5):
        surf.rod(ag_pt(sx_s, 0.165, -thick * 0.5 - 0.014), ag_pt(sx_s * 0.78, 0.95, -thick * 0.5 - 0.014), 0.0015, 'brass', 4)


def add_taiwan_blue_train(surf, glass_surf, x_near, y0, y1, z_rail):
    """台铁经典「蓝皮普快」蓝白复古慢车车厢（全长车身、显眼转向架与压轨实心钢轮、车门接缝与扶手、对坐深绿卡座座椅与车顶白色拉环！）。"""
    car_w = 2.72
    xc = x_near + car_w * 0.5
    x_far = x_near + car_w
    z_floor = z_rail + 0.82
    z_sill = z_floor + 0.82
    z_win_top = z_sill + 0.94
    z_eave = z_win_top + 0.34
    z_roof = z_eave + 0.34
    # 1. 车底深铁底盘、前后清晰可见的转向架纵梁与弹簧 + 4 组实心钢轮压在双轨顶面 z_rail！
    surf.box(xc, 0.5 * (y0 + y1), z_floor - 0.10, car_w - 0.16, y1 - y0 - 0.15, 0.20, 'wrought_iron')
    # 车底储气缸与悬架横梁增加真实机械层次
    for cy_u in (y0 + 5.2, y0 + 7.2):
        surf.rod((x_near + 0.35, cy_u - 0.65, z_floor - 0.26), (x_near + 0.35, cy_u + 0.65, z_floor - 0.26), 0.16, 'wrought_iron', 12)
    for by in (y0 + 2.1, y1 - 2.4):
        surf.box(x_near + 0.24, by, z_rail + 0.44, 0.18, 2.45, 0.28, 'wrought_iron')
        surf.box(x_far - 0.24, by, z_rail + 0.44, 0.18, 2.45, 0.28, 'wrought_iron')
        surf.box(xc, by, z_rail + 0.44, car_w - 0.45, 0.65, 0.26, 'wrought_iron')
        for wy in (by - 0.85, by + 0.85):
            surf.rod((x_near + 0.42, wy, z_rail + 0.40), (x_far - 0.42, wy, z_rail + 0.40), 0.08, 'wrought_iron', 10)
            for wx in (x_near + 0.56, x_far - 0.56):
                surf.rod((wx - 0.06, wy, z_rail + 0.40), (wx + 0.06, wy, z_rail + 0.40), 0.40, 'rail_steel', 20)
                _cap_x(surf, wx - 0.062, wy, z_rail + 0.40, 0.40, 'rail_steel', pos_x=False, segs=20)
                _cap_x(surf, wx + 0.062, wy, z_rail + 0.40, 0.40, 'rail_steel', pos_x=True, segs=20)
    # 前端（y0 处）车钩、防撞缓冲器与复古车端小窗/铁梯，从月台前景清晰可见！
    surf.box(xc, y0 - 0.28, z_floor - 0.08, 0.28, 0.52, 0.22, 'wrought_iron')
    for bx_buf in (x_near + 0.58, x_far - 0.58):
        surf.rod((bx_buf, y0, z_floor - 0.06), (bx_buf, y0 - 0.32, z_floor - 0.06), 0.10, 'wrought_iron', 12)
        surf.box(bx_buf, y0 - 0.34, z_floor - 0.06, 0.24, 0.05, 0.24, 'rail_steel')

    # 2. 近月台侧与远侧蓝白双色车厢壁 + 复古温暖内饰（浅奶油内壁 + 双排对坐深绿卡座 + 车顶双排白吊环！）
    surf.box(x_near + 0.04, 0.5 * (y0 + y1), 0.5 * (z_floor + z_sill - 0.24), 0.08, y1 - y0, (z_sill - 0.24) - z_floor, 'train_blue')
    surf.box(x_near + 0.036, 0.5 * (y0 + y1), z_sill - 0.12, 0.088, y1 - y0 + 0.02, 0.24, 'train_cream')
    surf.box(x_near + 0.036, 0.5 * (y0 + y1), z_floor + 0.08, 0.088, y1 - y0 + 0.02, 0.05, 'train_cream')
    surf.box(x_near + 0.04, 0.5 * (y0 + y1), 0.5 * (z_win_top + z_eave), 0.08, y1 - y0, z_eave - z_win_top, 'train_blue')
    # 远侧车厢实墙 + 浅奶油内饰墙板 + 前后端壁 + 木地板
    surf.box(x_far - 0.04, 0.5 * (y0 + y1), 0.5 * (z_floor + z_eave), 0.08, y1 - y0, z_eave - z_floor, 'train_blue')
    surf.box(x_far - 0.11, 0.5 * (y0 + y1), 0.5 * (z_floor + z_eave), 0.04, y1 - y0 - 0.2, z_eave - z_floor - 0.1, 'train_interior_wall')
    surf.box(xc, y0 + 0.06, 0.5 * (z_floor + z_eave), car_w, 0.12, z_eave - z_floor, 'train_blue')
    surf.box(xc, y1 - 0.06, 0.5 * (z_floor + z_eave), car_w, 0.12, z_eave - z_floor, 'train_blue')
    surf.box(xc, 0.5 * (y0 + y1), z_floor + 0.02, car_w - 0.16, y1 - y0 - 0.24, 0.04, 'hinoki_wood')
    # 车厢顶部暖灯带 + 两根拉手横杆 + 密集复古白色手拉吊环 + 对坐深绿皮卡座！
    for hx_bar in (x_near + 0.85, x_far - 0.85):
        surf.rod((hx_bar, y0 + 1.5, z_eave - 0.22), (hx_bar, y1 - 1.5, z_eave - 0.22), 0.015, 'rail_steel', 8)
        for hy_ring in steps(y0 + 1.9, y1 - 1.9, 10):
            surf.rod((hx_bar, hy_ring, z_eave - 0.36), (hx_bar, hy_ring, z_eave - 0.22), 0.008, 'train_cream', 6)
            surf.rod((hx_bar, hy_ring - 0.01, z_eave - 0.40), (hx_bar, hy_ring + 0.01, z_eave - 0.40), 0.055, 'train_cream', 10)
    for ly in steps(y0 + 1.8, y1 - 1.8, 5):
        surf.box(xc, ly, z_eave - 0.04, 0.36, 0.22, 0.06, 'warm_bulb')
    for sy in steps(y0 + 2.0, y1 - 1.6, 6):
        # 靠远窗与靠近窗对坐深绿皮卡座座椅（透过车窗一眼清晰！）
        for sx_seat in (x_far - 0.52, x_near + 0.56):
            surf.box(sx_seat, sy, z_floor + 0.42, 0.72, 0.52, 0.12, 'train_seat_green')
            surf.box(sx_seat, sy + 0.22, z_floor + 0.82, 0.72, 0.10, 0.76, 'train_seat_green')
            surf.box(sx_seat, sy + 0.22, z_floor + 1.22, 0.74, 0.08, 0.06, 'train_cream')

    # 近月台端凹入式复古车门（y0+0.32 .. y0+1.40）+ 车门双扇接缝、车门玻璃小窗、登车双阶铁踏板与两侧黄铜扶手！
    door_a, door_b = y0 + 0.32, y0 + 1.38
    surf.box(x_near + 0.04, 0.5 * (y0 + door_a), 0.5 * (z_sill + z_win_top), 0.08, door_a - y0, z_win_top - z_sill, 'train_blue')
    # 车门双扇凹框 + 门上双窄玻璃窗 + 门缝压条
    surf.box(x_near + 0.10, 0.5 * (door_a + door_b), 0.5 * (z_floor + z_eave), 0.06, door_b - door_a, z_eave - z_floor, 'train_blue')
    surf.box(x_near + 0.06, 0.5 * (door_a + door_b), 0.5 * (z_floor + z_eave), 0.03, 0.025, z_eave - z_floor, 'wrought_iron')
    for d_mid in (door_a + 0.28, door_b - 0.28):
        surf.box(x_near + 0.06, d_mid, z_sill + 0.46, 0.05, 0.36, 0.68, 'train_cream')
        glass_surf.quad((x_near + 0.04, d_mid - 0.15, z_sill + 0.14), (x_near + 0.04, d_mid + 0.15, z_sill + 0.14),
                        (x_near + 0.04, d_mid + 0.15, z_sill + 0.78), (x_near + 0.04, d_mid - 0.15, z_sill + 0.78), 'platform_glass')
    for hy_d in (door_a - 0.06, door_b + 0.06):
        surf.rod((x_near - 0.05, hy_d, z_floor + 0.10), (x_near - 0.05, hy_d, z_win_top - 0.05), 0.018, 'brass', 8)
    surf.box(x_near - 0.06, 0.5 * (door_a + door_b), z_floor - 0.16, 0.26, 1.08, 0.045, 'wrought_iron')
    surf.box(x_near - 0.10, 0.5 * (door_a + door_b), z_floor - 0.34, 0.24, 1.08, 0.045, 'wrought_iron')

    # 5 扇高精推拉铝框单通道玻璃车窗（带中横推拉铝条、拉手锁扣与窗侧复古车号铭牌！）
    win_spans = []
    wy_cur = door_b + 0.48
    win_len, pillar_len = 1.62, 0.48
    for _ in range(5):
        if wy_cur + win_len > y1 - 0.55:
            break
        win_spans.append((wy_cur, wy_cur + win_len))
        wy_cur += win_len + pillar_len
    last_y = door_b
    for idx_w, (wa, wb) in enumerate(win_spans):
        pw = wa - last_y
        if pw > 0.05:
            surf.box(x_near + 0.04, 0.5 * (last_y + wa), 0.5 * (z_sill + z_win_top), 0.08, pw, z_win_top - z_sill, 'train_blue')
        wm = 0.5 * (wa + wb)
        # 立体铝框 + 上下推拉滑槽 + 中横双锁扣
        surf.box(x_near + 0.015, wm, z_sill + 0.025, 0.075, wb - wa + 0.04, 0.05, 'train_cream')
        surf.box(x_near + 0.015, wm, z_win_top - 0.025, 0.075, wb - wa + 0.04, 0.05, 'train_cream')
        surf.box(x_near + 0.015, wa + 0.025, 0.5 * (z_sill + z_win_top), 0.075, 0.05, z_win_top - z_sill, 'train_cream')
        surf.box(x_near + 0.015, wb - 0.025, 0.5 * (z_sill + z_win_top), 0.075, 0.05, z_win_top - z_sill, 'train_cream')
        # 上下推拉分界铝横条与两枚锁扣
        z_bar = z_sill + (z_win_top - z_sill) * 0.56
        surf.box(x_near + 0.01, wm, z_bar, 0.05, wb - wa - 0.04, 0.036, 'train_cream')
        for dx_l in (-0.32, 0.32):
            surf.box(x_near - 0.008, wm + dx_l, z_bar, 0.025, 0.06, 0.055, 'brass')
        glass_surf.quad((x_near + 0.02, wa + 0.04, z_sill + 0.04), (x_near + 0.02, wb - 0.04, z_sill + 0.04),
                        (x_near + 0.02, wb - 0.04, z_win_top - 0.04), (x_near + 0.02, wa + 0.04, z_win_top - 0.04), 'platform_glass')
        last_y = wb
    if y1 - last_y > 0.05:
        surf.box(x_near + 0.04, 0.5 * (last_y + y1), 0.5 * (z_sill + z_win_top), 0.08, y1 - last_y, z_win_top - z_sill, 'train_blue')
    # 车身奶油白经典编号牌（门旁与车中）
    surf.box(x_near - 0.006, door_b + 0.24, z_sill - 0.42, 0.018, 0.34, 0.14, 'brass')

    # 3. 经典圆弧拱顶银灰老式车顶 + 6 个流线双阶弧顶通风帽（彻底告别粗多边形圆柱！）
    n_r = 12
    arc_x = [xc - (car_w * 0.5 + 0.05) * cos(pi * i / n_r) for i in range(n_r + 1)]
    arc_z = [z_eave + (z_roof - z_eave) * sin(pi * i / n_r) for i in range(n_r + 1)]
    r_front = [(arc_x[i], y0, arc_z[i]) for i in range(n_r + 1)]
    r_back = [(arc_x[i], y1, arc_z[i]) for i in range(n_r + 1)]
    surf.ribbon(r_front, r_back, 'train_roof_grey')
    for y_end, rev in ((y0, False), (y1, True)):
        c_roof = (xc, y_end, z_eave)
        for i in range(n_r):
            p0 = (arc_x[i], y_end, arc_z[i])
            p1 = (arc_x[i + 1], y_end, arc_z[i + 1])
            surf.quad(c_roof, p1 if rev else p0, p0 if rev else p1, c_roof, 'train_roof_grey')
    for vy in steps(y0 + 1.5, y1 - 1.5, 5):
        surf.rod((xc, vy, z_roof - 0.02), (xc, vy, z_roof + 0.08), 0.12, 'train_roof_grey', 18)
        surf.rod((xc, vy, z_roof + 0.07), (xc, vy, z_roof + 0.14), 0.20, 'train_roof_grey', 18)
        surf.rod((xc, vy, z_roof + 0.13), (xc, vy, z_roof + 0.17), 0.15, 'train_roof_grey', 18)
        _cap_z(surf, xc, vy, z_roof + 0.17, 0.15, 'train_roof_grey', up=True, segs=18)


def place_spring_blossom_tree(parent, name, location, dimensions, leaf_mat, seed=109, rot_z=0.0, with_planter=True):
    """台东早春丰茂樱花与红竹叶乔木（粗壮收分老树干 + 双树冠密花 + 底部复古红砖圆形树池花坛，绝不插死地！）。"""
    wood, leaves = nt._Batch(), nt._Batch()
    nt._cherry(wood, leaves, Random(seed))
    w2, l2 = nt._Batch(), nt._Batch()
    nt._cherry(w2, l2, Random(seed + 23))
    ca, sa = cos(radians(145)), sin(radians(145))
    off_w = len(wood.points)
    for p in w2.points:
        wood.points.append(V((p.x * ca - p.y * sa, p.x * sa + p.y * ca, p.z * 0.92)))
    wood.faces.extend([tuple(idx + off_w for idx in f) for f in w2.faces])
    wood.uv.extend(w2.uv)
    off_l = len(leaves.points)
    for p in l2.points:
        leaves.points.append(V((p.x * ca - p.y * sa, p.x * sa + p.y * ca, p.z * 0.92)))
    leaves.faces.extend([tuple(idx + off_l for idx in f) for f in l2.faces])
    leaves.uv.extend(l2.uv)
    coords = np.asarray(wood.points + leaves.points)
    sx = dimensions[0] / max(0.01, np.ptp(coords[:, 0]))
    sz = dimensions[1] / max(0.01, coords[:, 2].max())
    sc = V((sx, sx * 0.90, sz))
    for batch in (wood, leaves):
        batch.points = [p * sc for p in batch.points]
    # 底部连续收分粗壮樱树老干（告别瘦黑细枝插地！）
    trunk_surf = Surface(name + '_OldTrunk', {'bark': nt._bark(False)})
    trunk_surf.rod((0.0, 0.0, -0.05), (0.04, 0.02, 0.72), 0.19, 'bark', 12)
    trunk_surf.rod((0.04, 0.02, 0.68), (0.10, -0.02, 1.38), 0.145, 'bark', 12)
    trunk_surf.rod((0.10, -0.02, 1.32), (0.20, -0.04, 1.98), 0.105, 'bark', 10)
    trunk_surf.rod((0.10, -0.02, 1.32), (-0.32, 0.18, 2.25), 0.085, 'bark', 10)
    root = empty(name, location, parent)
    root.rotation_euler.z = radians(rot_z)
    trunk_surf.finish(root)
    wood.finish(name + '_Branches', root, nt._bark(False), True)
    leaves.finish(name + '_BlossomCanopy', root, leaf_mat)
    return root


def add_pergola_blossom_vines(parent, name, anchor_lines, leaf_mat, seed=128):
    """紧贴阳光花棚粗实木质老藤与短分枝生长的花叶（粗壮可见老藤 + 零悬垂浮空纸屑！）。"""
    rng = Random(seed)
    wood, leaves = nt._Batch(), nt._Batch()
    for p0, p1, count in anchor_lines:
        v0, v1 = V(p0), V(p1)
        pts = [v0.lerp(v1, t) + V((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.02)))
               for t in steps(0.0, 1.0, 8)]
        # 加粗主藤至 0.036→0.022，清晰可见木质藤条牢牢缠绕花棚横梁！
        wood.branch(pts, 0.036, 0.022, 6, 2)
        for _ in range(count):
            t = rng.uniform(0.04, 0.96)
            base = v0.lerp(v1, t) + V((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), -0.02))
            drop = rng.uniform(0.10, 0.26)
            tip = base + V((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), -drop))
            # 粗壮可见分枝（0.018→0.010），彻底告别隐形细线造成花叶浮空错觉！
            twig = wood.branch([base, base.lerp(tip, 0.5) + V((0.02, -0.02, 0.0)), tip], 0.018, 0.010, 5, 2)
            for k in range(len(twig)):
                for _sub in range(2):
                    pt = twig[k] + V((rng.uniform(-0.022, 0.022), rng.uniform(-0.022, 0.022), rng.uniform(-0.020, 0.020)))
                    sz = rng.uniform(0.10, 0.17)
                    axis = V((rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), rng.uniform(-0.6, 0.4))).normalized()
                    var = rng.choice((0, 1)) if rng.random() < 0.65 else 2
                    leaves.leaf(pt, axis * sz, sz * 1.04, var, rng.uniform(-1.5, 1.5), center=True)
    root = empty(name, (0, 0, 0), parent)
    wood.finish(name + '_Vines', root, nt._bark(False), True)
    leaves.finish(name + '_Flowers', root, leaf_mat)
    return root


# ==============================================================================
# 04《冬 未了》柏林新古典主义金箔管风琴交响音乐大厅构件与中高模乐器
# ==============================================================================
def add_ivory_gilt_plinth(surf):
    """柏林音乐厅象牙白金箔谱台式实体展台——精确 WalnutDeck 嵌槽(z=1.014)与画架托面(z=1.039)。"""
    hx, hy, h_top = 0.638, 0.378, 1.039
    # 底部阶梯式象牙白鎏金基座（深胡桃底垫 + 象牙白梯座 + 金箔腰线）
    surf.box(0.0, 0.0, 0.018, hx * 2.0 + 0.08, hy * 2.0 + 0.08, 0.036, 'walnut')
    surf.box(0.0, 0.0, 0.058, hx * 2.0 + 0.04, hy * 2.0 + 0.04, 0.046, 'ivory_plaster')
    surf.box(0.0, 0.0, 0.086, hx * 2.0 + 0.02, hy * 2.0 + 0.02, 0.014, 'antique_gold_leaf')
    # 四面象牙白古典围板 + 深胡桃木精工顶板（严格预留 WalnutDeck 嵌槽 z=1.014 与右侧托面 z=1.039！）
    surf.box(0.0, -hy, 0.535, hx * 2.0, 0.026, 0.90, 'ivory_plaster')
    surf.box(0.0, hy, 0.535, hx * 2.0, 0.026, 0.90, 'ivory_plaster')
    surf.box(-hx, 0.0, 0.535, 0.026, hy * 2.0, 0.90, 'ivory_plaster')
    surf.box(hx, 0.0, 0.535, 0.026, hy * 2.0, 0.90, 'ivory_plaster')
    # 顶部深胡桃木冠沿线脚与实体顶板嵌槽
    surf.box(0.0, 0.0, 1.003, hx * 2.0, hy * 2.0, 0.022, 'walnut')
    surf.box(0.5 * (0.152 + hx), 0.0, 1.0265, hx - 0.152, hy * 2.0, 0.025, 'walnut')
    surf.box(0.5 * (-hx - 0.555), 0.0, 1.0265, hx - 0.555, hy * 2.0, 0.025, 'walnut')
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (-hy - 0.277), 1.0265, 0.152 + 0.555, hy - 0.277, 0.025, 'walnut')
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (0.277 + hy), 1.0265, 0.152 + 0.555, hy - 0.277, 0.025, 'walnut')
    # 顶沿鎏金檐口线脚
    surf.box(0.0, -hy - 0.016, h_top - 0.036, hx * 2.0 + 0.08, 0.038, 0.032, 'antique_gold_leaf')
    surf.box(0.0, hy + 0.016, h_top - 0.036, hx * 2.0 + 0.08, 0.038, 0.032, 'antique_gold_leaf')
    surf.box(-hx - 0.016, 0.0, h_top - 0.036, 0.038, hy * 2.0 + 0.08, 0.032, 'antique_gold_leaf')
    surf.box(hx + 0.016, 0.0, h_top - 0.036, 0.038, hy * 2.0 + 0.08, 0.032, 'antique_gold_leaf')
    # 四角古典迷你立柱 + 金箔柱头柱础
    for sx in (-hx - 0.008, hx + 0.008):
        for sy in (-hy - 0.008, hy + 0.008):
            surf.rod((sx, sy, 0.09), (sx, sy, 0.96), 0.032, 'ivory_plaster', 12)
            surf.box(sx, sy, 0.965, 0.072, 0.072, 0.040, 'antique_gold_leaf')
            surf.box(sx, sy, 0.105, 0.070, 0.070, 0.032, 'antique_gold_leaf')
    # 正背面三连古典金箔线脚嵌框 + 暗红丝绒背衬 + 中央金色七弦琴（Lyre）几何徽饰
    for sy_s in (-1, 1):
        yf = sy_s * (hy + 0.015)
        for px, pw in ((-0.38, 0.30), (0.0, 0.36), (0.38, 0.30)):
            surf.box(px, yf, 0.54, pw + 0.032, 0.014, 0.62, 'antique_gold_leaf')
            surf.box(px, sy_s * (hy + 0.019), 0.54, pw - 0.018, 0.010, 0.56, 'velvet_crimson')
        # 中央金色七弦琴几何轮廓（底座 + 左右弯臂 + 顶横梁 + 5 根琴弦）
        yl = sy_s * (hy + 0.027)
        surf.box(0.0, yl, 0.42, 0.14, 0.012, 0.032, 'antique_gold_leaf')
        surf.box(0.0, yl, 0.68, 0.18, 0.012, 0.022, 'antique_gold_leaf')
        for sx_a in (-1, 1):
            surf.rod((sx_a * 0.055, yl, 0.43), (sx_a * 0.088, yl, 0.56), 0.012, 'antique_gold_leaf', 6)
            surf.rod((sx_a * 0.088, yl, 0.56), (sx_a * 0.068, yl, 0.68), 0.012, 'antique_gold_leaf', 6)
        for sx_st in steps(-0.042, 0.042, 4):
            surf.rod((sx_st, yl, 0.43), (sx_st, yl, 0.68), 0.0035, 'antique_gold_leaf', 4)


def add_neoclassical_column(surf, x, y, z0, z1, radius=0.22):
    """柏林新古典主义象牙白鎏金石柱（阶梯柱础 + 圆柱身 + 金箔双环颈线 + 鎏金柱头）。"""
    surf.box(x, y, z0 + 0.08, radius * 2.8, radius * 2.8, 0.16, 'ivory_plaster')
    surf.rod((x, y, z0 + 0.16), (x, y, z0 + 0.28), radius * 1.24, 'ivory_plaster', 20)
    surf.rod((x, y, z0 + 0.28), (x, y, z0 + 0.34), radius * 1.12, 'antique_gold_leaf', 20)
    surf.rod((x, y, z0 + 0.33), (x, y, z1 - 0.36), radius, 'ivory_plaster', 24)
    surf.rod((x, y, z1 - 0.38), (x, y, z1 - 0.30), radius * 1.12, 'antique_gold_leaf', 20)
    surf.rod((x, y, z1 - 0.30), (x, y, z1 - 0.14), radius * 1.30, 'antique_gold_leaf', 20)
    surf.box(x, y, z1 - 0.07, radius * 3.0, radius * 3.0, 0.14, 'ivory_plaster')


def add_neoclassical_arch_window(surf, glass_surf, x_wall, x_inner_face, yc, z_sill, w, h_rect, normal_x=1.0):
    """柏林音乐厅高拱冬雪玻璃大窗（鎏金半圆拱券 + 象牙白细密窗格 + 单通道透明玻璃）。"""
    r = w * 0.5
    z_spring = z_sill + h_rect
    # 窗台板与外侧立框
    surf.box(x_inner_face - normal_x * 0.12, yc, z_sill - 0.05, 0.44, w + 0.34, 0.12, 'ivory_plaster')
    surf.box(x_wall, yc - r, z_sill + h_rect * 0.5, 0.14, 0.09, h_rect, 'ivory_plaster')
    surf.box(x_wall, yc + r, z_sill + h_rect * 0.5, 0.14, 0.09, h_rect, 'ivory_plaster')
    surf.box(x_wall, yc, z_sill + 0.04, 0.14, w, 0.09, 'ivory_plaster')
    # 细密象牙白竖横窗格
    for dy in steps(-r * 0.55, r * 0.55, 2):
        h_top = z_spring + sqrt(max(0.0, r * r - dy * dy))
        surf.box(x_wall, yc + dy, 0.5 * (z_sill + h_top), 0.06, 0.036, h_top - z_sill, 'ivory_plaster')
    for dz in steps(z_sill + 0.65, z_spring, 4):
        surf.box(x_wall, yc, dz, 0.06, w, 0.036, 'ivory_plaster')
    # 半圆拱顶框 + 放射扇形窗骨 + 室内侧金色半圆拱券线脚
    n_arc = 18
    arc_pts = [(x_wall, yc + r * cos(pi * i / n_arc), z_spring + r * sin(pi * i / n_arc)) for i in range(n_arc + 1)]
    g_pts = [(x_inner_face + normal_x * 0.03, yc + (r + 0.10) * cos(pi * i / n_arc), z_spring + (r + 0.10) * sin(pi * i / n_arc))
             for i in range(n_arc + 1)]
    for i in range(n_arc):
        surf.rod(arc_pts[i], arc_pts[i + 1], 0.052, 'ivory_plaster', 6)
        surf.rod(g_pts[i], g_pts[i + 1], 0.058, 'antique_gold_leaf', 6)
    for ang_deg in (30, 60, 90, 120, 150):
        rad = radians(ang_deg)
        surf.rod((x_wall, yc, z_spring), (x_wall, yc + r * cos(rad), z_spring + r * sin(rad)), 0.020, 'ivory_plaster', 6)
    # 单通道透明玻璃
    if normal_x > 0:
        glass_surf.quad((x_wall, yc - r, z_sill), (x_wall, yc + r, z_sill),
                        (x_wall, yc + r, z_spring), (x_wall, yc - r, z_spring), 'winter_glass')
    else:
        glass_surf.quad((x_wall, yc + r, z_sill), (x_wall, yc - r, z_sill),
                        (x_wall, yc - r, z_spring), (x_wall, yc + r, z_spring), 'winter_glass')
    for i in range(n_arc):
        glass_surf.quad((x_wall, yc, z_spring), arc_pts[i], arc_pts[i + 1], (x_wall, yc, z_spring + 0.002), 'winter_glass')


def add_pipe_organ_wall(surf, xc, y_wall, z_base):
    """柏林新古典主义三层对称巨型拉丝黄铜管风琴音管墙（实心雕塑三角山花 + 61 根显式实心封顶音管 + 完整三层键盘/脚键盘演奏台！）。"""
    # 1. 下部深胡桃木与象牙白鎏金底座台（宽 10.4m × 高 1.65m）
    z_case = z_base + 1.65
    surf.box(xc, y_wall - 0.55, z_base + 0.825, 10.4, 1.10, 1.65, 'walnut')
    surf.box(xc, y_wall - 1.12, z_case - 0.08, 10.65, 0.18, 0.18, 'antique_gold_leaf')
    surf.box(xc, y_wall - 1.11, z_base + 0.14, 10.60, 0.14, 0.28, 'ivory_plaster')
    for px in steps(-4.6, 4.6, 8):
        surf.box(xc + px, y_wall - 1.12, z_base + 0.85, 0.10, 0.08, 1.32, 'antique_gold_leaf')
    # 显眼完整的新古典管风琴演奏台（Console：主体深木箱 + 两侧音栓拉杆板 + 三层错落黑白手键盘 + 乐谱架 + 底部木脚键盘 + 后退红绒长凳！）
    yc_con = y_wall - 1.48
    surf.box(xc, yc_con, z_base + 0.64, 1.88, 0.72, 1.28, 'walnut')
    surf.box(xc, yc_con - 0.38, z_base + 0.06, 1.96, 0.14, 0.12, 'antique_gold_leaf')
    # 左右音栓抽屉立板（金色音栓阵）
    for sx_s in (-0.74, 0.74):
        surf.box(xc + sx_s, yc_con - 0.34, z_base + 0.98, 0.34, 0.22, 0.42, 'walnut')
        for r_k in range(3):
            for c_k in (-0.08, 0.08):
                surf.rod((xc + sx_s + c_k, yc_con - 0.45, z_base + 0.86 + r_k * 0.095),
                         (xc + sx_s + c_k, yc_con - 0.50, z_base + 0.86 + r_k * 0.095), 0.018, 'piano_ivory', 8)
    # 三层阶梯手键盘（清晰黑键+象牙白键）与中央谱架
    for k_idx in range(3):
        ky = yc_con - 0.46 + k_idx * 0.11
        kz = z_base + 0.82 + k_idx * 0.085
        surf.box(xc, ky, kz, 1.18, 0.15, 0.032, 'piano_ivory')
        for bx in steps(-0.52, 0.52, 16):
            surf.box(xc + bx, ky + 0.03, kz + 0.022, 0.022, 0.08, 0.022, 'piano_ebony')
    # 演奏台上方摊开总谱
    surf.ribbon([(xc - 0.32, yc_con - 0.18, z_base + 1.16), (xc + 0.32, yc_con - 0.18, z_base + 1.16)],
                [(xc - 0.32, yc_con - 0.08, z_base + 1.46), (xc + 0.32, yc_con - 0.08, z_base + 1.46)],
                'sheet_music', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    # 脚键盘（Pedalboard）与错开安放的暗红天鹅绒长凳
    for px_p in steps(-0.52, 0.52, 12):
        surf.box(xc + px_p, yc_con - 0.58, z_base + 0.06, 0.042, 0.52, 0.04, 'hinoki_wood')
    surf.box(xc, yc_con - 0.96, z_base + 0.56, 1.28, 0.36, 0.09, 'velvet_crimson')
    for sx in (-0.54, 0.54):
        surf.box(xc + sx, yc_con - 0.96, z_base + 0.28, 0.075, 0.34, 0.56, 'walnut')

    # 2. 五段式新古典琴壳立柱、压暗背板（突显锡银与黄铜音管高光！）与实心厚重古典雕刻山花冠顶！
    bays = [
        (-3.95, 1.95, z_case + 0.10, 4.65, 11, 'arch', 'organ_pipe_brass'),
        (-1.92, 1.78, z_case + 0.35, 3.85, 13, 'v', 'organ_pipe_pewter'),
        (0.00, 2.02, z_case + 0.10, 5.45, 13, 'arch', 'organ_pipe_brass'),
        (1.92, 1.78, z_case + 0.35, 3.85, 13, 'v', 'organ_pipe_pewter'),
        (3.95, 1.95, z_case + 0.10, 4.65, 11, 'arch', 'organ_pipe_brass'),
    ]
    surf.box(xc, y_wall - 0.16, z_case + 2.85, 10.2, 0.32, 5.70, 'organ_back_dark')
    # 琴背纵横雕花线脚消除平淡
    for fx_b in (-2.42, -1.42, 1.42, 2.42):
        surf.box(xc + fx_b, y_wall - 0.34, z_case + 2.45, 0.06, 0.05, 4.30, 'antique_gold_leaf')
    for div_x, div_h in ((-5.05, 5.15), (-2.90, 5.15), (-1.04, 5.95), (1.04, 5.95), (2.90, 5.15), (5.05, 5.15)):
        surf.box(xc + div_x, y_wall - 0.65, z_case + div_h * 0.5, 0.30, 0.94, div_h, 'ivory_plaster')
        surf.box(xc + div_x, y_wall - 1.13, z_case + div_h * 0.5, 0.11, 0.08, div_h - 0.25, 'antique_gold_leaf')
        surf.box(xc + div_x, y_wall - 0.65, z_case + div_h + 0.12, 0.46, 1.14, 0.24, 'antique_gold_leaf')
    # 实心厚重新古典雕塑三角山花（实心象牙白三角形鼓室 Tympanum + 多层厚重鎏金斜檐 + 中央金色太阳圆徽，彻底告别衣架细条！）
    for gx, gw, gz, gh in ((-3.95, 2.44, z_case + 5.25, 0.86), (0.0, 2.58, z_case + 6.05, 0.98), (3.95, 2.44, z_case + 5.25, 0.86)):
        surf.box(xc + gx, y_wall - 0.68, gz, gw + 0.10, 1.18, 0.26, 'ivory_plaster')
        surf.box(xc + gx, y_wall - 1.28, gz + 0.04, gw + 0.16, 0.09, 0.12, 'antique_gold_leaf')
        surf.box(xc + gx, y_wall - 1.24, gz - 0.12, gw + 0.08, 0.07, 0.08, 'antique_gold_leaf')
        # 实心象牙白阶梯鼓室墙面（front/back quad 实心封闭三角形）
        yb_p, yf_p = y_wall - 0.32, y_wall - 1.12
        xl_p, xr_p, xm_p = xc + gx - gw * 0.48, xc + gx + gw * 0.48, xc + gx
        zb_p, zt_p = gz + 0.13, gz + 0.13 + gh
        # 正面实心象牙白三角鼓室 + 厚重斜屋檐盖板 + 鎏金雕花斜檐线脚
        surf.quad((xl_p, yf_p, zb_p), (xr_p, yf_p, zb_p), (xm_p, yf_p, zt_p), (xm_p, yf_p, zt_p), 'ivory_plaster')
        surf.quad((xr_p, yb_p, zb_p), (xl_p, yb_p, zb_p), (xm_p, yb_p, zt_p), (xm_p, yb_p, zt_p), 'ivory_plaster')
        # 左右厚重实心挑檐斜坡板（象牙白石雕顶 + 前沿金色双层压线）
        surf.quad((xl_p - 0.12, yf_p - 0.12, zb_p - 0.04), (xm_p, yf_p - 0.12, zt_p + 0.10),
                  (xm_p, yb_p, zt_p + 0.10), (xl_p - 0.12, yb_p, zb_p - 0.04), 'ivory_plaster')
        surf.quad((xm_p, yf_p - 0.12, zt_p + 0.10), (xr_p + 0.12, yf_p - 0.12, zb_p - 0.04),
                  (xr_p + 0.12, yb_p, zb_p - 0.04), (xm_p, yb_p, zt_p + 0.10), 'ivory_plaster')
        surf.rod((xl_p - 0.10, yf_p - 0.12, zb_p - 0.02), (xm_p, yf_p - 0.12, zt_p + 0.08), 0.085, 'antique_gold_leaf', 6)
        surf.rod((xr_p + 0.10, yf_p - 0.12, zb_p - 0.02), (xm_p, yf_p - 0.12, zt_p + 0.08), 0.085, 'antique_gold_leaf', 6)
        # 山花鼓室中央鎏金太阳浮雕圆徽 + 顶雕宝瓶
        _solid_disc_facing_neg_y(surf, xm_p, yf_p - 0.04, zb_p + gh * 0.36, 0.22, 'antique_gold_leaf', 20)
        surf.rod((xm_p, yf_p - 0.02, zt_p + 0.06), (xm_p, yf_p - 0.02, zt_p + 0.42), 0.11, 'antique_gold_leaf', 14)
        _cap_z(surf, xm_p, yf_p - 0.02, zt_p + 0.42, 0.11, 'antique_gold_leaf', up=True, segs=14)
    for wx in (-1.92, 1.92):
        surf.box(xc + wx, y_wall - 0.58, z_case + 4.42, 1.85, 0.85, 0.24, 'ivory_plaster')
        surf.box(xc + wx, y_wall - 1.02, z_case + 4.42, 1.85, 0.08, 0.10, 'antique_gold_leaf')

    # 3. 逐根精细构建 61 根拉丝黄铜/锡银管风琴音管（底部锥脚 + 圆柱管身 + 显式实心圆盘封顶 + 嘴口黑缝）
    for bx, bw, bz0, h_max, count, shape, mat in bays:
        xs = steps(bx - bw * 0.44, bx + bw * 0.44, count - 1)
        for i, px in enumerate(xs):
            t = abs((i / max(1, count - 1)) * 2.0 - 1.0)
            if shape == 'arch':
                frac = 1.0 - 0.38 * (t ** 1.45)
                rad = 0.040 + 0.042 * (1.0 - t)
                py = y_wall - 0.84 - 0.14 * (1.0 - t)
            else:
                frac = 0.62 + 0.38 * (t ** 1.2)
                rad = 0.030 + 0.022 * t
                py = y_wall - 0.72
            ph = h_max * frac
            foot_h = 0.42 + 0.22 * frac
            surf.rod((xc + px, py, bz0), (xc + px, py, bz0 + foot_h * 0.5), rad * 0.35, mat, 10)
            surf.rod((xc + px, py, bz0 + foot_h * 0.5), (xc + px, py, bz0 + foot_h), rad * 0.75, mat, 12)
            surf.box(xc + px, py - rad * 0.96, bz0 + foot_h + 0.04, rad * 1.25, 0.014, 0.045, 'organ_back_dark')
            surf.rod((xc + px, py, bz0 + foot_h), (xc + px, py, bz0 + ph), rad, mat, 14)
            _cap_z(surf, xc + px, py, bz0 + ph, rad, mat, up=True, segs=14)


def add_grand_piano(surf, cx, cy, z0, ang_deg=0.0):
    """高精度音乐会九尺黑色烤漆三角演奏钢琴（20 点 S 形轮廓 + 42° 支起琴盖 + 闪亮金色铸铁弦板与斜排琴弦 + 立体黑白键 + 清晰三踏板竖琴架！）。"""
    contour = [
        (-0.78, -0.78), (0.78, -0.78), (0.78, -0.35), (0.74, -0.10), (0.58, 0.16),
        (0.42, 0.46), (0.38, 0.78), (0.36, 1.15), (0.26, 1.42), (0.04, 1.56),
        (-0.24, 1.55), (-0.52, 1.40), (-0.70, 1.12), (-0.78, 0.74), (-0.78, 0.20),
    ]
    z_bot, z_top = z0 + 0.72, z0 + 1.02
    bot_r = [_rot_pt(cx, cy, x, y, z_bot, ang_deg) for x, y in contour]
    top_r = [_rot_pt(cx, cy, x, y, z_top, ang_deg) for x, y in contour]
    surf.ribbon(bot_r + [bot_r[0]], top_r + [top_r[0]], 'piano_ebony')
    bc = _rot_pt(cx, cy, -0.12, 0.25, z_bot, ang_deg)
    tc = _rot_pt(cx, cy, -0.12, 0.25, z_top - 0.015, ang_deg)
    # 内部闪亮拉丝金色铸铁音板（抬高至琴口齐平下方 1.5cm，清晰映出金色光泽！）
    inner_r = [_rot_pt(cx, cy, x * 0.92, y * 0.92, z_top - 0.018, ang_deg) for x, y in contour]
    for i in range(len(contour)):
        ni = (i + 1) % len(contour)
        surf.quad(bc, bot_r[ni], bot_r[i], bc, 'piano_ebony')
        surf.quad(tc, inner_r[i], inner_r[ni], tc, 'antique_gold_leaf')
    # 内部斜排拉丝金色金属琴弦束 + 经典铸铁音板横撑筋条！
    for k_str in range(14):
        sx_a = -0.60 + k_str * 0.085
        ey = 1.28 - k_str * 0.08
        surf.rod(_rot_pt(cx, cy, sx_a, -0.58, z_top - 0.004, ang_deg),
                 _rot_pt(cx, cy, sx_a * 0.55 - 0.16, ey, z_top - 0.004, ang_deg), 0.004, 'organ_pipe_brass', 4)
    # 44° 支起大琴盖（绕左侧 x = -0.78 铰链翻起）+ 粗黄铜撑杆
    lid_ang = radians(44.0)
    ca_l, sa_l = cos(lid_ang), sin(lid_ang)
    lid_b, lid_t = [], []
    for x, y in contour:
        dx = x - (-0.78)
        lx = -0.78 + dx * ca_l
        lz = z_top + dx * sa_l
        lid_b.append(_rot_pt(cx, cy, lx, y, lz, ang_deg))
        lid_t.append(_rot_pt(cx, cy, lx - 0.028 * sa_l, y, lz + 0.028 * ca_l, ang_deg))
    surf.ribbon(lid_b + [lid_b[0]], lid_t + [lid_t[0]], 'piano_ebony')
    lbc = _rot_pt(cx, cy, -0.78 + 0.66 * ca_l, 0.25, z_top + 0.66 * sa_l, ang_deg)
    ltc = _rot_pt(cx, cy, -0.78 + 0.66 * ca_l - 0.028 * sa_l, 0.25, z_top + 0.66 * sa_l + 0.028 * ca_l, ang_deg)
    for i in range(len(contour)):
        ni = (i + 1) % len(contour)
        surf.quad(lbc, lid_b[ni], lid_b[i], lbc, 'piano_ebony')
        surf.quad(ltc, lid_t[i], lid_t[ni], ltc, 'piano_ebony')
    surf.rod(_rot_pt(cx, cy, 0.56, -0.05, z_top - 0.01, ang_deg),
             _rot_pt(cx, cy, -0.78 + 1.24 * ca_l, -0.05, z_top + 1.24 * sa_l, ang_deg), 0.016, 'antique_gold_leaf', 8)
    # 键盘盒、清晰高对比黑白键盘（32 枚抬高乌木黑键！）+ 谱架与真实五线谱总谱
    _local_box(surf, cx, cy, z0 + 0.77, 0.0, -0.89, 1.56, 0.26, 0.14, 'piano_ebony', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.855, 0.0, -0.92, 1.36, 0.18, 0.030, 'piano_ivory', ang_deg)
    for k_idx in range(30):
        if k_idx % 7 in (2, 6):
            continue
        kx = -0.62 + k_idx * (1.24 / 29.0)
        _local_box(surf, cx, cy, z0 + 0.884, kx, -0.87, 0.024, 0.115, 0.032, 'piano_ebony', ang_deg)
    # 钢琴双页总谱（精确 UV 映射 berlin_sheet_music.png！）
    p0_s = _rot_pt(cx, cy, -0.34, -0.70, z0 + 0.99, ang_deg)
    p1_s = _rot_pt(cx, cy, 0.34, -0.70, z0 + 0.99, ang_deg)
    p2_s = _rot_pt(cx, cy, -0.34, -0.62, z0 + 1.28, ang_deg)
    p3_s = _rot_pt(cx, cy, 0.34, -0.62, z0 + 1.28, ang_deg)
    surf.ribbon([p0_s, p1_s], [p2_s, p3_s], 'sheet_music', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    # 三根车削大琴腿 + 清晰醒目的经典双柱三踏板竖琴架（Pedal Lyre + 3 枚加宽抛光黄铜脚踏板！）
    for lx, ly in ((-0.62, -0.66), (0.62, -0.66), (-0.18, 1.24)):
        surf.rod(_rot_pt(cx, cy, lx, ly, z0 + 0.05, ang_deg), _rot_pt(cx, cy, lx, ly, z_bot, ang_deg), 0.062, 'piano_ebony', 12)
        surf.rod(_rot_pt(cx, cy, lx, ly, z0, ang_deg), _rot_pt(cx, cy, lx, ly, z0 + 0.07, ang_deg), 0.048, 'antique_gold_leaf', 10)
    # 踏板竖琴架（Lyre）：双粗黑立柱 + 内部金色拉杆 + 底部厚踏板盒 + 3 枚长黄铜踏板 + 后端斜撑杆
    for px in (-0.15, 0.15):
        surf.rod(_rot_pt(cx, cy, px, -0.58, z0 + 0.10, ang_deg), _rot_pt(cx, cy, px, -0.58, z_bot, ang_deg), 0.028, 'piano_ebony', 10)
        surf.rod(_rot_pt(cx, cy, px * 0.85, -0.52, z0 + 0.12, ang_deg), _rot_pt(cx, cy, px * 0.85, 0.02, z_bot, ang_deg), 0.015, 'piano_ebony', 6)
    for px_r in (-0.06, 0.0, 0.06):
        surf.rod(_rot_pt(cx, cy, px_r, -0.58, z0 + 0.12, ang_deg), _rot_pt(cx, cy, px_r, -0.58, z_bot, ang_deg), 0.008, 'antique_gold_leaf', 6)
    _local_box(surf, cx, cy, z0 + 0.11, 0.0, -0.58, 0.42, 0.14, 0.09, 'piano_ebony', ang_deg)
    for px in (-0.10, 0.0, 0.10):
        _local_box(surf, cx, cy, z0 + 0.085, px, -0.69, 0.036, 0.18, 0.024, 'antique_gold_leaf', ang_deg)
    # 演奏钢琴深红天鹅绒琴凳
    _local_box(surf, cx, cy, z0 + 0.50, 0.0, -1.36, 0.80, 0.38, 0.09, 'velvet_crimson', ang_deg)
    for sx in (-0.34, 0.34):
        for sy in (-0.14, 0.14):
            _local_box(surf, cx, cy, z0 + 0.24, sx, -1.36 + sy, 0.048, 0.048, 0.48, 'piano_ebony', ang_deg)


def add_concert_cello_and_stand(surf, cx, cy, z0, ang_deg=0.0):
    """高精度音乐会琥珀漆大提琴（带实体黑钢 A 字琴架 + 清晰乌木指板/拉弦板/对称 F 孔/琴码/4 弦 + 柏林古典胡桃木酒红软包演奏椅，零穿插！）。"""
    # 1. 实体黑色钢管 A 字大提琴专用立架
    for sx in (-0.18, 0.18):
        surf.rod(_rot_pt(cx, cy, sx, -0.16, z0 + 0.02, ang_deg), _rot_pt(cx, cy, sx, 0.22, z0 + 0.02, ang_deg), 0.015, 'piano_ebony', 8)
        surf.rod(_rot_pt(cx, cy, sx, -0.14, z0 + 0.02, ang_deg), _rot_pt(cx, cy, sx * 0.72, 0.14, z0 + 0.62, ang_deg), 0.014, 'piano_ebony', 8)
        surf.rod(_rot_pt(cx, cy, sx, 0.22, z0 + 0.02, ang_deg), _rot_pt(cx, cy, sx * 0.72, 0.14, z0 + 0.62, ang_deg), 0.014, 'piano_ebony', 8)
        surf.rod(_rot_pt(cx, cy, sx, -0.14, z0 + 0.03, ang_deg), _rot_pt(cx, cy, sx, -0.14, z0 + 0.26, ang_deg), 0.015, 'piano_ebony', 8)
    surf.rod(_rot_pt(cx, cy, -0.18, 0.14, z0 + 0.56, ang_deg), _rot_pt(cx, cy, 0.18, 0.14, z0 + 0.56, ang_deg), 0.014, 'piano_ebony', 8)
    # 古典深胡桃木框 + 皇家深酒红天鹅绒软包演奏椅（拉远至 (-0.66, 0.44) 彻底零贴碰零穿插！）
    icx, icy = -0.66, 0.44
    ia = ang_deg + 16.0
    _local_box(surf, cx, cy, z0 + 0.42, icx, icy, 0.48, 0.46, 0.055, 'walnut', ia)
    _local_box(surf, cx, cy, z0 + 0.465, icx, icy, 0.42, 0.40, 0.048, 'velvet_crimson', ia)
    # 实木雕框靠背与酒红软包靠垫
    _local_box(surf, cx, cy, z0 + 0.88, icx, icy + 0.20, 0.46, 0.045, 0.055, 'walnut', ia)
    _local_box(surf, cx, cy, z0 + 0.72, icx, icy + 0.20, 0.36, 0.048, 0.28, 'velvet_crimson', ia)
    for sx_c in (-0.21, 0.21):
        for sy_c in (-0.20, 0.20):
            _local_box(surf, cx, cy, z0 + 0.21, icx + sx_c, icy + sy_c, 0.040, 0.040, 0.42, 'walnut', ia)
        _local_box(surf, cx, cy, z0 + 0.66, icx + sx_c, icy + 0.20, 0.040, 0.042, 0.48, 'walnut', ia)

    # 2. 22 点真实 8 字曲线大提琴（正面补齐突出清晰的乌木指板、拉弦板、枫木琴码、对称 F 孔与 4 根闪亮琴弦！）
    contour = [
        (0.00, 0.00), (0.12, 0.012), (0.20, 0.075), (0.22, 0.17), (0.19, 0.27),
        (0.11, 0.35), (0.105, 0.41), (0.165, 0.49), (0.17, 0.58), (0.115, 0.67),
        (0.036, 0.72), (-0.036, 0.72), (-0.115, 0.67), (-0.17, 0.58), (-0.165, 0.49),
        (-0.105, 0.41), (-0.11, 0.35), (-0.19, 0.27), (-0.22, 0.17), (-0.20, 0.075),
        (-0.12, 0.012),
    ]
    zb = z0 + 0.24
    thick, tilt = 0.12, 0.20

    def c_pt(px, pz, py_off):
        return _rot_pt(cx, cy, px, py_off + pz * tilt, zb + pz, ang_deg)

    surf.rod(_rot_pt(cx, cy, 0.0, -0.02, z0, ang_deg), c_pt(0.0, 0.02, 0.0), 0.010, 'organ_pipe_pewter', 8)
    f_r = [c_pt(x, z, -thick * 0.5) for x, z in contour]
    b_r = [c_pt(x, z, thick * 0.5) for x, z in contour]
    surf.ribbon(f_r + [f_r[0]], b_r + [b_r[0]], 'cello_amber')
    fc, bc = c_pt(0.0, 0.34, -thick * 0.5 - 0.016), c_pt(0.0, 0.34, thick * 0.5 + 0.012)
    for i in range(len(contour)):
        ni = (i + 1) % len(contour)
        surf.quad(fc, f_r[i], f_r[ni], fc, 'cello_amber')
        surf.quad(bc, b_r[ni], b_r[i], bc, 'cello_amber')
    # 醒目立体乌木指板（悬出拱面表面 3.5cm，绝不被面板吞没！）、乌木拉弦板、枫木琴码、对称深黑 F 孔与 4 根金属琴弦！
    surf.rod(c_pt(0.0, 0.44, -thick * 0.5 - 0.036), c_pt(0.0, 1.08, -thick * 0.5 - 0.022), 0.026, 'piano_ebony', 8)
    surf.rod(c_pt(0.0, 0.05, -thick * 0.5 - 0.024), c_pt(0.0, 0.26, -thick * 0.5 - 0.030), 0.028, 'piano_ebony', 8)
    # 浅象牙色立体枫木琴码（Bridge）
    surf.rod(c_pt(-0.044, 0.33, -thick * 0.5 - 0.038), c_pt(0.044, 0.33, -thick * 0.5 - 0.038), 0.014, 'piano_ivory', 8)
    # 左右对称经典 F 孔音孔深黑剪影
    for sx_f in (-1, 1):
        surf.rod(c_pt(sx_f * 0.072, 0.26, -thick * 0.5 - 0.020), c_pt(sx_f * 0.054, 0.42, -thick * 0.5 - 0.020), 0.0085, 'piano_ebony', 6)
        surf.rod(c_pt(sx_f * 0.080, 0.26, -thick * 0.5 - 0.020), c_pt(sx_f * 0.080, 0.28, -thick * 0.5 - 0.020), 0.013, 'piano_ebony', 8)
        surf.rod(c_pt(sx_f * 0.048, 0.41, -thick * 0.5 - 0.020), c_pt(sx_f * 0.048, 0.43, -thick * 0.5 - 0.020), 0.011, 'piano_ebony', 8)
    # 4 根高反光银金属琴弦
    for sx_st in (-0.015, -0.005, 0.005, 0.015):
        surf.rod(c_pt(sx_st, 0.25, -thick * 0.5 - 0.042), c_pt(sx_st * 0.75, 1.12, -thick * 0.5 - 0.038), 0.0020, 'organ_pipe_pewter', 4)
    surf.rod(c_pt(0.0, 0.72, -0.015), c_pt(0.0, 1.24, -0.015), 0.022, 'cello_amber', 8)
    for sx_p in (-1, 1):
        for pz_p in (1.12, 1.18):
            surf.rod(c_pt(0.0, pz_p, -0.015), c_pt(sx_p * 0.075, pz_p, -0.015), 0.009, 'piano_ebony', 6)
    surf.rod(_rot_pt(cx, cy, 0.24, 0.05, z0 + 0.04, ang_deg), _rot_pt(cx, cy, 0.16, 0.16, z0 + 0.80, ang_deg), 0.007, 'cello_amber', 6)
    # 3. 旁边立式交响乐谱架（配真实五线谱总谱）
    add_music_stand(surf, *_rot_pt(cx, cy, 0.56, -0.46, z0, ang_deg)[:2], z0, ang_deg - 10.0)


def add_music_stand(surf, cx, cy, z0, ang_deg=0.0):
    """经典交响乐团黑色金属三脚乐谱架 + 真实微米黄双页五线谱总谱（轻微中脊折角，零刺眼死白塑料感！）。"""
    surf.rod((cx, cy, z0 + 0.08), (cx, cy, z0 + 1.10), 0.015, 'piano_ebony', 8)
    for k in range(3):
        a = radians(ang_deg + k * 120.0)
        surf.rod((cx, cy, z0 + 0.22), (cx + 0.24 * cos(a), cy + 0.24 * sin(a), z0), 0.012, 'piano_ebony', 6)
    # 黑铁谱托背板 + 底部托唇
    p0 = _rot_pt(cx, cy, -0.25, -0.08, z0 + 1.02, ang_deg)
    p1 = _rot_pt(cx, cy, 0.25, -0.08, z0 + 1.02, ang_deg)
    p2 = _rot_pt(cx, cy, 0.25, 0.11, z0 + 1.32, ang_deg)
    p3 = _rot_pt(cx, cy, -0.25, 0.11, z0 + 1.32, ang_deg)
    surf.quad(p0, p1, p2, p3, 'piano_ebony')
    surf.rod(p0, p1, 0.014, 'piano_ebony', 6)
    # 微折打开的双页真实五线谱总谱（精确 UV 映射 berlin_sheet_music.png！）
    ql_b = _rot_pt(cx, cy, -0.22, -0.10, z0 + 1.035, ang_deg)
    qm_b = _rot_pt(cx, cy, 0.0, -0.085, z0 + 1.035, ang_deg)
    qr_b = _rot_pt(cx, cy, 0.22, -0.10, z0 + 1.035, ang_deg)
    ql_t = _rot_pt(cx, cy, -0.22, 0.08, z0 + 1.30, ang_deg)
    qm_t = _rot_pt(cx, cy, 0.0, 0.095, z0 + 1.30, ang_deg)
    qr_t = _rot_pt(cx, cy, 0.22, 0.08, z0 + 1.30, ang_deg)
    surf.ribbon([ql_b, qm_b, qr_b], [ql_t, qm_t, qr_t], 'sheet_music',
                lambda k, side: ((0.0, 0.5, 1.0)[k], (0.0, 1.0)[side]))


def add_timpani_set(surf, cx, cy, z0, ang_deg=0.0):
    """三只大小递进的交响紫铜半球定音鼓（旋转车削铜锅 + 显式实心羊皮鼓面封盖 + 6 根调音拉杆 + 金属脚踏架）。"""
    drums = [(-0.82, 0.16, 0.37), (0.0, 0.0, 0.33), (0.76, 0.16, 0.29)]
    for lx, ly, rad in drums:
        dx, dy, _ = _rot_pt(cx, cy, lx, ly, z0, ang_deg)
        prof = [(0.04, 0.24), (0.45, 0.30), (0.76, 0.42), (0.94, 0.58), (1.00, 0.74), (1.02, 0.84)]
        angs = steps(0, 2 * pi, 22)
        rings = [[(dx + rad * r * cos(a), dy + rad * r * sin(a), z0 + h) for a in angs] for r, h in prof]
        for i in range(len(rings) - 1):
            surf.ribbon(rings[i], rings[i + 1], 'timpani_copper')
        _cap_z(surf, dx, dy, z0 + 0.845, rad * 0.99, 'drum_head', up=True, segs=22)
        surf.rod((dx, dy, z0 + 0.81), (dx, dy, z0 + 0.855), rad * 1.05, 'organ_pipe_pewter', 22)
        for k in range(6):
            a = k * (2 * pi / 6)
            sx, sy = dx + (rad + 0.045) * cos(a), dy + (rad + 0.045) * sin(a)
            surf.rod((sx, sy, z0), (sx, sy, z0 + 0.86), 0.013, 'piano_ebony', 6)
        surf.rod((dx, dy, z0 + 0.04), (dx, dy, z0 + 0.08), rad * 0.86, 'piano_ebony', 16)


def add_conductor_podium(surf, cx, cy, z0):
    """交响音乐厅中央指挥台（深胡桃木底座 + 暗红天鹅绒踏面 + 厚重圆球柱头黄铜双横护栏 + 指挥谱架）。"""
    surf.box(cx, cy, z0 + 0.09, 1.52, 1.26, 0.18, 'walnut')
    surf.box(cx, cy, z0 + 0.19, 1.42, 1.16, 0.025, 'velvet_crimson')
    for hx in (-0.64, 0.0, 0.64):
        surf.rod((cx + hx, cy - 0.54, z0 + 0.18), (cx + hx, cy - 0.54, z0 + 1.02), 0.028, 'antique_gold_leaf', 12)
        surf.rod((cx + hx, cy - 0.54, z0 + 1.01), (cx + hx, cy - 0.54, z0 + 1.09), 0.042, 'antique_gold_leaf', 12)
        _cap_z(surf, cx + hx, cy - 0.54, z0 + 1.09, 0.042, 'antique_gold_leaf', up=True, segs=12)
    surf.rod((cx - 0.64, cy - 0.54, z0 + 1.01), (cx + 0.64, cy - 0.54, z0 + 1.01), 0.026, 'antique_gold_leaf', 10)
    surf.rod((cx - 0.64, cy - 0.54, z0 + 0.62), (cx + 0.64, cy - 0.54, z0 + 0.62), 0.018, 'antique_gold_leaf', 8)
    add_music_stand(surf, cx, cy + 0.34, z0 + 0.18, ang_deg=180.0)


def add_neoclassical_sconce(surf, x_wall, y, z, normal_x=1.0):
    """柏林新古典主义鎏金双臂壁灯（雕花圆壁座 + 弯曲金臂 + 磨砂奶白玻璃郁金香灯罩，彻底替代简陋发光白条！）。"""
    # 墙面圆壁座
    surf.rod((x_wall, y, z), (x_wall + normal_x * 0.05, y, z), 0.085, 'antique_gold_leaf', 14)
    # 伸出主托臂与左右两支弯臂 + 磨砂郁金香灯罩
    xm = x_wall + normal_x * 0.20
    surf.rod((x_wall + normal_x * 0.04, y, z), (xm, y, z - 0.04), 0.018, 'antique_gold_leaf', 8)
    for dy in (-0.13, 0.13):
        surf.rod((xm, y, z - 0.04), (xm + normal_x * 0.04, y + dy, z + 0.04), 0.014, 'antique_gold_leaf', 8)
        # 磨砂奶白郁金香玻璃灯罩（两段微敞口杯体）
        bx, by = xm + normal_x * 0.04, y + dy
        surf.rod((bx, by, z + 0.03), (bx, by, z + 0.08), 0.038, 'antique_gold_leaf', 12)
        surf.rod((bx, by, z + 0.08), (bx, by, z + 0.21), 0.055, 'frosted_lamp_glass', 14)
        _cap_z(surf, bx, by, z + 0.21, 0.055, 'frosted_lamp_glass', up=True, segs=14)


def add_crystal_chandelier(surf, x, y, z_ceil, z_center, scale=1.0):
    """柏林新古典波西米亚多层水晶黄铜大吊灯（精致鎏金骨架 + 高反光水晶棱柱群 + 温润琥珀烛光，零过曝并片！）。"""
    surf.rod((x, y, z_center + 0.55 * scale), (x, y, z_ceil), 0.026 * scale, 'antique_gold_leaf', 10)
    surf.rod((x, y, z_ceil - 0.14), (x, y, z_ceil), 0.24 * scale, 'antique_gold_leaf', 14)
    surf.rod((x, y, z_center - 0.55 * scale), (x, y, z_center + 0.55 * scale), 0.055 * scale, 'antique_gold_leaf', 12)
    surf.rod((x, y, z_center - 0.72 * scale), (x, y, z_center - 0.54 * scale), 0.088 * scale, 'crystal_glass', 12)
    tiers = [
        (0.88 * scale, 0.05 * scale, 12),
        (0.58 * scale, 0.38 * scale, 8),
        (0.46 * scale, -0.32 * scale, 6),
    ]
    for rad, dz, n_bulbs in tiers:
        zt = z_center + dz
        ring_pts = [(x + rad * cos(2 * pi * i / 20), y + rad * sin(2 * pi * i / 20), zt) for i in range(21)]
        for i in range(20):
            surf.rod(ring_pts[i], ring_pts[i + 1], 0.028 * scale, 'antique_gold_leaf', 6)
            mx, my = ring_pts[i][0], ring_pts[i][1]
            surf.rod((mx, my, zt - 0.02), (mx, my, zt - 0.22 * scale), 0.015 * scale, 'crystal_glass', 6)
        for k in range(n_bulbs):
            a = 2 * pi * k / n_bulbs
            bx, by = x + (rad + 0.06 * scale) * cos(a), y + (rad + 0.06 * scale) * sin(a)
            surf.rod((x, y, zt - 0.04 * scale), (bx, by, zt), 0.013 * scale, 'antique_gold_leaf', 6)
            # 鎏金小烛碟 + 纤细暖琥珀烛芯
            surf.rod((bx, by, zt - 0.01), (bx, by, zt + 0.02), 0.042 * scale, 'antique_gold_leaf', 10)
            surf.rod((bx, by, zt + 0.02), (bx, by, zt + 0.11 * scale), 0.016 * scale, 'piano_ivory', 8)
            surf.rod((bx, by, zt + 0.11 * scale), (bx, by, zt + 0.17 * scale), 0.020 * scale, 'chandelier_bulb', 8)
            _cap_z(surf, bx, by, zt + 0.17 * scale, 0.020 * scale, 'chandelier_bulb', up=True, segs=8)


# ==============================================================================
# 第 2 批（05–08 早期四专）定制实体展台与电影级片场中高模道具库
# ==============================================================================
def _add_plinth_top_deck(surf, hx, hy, mat_main, mat_recess=None, z_offset=0.0):
    """标准 v7 定制实体展台精准顶板：左半 [-0.555, 0.152]×[-0.277, 0.277] 留 z=1.014+z_offset 唱盘嵌槽，右半与四边齐平 z=1.039+z_offset 托住黄铜画架（12 号 pond=True 传入 z_offset=-0.16）。"""
    mr = mat_recess or mat_main
    surf.box(0.0, 0.0, 1.003 + z_offset, hx * 2.0, hy * 2.0, 0.022, mr)
    surf.box(0.5 * (0.152 + hx), 0.0, 1.0265 + z_offset, hx - 0.152, hy * 2.0, 0.025, mat_main)
    surf.box(0.5 * (-hx - 0.555), 0.0, 1.0265 + z_offset, hx - 0.555, hy * 2.0, 0.025, mat_main)
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (-hy - 0.277), 1.0265 + z_offset, 0.152 + 0.555, hy - 0.277, 0.025, mat_main)
    surf.box(0.5 * (-0.555 + 0.152), 0.5 * (0.277 + hy), 1.0265 + z_offset, 0.152 + 0.555, hy - 0.277, 0.025, mat_main)


# --- 05《苏打绿（同名）》台北绿意青春排练室道具与展台 ---
def add_sticker_crate_plinth(surf):
    """05 复古贴纸木箱实体展台：旧木板箱 + 暗铁包角 + 正背面精准 UV 映射乐队贴纸与演出票根。"""
    hx, hy, h_top = 0.642, 0.382, 1.039
    z_foot = 0.045
    # 4 只矮木块脚垫（抬离地面 4.5cm 彻底消除 Lightmap 箱底死黑框）
    for fx in (-hx + 0.09, hx - 0.09):
        for fy in (-hy + 0.08, hy - 0.08):
            surf.box(fx, fy, z_foot * 0.5, 0.10, 0.10, z_foot, 'riveted_iron')
    body_h = h_top - z_foot - 0.025
    zc = z_foot + body_h * 0.5
    # 主箱体四壁 + 横拼木条压线
    surf.box(0.0, -hy + 0.012, zc, hx * 2.0, 0.024, body_h, 'campus_crate_wood')
    surf.box(0.0, hy - 0.012, zc, hx * 2.0, 0.024, body_h, 'campus_crate_wood')
    surf.box(-hx + 0.012, 0.0, zc, 0.024, hy * 2.0, body_h, 'campus_crate_wood')
    surf.box(hx - 0.012, 0.0, zc, 0.024, hy * 2.0, body_h, 'campus_crate_wood')
    _add_plinth_top_deck(surf, hx, hy, 'campus_wainscot', 'campus_crate_wood')
    # 四角粗木竖条框与复古暗铁护角
    for sx in (-hx - 0.008, hx + 0.008):
        for sy in (-hy - 0.008, hy + 0.008):
            surf.box(sx, sy, z_foot + (h_top - z_foot) * 0.5, 0.048, 0.048, h_top - z_foot, 'campus_wainscot')
            for sz in (z_foot + 0.032, h_top - 0.032):
                surf.box(sx, sy, sz, 0.064, 0.064, 0.064, 'riveted_iron')
    for sz in (z_foot + 0.03, 0.52, h_top - 0.024):
        surf.box(0.0, -hy - 0.010, sz, hx * 2.0 + 0.03, 0.024, 0.042, 'campus_wainscot')
        surf.box(0.0, hy + 0.010, sz, hx * 2.0 + 0.03, 0.024, 0.042, 'campus_wainscot')
    # 两侧复古内嵌暗铁提手（提升侧面层次）
    for sx_s in (-1, 1):
        surf.box(sx_s * (hx + 0.012), 0.0, 0.58, 0.022, 0.20, 0.11, 'riveted_iron')
        surf.box(sx_s * (hx + 0.020), 0.0, 0.58, 0.012, 0.14, 0.028, 'chrome_metal')
    # 正背面清晰映射 3 张复古乐队贴纸/演出票根（self_titled_crate_art）
    for sy_sign in (-1, 1):
        yf = sy_sign * (hy + 0.016)
        cards = [(-0.37, 0.24, 0.52, 0.78, 0.0, 0.33),
                 (0.0, 0.25, 0.50, 0.80, 0.335, 0.665),
                 (0.37, 0.24, 0.53, 0.79, 0.67, 1.0)]
        for cx_c, cw, zb, zt, u0, u1 in cards:
            xl, xr = cx_c - cw * 0.5, cx_c + cw * 0.5
            if sy_sign < 0:
                surf.ribbon([(xl, yf, zb), (xr, yf, zb)], [(xl, yf, zt), (xr, yf, zt)],
                            'self_titled_crate_art', lambda k, side, a=u0, b=u1: ((a, b)[k], (0.04, 0.96)[side]))
            else:
                surf.ribbon([(xr, yf, zb), (xl, yf, zb)], [(xr, yf, zt), (xl, yf, zt)],
                            'self_titled_crate_art', lambda k, side, a=u0, b=u1: ((a, b)[k], (0.04, 0.96)[side]))


def add_soda_fridge(surf, glass_surf, cx, cy, z0, ang_deg=0.0):
    """05 荧光绿苏打水复古玻璃门冰柜（顶部灯箱牌 + 内部发光荧光绿背板 + 4 层搁架与 20 瓶绿玻璃汽水）。"""
    w, d, h = 0.92, 0.68, 2.06
    # 奶油白复古冰柜外壳（左右壁、背壁、顶箱与底部压缩机箱）
    _local_box(surf, cx, cy, z0 + 0.16, 0.0, 0.0, w, d, 0.32, 'fridge_white', ang_deg)
    _local_box(surf, cx, cy, z0 + h - 0.14, 0.0, 0.0, w, d, 0.28, 'fridge_white', ang_deg)
    _local_box(surf, cx, cy, z0 + 1.05, -w * 0.5 + 0.04, 0.0, 0.08, d, 1.48, 'fridge_white', ang_deg)
    _local_box(surf, cx, cy, z0 + 1.05, w * 0.5 - 0.04, 0.0, 0.08, d, 1.48, 'fridge_white', ang_deg)
    _local_box(surf, cx, cy, z0 + 1.05, 0.0, d * 0.5 - 0.04, w - 0.12, 0.08, 1.48, 'fridge_white', ang_deg)
    # 内部荧光绿背光灯板（营造标志性苏打绿青春微光）
    _local_box(surf, cx, cy, z0 + 1.05, 0.0, d * 0.5 - 0.09, w - 0.20, 0.02, 1.38, 'fridge_inner_green', ang_deg)
    # 顶部「SODA GREEN · 蘇打綠」发光灯箱广告牌（映射 soda_fridge_header）
    p0 = _rot_pt(cx, cy, -w * 0.44, -d * 0.5 - 0.008, z0 + h - 0.24, ang_deg)
    p1 = _rot_pt(cx, cy, w * 0.44, -d * 0.5 - 0.008, z0 + h - 0.24, ang_deg)
    p2 = _rot_pt(cx, cy, -w * 0.44, -d * 0.5 - 0.008, z0 + h - 0.03, ang_deg)
    p3 = _rot_pt(cx, cy, w * 0.44, -d * 0.5 - 0.008, z0 + h - 0.03, ang_deg)
    surf.ribbon([p0, p1], [p2, p3], 'soda_fridge_header', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    # 4 层金属搁架 + 20 瓶实心封顶荧光绿苏打水玻璃瓶
    for shelf_z in (0.42, 0.78, 1.14, 1.50):
        _local_box(surf, cx, cy, z0 + shelf_z, 0.0, 0.0, w - 0.18, d - 0.18, 0.018, 'chrome_metal', ang_deg)
        for bx in steps(-0.30, 0.30, 4):
            for by in (-0.12, 0.06):
                bp = _rot_pt(cx, cy, bx, by, z0 + shelf_z + 0.01, ang_deg)
                bt = _rot_pt(cx, cy, bx, by, z0 + shelf_z + 0.16, ang_deg)
                bn = _rot_pt(cx, cy, bx, by, z0 + shelf_z + 0.23, ang_deg)
                surf.rod(bp, bt, 0.032, 'soda_bottle_green', 10)
                surf.rod(bt, bn, 0.013, 'soda_bottle_green', 8)
                _cap_z(surf, bn[0], bn[1], bn[2], 0.014, 'chrome_metal', up=True, segs=8)
    # 门框与镀铬长把手 + 单通道透明玻璃门
    _local_box(surf, cx, cy, z0 + 1.05, -w * 0.46, -d * 0.5 - 0.015, 0.06, 0.04, 1.46, 'chrome_metal', ang_deg)
    _local_box(surf, cx, cy, z0 + 1.05, w * 0.46, -d * 0.5 - 0.015, 0.06, 0.04, 1.46, 'chrome_metal', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.34, 0.0, -d * 0.5 - 0.015, w - 0.04, 0.04, 0.05, 'chrome_metal', ang_deg)
    _local_box(surf, cx, cy, z0 + 1.76, 0.0, -d * 0.5 - 0.015, w - 0.04, 0.04, 0.05, 'chrome_metal', ang_deg)
    surf.rod(_rot_pt(cx, cy, -w * 0.42, -d * 0.5 - 0.06, z0 + 0.84, ang_deg),
             _rot_pt(cx, cy, -w * 0.42, -d * 0.5 - 0.06, z0 + 1.32, ang_deg), 0.016, 'chrome_metal', 10)
    g0 = _rot_pt(cx, cy, -w * 0.43, -d * 0.5 - 0.012, z0 + 0.36, ang_deg)
    g1 = _rot_pt(cx, cy, w * 0.43, -d * 0.5 - 0.012, z0 + 0.36, ang_deg)
    g2 = _rot_pt(cx, cy, w * 0.43, -d * 0.5 - 0.012, z0 + 1.74, ang_deg)
    g3 = _rot_pt(cx, cy, -w * 0.43, -d * 0.5 - 0.012, z0 + 1.74, ang_deg)
    glass_surf.quad(g0, g1, g2, g3, 'campus_glass')


def add_wooden_louver_window(surf, glass_surf, x_wall, yc, z0, z1, w=2.2):
    """05 台北校园老木百叶落地窗（厚木窗框 + 14 片微斜百叶片 + 透明玻璃）。"""
    zc, h = 0.5 * (z0 + z1), z1 - z0
    surf.box(x_wall, yc - w * 0.5, zc, 0.16, 0.10, h, 'campus_wainscot')
    surf.box(x_wall, yc + w * 0.5, zc, 0.16, 0.10, h, 'campus_wainscot')
    surf.box(x_wall, yc, z0, 0.24, w + 0.18, 0.10, 'campus_wainscot')
    surf.box(x_wall, yc, z1, 0.18, w + 0.16, 0.10, 'campus_wainscot')
    surf.box(x_wall, yc, zc, 0.10, 0.07, h - 0.10, 'campus_wainscot')
    # 上半段倾斜老木百叶片，下半段通透明亮透出台北绿意
    for lz in steps(z0 + h * 0.42, z1 - 0.14, 10):
        surf.box(x_wall + 0.04, yc, lz, 0.11, w - 0.12, 0.022, 'campus_wainscot')
    glass_surf.quad((x_wall - 0.03, yc - w * 0.48, z0 + 0.04), (x_wall - 0.03, yc + w * 0.48, z0 + 0.04),
                    (x_wall - 0.03, yc + w * 0.48, z1 - 0.04), (x_wall - 0.03, yc - w * 0.48, z1 - 0.04), 'campus_glass')


def add_mic_stand_and_amp(surf, cx, cy, z0, ang_deg=0.0):
    """05 排练室小型复古吉他音箱 + 落地话筒架 + 校园木圆凳。"""
    # 复古小吉他音箱
    _local_box(surf, cx, cy, z0 + 0.28, 0.0, 0.0, 0.58, 0.28, 0.52, 'amp_tolex', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.28, 0.0, -0.144, 0.50, 0.012, 0.40, 'speaker_grille', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.50, 0.0, -0.144, 0.50, 0.014, 0.06, 'amp_gold', ang_deg)
    # 落地镀铬斜臂话筒架
    mx, my, _ = _rot_pt(cx, cy, 0.65, -0.25, z0, ang_deg)
    surf.rod((mx, my, z0 + 0.02), (mx, my, z0 + 1.38), 0.014, 'chrome_metal', 8)
    for k in range(3):
        a = radians(ang_deg + k * 120.0)
        surf.rod((mx, my, z0 + 0.14), (mx + 0.24 * cos(a), my + 0.24 * sin(a), z0), 0.011, 'riveted_iron', 6)
    p_boom0 = _rot_pt(mx, my, -0.18, 0.16, z0 + 1.28, ang_deg)
    p_boom1 = _rot_pt(mx, my, 0.26, -0.22, z0 + 1.54, ang_deg)
    surf.rod(p_boom0, p_boom1, 0.010, 'chrome_metal', 8)
    surf.rod(p_boom1, (p_boom1[0], p_boom1[1], p_boom1[2] + 0.04), 0.030, 'chrome_metal', 12)
    _cap_z(surf, p_boom1[0], p_boom1[1], p_boom1[2] + 0.04, 0.030, 'chrome_metal', up=True, segs=12)


# --- 06《小宇宙》复古蒸汽朋克天文台 × 星图档案库道具与展台 ---
def add_brass_orrery_plinth(surf):
    """06 黄铜星仪台实体展台：深桃花心木仪座 + 拉丝黄铜刻度环与侧齿轮装饰 + 精准唱盘嵌槽顶面。"""
    hx, hy, h_top = 0.642, 0.382, 1.039
    z_foot = 0.048
    # 4 只古铜狮爪方座脚（抬离地面防 Lightmap 黑框）
    for fx in (-hx + 0.08, hx - 0.08):
        for fy in (-hy + 0.07, hy - 0.07):
            surf.box(fx, fy, z_foot * 0.5, 0.11, 0.11, z_foot, 'astro_bronze')
    body_h = h_top - z_foot - 0.025
    zc = z_foot + body_h * 0.5
    surf.box(0.0, -hy + 0.014, zc, hx * 2.0, 0.028, body_h, 'astro_mahogany')
    surf.box(0.0, hy - 0.014, zc, hx * 2.0, 0.028, body_h, 'astro_mahogany')
    surf.box(-hx + 0.014, 0.0, zc, 0.028, hy * 2.0, body_h, 'astro_mahogany')
    surf.box(hx - 0.014, 0.0, zc, 0.028, hy * 2.0, body_h, 'astro_mahogany')
    _add_plinth_top_deck(surf, hx, hy, 'astro_mahogany')
    # 四角黄铜圆柱角柱 + 顶底黄铜线脚框
    for sx in (-hx - 0.010, hx + 0.010):
        for sy in (-hy - 0.010, hy + 0.010):
            surf.rod((sx, sy, z_foot), (sx, sy, h_top), 0.032, 'astro_brass', 14)
    for sz in (z_foot + 0.025, 0.54, h_top - 0.022):
        surf.box(0.0, -hy - 0.012, sz, hx * 2.0 + 0.05, 0.026, 0.032, 'astro_brass')
        surf.box(0.0, hy + 0.012, sz, hx * 2.0 + 0.05, 0.026, 0.032, 'astro_brass')
        surf.box(-hx - 0.012, 0.0, sz, 0.026, hy * 2.0 + 0.05, 0.032, 'astro_brass')
        surf.box(hx + 0.012, 0.0, sz, 0.026, hy * 2.0 + 0.05, 0.032, 'astro_brass')
    # 正背面中央古典黄铜天文齿轮圆徽（实心封盖）
    for sy_sign in (-1, 1):
        yf = sy_sign * (hy + 0.022)
        if sy_sign < 0:
            _solid_disc_facing_neg_y(surf, 0.0, yf, 0.54, 0.16, 'astro_copper', 24)
            _solid_disc_facing_neg_y(surf, 0.0, yf - 0.008, 0.54, 0.10, 'astro_brass', 20)
        for k in range(12):
            a = 2 * pi * k / 12
            surf.box(0.165 * cos(a), yf, 0.54 + 0.165 * sin(a), 0.032, 0.020, 0.032, 'astro_brass')


def add_grand_armillary_orrery(surf, root, m, cx, cy, z_center, z_ceil, radius=2.05):
    """06 天文台穹顶下巨型多层同心旋转黄铜星象仪 + 悬浮发光宇宙星系玻璃球 + 轨道行星。"""
    # 穹顶悬挂粗青铜主吊轴与机械齿轮冠
    surf.rod((cx, cy, z_center + radius * 0.85), (cx, cy, z_ceil + 0.1), 0.042, 'astro_bronze', 12)
    surf.rod((cx, cy, z_center + radius * 0.82), (cx, cy, z_center + radius * 0.96), 0.18, 'astro_brass', 18)
    _cap_z(surf, cx, cy, z_center + radius * 0.82, 0.18, 'astro_brass', up=False, segs=18)

    def add_ring(rad, tilt_x, tilt_y, thick, height, mat_key):
        tx, ty = radians(tilt_x), radians(tilt_y)
        cx_t, sx_t = cos(tx), sin(tx)
        cy_t, sy_t = cos(ty), sin(ty)

        def pt(r, a, dz):
            px, py, pz = r * cos(a), r * sin(a), dz
            y1 = py * cx_t - pz * sx_t
            z1 = py * sx_t + pz * cx_t
            x2 = px * cy_t + z1 * sy_t
            z2 = -px * sy_t + z1 * cy_t
            return (cx + x2, cy + y1, z_center + z2)

        angs = steps(0, 2 * pi, 64)
        ri, ro = rad - thick * 0.5, rad + thick * 0.5
        zl, zh = -height * 0.5, height * 0.5
        for (ra, za), (rb, zb) in (((ri, zl), (ro, zl)), ((ro, zl), (ro, zh)), ((ro, zh), (ri, zh)), ((ri, zh), (ri, zl))):
            surf.ribbon([pt(ra, a, za) for a in angs], [pt(rb, a, zb) for a in angs], mat_key)
        return pt

    p_out = add_ring(radius, 14, -10, 0.036, 0.085, 'astro_brass')
    p_mid = add_ring(radius * 0.76, -24, 16, 0.030, 0.068, 'astro_copper')
    p_in = add_ring(radius * 0.52, 32, 22, 0.026, 0.056, 'astro_brass')
    add_ring(radius * 0.92, 90, 0, 0.024, 0.052, 'astro_bronze')
    # 贯穿斜极轴（黄铜长轴 + 箭尾）
    surf.rod((cx - 0.65, cy - 0.45, z_center - radius * 0.72),
             (cx + 0.65, cy + 0.45, z_center + radius * 0.72), 0.018, 'astro_brass', 10)
    # 中心悬浮发光宇宙星系玻璃球 + 轨道行星
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.34, location=(cx, cy, z_center))
    orb = bpy.context.active_object
    orb.name = 'CosmosGalaxyOrb'
    orb.data.materials.append(m['galaxy_orb_glow'])
    orb.data.shade_smooth()
    orb.parent = root
    for idx, (fn, r_orb, ang_d, size_p, mkey) in enumerate((
        (p_out, radius, 25, 0.095, 'astro_copper'),
        (p_out, radius, 205, 0.075, 'astro_brass'),
        (p_mid, radius * 0.76, 115, 0.085, 'astro_bronze'),
        (p_mid, radius * 0.76, 300, 0.068, 'astro_copper'),
        (p_in, radius * 0.52, 48, 0.065, 'astro_brass'),
    )):
        loc = fn(r_orb, radians(ang_d), 0.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=size_p, location=loc)
        pl = bpy.context.active_object
        pl.name = f'CosmosPlanet_{idx}'
        pl.data.materials.append(m[mkey])
        pl.data.shade_smooth()
        pl.parent = root


def add_brass_telescope(surf, cx, cy, z0, ang_deg=0.0):
    """06 复古古铜折射天文望远镜（红木三脚架 + 赤道仪云台 + 多段拉丝黄铜镜筒 + 寻星镜）。"""
    # 红木三脚架与黄铜脚尖
    hub = (cx, cy, z0 + 1.28)
    for k in range(3):
        a = radians(ang_deg + k * 120.0 + 30.0)
        foot = (cx + 0.58 * cos(a), cy + 0.58 * sin(a), z0)
        surf.rod(hub, foot, 0.026, 'astro_mahogany', 8)
        surf.rod((cx + 0.30 * cos(a), cy + 0.30 * sin(a), z0 + 0.62), (cx, cy, z0 + 0.58), 0.012, 'astro_brass', 6)
    surf.rod((cx, cy, z0 + 1.22), (cx, cy, z0 + 1.48), 0.068, 'astro_bronze', 14)
    _cap_z(surf, cx, cy, z0 + 1.48, 0.068, 'astro_bronze', up=True, segs=14)
    # 仰角 28° 折射黄铜主镜筒（多段台阶收口 + 实心镜片封盖）
    p_eye = _rot_pt(cx, cy, 0.0, -0.78, z0 + 1.12, ang_deg)
    p_mid = _rot_pt(cx, cy, 0.0, 0.0, z0 + 1.50, ang_deg)
    p_obj = _rot_pt(cx, cy, 0.0, 1.05, z0 + 2.02, ang_deg)
    p_dew = _rot_pt(cx, cy, 0.0, 1.26, z0 + 2.12, ang_deg)
    surf.rod(p_eye, p_mid, 0.052, 'astro_copper', 16)
    surf.rod(p_mid, p_obj, 0.088, 'astro_brass', 18)
    surf.rod(p_obj, p_dew, 0.104, 'astro_brass', 18)
    # 侧挂小寻星镜
    f0 = _rot_pt(cx, cy, 0.12, -0.20, z0 + 1.54, ang_deg)
    f1 = _rot_pt(cx, cy, 0.12, 0.42, z0 + 1.84, ang_deg)
    surf.rod(f0, f1, 0.026, 'astro_brass', 10)


def add_curved_archive_bookshelf(surf, r_wall, a0_deg, a1_deg, z0, z1, with_ladder=False, seed=606):
    """06 弧形深桃花心木星图档案书架 + 错落精装古籍 + 黄铜滑轨（可选旋转滑动黄铜书梯）。"""
    rng = Random(seed)
    segs = max(4, int(abs(a1_deg - a0_deg) / 10.0))
    angs = steps(a0_deg, a1_deg, segs)
    r_in = r_wall - 0.46
    # 立柱隔板与 7 层搁板
    for a in angs:
        rad = radians(a)
        px, py = (r_wall - 0.23) * sin(rad), (r_wall - 0.23) * cos(rad)
        surf.box(px, py, 0.5 * (z0 + z1), 0.055, 0.44, z1 - z0, 'astro_mahogany', angle=a)
    shelves = steps(z0 + 0.12, z1 - 0.08, 7)
    book_mats = ('astro_book_red', 'astro_book_green', 'astro_book_tan', 'astro_book_dark', 'astro_mahogany')
    for s_idx, sz in enumerate(shelves):
        for i in range(len(angs) - 1):
            am = 0.5 * (angs[i] + angs[i + 1])
            da = abs(angs[i + 1] - angs[i])
            arc_w = radians(da) * (r_wall - 0.23)
            rad = radians(am)
            px, py = (r_wall - 0.23) * sin(rad), (r_wall - 0.23) * cos(rad)
            surf.box(px, py, sz, arc_w, 0.42, 0.04, 'astro_mahogany', angle=am)
            # 书架内排布高低错落、前后微差、带烫金腰线的复古古籍（告别纯色乐高方块墙！）
            if s_idx < len(shelves) - 1:
                sh_h = shelves[s_idx + 1] - sz - 0.05
                n_bk = 8
                for b_k in range(n_bk):
                    if rng.random() < 0.09:
                        continue
                    frac = (b_k + 0.5) / n_bk
                    ba = radians(angs[i] + frac * (angs[i + 1] - angs[i]))
                    bh = sh_h * rng.uniform(0.54, 0.90)
                    bw = (arc_w / n_bk) * rng.uniform(0.68, 0.94)
                    r_bk = r_wall - 0.24 + rng.uniform(-0.028, 0.028)
                    bx, by = r_bk * sin(ba), r_bk * cos(ba)
                    surf.box(bx, by, sz + 0.02 + bh * 0.5, bw, 0.22, bh, rng.choice(book_mats), angle=degrees(ba))
                    # 书脊烫金细腰线
                    if rng.random() < 0.55:
                        gx, gy = (r_bk - 0.115) * sin(ba), (r_bk - 0.115) * cos(ba)
                        surf.box(gx, gy, sz + 0.02 + bh * 0.72, bw * 0.92, 0.012, 0.016, 'astro_brass', angle=degrees(ba))
    # 顶部黄铜滚动滑轨
    for i in range(len(angs) - 1):
        a_a, a_b = radians(angs[i]), radians(angs[i + 1])
        surf.rod((r_in * sin(a_a), r_in * cos(a_a), z1 - 0.22),
                 (r_in * sin(a_b), r_in * cos(a_b), z1 - 0.22), 0.018, 'astro_brass', 8)
    if with_ladder:
        la = radians(0.5 * (a0_deg + a1_deg))
        ca, sa = cos(la), sin(la)
        # 靠架微斜黄铜双轨书梯（11 级防滑踏棍）
        for side in (-0.22, 0.22):
            tx, ty = side * ca, -side * sa
            p_top = ((r_in - 0.02) * sa + tx, (r_in - 0.02) * ca + ty, z1 - 0.20)
            p_bot = ((r_in - 0.62) * sa + tx, (r_in - 0.62) * ca + ty, z0)
            surf.rod(p_top, p_bot, 0.018, 'astro_brass', 8)
        for rz in steps(z0 + 0.28, z1 - 0.45, 10):
            frac = (rz - z0) / max(0.1, z1 - 0.20 - z0)
            rr = (r_in - 0.62) + frac * 0.60
            p_l = (rr * sa - 0.22 * ca, rr * ca + 0.22 * sa, rz)
            p_r = (rr * sa + 0.22 * ca, rr * ca - 0.22 * sa, rz)
            surf.rod(p_l, p_r, 0.012, 'astro_brass', 6)


def add_chart_table_and_lamp(surf, cx, cy, z0, ang_deg=0.0):
    """06 星图长桌（铺设古典星图卷轴）+ 复古绿玻璃银行家台灯。"""
    w, d, h = 1.65, 0.86, 0.78
    _local_box(surf, cx, cy, z0 + h - 0.03, 0.0, 0.0, w, d, 0.06, 'astro_mahogany', ang_deg)
    for sx in (-w * 0.44, w * 0.44):
        for sy in (-d * 0.40, d * 0.40):
            surf.rod(_rot_pt(cx, cy, sx, sy, z0, ang_deg), _rot_pt(cx, cy, sx, sy, z0 + h - 0.04, ang_deg), 0.034, 'astro_mahogany', 10)
    # 桌面展开的古典铜版星图（精确映射 cosmos_star_chart）
    p0 = _rot_pt(cx, cy, -0.58, -0.30, z0 + h + 0.005, ang_deg)
    p1 = _rot_pt(cx, cy, 0.58, -0.30, z0 + h + 0.005, ang_deg)
    p2 = _rot_pt(cx, cy, -0.58, 0.30, z0 + h + 0.005, ang_deg)
    p3 = _rot_pt(cx, cy, 0.58, 0.30, z0 + h + 0.005, ang_deg)
    surf.ribbon([p0, p1], [p2, p3], 'cosmos_star_chart', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    # 复古翡翠绿玻璃银行家台灯
    lx, ly, _ = _rot_pt(cx, cy, 0.56, 0.20, z0 + h, ang_deg)
    surf.rod((lx, ly, z0 + h), (lx, ly, z0 + h + 0.03), 0.085, 'astro_brass', 14)
    _cap_z(surf, lx, ly, z0 + h + 0.03, 0.085, 'astro_brass', up=True, segs=14)
    surf.rod((lx, ly, z0 + h + 0.03), (lx, ly, z0 + h + 0.36), 0.014, 'astro_brass', 8)
    _local_box(surf, cx, cy, z0 + h + 0.36, 0.56, 0.20, 0.24, 0.13, 0.09, 'banker_lamp_green', ang_deg)


# --- 07《无与伦比的美丽》莫奈睡莲玻璃花房道具与展台（严禁绵羊与毛线）---
def add_cast_iron_flower_plinth(surf):
    """07 维多利亚墨绿铸铁雕花玻璃花几实体展台（纤细弧拱铸铁腿架 + 温润浅石顶板与精准唱盘嵌槽）。"""
    hx, hy, h_top = 0.642, 0.382, 1.039
    z_foot = 0.045
    # 底部四脚铸铁球座与下层镂空横档
    for sx in (-hx + 0.02, hx - 0.02):
        for sy in (-hy + 0.02, hy - 0.02):
            surf.rod((sx, sy, 0.0), (sx, sy, h_top - 0.03), 0.026, 'iron_sage_green', 12)
            surf.rod((sx, sy, 0.0), (sx, sy, 0.055), 0.040, 'iron_sage_dark', 12)
    # 铸铁雕花弧拱围裙与交叉卷草斜撑（优雅通透绝非厚重实心石块！）
    for sz in (0.18, 0.90):
        surf.rod((-hx + 0.02, -hy + 0.02, sz), (hx - 0.02, -hy + 0.02, sz), 0.018, 'iron_sage_green', 8)
        surf.rod((-hx + 0.02, hy - 0.02, sz), (hx - 0.02, hy - 0.02, sz), 0.018, 'iron_sage_green', 8)
        surf.rod((-hx + 0.02, -hy + 0.02, sz), (-hx + 0.02, hy - 0.02, sz), 0.018, 'iron_sage_green', 8)
        surf.rod((hx - 0.02, -hy + 0.02, sz), (hx - 0.02, hy - 0.02, sz), 0.018, 'iron_sage_green', 8)
    for sy_s in (-hy + 0.02, hy - 0.02):
        surf.rod((-hx + 0.02, sy_s, 0.18), (0.0, sy_s, 0.90), 0.013, 'iron_sage_green', 6)
        surf.rod((hx - 0.02, sy_s, 0.18), (0.0, sy_s, 0.90), 0.013, 'iron_sage_green', 6)
        surf.rod((-hx + 0.02, sy_s, 0.90), (0.0, sy_s, 0.18), 0.013, 'iron_sage_green', 6)
        surf.rod((hx - 0.02, sy_s, 0.90), (0.0, sy_s, 0.18), 0.013, 'iron_sage_green', 6)
        # 中心铸铁玫瑰圆徽
        for k in range(16):
            a0, a1 = 2 * pi * k / 16, 2 * pi * (k + 1) / 16
            surf.rod((0.14 * cos(a0), sy_s, 0.54 + 0.14 * sin(a0)),
                     (0.14 * cos(a1), sy_s, 0.54 + 0.14 * sin(a1)), 0.012, 'iron_sage_green', 6)
    # 顶板下缘一圈墨绿铸铁包边 + 精准唱盘嵌槽浅暖石台面
    surf.box(0.0, -hy - 0.008, 1.016, hx * 2.0 + 0.04, 0.024, 0.048, 'iron_sage_green')
    surf.box(0.0, hy + 0.008, 1.016, hx * 2.0 + 0.04, 0.024, 0.048, 'iron_sage_green')
    surf.box(-hx - 0.008, 0.0, 1.016, 0.024, hy * 2.0 + 0.04, 0.048, 'iron_sage_green')
    surf.box(hx + 0.008, 0.0, 1.016, 0.024, hy * 2.0 + 0.04, 0.048, 'iron_sage_green')
    _add_plinth_top_deck(surf, hx, hy, 'monet_stone_tile', 'iron_sage_dark')


def add_french_tea_gazebo(surf, cx, cy, z0, rad=1.55, h_col=2.55):
    """07 水畔法式墨绿铸铁雕花花茶凉亭（六柱镂空弧拱 + 穹顶肋骨 + 法式铁圆桌与双藤椅）。"""
    cols = [(cx + rad * cos(2 * pi * i / 6), cy + rad * sin(2 * pi * i / 6)) for i in range(6)]
    for x, y in cols:
        surf.rod((x, y, z0), (x, y, z0 + h_col), 0.036, 'iron_sage_green', 10)
        surf.rod((x, y, z0), (x, y, z0 + 0.18), 0.056, 'iron_sage_dark', 10)
    # 六边环形铸铁顶圈 + 弧形穹顶肋骨与尖顶
    for i in range(6):
        xa, ya = cols[i]
        xb, yb = cols[(i + 1) % 6]
        surf.rod((xa, ya, z0 + h_col), (xb, yb, z0 + h_col), 0.032, 'iron_sage_green', 8)
        surf.rod((xa, ya, z0 + h_col - 0.24), (xb, yb, z0 + h_col - 0.24), 0.020, 'iron_sage_green', 6)
        # 优雅弯拱穹顶肋条
        pts = []
        for s in range(7):
            t = s / 6.0
            rr = rad * cos(t * pi * 0.5)
            zz = z0 + h_col + 1.05 * sin(t * pi * 0.5)
            ang = 2 * pi * i / 6
            pts.append((cx + rr * cos(ang), cy + rr * sin(ang), zz))
        for s in range(6):
            surf.rod(pts[s], pts[s + 1], 0.022, 'iron_sage_green', 6)
    surf.rod((cx, cy, z0 + h_col + 1.00), (cx, cy, z0 + h_col + 1.38), 0.024, 'iron_sage_green', 8)
    # 凉亭中央法式锻铁雕花花茶圆桌 + 白瓷茶壶双茶杯 + 两把法式镂空弧背锻铁花园椅（告别简模方板椅！）
    surf.rod((cx, cy, z0 + 0.06), (cx, cy, z0 + 0.74), 0.028, 'iron_sage_green', 10)
    for k in range(3):
        ka = radians(k * 120.0 + 30.0)
        surf.rod((cx, cy, z0 + 0.22), (cx + 0.34 * cos(ka), cy + 0.34 * sin(ka), z0), 0.018, 'iron_sage_green', 8)
    surf.rod((cx, cy, z0 + 0.73), (cx, cy, z0 + 0.765), 0.46, 'iron_sage_green', 24)
    _cap_z(surf, cx, cy, z0 + 0.768, 0.43, 'monet_stone_tile', up=True, segs=24)
    # 桌面复古白瓷茶壶与两只茶杯
    surf.rod((cx - 0.06, cy + 0.04, z0 + 0.77), (cx - 0.06, cy + 0.04, z0 + 0.90), 0.065, 'porcelain_white', 14)
    _cap_z(surf, cx - 0.06, cy + 0.04, z0 + 0.90, 0.055, 'porcelain_white', up=True, segs=14)
    for tx_c, ty_c in ((0.16, -0.06), (-0.22, -0.08)):
        surf.rod((cx + tx_c, cy + ty_c, z0 + 0.77), (cx + tx_c, cy + ty_c, z0 + 0.83), 0.036, 'porcelain_white', 12)
        _cap_z(surf, cx + tx_c, cy + ty_c, z0 + 0.83, 0.036, 'porcelain_white', up=True, segs=12)
    for sx_c, ang_c in ((-0.76, -82.0), (0.76, 82.0)):
        px, py = cx + sx_c, cy - 0.08
        # 圆形锻铁座圈 + 饱满亚麻软垫
        surf.rod((px, py, z0 + 0.43), (px, py, z0 + 0.46), 0.23, 'iron_sage_green', 16)
        surf.rod((px, py, z0 + 0.45), (px, py, z0 + 0.49), 0.21, 'linen_cushion', 16)
        _cap_z(surf, px, py, z0 + 0.49, 0.21, 'linen_cushion', up=True, segs=16)
        for k in range(4):
            ka = radians(k * 90.0 + 45.0)
            surf.rod((px + 0.21 * cos(ka), py + 0.21 * sin(ka), z0),
                     (px + 0.17 * cos(ka), py + 0.17 * sin(ka), z0 + 0.45), 0.014, 'iron_sage_green', 6)
        # 优雅法式半圆弧形锻铁镂空卷草靠背（12 段弯铁弧拱 + 中心心形/圆环镂空雕花）
        n_b = 12
        back_pts = []
        for s in range(n_b + 1):
            t = pi * (s / n_b)
            lx = -0.21 * cos(t)
            lz = 0.46 + 0.42 * sin(t)
            ly = 0.20 + 0.05 * sin(t)
            back_pts.append(_rot_pt(px, py, lx, ly, z0 + lz, ang_c))
        for s in range(n_b):
            surf.rod(back_pts[s], back_pts[s + 1], 0.014, 'iron_sage_green', 8)
        # 靠背内部精致对称卷草细铁丝
        for lx_s in (-0.11, 0.0, 0.11):
            p_lo = _rot_pt(px, py, lx_s, 0.20, z0 + 0.46, ang_c)
            p_hi = _rot_pt(px, py, lx_s * 0.65, 0.24, z0 + 0.80, ang_c)
            surf.rod(p_lo, p_hi, 0.009, 'iron_sage_green', 6)
        c_ring = [_rot_pt(px, py, 0.085 * cos(2 * pi * i / 12), 0.23, z0 + 0.68 + 0.085 * sin(2 * pi * i / 12), ang_c) for i in range(13)]
        for i in range(12):
            surf.rod(c_ring[i], c_ring[i + 1], 0.008, 'iron_sage_green', 6)


def add_water_lily_cluster(surf, cx, cy, z_water, scale=1.0, bloom_mat='lily_bloom_pink', seed=71):
    """07 莫奈睡莲浮叶群与多层立体睡莲花。"""
    rng = Random(seed)
    # 3 片带 V 形缺口的碧绿睡莲浮叶
    for k in range(3):
        ox = rng.uniform(-0.42, 0.42) * scale
        oy = rng.uniform(-0.36, 0.36) * scale
        rad = rng.uniform(0.18, 0.28) * scale
        rot0 = rng.uniform(0, 2 * pi)
        segs = 14
        c_pt = (cx + ox, cy + oy, z_water + 0.008)
        pts = [(cx + ox + rad * cos(rot0 + 0.28 + (2 * pi - 0.56) * i / segs),
                cy + oy + rad * sin(rot0 + 0.28 + (2 * pi - 0.56) * i / segs),
                z_water + 0.008) for i in range(segs + 1)]
        for i in range(segs):
            surf.quad(c_pt, pts[i], pts[i + 1], c_pt, 'lily_pad_green')
    # 1 朵 12 瓣内外双层立体睡莲花 + 金黄花蕊
    fx, fy = cx + rng.uniform(-0.14, 0.14) * scale, cy + rng.uniform(-0.14, 0.14) * scale
    for layer, (n_p, r_p, h_p) in enumerate(((8, 0.13 * scale, 0.055 * scale), (6, 0.085 * scale, 0.085 * scale))):
        for i in range(n_p):
            a = 2 * pi * i / n_p + layer * 0.4
            ca, sa = cos(a), sin(a)
            p_base = (fx + 0.02 * ca, fy + 0.02 * sa, z_water + 0.015)
            p_l = (fx + r_p * 0.55 * ca - 0.032 * scale * sa, fy + r_p * 0.55 * sa + 0.032 * scale * ca, z_water + 0.015 + h_p * 0.55)
            p_r = (fx + r_p * 0.55 * ca + 0.032 * scale * sa, fy + r_p * 0.55 * sa - 0.032 * scale * ca, z_water + 0.015 + h_p * 0.55)
            p_tip = (fx + r_p * ca, fy + r_p * sa, z_water + 0.015 + h_p)
            surf.quad(p_base, p_l, p_tip, p_r, bloom_mat)
    surf.rod((fx, fy, z_water + 0.015), (fx, fy, z_water + 0.065 * scale), 0.028 * scale, 'lily_stamen_gold', 8)
    _cap_z(surf, fx, fy, z_water + 0.065 * scale, 0.028 * scale, 'lily_stamen_gold', up=True, segs=8)


# --- 08《陪我歌唱》深胡桃木声学雨夜琴房豪华精装道具与展台 ---
def add_walnut_piano_cabinet_plinth(surf):
    """08 深胡桃木声学琴柜实体展台（呼应四周竖格栅 + 细拉丝黄铜腰线 + 精准唱盘嵌槽顶面）。"""
    hx, hy, h_top = 0.642, 0.382, 1.039
    z_foot = 0.048
    # 内收暗黄铜底座（抬离水磨石地面防 Lightmap 黑框）
    surf.box(0.0, 0.0, z_foot * 0.5, hx * 1.82, hy * 1.76, z_foot, 'brass_rod')
    body_h = h_top - z_foot - 0.025
    zc = z_foot + body_h * 0.5
    surf.box(0.0, -hy + 0.014, zc, hx * 2.0, 0.028, body_h, 'walnut_gloss')
    surf.box(0.0, hy - 0.014, zc, hx * 2.0, 0.028, body_h, 'walnut_gloss')
    surf.box(-hx + 0.014, 0.0, zc, 0.028, hy * 2.0, body_h, 'walnut_gloss')
    surf.box(hx - 0.014, 0.0, zc, 0.028, hy * 2.0, body_h, 'walnut_gloss')
    _add_plinth_top_deck(surf, hx, hy, 'walnut_gloss')
    # 正背面精致竖向声学胡桃木细格栅 + 上下拉丝黄铜压线
    for sy_sign in (-1, 1):
        yf = sy_sign * (hy + 0.012)
        for sx in steps(-hx + 0.07, hx - 0.07, 13):
            surf.box(sx, yf, zc, 0.024, 0.020, body_h - 0.08, 'walnut_gloss')
        for sz in (z_foot + 0.03, h_top - 0.03):
            surf.box(0.0, sy_sign * (hy + 0.016), sz, hx * 2.0 + 0.02, 0.016, 0.018, 'brass')


def add_upright_piano(surf, cx, cy, z0, ang_deg=0.0):
    """08 高精度黑色烤漆立式钢琴（立体黑白键盘 + 双页五线谱 + 三黄铜脚踏板 + 琴凳）。"""
    w, d, h = 1.52, 0.62, 1.30
    # 主琴箱体（上下门板 + 钢琴顶盖）
    _local_box(surf, cx, cy, z0 + h * 0.5, 0.0, 0.04, w, d - 0.10, h, 'piano_ebony', ang_deg)
    _local_box(surf, cx, cy, z0 + h + 0.02, 0.0, 0.02, w + 0.04, d - 0.06, 0.04, 'piano_ebony', ang_deg)
    # 突出键盘盒 + 双侧腿柱
    _local_box(surf, cx, cy, z0 + 0.72, 0.0, -0.22, w - 0.02, 0.30, 0.14, 'piano_ebony', ang_deg)
    for sx in (-w * 0.44, w * 0.44):
        _local_box(surf, cx, cy, z0 + 0.34, sx, -0.30, 0.075, 0.085, 0.68, 'piano_ebony', ang_deg)
    # 30 枚立体黑白钢琴键
    _local_box(surf, cx, cy, z0 + 0.805, 0.0, -0.26, 1.34, 0.17, 0.026, 'piano_ivory', ang_deg)
    for k_idx in range(30):
        if k_idx % 7 in (2, 6):
            continue
        kx = -0.61 + k_idx * (1.22 / 29.0)
        _local_box(surf, cx, cy, z0 + 0.830, kx, -0.22, 0.022, 0.105, 0.028, 'piano_ebony', ang_deg)
    # 谱架与真实双页五线谱（sheet_music）
    p0 = _rot_pt(cx, cy, -0.32, -0.22, z0 + 0.90, ang_deg)
    p1 = _rot_pt(cx, cy, 0.32, -0.22, z0 + 0.90, ang_deg)
    p2 = _rot_pt(cx, cy, -0.32, -0.18, z0 + 1.16, ang_deg)
    p3 = _rot_pt(cx, cy, 0.32, -0.18, z0 + 1.16, ang_deg)
    surf.ribbon([p0, p1], [p2, p3], 'sheet_music', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    # 底部 3 枚拉丝黄铜脚踏板
    for px in (-0.11, 0.0, 0.11):
        _local_box(surf, cx, cy, z0 + 0.07, px, -0.24, 0.032, 0.14, 0.022, 'brass', ang_deg)
    # 配套胡桃木真皮琴凳
    _local_box(surf, cx, cy, z0 + 0.48, 0.0, -0.78, 0.78, 0.36, 0.085, 'leather_caramel_sofa', ang_deg)
    for sx in (-0.33, 0.33):
        for sy in (-0.13, 0.13):
            _local_box(surf, cx, cy, z0 + 0.23, sx, -0.78 + sy, 0.045, 0.045, 0.46, 'piano_ebony', ang_deg)


def add_vinyl_record_cabinet(surf, x_wall, yc, z0, length=4.2, height=2.15, normal_x=1.0, seed=808):
    """08 整墙暖背光深胡桃木黑胶唱片柜（密集极薄 12 寸唱片脊 + 4 格正面斜靠展示专辑封面与半露黑胶碟片）。"""
    rng = Random(seed)
    depth = 0.42
    cx = x_wall + normal_x * (depth * 0.5)
    surf.box(x_wall + normal_x * 0.02, yc, z0 + height * 0.5, 0.04, length, height, 'walnut_gloss')
    zs = steps(z0 + 0.08, z0 + height - 0.04, 4)
    ys = steps(yc - length * 0.5 + 0.04, yc + length * 0.5 - 0.04, 4)
    for sz in zs:
        surf.box(cx, yc, sz, depth, length, 0.038, 'walnut_gloss')
    for sy in ys:
        surf.box(cx, sy, z0 + height * 0.5, depth, 0.038, height, 'walnut_gloss')
    mats = ('vinyl_spine_a', 'vinyl_spine_b', 'vinyl_spine_c', 'vinyl_spine_d', 'piano_ebony', 'piano_ivory')
    featured = {(2, 1): 'vinyl_cover_1', (2, 2): 'vinyl_cover_2', (1, 1): 'vinyl_cover_3', (1, 2): 'vinyl_cover_4'}
    for j in range(len(zs) - 1):
        zb, zt = zs[j] + 0.02, zs[j + 1] - 0.02
        for i in range(len(ys) - 1):
            ya, yb = ys[i] + 0.03, ys[i + 1] - 0.03
            ym = 0.5 * (ya + yb)
            surf.box(x_wall + normal_x * 0.08, ym, zt - 0.012, 0.025, (yb - ya) - 0.06, 0.015, 'shelf_warm_glow')
            if (j, i) in featured:
                # 12 寸斜靠正面展示的真实黑胶封套（0.34m×0.34m）+ 右侧露半截黑色黑胶圆盘
                cov_mat = featured[(j, i)]
                xf_bot = x_wall + normal_x * 0.30
                xf_top = x_wall + normal_x * 0.22
                y_l, y_r = ym - 0.17, ym + 0.17
                z_b, z_t = zb + 0.01, zb + 0.35
                if normal_x < 0:
                    surf.ribbon([(xf_bot, y_l, z_b), (xf_bot, y_r, z_b)],
                                [(xf_top, y_l, z_t), (xf_top, y_r, z_t)],
                                cov_mat, lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
                else:
                    surf.ribbon([(xf_bot, y_r, z_b), (xf_bot, y_l, z_b)],
                                [(xf_top, y_r, z_t), (xf_top, y_l, z_t)],
                                cov_mat, lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
                # 半露出的黑色 12 寸黑胶碟片（朝室内）
                _cap_x(surf, x_wall + normal_x * 0.24, ym + 0.14, zb + 0.18, 0.155, 'piano_ebony', pos_x=(normal_x > 0), segs=20)
            else:
                # 极薄密集 12 寸黑胶唱片脊（24 张/格，彻底告别粗厚书脊！）
                n_rec = 24
                for k in range(n_rec):
                    ry = ya + 0.03 + (k / n_rec) * (yb - ya - 0.06)
                    surf.box(x_wall + normal_x * 0.22, ry, zb + 0.165, 0.32, 0.008, 0.325, rng.choice(mats))


def add_caramel_sofa_and_tube_amp(surf, cx, cy, z0, ang_deg=0.0):
    """08 复古圆润软包焦糖真皮双人沙发（圆柱扶手+弧面靠包+双抱枕）+ 胡桃木茶几 + 专业多管暖橙胆机功放。"""
    # 胡桃木底框与锥腿
    _local_box(surf, cx, cy, z0 + 0.16, 0.0, 0.0, 1.88, 0.86, 0.09, 'walnut_gloss', ang_deg)
    for sx in (-0.86, 0.86):
        for sy in (-0.36, 0.36):
            surf.rod(_rot_pt(cx, cy, sx, sy, z0, ang_deg), _rot_pt(cx, cy, sx, sy, z0 + 0.16, ang_deg), 0.026, 'walnut_gloss', 8)
        # 圆润真皮扶手（主体 + 顶部光滑半圆滚筒包边，告别 90° 硬直方块！）
        _local_box(surf, cx, cy, z0 + 0.38, sx, -0.02, 0.16, 0.82, 0.34, 'leather_caramel_sofa', ang_deg)
        surf.rod(_rot_pt(cx, cy, sx, -0.42, z0 + 0.55, ang_deg),
                 _rot_pt(cx, cy, sx, 0.38, z0 + 0.55, ang_deg), 0.088, 'leather_caramel_sofa', 14)
    # 圆润软包双坐垫（前沿加圆弧滚边 + 饱满弧面）+ 微后仰双软包靠背
    for sx_c in (-0.39, 0.39):
        _local_box(surf, cx, cy, z0 + 0.29, sx_c, -0.02, 0.74, 0.66, 0.17, 'leather_caramel_sofa', ang_deg)
        surf.rod(_rot_pt(cx, cy, sx_c - 0.36, -0.35, z0 + 0.29, ang_deg),
                 _rot_pt(cx, cy, sx_c + 0.36, -0.35, z0 + 0.29, ang_deg), 0.086, 'leather_caramel_sofa', 14)
        # 微仰饱满靠背垫 + 顶圆弧枕边
        _local_box(surf, cx, cy, z0 + 0.58, sx_c, 0.26, 0.73, 0.18, 0.40, 'leather_caramel_sofa', ang_deg)
        surf.rod(_rot_pt(cx, cy, sx_c - 0.35, 0.28, z0 + 0.78, ang_deg),
                 _rot_pt(cx, cy, sx_c + 0.35, 0.28, z0 + 0.78, ang_deg), 0.085, 'leather_caramel_sofa', 14)
    # 2 只撞色复古软抱枕（斜倚于两侧扶手角）
    _local_box(surf, cx, cy, z0 + 0.48, -0.64, 0.10, 0.14, 0.34, 0.34, 'pillow_cream', ang_deg + 16.0)
    _local_box(surf, cx, cy, z0 + 0.48, 0.64, 0.10, 0.14, 0.34, 0.34, 'pillow_sage', ang_deg - 18.0)

    # 前方深胡桃木茶几 + 专业高精真空管功放（暗枪灰机身 + 胡桃木侧板 + 后排 3 变压器罩 + 前排 4 枚深琥珀暖橙电子管！）
    tx, ty = 0.0, -1.06
    _local_box(surf, cx, cy, z0 + 0.40, tx, ty, 1.18, 0.58, 0.045, 'walnut_gloss', ang_deg)
    for sx in (-0.52, 0.52):
        for sy in (-0.22, 0.22):
            surf.rod(_rot_pt(cx, cy, tx + sx, ty + sy, z0, ang_deg),
                     _rot_pt(cx, cy, tx + sx, ty + sy, z0 + 0.39, ang_deg), 0.020, 'brass_rod', 8)
    # 专业胆机主体（宽 0.48m × 深 0.34m × 高 0.12m）
    ax, ay = tx - 0.08, ty
    _local_box(surf, cx, cy, z0 + 0.485, ax, ay, 0.44, 0.34, 0.12, 'tube_chassis', ang_deg)
    # 左右胡桃木倒角侧腮板 + 前面板拉丝黄铜条与双旋转音量钮
    _local_box(surf, cx, cy, z0 + 0.485, ax - 0.235, ay, 0.032, 0.35, 0.125, 'walnut_gloss', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.485, ax + 0.235, ay, 0.032, 0.35, 0.125, 'walnut_gloss', ang_deg)
    _local_box(surf, cx, cy, z0 + 0.485, ax, ay - 0.174, 0.42, 0.012, 0.105, 'brass', ang_deg)
    for kx in (-0.14, 0.14):
        surf.rod(_rot_pt(cx, cy, ax + kx, ay - 0.175, z0 + 0.485, ang_deg),
                 _rot_pt(cx, cy, ax + kx, ay - 0.205, z0 + 0.485, ang_deg), 0.024, 'tube_chassis', 12)
    # 后排 3 只重型黑漆方形输出/电源变压器罩
    for bx in (-0.13, 0.0, 0.13):
        _local_box(surf, cx, cy, z0 + 0.595, ax + bx, ay + 0.085, 0.105, 0.11, 0.105, 'piano_ebony', ang_deg)
    # 前排 4 枚错落电子管（黄铜管座 + 温暖深琥珀橘红发光灯丝芯，绝不惨白蜡烛！）
    for gx, h_t, r_t in ((-0.15, 0.10, 0.022), (-0.05, 0.085, 0.018), (0.05, 0.085, 0.018), (0.15, 0.10, 0.022)):
        p0 = _rot_pt(cx, cy, ax + gx, ay - 0.065, z0 + 0.545, ang_deg)
        p1 = _rot_pt(cx, cy, ax + gx, ay - 0.065, z0 + 0.568, ang_deg)
        p2 = _rot_pt(cx, cy, ax + gx, ay - 0.065, z0 + 0.545 + h_t, ang_deg)
        surf.rod(p0, p1, r_t * 1.15, 'brass', 12)
        surf.rod(p1, p2, r_t * 0.72, 'tube_amp_glow', 12)
        _cap_z(surf, p2[0], p2[1], p2[2], r_t * 0.72, 'tube_amp_glow', up=True, segs=12)


# ==============================================================================
# 第 3 批（09–12 十周年与新篇章）定制实体展台与电影级片场中高模道具库
# ==============================================================================

# --- 09《十年一刻》东方戏台红绒剧场道具与展台 ---
def add_opera_trunk_plinth(surf):
    """09 红漆描金戏台箱实体展台：抬脚 0.045m 防黑框 + 朱漆箱身 + 描金回纹边框 + 铜锁牌 + 标准 1.039m 嵌槽顶板。"""
    hx, hy, h_top = 0.642, 0.382, 1.039
    z_foot = 0.045
    for fx in (-hx + 0.08, hx - 0.08):
        for fy in (-hy + 0.07, hy - 0.07):
            surf.box(fx, fy, z_foot * 0.5, 0.11, 0.10, z_foot, 'opera_clock_bronze')
    body_h = h_top - z_foot - 0.025
    zc = z_foot + body_h * 0.5
    surf.box(0.0, 0.0, zc, hx * 2.0, hy * 2.0, body_h, 'opera_lacquer_red')
    _add_plinth_top_deck(surf, hx, hy, 'opera_lacquer_red', 'walnut')
    # 描金立柱边条与包铜八角
    for sx in (-hx - 0.006, hx + 0.006):
        for sy in (-hy - 0.006, hy + 0.006):
            surf.box(sx, sy, z_foot + (h_top - z_foot) * 0.5, 0.036, 0.036, h_top - z_foot, 'opera_gold_trim')
            for sz in (z_foot + 0.036, h_top - 0.036):
                surf.box(sx, sy, sz, 0.062, 0.062, 0.064, 'opera_gold_trim')
    # 正背面描金双框与中式复古圆形铜面叶锁扣
    for sy_s in (-1, 1):
        yf = sy_s * (hy + 0.008)
        for sz in (z_foot + 0.05, h_top - 0.045, 0.56):
            surf.box(0.0, yf, sz, hx * 2.0 - 0.04, 0.016, 0.026, 'opera_gold_trim')
        for sx in (-0.48, 0.48):
            surf.box(sx, yf, 0.54, 0.024, 0.014, 0.84, 'opera_gold_trim')
        # 圆形中式铜锁面叶
        for seg in range(16):
            a0 = 2.0 * pi * seg / 16.0
            a1 = 2.0 * pi * (seg + 1) / 16.0
            r_l = 0.105
            c_pt = (0.0, yf + sy_s * 0.012, 0.56)
            p0 = (r_l * cos(a0), yf + sy_s * 0.012, 0.56 + r_l * sin(a0))
            p1 = (r_l * cos(a1), yf + sy_s * 0.012, 0.56 + r_l * sin(a1))
            if sy_s < 0:
                surf.quad(c_pt, p0, p1, c_pt, 'opera_gold_trim')
            else:
                surf.quad(c_pt, p1, p0, c_pt, 'opera_gold_trim')
        surf.box(0.0, yf + sy_s * 0.020, 0.54, 0.028, 0.018, 0.075, 'opera_clock_bronze')
    # 两侧铜环提手
    for sx_s in (-1, 1):
        surf.box(sx_s * (hx + 0.012), 0.0, 0.58, 0.018, 0.16, 0.10, 'opera_gold_trim')
        surf.rod((sx_s * (hx + 0.024), -0.055, 0.56), (sx_s * (hx + 0.024), 0.055, 0.56), 0.012, 'opera_clock_bronze', 8)


def add_velvet_curtain_drape(surf, p0, p1, z_bot, z_top, waves=9, amp=0.14, mat='opera_velvet_crimson'):
    """09 真实立体自然双频波浪褶皱丝绒大幕（主褶 + 次褶微扰，告别等距机械波浪板）。"""
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    L = max(1e-4, (dx * dx + dy * dy) ** 0.5)
    nx, ny = -dy / L, dx / L
    n_u = waves * 7
    n_v = 8
    rows = []
    for iv in range(n_v + 1):
        tv = iv / n_v
        z = z_bot + tv * (z_top - z_bot)
        amp_v = amp * (0.62 + 0.38 * sin(tv * pi * 0.85))
        row = []
        for iu in range(n_u + 1):
            tu = iu / n_u
            w = (0.76 * sin(tu * waves * 2.0 * pi) + 0.24 * sin(tu * (waves * 1.63) * 2.0 * pi + 1.1)) * amp_v
            row.append((p0[0] + dx * tu + nx * w, p0[1] + dy * tu + ny * w, z))
        rows.append(row)
    for iv in range(n_v):
        surf.ribbon(rows[iv], rows[iv + 1], mat)


def add_brass_clockwork_gear(surf, cx, cy, cz, radius, thick=0.065, teeth=18, spokes=6, mat='opera_clock_brass', hub_mat='opera_clock_bronze', ang_deg=0.0):
    """09 实心封盖镂空辐条巨型黄铜时光齿轮（正面朝 -Y，带外齿、内轮缘、实心辐条与中心轴帽）。"""
    r_in = radius * 0.78
    r_hub = radius * 0.24
    # 外圆环双面与内外圆柱壁
    n_seg = teeth * 2
    angles = [2.0 * pi * i / n_seg for i in range(n_seg + 1)]
    f_out = [_rot_pt(cx, cy, radius * cos(a), -thick * 0.5, cz + radius * sin(a), ang_deg) for a in angles]
    b_out = [_rot_pt(cx, cy, radius * cos(a), thick * 0.5, cz + radius * sin(a), ang_deg) for a in angles]
    f_in = [_rot_pt(cx, cy, r_in * cos(a), -thick * 0.5, cz + r_in * sin(a), ang_deg) for a in angles]
    b_in = [_rot_pt(cx, cy, r_in * cos(a), thick * 0.5, cz + r_in * sin(a), ang_deg) for a in angles]
    surf.ribbon(f_out, b_out, mat)
    surf.ribbon(b_in, f_in, mat)
    surf.ribbon(f_in, f_out, mat)
    surf.ribbon(b_out, b_in, mat)
    # 实心外齿块
    tooth_h = radius * 0.13
    tooth_w = (2.0 * pi * radius / teeth) * 0.44
    for i in range(teeth):
        a = 2.0 * pi * i / teeth
        tx = (radius + tooth_h * 0.42) * cos(a)
        tz = (radius + tooth_h * 0.42) * sin(a)
        # 用径向短棒与切向小盒构建厚实齿轮齿
        p_base = _rot_pt(cx, cy, (radius - 0.01) * cos(a), 0.0, cz + (radius - 0.01) * sin(a), ang_deg)
        p_tip = _rot_pt(cx, cy, (radius + tooth_h) * cos(a), 0.0, cz + (radius + tooth_h) * sin(a), ang_deg)
        surf.rod(p_base, p_tip, min(thick * 0.46, tooth_w * 0.55), mat, 6)
    # 中心实心轮毂 + 正背封盖轴帽
    p_hf = _rot_pt(cx, cy, 0.0, -thick * 0.85, cz, ang_deg)
    p_hb = _rot_pt(cx, cy, 0.0, thick * 0.85, cz, ang_deg)
    surf.rod(p_hf, p_hb, r_hub, hub_mat, 18)
    for sign_y in (-1, 1):
        yc = sign_y * thick * 0.85
        c_hub = _rot_pt(cx, cy, 0.0, yc, cz, ang_deg)
        for seg in range(16):
            a0 = 2.0 * pi * seg / 16.0
            a1 = 2.0 * pi * (seg + 1) / 16.0
            q0 = _rot_pt(cx, cy, r_hub * cos(a0), yc, cz + r_hub * sin(a0), ang_deg)
            q1 = _rot_pt(cx, cy, r_hub * cos(a1), yc, cz + r_hub * sin(a1), ang_deg)
            if sign_y < 0:
                surf.quad(c_hub, q0, q1, c_hub, mat)
            else:
                surf.quad(c_hub, q1, q0, c_hub, mat)
    # 镂空辐条
    for k in range(spokes):
        a = 2.0 * pi * k / spokes + 0.18
        p0 = _rot_pt(cx, cy, (r_hub * 0.7) * cos(a), 0.0, cz + (r_hub * 0.7) * sin(a), ang_deg)
        p1 = _rot_pt(cx, cy, (r_in + 0.02) * cos(a), 0.0, cz + (r_in + 0.02) * sin(a), ang_deg)
        surf.rod(p0, p1, radius * 0.048, mat, 8)


def add_vanity_mirror_table(surf, cx, cy, z0, ang_deg=0.0):
    """09 戏院后台复古好莱坞圆泡灯泡化妆台：深紫檀框 + 真实高反射镜面 + 12 颗光滑球形磨砂灯泡与黄铜灯座。"""
    # 胡桃木梳妆台面与双侧抽屉腿柜
    _local_box(surf, cx, cy, z0 + 0.78, 0.0, 0.0, 1.56, 0.62, 0.055, 'walnut', ang_deg)
    for sx in (-0.60, 0.60):
        _local_box(surf, cx, cy, z0 + 0.42, sx, 0.02, 0.30, 0.54, 0.66, 'walnut', ang_deg)
        for dz in (0.28, 0.46, 0.62):
            _local_box(surf, cx, cy, z0 + dz, sx, -0.26, 0.24, 0.016, 0.12, 'opera_lacquer_red', ang_deg)
            _local_box(surf, cx, cy, z0 + dz, sx, -0.28, 0.045, 0.018, 0.018, 'opera_gold_trim', ang_deg)
    # 复古深胡桃木与描金双层大化妆镜框（压稳色调彻底告别受光发粉红！）+ 真实高反光银镜
    _local_box(surf, cx, cy, z0 + 1.40, 0.0, 0.24, 1.42, 0.065, 1.20, 'walnut', ang_deg)
    _local_box(surf, cx, cy, z0 + 1.40, 0.0, 0.212, 1.24, 0.018, 1.02, 'opera_gold_trim', ang_deg)
    _local_box(surf, cx, cy, z0 + 1.40, 0.0, 0.200, 1.14, 0.010, 0.92, 'vanity_mirror', ang_deg)
    # 沿镜框左、上、右环绕 12 颗真实光滑圆球形好莱坞磨砂灯泡（6 环经纬近似光滑圆球 + 黄铜灯座杯，彻底告别方块灯！）
    bulb_pts = [
        (-0.63, 0.96), (-0.63, 1.24), (-0.63, 1.52), (-0.63, 1.80),
        (-0.36, 1.92), (-0.12, 1.92), (0.12, 1.92), (0.36, 1.92),
        (0.63, 1.80), (0.63, 1.52), (0.63, 1.24), (0.63, 0.96),
    ]
    for bx, bz in bulb_pts:
        p0 = _rot_pt(cx, cy, bx, 0.21, z0 + bz, ang_deg)
        p1 = _rot_pt(cx, cy, bx, 0.172, z0 + bz, ang_deg)
        surf.rod(p0, p1, 0.022, 'opera_gold_trim', 12)
        # 球形灯泡（沿局部 -Y 方向分 6 段经线旋转剖面构建光滑圆球！）
        r_b = 0.032
        yc_b = 0.145
        rings_b = []
        for ir in range(7):
            phi = -0.5 * pi + pi * ir / 6.0
            rad_r = max(0.002, r_b * cos(phi))
            y_r = yc_b + r_b * sin(phi)
            rings_b.append([_rot_pt(cx, cy, bx + rad_r * cos(2.0 * pi * j / 12.0), y_r, z0 + bz + rad_r * sin(2.0 * pi * j / 12.0), ang_deg) for j in range(13)])
        for ir in range(6):
            surf.ribbon(rings_b[ir], rings_b[ir + 1], 'vanity_bulb_glow')
    # 桌面油彩盒、剧本卷与复古铜镜托
    _local_box(surf, cx, cy, z0 + 0.835, -0.34, -0.08, 0.26, 0.18, 0.048, 'opera_lacquer_red', ang_deg + 10.0)
    _local_box(surf, cx, cy, z0 + 0.865, 0.28, -0.06, 0.18, 0.14, 0.11, 'opera_gold_trim', ang_deg - 14.0)
    # 红丝绒圆凳（位于台前）
    scx, scy = 0.04, -0.72
    p_sb = _rot_pt(cx, cy, scx, scy, z0 + 0.38, ang_deg)
    p_st = _rot_pt(cx, cy, scx, scy, z0 + 0.48, ang_deg)
    surf.rod(p_sb, p_st, 0.21, 'opera_velvet_crimson', 18)
    _cap_z(surf, p_st[0], p_st[1], p_st[2], 0.21, 'opera_velvet_crimson', up=True, segs=18)
    for k in range(4):
        a = radians(45 + k * 90)
        surf.rod(_rot_pt(cx, cy, scx + 0.16 * cos(a), scy + 0.16 * sin(a), z0, ang_deg),
                 _rot_pt(cx, cy, scx + 0.13 * cos(a), scy + 0.13 * sin(a), z0 + 0.39, ang_deg), 0.022, 'walnut', 8)


def add_opera_prop_trunks(surf, cx, cy, z0, ang_deg=-24.0):
    """09 右后方精雕叠放戏院红漆描金戏箱与胡桃木旅行箱（带包铜八角、描金边框、锁扣与侧提手，与中央展台同级精致）。"""
    # 下层大戏箱 (1.18 × 0.68 × 0.70)
    w1, d1, h1 = 1.18, 0.68, 0.70
    _local_box(surf, cx, cy, z0 + h1 * 0.5, 0.0, 0.0, w1, d1, h1, 'opera_lacquer_red', ang_deg)
    for sx in (-w1 * 0.5, w1 * 0.5):
        for sy in (-d1 * 0.5, d1 * 0.5):
            _local_box(surf, cx, cy, z0 + h1 * 0.5, sx, sy, 0.036, 0.036, h1 + 0.01, 'opera_gold_trim', ang_deg)
            for sz in (0.04, h1 - 0.04):
                _local_box(surf, cx, cy, z0 + sz, sx, sy, 0.068, 0.068, 0.068, 'opera_gold_trim', ang_deg)
    for sz in (0.04, h1 * 0.66, h1 - 0.04):
        _local_box(surf, cx, cy, z0 + sz, 0.0, -d1 * 0.5 - 0.01, w1, 0.016, 0.026, 'opera_gold_trim', ang_deg)
    _local_box(surf, cx, cy, z0 + h1 * 0.66, 0.0, -d1 * 0.5 - 0.018, 0.12, 0.020, 0.12, 'opera_gold_trim', ang_deg)
    _local_box(surf, cx, cy, z0 + h1 * 0.64, 0.0, -d1 * 0.5 - 0.024, 0.032, 0.018, 0.062, 'opera_clock_bronze', ang_deg)
    # 上层偏转胡桃木饰铜箱 (0.78 × 0.48 × 0.42)
    a2 = ang_deg + 14.0
    w2, d2, h2 = 0.78, 0.48, 0.42
    z2 = z0 + h1
    _local_box(surf, cx, cy, z2 + h2 * 0.5, 0.04, 0.02, w2, d2, h2, 'walnut', a2)
    for sx in (-w2 * 0.5 + 0.04, w2 * 0.5 + 0.04):
        for sy in (-d2 * 0.5 + 0.02, d2 * 0.5 + 0.02):
            _local_box(surf, cx, cy, z2 + h2 * 0.5, sx, sy, 0.030, 0.030, h2 + 0.01, 'opera_clock_bronze', a2)
    for lx in (-0.20, 0.28):
        _local_box(surf, cx, cy, z2 + h2 * 0.55, lx, -d2 * 0.5 + 0.01, 0.065, 0.022, 0.09, 'opera_gold_trim', a2)


# --- 10《你在烦恼什么》台北纯白拱顶艺术画廊道具与展台 ---
def add_plaster_gallery_plinth(surf):
    """10 雕塑石膏画廊台实体展台：竖向罗马凹槽石膏柱身 + 温润浅橡木收口 + 抬脚 0.045m + 标准 1.039m 嵌槽顶板。"""
    hx, hy, h_top = 0.642, 0.382, 1.039
    z_foot = 0.045
    # 内缩暗橡木隐形踢脚垫（抬离地面 4.5cm 根除底部黑框）
    surf.box(0.0, 0.0, z_foot * 0.5, hx * 1.72, hy * 1.66, z_foot, 'gallery_oak_trim')
    body_h = h_top - z_foot - 0.025
    zc = z_foot + body_h * 0.5
    surf.box(0.0, 0.0, zc, hx * 1.94, hy * 1.94, body_h, 'gallery_plinth_plaster')
    # 底部与顶部石膏收边线脚
    surf.box(0.0, 0.0, z_foot + 0.032, hx * 2.02, hy * 2.02, 0.064, 'gallery_plinth_plaster')
    surf.box(0.0, 0.0, h_top - 0.048, hx * 2.02, hy * 2.02, 0.044, 'gallery_plinth_plaster')
    # 四周精细竖向石膏雕塑肋条（复古罗马柱凹槽质感）
    flute_h = body_h - 0.12
    for sy_s in (-1, 1):
        for fx in steps(-hx + 0.07, hx - 0.07, 13):
            surf.rod((fx, sy_s * (hy - 0.004), z_foot + 0.065),
                     (fx, sy_s * (hy - 0.004), z_foot + 0.065 + flute_h), 0.018, 'gallery_plinth_plaster', 8)
    for sx_s in (-1, 1):
        for fy in steps(-hy + 0.07, hy - 0.07, 7):
            surf.rod((sx_s * (hx - 0.004), fy, z_foot + 0.065),
                     (sx_s * (hx - 0.004), fy, z_foot + 0.065 + flute_h), 0.018, 'gallery_plinth_plaster', 8)
    _add_plinth_top_deck(surf, hx, hy, 'gallery_oak_trim', 'gallery_plinth_plaster')


def add_floating_balloons(root, m, specs):
    """10 台北纯白艺术画廊漂浮马卡龙彩色气球群（独立平滑椭球 + 气球嘴结 + 纤细垂线）。"""
    strings = Surface('GalleryBalloonStrings', m)
    for idx, (bx, by, bz, r, mat_key, s_len) in enumerate(specs):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=r, location=(bx, by, bz))
        obj = bpy.context.active_object
        obj.name = f'GalleryBalloon_{idx}'
        obj.scale = (0.92, 0.92, 1.12)
        obj.data.materials.append(m[mat_key])
        obj.data.shade_smooth()
        obj.parent = root
        # 底部小气球嘴结与轻盈柔弯浅灰细丝带（彻底告别黑色硬直铁丝！）
        z_bot = bz - r * 1.12
        strings.rod((bx, by, z_bot - 0.025), (bx, by, z_bot + 0.012), r * 0.11, mat_key, 8)
        pts = [(bx + 0.065 * sin(t * 4.4 + idx), by + 0.045 * cos(t * 3.5 + idx), z_bot - 0.022 - t * s_len)
               for t in steps(0.0, 1.0, 14)]
        for k in range(len(pts) - 1):
            strings.rod(pts[k], pts[k + 1], 0.0020, 'gallery_string_silk', 5)
    strings.finish(root)


def add_hanging_brass_birdcage(surf, cx, cy, z_ceil, z_base, rad=0.34, h_cage=0.72):
    """10 悬空古典金铜鸟笼（敞开笼门释放烦恼的意象，带顶环吊链、弧顶铜丝与敞门）。"""
    # 悬吊黄铜链杆锚定天花板（零浮空）
    z_top = z_base + h_cage
    surf.rod((cx, cy, z_top + 0.12), (cx, cy, z_ceil), 0.008, 'gallery_cage_brass', 6)
    # 底座托盘与圆环箍
    surf.rod((cx, cy, z_base), (cx, cy, z_base + 0.045), rad, 'gallery_cage_brass', 24)
    _cap_z(surf, cx, cy, z_base, rad, 'gallery_cage_brass', up=False, segs=24)
    _cap_z(surf, cx, cy, z_base + 0.045, rad, 'gallery_oak_trim', up=True, segs=24)
    # 三道横向铜环 + 16 根直立与半球顶铜丝（正面留出敞开笼门缺口）
    h_cyl = h_cage * 0.62
    for z_ring in (z_base + 0.22, z_base + h_cyl):
        for i in range(24):
            a0 = 2.0 * pi * i / 24.0
            a1 = 2.0 * pi * (i + 1) / 24.0
            surf.rod((cx + rad * cos(a0), cy + rad * sin(a0), z_ring),
                     (cx + rad * cos(a1), cy + rad * sin(a1), z_ring), 0.007, 'gallery_cage_brass', 6)
    for i in range(16):
        a = 2.0 * pi * i / 16.0
        # 正对相机方向 (-Y, angle ~ 270°) 留一格敞门
        is_door = abs((a - 1.5 * pi + pi) % (2.0 * pi) - pi) < 0.26
        x0, y0 = cx + rad * cos(a), cy + rad * sin(a)
        if not is_door:
            surf.rod((x0, y0, z_base + 0.04), (x0, y0, z_base + h_cyl), 0.006, 'gallery_cage_brass', 6)
        # 弧形穹顶铜丝
        prev = (x0, y0, z_base + h_cyl)
        for s in range(1, 7):
            phi = (s / 6.0) * (pi * 0.5)
            r_s = rad * cos(phi)
            z_s = z_base + h_cyl + (h_cage - h_cyl) * sin(phi)
            cur = (cx + r_s * cos(a), cy + r_s * sin(a), z_s)
            surf.rod(prev, cur, 0.006, 'gallery_cage_brass', 6)
            prev = cur
    # 顶冠小圆球
    surf.rod((cx, cy, z_top), (cx, cy, z_top + 0.12), 0.022, 'gallery_cage_brass', 10)
    # 向外大敞开的复古金铜小笼门
    door_x, door_y = cx + rad * 0.34, cy - rad * 0.94
    surf.rod((door_x, door_y, z_base + 0.06), (door_x, door_y, z_base + 0.36), 0.007, 'gallery_cage_brass', 6)
    surf.rod((door_x, door_y, z_base + 0.06), (door_x + 0.18, door_y - 0.14, z_base + 0.06), 0.007, 'gallery_cage_brass', 6)
    surf.rod((door_x, door_y, z_base + 0.36), (door_x + 0.18, door_y - 0.14, z_base + 0.36), 0.007, 'gallery_cage_brass', 6)
    surf.rod((door_x + 0.18, door_y - 0.14, z_base + 0.06), (door_x + 0.18, door_y - 0.14, z_base + 0.36), 0.007, 'gallery_cage_brass', 6)


# --- 11《现场纪实》台北小巨蛋青绿荧光海体育馆道具与展台 ---
def add_arena_console_plinth(surf):
    """11 演唱会控台飞行箱实体展台：抬脚 0.045m + 黑铝重型箱体 + 青绿巡演霓虹腰线 + 巡演贴标 + 标准 1.039m 嵌槽顶板。"""
    hx, hy, h_top = 0.642, 0.382, 1.039
    z_foot = 0.045
    for fx in (-hx + 0.09, hx - 0.09):
        for fy in (-hy + 0.08, hy - 0.08):
            surf.box(fx, fy, z_foot * 0.5, 0.095, 0.095, z_foot, 'cable_rubber')
    body_h = h_top - z_foot - 0.025
    zc = z_foot + body_h * 0.5
    surf.box(0.0, 0.0, zc, hx * 2.0, hy * 2.0, body_h, 'amp_tolex')
    _add_plinth_top_deck(surf, hx, hy, 'amp_tolex', 'arena_truss_black')
    # 12 条拉丝铝合金包边 + 八角镀铬球角
    for sx in (-hx - 0.008, hx + 0.008):
        for sy in (-hy - 0.008, hy + 0.008):
            surf.box(sx, sy, z_foot + (h_top - z_foot) * 0.5, 0.042, 0.042, h_top - z_foot, 'flight_alu')
            for sz in (z_foot + 0.032, h_top - 0.028):
                surf.box(sx, sy, sz, 0.068, 0.068, 0.068, 'chrome_metal')
    for sz in (z_foot + 0.022, h_top - 0.020):
        surf.box(0.0, -hy - 0.008, sz, hx * 2.0 + 0.04, 0.040, 0.040, 'flight_alu')
        surf.box(0.0, hy + 0.008, sz, hx * 2.0 + 0.04, 0.040, 0.040, 'flight_alu')
        surf.box(-hx - 0.008, 0.0, sz, 0.040, hy * 2.0 + 0.04, 0.040, 'flight_alu')
        surf.box(hx + 0.008, 0.0, sz, 0.040, hy * 2.0 + 0.04, 0.040, 'flight_alu')
    # 环绕青绿发光控台状态灯带 + 蝴蝶锁扣 + 正背面巡演铭牌
    for sy_s in (-1, 1):
        yf = sy_s * (hy + 0.012)
        surf.box(0.0, yf, 0.80, hx * 1.92, 0.016, 0.022, 'arena_emerald_neon')
        for lx in (-0.36, 0.36):
            surf.box(lx, yf + sy_s * 0.006, 0.72, 0.10, 0.020, 0.11, 'chrome_metal')
        # 巡演铭牌贴图（z = 0.24..0.56）
        if sy_s < 0:
            surf.ribbon([(-0.48, yf + sy_s * 0.006, 0.24), (0.48, yf + sy_s * 0.006, 0.24)],
                        [(-0.48, yf + sy_s * 0.006, 0.58), (0.48, yf + sy_s * 0.006, 0.58)],
                        'arena_case_badge', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
        else:
            surf.ribbon([(0.48, yf + sy_s * 0.006, 0.24), (-0.48, yf + sy_s * 0.006, 0.24)],
                        [(0.48, yf + sy_s * 0.006, 0.58), (-0.48, yf + sy_s * 0.006, 0.58)],
                        'arena_case_badge', lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    for sx_s in (-1, 1):
        surf.box(sx_s * (hx + 0.014), 0.0, 0.58, 0.024, 0.18, 0.11, 'chrome_metal')


def add_arena_circular_truss(surf, vol_surf, rad=6.6, z_low=7.1, h_truss=0.58, z_ceil=12.4, segs=32):
    """11 台北小巨蛋高空 360° 环形黑钢灯光桁架 + 16 盏演唱会追光灯头 + 12 道梦幻青绿体积追光光柱（God Rays）！"""
    r_in, r_out = rad - 0.26, rad + 0.26
    z_hi = z_low + h_truss
    for i in range(segs):
        a0 = 2.0 * pi * i / segs
        a1 = 2.0 * pi * (i + 1) / segs
        p_in0, p_in1 = (r_in * cos(a0), r_in * sin(a0), z_low), (r_in * cos(a1), r_in * sin(a1), z_low)
        p_out0, p_out1 = (r_out * cos(a0), r_out * sin(a0), z_low), (r_out * cos(a1), r_out * sin(a1), z_low)
        p_top0, p_top1 = (rad * cos(a0), rad * sin(a0), z_hi), (rad * cos(a1), rad * sin(a1), z_hi)
        surf.rod(p_in0, p_in1, 0.048, 'arena_truss_black', 8)
        surf.rod(p_out0, p_out1, 0.048, 'arena_truss_black', 8)
        surf.rod(p_top0, p_top1, 0.048, 'arena_truss_black', 8)
        surf.rod(p_in0, p_top1, 0.024, 'arena_truss_black', 6)
        surf.rod(p_out0, p_top1, 0.024, 'arena_truss_black', 6)
        surf.rod(p_in0, p_out0, 0.024, 'arena_truss_black', 6)
        if i % 2 == 0:
            surf.rod((r_in * 0.99 * cos(a0), r_in * 0.99 * sin(a0), z_low - 0.05),
                     (r_in * 0.99 * cos(a1), r_in * 0.99 * sin(a1), z_low - 0.05), 0.022, 'arena_emerald_neon', 6)
    for k in range(8):
        a = 2.0 * pi * k / 8.0
        surf.rod((rad * cos(a), rad * sin(a), z_hi), (rad * 1.06 * cos(a), rad * 1.06 * sin(a), z_ceil), 0.028, 'arena_truss_black', 6)
    # 16 盏演唱会摇头追光灯头 + 8 道精准锁死灯口坐标的十字柔边青绿空气追光束（完全避开中央 LED 主屏与展台视廊！）
    beam_indices = {1, 2, 5, 6, 9, 10, 13, 14}
    for k in range(16):
        a = 2.0 * pi * k / 16.0
        lp = V((rad * cos(a), rad * sin(a), z_low - 0.24))
        # 追光朝向舞台两侧交叉扫射，绕开正中 LED 屏文字区与中央飞行箱
        if k in beam_indices:
            side_x = -3.8 if lp.x > 0 else 3.8
            side_y = 2.6 if lp.y > 0 else -1.2
            tgt = V((side_x * 0.85, side_y, 0.2))
        else:
            tgt = V((0.0, 0.35, 0.9)) if k % 2 == 0 else V((2.6 * cos(a + 0.7), 2.6 * sin(a + 0.7), 0.4))
        d = (tgt - lp).normalized()
        surf.rod(lp - d * 0.22, lp + d * 0.16, 0.11, 'arena_truss_black', 12)
        surf.rod(lp + d * 0.14, lp + d * 0.17, 0.092, 'arena_spot_beam', 12)
        surf.rod((lp.x, lp.y, z_low), (lp.x, lp.y, lp.z + 0.08), 0.024, 'arena_truss_black', 6)
        if k in beam_indices:
            u = d.orthogonal().normalized()
            v = d.cross(u)
            p_start = lp + d * 0.17
            p_end = lp + d * 7.6
            w0, w1 = 0.095, 0.62
            # 双正交十字柔边光片（UV v=1 在灯口、v=0 在远端平滑归零，双面可见，绝无圆柱硬边与悬空平切底口！）
            for axis_b in (u, v):
                a_far0, a_far1 = p_end - axis_b * w1, p_end + axis_b * w1
                a_near0, a_near1 = p_start - axis_b * w0, p_start + axis_b * w0
                vol_surf.ribbon([a_far0, a_far1], [a_near0, a_near1], 'arena_vol_cone',
                                lambda kk, side: ((0.0, 1.0)[kk], (0.0, 1.0)[side]))
                vol_surf.ribbon([a_far1, a_far0], [a_near1, a_near0], 'arena_vol_cone',
                                lambda kk, side: ((0.0, 1.0)[kk], (0.0, 1.0)[side]))


def add_arena_glowstick_sea(surf, r_start=8.6, n_tiers=8, seed=1109):
    """11 台北小巨蛋 360° 阶梯环形看台 + 1,600+ 支细腻真实比例青绿荧光星海点阵（告别粗白灯管，还原万人星海纵深！）。"""
    rng = Random(seed)
    glow_mats = ('arena_glow_a', 'arena_glow_a', 'arena_glow_b', 'arena_glow_b', 'arena_glow_c')
    for t in range(n_tiers):
        r0 = r_start + t * 0.96
        r1 = r0 + 0.94
        z_tier = 0.55 + t * 0.76
        surf.deck(0, 360, r0, r1, z_tier, 'arena_stand_dark', 64)
        surf.wall(0, 360, r0, z_tier - 0.76, z_tier, 'arena_stand_dark', 64)
        # 细腻密集的万人荧光星海（每层 140..280 支，共 ~1,680 支，纤细青绿微倾光棒）
        count = 140 + t * 22
        for j in range(count):
            a = 2.0 * pi * (j + rng.uniform(-0.42, 0.42)) / count
            deg = (a * 180.0 / pi) % 360.0
            # 北侧 LED 主屏正后方底层略避让
            if t < 3 and (deg > 66.0 and deg < 114.0):
                continue
            r_g = r0 + rng.uniform(0.14, 0.84)
            z_g = z_tier + rng.uniform(0.32, 0.86)
            tilt_x = rng.uniform(-0.07, 0.07)
            tilt_y = rng.uniform(-0.07, 0.07)
            h_stick = rng.uniform(0.12, 0.21)
            p0 = (r_g * cos(a), r_g * sin(a), z_g)
            p1 = (p0[0] + tilt_x, p0[1] + tilt_y, z_g + h_stick)
            surf.rod(p0, p1, 0.013, rng.choice(glow_mats), 4)


# --- 12《池堂怪谈》超现实波普魔幻池塘剧场道具与展台 ---
def add_pond_fables_plinth(surf):
    """12 玄武岩波普荷池岛台实体展台：严格匹配 pond=True 的 0.88m 高度基线（z_offset=-0.16），双色青绿/暖橘波普霓虹嵌槽！"""
    hx, hy, h_top = 0.802, 0.462, 0.879
    z_foot = 0.045
    # 内收玄武岩悬挑底座（抬离地面 4.5cm 防 AO 黑框，呈现漂浮岛台雕塑感）
    surf.box(0.0, 0.0, z_foot + 0.055, hx * 1.46, hy * 1.38, 0.11, 'pond_basalt_dark')
    # 底座外圈环绕柔和青绿底光条
    surf.box(0.0, -hy * 0.72, z_foot + 0.024, hx * 1.44, 0.016, 0.016, 'pond_neon_teal')
    surf.box(0.0, hy * 0.72, z_foot + 0.024, hx * 1.44, 0.016, 0.016, 'pond_neon_teal')
    # 主玄武岩宽体岛台（z = 0.155 .. 0.854）
    z_bot = 0.155
    body_h = (h_top - 0.025) - z_bot
    surf.box(0.0, 0.0, z_bot + body_h * 0.5, hx * 2.0, hy * 2.0, body_h, 'pond_basalt_top')
    # 精准对齐 pond=True DeckAssembly 的顶板嵌槽（z_offset = -0.16 → 嵌槽 0.854 / 台面 0.879）
    _add_plinth_top_deck(surf, hx, hy, 'pond_basalt_top', 'pond_basalt_dark', z_offset=-0.16)
    # 台体中腰错位波普双色霓虹装饰槽（前青绿 + 暖橘点缀，呼应池堂怪谈美学）
    for sy_s in (-1, 1):
        yf = sy_s * (hy + 0.008)
        surf.box(-0.22, yf, 0.54, 0.96, 0.016, 0.024, 'pond_neon_teal')
        surf.box(0.46, yf, 0.44, 0.44, 0.016, 0.024, 'pond_neon_orange')
        surf.box(0.0, yf, 0.79, hx * 1.92, 0.014, 0.016, 'pond_basalt_dark')
    for sx_s in (-1, 1):
        xf = sx_s * (hx + 0.008)
        surf.box(xf, 0.0, 0.54, 0.016, hy * 1.72, 0.022, 'pond_neon_teal')


def add_surreal_glow_lotus(surf, cx, cy, z_water, radius=1.15, yaw_deg=0.0, with_orb=True):
    """12 有机波浪卷边奇幻大荷叶 + 贴面分叉发光叶脉 + 双层花瓣暖光电子莲花（彻底告别自行车轮/素圆柱！）。"""
    n_seg = 30
    gap = 0.36
    a0_start = radians(yaw_deg) + gap * 0.5
    a_span = 2.0 * pi - gap
    angles = [a0_start + a_span * i / n_seg for i in range(n_seg + 1)]
    c_top = (cx, cy, z_water + 0.032)
    # 双圈有机曲面：内圈微凹、外缘自然波浪卷翘（真实植物轮廓！）
    mid_ring = [
        (cx + radius * 0.58 * cos(a), cy + radius * 0.58 * sin(a), z_water + 0.042 + 0.014 * sin(a * 5.0))
        for a in angles
    ]
    rim_top = [
        (cx + radius * (0.96 + 0.045 * sin(a * 6.0 + 0.4)) * cos(a),
         cy + radius * (0.96 + 0.045 * sin(a * 6.0 + 0.4)) * sin(a),
         z_water + 0.095 + 0.034 * sin(a * 7.0 + 0.8))
        for a in angles
    ]
    rim_bot = [
        (p[0], p[1], z_water + 0.008) for p in rim_top
    ]
    for i in range(n_seg):
        surf.quad(c_top, mid_ring[i], mid_ring[i + 1], c_top, 'pond_lotus_leaf')
        surf.quad(mid_ring[i], rim_top[i], rim_top[i + 1], mid_ring[i + 1], 'pond_lotus_leaf')
        surf.quad(rim_bot[i], rim_top[i], rim_top[i + 1], rim_bot[i + 1], 'pond_lotus_leaf')
    # 柔和细弯分叉荧光叶脉（纤细克制贴叶面，绝不再像直辐条自行车轮！）
    for k in range(6):
        a = a0_start + a_span * (k + 0.5) / 6.0
        p_m = (cx + radius * 0.48 * cos(a + 0.04), cy + radius * 0.48 * sin(a + 0.04), z_water + 0.048)
        p_e1 = (cx + radius * 0.86 * cos(a - 0.12), cy + radius * 0.86 * sin(a - 0.12), z_water + 0.084)
        p_e2 = (cx + radius * 0.86 * cos(a + 0.12), cy + radius * 0.86 * sin(a + 0.12), z_water + 0.084)
        surf.rod((cx, cy, z_water + 0.040), p_m, 0.0085, 'pond_lotus_vein', 5)
        surf.rod(p_m, p_e1, 0.0065, 'pond_lotus_vein', 5)
        surf.rod(p_m, p_e2, 0.0065, 'pond_lotus_vein', 5)
    if with_orb:
        # 双层 12 片立体微翘发光电子莲花瓣 + 中央温润金橘灯芯（精致雕塑莲灯）
        z_l = z_water + 0.055
        for layer, (n_pet, r_pet, h_pet, tilt_p) in enumerate(((7, 0.24, 0.16, 0.35), (5, 0.15, 0.21, 0.65))):
            for ip in range(n_pet):
                pa = radians(yaw_deg) + 2.0 * pi * (ip + 0.5 * layer) / n_pet
                ca, sa = cos(pa), sin(pa)
                tx, ty = -sa, ca
                base_p = (cx + 0.04 * ca, cy + 0.04 * sa, z_l)
                mid_l = (cx + r_pet * 0.55 * ca - 0.065 * tx, cy + r_pet * 0.55 * sa - 0.065 * ty, z_l + h_pet * 0.55)
                mid_r = (cx + r_pet * 0.55 * ca + 0.065 * tx, cy + r_pet * 0.55 * sa + 0.065 * ty, z_l + h_pet * 0.55)
                tip_p = (cx + r_pet * ca, cy + r_pet * sa, z_l + h_pet * (0.75 + 0.25 * tilt_p))
                surf.quad(base_p, mid_l, tip_p, mid_r, 'pond_lotus_petal')
                surf.quad(base_p, mid_r, tip_p, mid_l, 'pond_lotus_petal')
        # 莲花花心磨砂球形金橘发光芯
        r_c = 0.082
        z_c = z_l + 0.115
        rings_c = []
        for ir in range(7):
            phi = -0.5 * pi + pi * ir / 6.0
            rad_r = max(0.002, r_c * cos(phi))
            zr = z_c + r_c * sin(phi)
            rings_c.append([(cx + rad_r * cos(2.0 * pi * j / 12.0), cy + rad_r * sin(2.0 * pi * j / 12.0), zr) for j in range(13)])
        for ir in range(6):
            surf.ribbon(rings_c[ir], rings_c[ir + 1], 'pond_lotus_core')


def add_crt_tv_unit(surf, cx, cy, z0, w=0.72, d=0.52, h=0.58, ang_deg=0.0, casing='crt_casing_grey', screen_quad=0, with_antenna=False):
    """12 单台复古 CRT 老电视机（底脚 + 倒角深凹双层屏幕框 + 微凸显像管屏 + 侧面百叶散热槽 + 旋钮 + V 形天线）。"""
    zc = z0 + h * 0.5 + 0.025
    # 4 只矮橡胶电视支脚
    for fx in (-w * 0.38, w * 0.38):
        for fy in (-d * 0.24, d * 0.22):
            _local_box(surf, cx, cy, z0 + 0.015, fx, fy, 0.075, 0.075, 0.030, 'pond_basalt_dark', ang_deg)
    # 主机壳 + 梯形收窄显像管尾箱 + 顶部圆润收沿
    _local_box(surf, cx, cy, zc, 0.0, 0.02, w, d * 0.68, h, casing, ang_deg)
    _local_box(surf, cx, cy, zc, 0.0, d * 0.34, w * 0.72, d * 0.30, h * 0.74, 'pond_basalt_dark', ang_deg)
    _local_box(surf, cx, cy, zc, 0.0, d * 0.48, w * 0.52, d * 0.16, h * 0.54, 'pond_basalt_dark', ang_deg)
    # 左右机壳侧壁复古百叶散热横槽
    for sx_s in (-1, 1):
        for vz in steps(-h * 0.26, h * 0.26, 4):
            _local_box(surf, cx, cy, zc + vz, sx_s * (w * 0.5 + 0.005), 0.04, 0.012, d * 0.42, 0.016, 'pond_basalt_dark', ang_deg)
    # 正面立体深凹双层屏幕外框（上下左右 4 条实体边条围出深邃显像管凹腔！）
    yf = -d * 0.32
    _local_box(surf, cx, cy, zc + h * 0.44, 0.0, yf - 0.026, w * 0.98, 0.056, h * 0.11, casing, ang_deg)
    _local_box(surf, cx, cy, zc - h * 0.44, 0.0, yf - 0.026, w * 0.98, 0.056, h * 0.11, casing, ang_deg)
    _local_box(surf, cx, cy, zc, -w * 0.455, yf - 0.026, w * 0.085, 0.056, h * 0.80, casing, ang_deg)
    _local_box(surf, cx, cy, zc, w * 0.355, yf - 0.024, w * 0.27, 0.052, h * 0.80, 'pond_basalt_dark', ang_deg)
    # 右侧复古两枚实体调台旋钮与金属扬声器竖栅
    kx = w * 0.355
    for kz in (h * 0.20, 0.02):
        p0 = _rot_pt(cx, cy, kx, yf - 0.045, zc + kz, ang_deg)
        p1 = _rot_pt(cx, cy, kx, yf - 0.082, zc + kz, ang_deg)
        surf.rod(p0, p1, 0.032, 'chrome_metal', 12)
        c_k = _rot_pt(cx, cy, kx, yf - 0.083, zc + kz, ang_deg)
        for seg in range(12):
            a0 = 2.0 * pi * seg / 12.0
            a1 = 2.0 * pi * (seg + 1) / 12.0
            q0 = _rot_pt(cx, cy, kx + 0.032 * cos(a0), yf - 0.083, zc + kz + 0.032 * sin(a0), ang_deg)
            q1 = _rot_pt(cx, cy, kx + 0.032 * cos(a1), yf - 0.083, zc + kz + 0.032 * sin(a1), ang_deg)
            surf.quad(c_k, q0, q1, c_k, 'pond_neon_orange' if kz > 0.1 else 'chrome_metal')
    for gz in steps(-h * 0.30, -h * 0.12, 4):
        _local_box(surf, cx, cy, zc + gz, kx, yf - 0.052, w * 0.17, 0.010, 0.012, 'chrome_metal', ang_deg)
    # 左侧微凸弧面 CRT 显像管屏幕（3x3 微微向外鼓起的真实显像管曲面！）
    uv_boxes = [
        (0.02, 0.48, 0.52, 0.98),
        (0.52, 0.98, 0.52, 0.98),
        (0.02, 0.48, 0.02, 0.48),
        (0.52, 0.98, 0.02, 0.48),
    ]
    u0, u1, v0, v1 = uv_boxes[screen_quad % 4]
    sx0, sx1 = -w * 0.415, w * 0.215
    sz0, sz1 = zc - h * 0.38, zc + h * 0.38
    ys_edge = yf - 0.016
    nx_g, nz_g = 4, 4
    grid_pts = []
    for iz in range(nz_g + 1):
        tz = iz / nz_g
        z_g = sz0 + tz * (sz1 - sz0)
        row = []
        for ix in range(nx_g + 1):
            tx = ix / nx_g
            x_g = sx0 + tx * (sx1 - sx0)
            bulge = 0.030 * sin(tx * pi) * sin(tz * pi)
            row.append(_rot_pt(cx, cy, x_g, ys_edge - bulge, z_g, ang_deg))
        grid_pts.append(row)
    for iz in range(nz_g):
        va = v0 + (iz / nz_g) * (v1 - v0)
        vb = v0 + ((iz + 1) / nz_g) * (v1 - v0)
        surf.ribbon(grid_pts[iz], grid_pts[iz + 1], 'crt_screen_art',
                    lambda k, side, a=u0, b=u1, c=va, d_=vb, ng=nx_g: (a + (k / ng) * (b - a), (c, d_)[side]))
    if with_antenna:
        base_a = _rot_pt(cx, cy, 0.0, 0.0, z0 + h + 0.03, ang_deg)
        surf.rod(base_a, _rot_pt(cx, cy, -0.34, 0.06, z0 + h + 0.50, ang_deg), 0.008, 'chrome_metal', 6)
        surf.rod(base_a, _rot_pt(cx, cy, 0.32, -0.04, z0 + h + 0.54, ang_deg), 0.008, 'chrome_metal', 6)
        _local_box(surf, cx, cy, z0 + h + 0.055, 0.0, 0.0, 0.14, 0.10, 0.05, 'pond_basalt_dark', ang_deg)


def add_surreal_stair_and_neon(surf, cx, cy, z0, ang_deg=0.0):
    """12 超现实黑白悬浮阶梯（配纤细暗色池中支撑杆兼顾物理扎实与梦境感）与发光霓虹边线。"""
    n_steps = 8
    for i in range(n_steps):
        sy = i * 0.42
        sz = z0 + 0.22 + i * 0.36
        _local_box(surf, cx, cy, sz, 0.0, sy, 1.32, 0.38, 0.09, 'pond_stair_white' if i % 2 == 0 else 'pond_basalt_top', ang_deg)
        if i % 2 == 0:
            _local_box(surf, cx, cy, sz - 0.052, 0.0, sy - 0.16, 1.24, 0.022, 0.018, 'pond_neon_teal', ang_deg)
        # 两侧纤细隐蔽暗柱锚定池底（视觉轻盈悬浮又 0 浮空穿帮）
        if i in (0, 3, 7):
            for sx in (-0.56, 0.56):
                surf.rod(_rot_pt(cx, cy, sx, sy, -0.35, ang_deg),
                         _rot_pt(cx, cy, sx, sy, sz - 0.04, ang_deg), 0.022, 'pond_basalt_dark', 8)
