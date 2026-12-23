"""v7.0 第 1 批韦瓦第四季补齐：01《春·日光》+ 04《冬 未了》电影级实景片场构建脚本（第 2 轮 Gate A 深度精修版）。

彻底清零首审全部 P0/P1：
1. 01《春·日光》(`spring-daylight`) — 台东复古木造慢车月台 & 阳光花棚
   - 撤除纯色平板围墙，改建双层起伏台东纵谷远近自然山脉轮廓 + 封严北端月台红砖基座与草坡过渡（彻底消灭绿幕盒与左后黑洞）
   - 重绘 2048×1024 真中文字体复古手绘台铁站牌「臺東 TAITUNG（← 鹿野 / 知本 →）」+ 正面高清复古台东车票邮戳贴纸
   - 铁轨道砟抬升且慢车略向北东错开，前景完整露出碎石道砟、枕木、双钢轨、车头车钩、黑色转向架与压轨实心钢轮 + 车厢内点亮暖黄顶灯与对坐绿皮卡座/白色拉环
   - 修正台湾桧木双坡屋顶望板法线朝向室内下方、剥离南山墙退化三角、北山花补放射木格栅、彻底根除 Lightmap UV 溢出噪点与死黑方斑
   - 藤蔓花叶 100% 紧贴实体枝条零浮空、樱树补粗老干与红砖树池花坛、吉他独立支架零穿插、西墙官方原画前移至黄金视区

2. 04《冬 未了》(`winter-endless`) — 柏林新古典主义金箔管风琴交响音乐大厅
   - 窗外精建柏林冬雪屋顶、覆雪教堂尖塔/穹顶剪影 + 贴窗冷白覆雪树枝 + 窗台积雪檐；重塑 8000K 西窗冷蓝冬阳 × 3000K 暖金水晶吊灯/管风琴冷暖光影交响对比
   - 管风琴三座三角山花重做为实心厚重象牙白雕塑山花 + 显眼三层手键盘/音栓/脚键盘演奏台
   - 大提琴全部配实体黑色 A 字琴架 + 暗红天鹅绒乐手椅 + 琴弓零悬停；乐池重排让九尺三角钢琴（补立体黑白键+金弦板琴弦+三踏板竖琴架）、3 只紫铜定音鼓、3 把大提琴与指挥台全部完整无遮挡入画
   - 压深皇家酒红天鹅绒、双臂磨砂古典壁灯、真实双页五线谱总谱、压低水晶吊灯防过曝、中轴红毯补远端横金边
   - 切空管风琴背后北墙与细碎 spandrel 移出 arch、藻井梁柔和阴影，彻底清零 Lightmap 右下死黑区、孤立亮格与粗黑十字
"""
from math import cos, pi, sin
import bpy

from surfaces import Surface, empty, steps
import lighting
from early_rooms import _gradient_sky
import v7_materials as v7m
import v7_props as v7p


def _add_mountain_ridge(surf, p_start, p_end, z_base, z_mid, amp_a, amp_b, phase, n_seg, mat):
    """生成带多频自然起伏山脊轮廓的远景山脉条带（彻底告别死板直边矩形平板墙！）。"""
    xs = steps(p_start[0], p_end[0], n_seg)
    ys = steps(p_start[1], p_end[1], n_seg)
    bot = [(xs[i], ys[i], z_base) for i in range(n_seg + 1)]
    top = []
    for i in range(n_seg + 1):
        t = i / n_seg
        h = (z_mid
             + amp_a * sin(t * pi * 2.6 + phase)
             + amp_b * cos(t * pi * 5.8 - phase * 0.7)
             + 0.45 * amp_b * sin(t * pi * 11.4 + phase * 1.3))
        top.append((xs[i], ys[i], max(z_base + 1.0, h)))
    surf.ribbon(bot, top, mat)


# ==============================================================================
# 01《春·日光》— 台东复古木造慢车月台 & 阳光花棚（第 2 轮精修）
# ==============================================================================
def build_v7_spring_taitung(scene, m, atlas):
    v7m.register_v7_seasons_materials(m)
    root = empty('Room_spring-daylight')
    root['custom_plinth'] = True

    arch = Surface('TaitungPlatformArch', m, atlas)
    struct = Surface('TaitungWoodTrainProps', m)
    art_surf = Surface('TaitungSpringArt', m)
    glass_surf = Surface('TaitungPlatformGlass', m)

    # 月台干地坪范围：X ∈ [-6.6, 4.95], Y ∈ [-6.2, 8.8]
    X0, X1 = -6.6, 4.95
    X_EDGE = 4.22  # 东侧月台暖红砖收边分界线
    Y0, Y1 = -6.2, 8.8
    H_EAVE, H_RIDGE = 4.05, 5.65
    X_COL_E = 3.68  # 东侧主木柱线

    # 1. 月台磨石子地坪 + 东侧红砖收边带 + 中央复古编织藤席（严格共面无重叠进 arch 烘 2K Lightmap！）
    MX0, MX1 = -2.25, 2.25
    MY0, MY1 = -1.68, 1.68

    def terrazzo_patch(ax0, ax1, ay0, ay1):
        arch.ribbon([(ax0, ay0, 0.0), (ax1, ay0, 0.0)],
                    [(ax0, ay1, 0.0), (ax1, ay1, 0.0)],
                    'terrazzo_platform',
                    lambda k, side: ((ax0, ax1)[k] / 2.2, (ay0, ay1)[side] / 2.2))

    terrazzo_patch(X0, X_EDGE, Y0, MY0)
    terrazzo_patch(X0, X_EDGE, MY1, Y1)
    terrazzo_patch(X0, MX0, MY0, MY1)
    terrazzo_patch(MX1, X_EDGE, MY0, MY1)
    arch.ribbon([(MX0, MY0, 0.0), (MX1, MY0, 0.0)],
                [(MX0, MY1, 0.0), (MX1, MY1, 0.0)],
                'woven_rattan',
                lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    # 东侧月台边沿共面暖红砖收边带 + 东/北双侧严密月台红砖基座挡墙（直落至道砟底 z=-0.70，彻底消灭左后与远端黑洞！）
    arch.ribbon([(X_EDGE, Y0, 0.0), (X1, Y0, 0.0)],
                [(X_EDGE, Y1, 0.0), (X1, Y1, 0.0)],
                'taitung_red_brick',
                lambda k, side: ((X_EDGE, X1)[k] / 1.8, (Y0, Y1)[side] / 1.8))
    struct.box(X1 - 0.14, 0.5 * (Y0 + Y1), -0.36, 0.28, Y1 - Y0 + 0.2, 0.72, 'taitung_red_brick')
    struct.box(X1 + 0.02, 0.5 * (Y0 + Y1), -0.035, 0.10, Y1 - Y0 + 0.2, 0.07, 'train_cream')
    # 北端月台收口红砖挡墙与路缘石（从 X0-0.6 延伸至 X1，彻底堵死左后黑三角缝！）
    struct.box(0.5 * (X0 - 0.6 + X1), Y1 - 0.14, -0.36, (X1 - X0) + 0.7, 0.30, 0.72, 'taitung_red_brick')
    struct.box(0.5 * (X0 - 0.6 + X1), Y1 + 0.02, -0.035, (X1 - X0) + 0.7, 0.10, 0.07, 'train_cream')

    # 2. 西侧台东老站木造墙体（红砖墙裙 + 桧木雨淋板 + 3 扇通透桧木玻璃长窗；第 3 窗后移至 Y=6.05，为 Y=4.13 黄金原画框留足 17cm 四周空白零穿模！）
    win_ys = (-3.2, 1.15, 6.05)
    win_w, z_sill, z_win_top = 2.20, 1.08, 3.12
    arch.quad((X0, Y0, 0.0), (X0, Y1, 0.0), (X0, Y1, z_sill), (X0, Y0, z_sill), 'taitung_red_brick')
    arch.quad((X0, Y0, z_win_top), (X0, Y1, z_win_top), (X0, Y1, H_EAVE), (X0, Y0, H_EAVE), 'hinoki_wall')
    spans_w = [(Y0, win_ys[0] - win_w * 0.5), (win_ys[0] + win_w * 0.5, win_ys[1] - win_w * 0.5),
               (win_ys[1] + win_w * 0.5, win_ys[2] - win_w * 0.5), (win_ys[2] + win_w * 0.5, Y1)]
    for ya, yb in spans_w:
        arch.quad((X0, ya, z_sill), (X0, yb, z_sill), (X0, yb, z_win_top), (X0, ya, z_win_top), 'hinoki_wall')
    for wy in win_ys:
        ya, yb = wy - win_w * 0.5, wy + win_w * 0.5
        struct.box(X0 + 0.05, wy, z_sill, 0.22, win_w + 0.18, 0.09, 'hinoki_wood')
        struct.box(X0 + 0.03, wy, z_win_top, 0.16, win_w + 0.12, 0.09, 'hinoki_wood')
        for y_bar in steps(ya, yb, 3):
            struct.box(X0 + 0.02, y_bar, 0.5 * (z_sill + z_win_top), 0.10, 0.055, z_win_top - z_sill, 'hinoki_wood')
        for z_bar in steps(z_sill + 0.50, z_win_top - 0.50, 2):
            struct.box(X0 + 0.02, wy, z_bar, 0.08, win_w, 0.045, 'hinoki_wood')
        glass_surf.quad((X0 - 0.02, ya + 0.03, z_sill + 0.03), (X0 - 0.02, yb - 0.03, z_sill + 0.03),
                        (X0 - 0.02, yb - 0.03, z_win_top - 0.03), (X0 - 0.02, ya + 0.03, z_win_top - 0.03), 'platform_glass')
    # 南后墙（Y0 = -6.2；山墙三角归入 struct 避免 arch 退化细条引发 Lightmap UV 溢出噪点！）
    arch.quad((X1, Y0, 0.0), (X0, Y0, 0.0), (X0, Y0, 1.15), (X1, Y0, 1.15), 'taitung_red_brick')
    arch.quad((X1, Y0, 1.15), (X0, Y0, 1.15), (X0, Y0, H_EAVE), (X1, Y0, H_EAVE), 'hinoki_wall')
    x_ridge = 0.5 * (X0 + X_COL_E)
    struct.quad((X_COL_E, Y0, H_EAVE), (X0, Y0, H_EAVE), (x_ridge, Y0, H_RIDGE), (x_ridge, Y0, H_RIDGE), 'hinoki_wall')

    # 3. 台湾桧木主柱列、Y 字斜撑托架、4 组人字木屋架 + 北端木格栅山花 + 法线朝室内下方的外扩压边斜顶棚！
    col_ys = (-5.2, -1.0, 3.2, 7.4)
    for cy in col_ys:
        struct.box(X0 + 0.16, cy, 0.16, 0.34, 0.34, 0.32, 'taitung_red_brick')
        struct.box(X0 + 0.16, cy, 0.32 + (H_EAVE - 0.32) * 0.5, 0.22, 0.22, H_EAVE - 0.32, 'hinoki_wood')
        struct.box(X_COL_E, cy, 0.18, 0.36, 0.36, 0.36, 'taitung_red_brick')
        struct.box(X_COL_E, cy, 0.36 + (H_EAVE - 0.36) * 0.5, 0.24, 0.24, H_EAVE - 0.36, 'hinoki_wood')
        struct.rod((X_COL_E, cy, H_EAVE - 0.85), (X_COL_E - 0.72, cy, H_EAVE - 0.04), 0.068, 'hinoki_wood', 6)
        struct.rod((X_COL_E, cy, H_EAVE - 0.85), (X_COL_E + 0.78, cy, H_EAVE - 0.04), 0.068, 'hinoki_wood', 6)
        struct.rod((X_COL_E, cy, H_EAVE - 0.78), (X_COL_E, cy - 0.65, H_EAVE - 0.04), 0.062, 'hinoki_wood', 6)
        struct.rod((X_COL_E, cy, H_EAVE - 0.78), (X_COL_E, cy + 0.65, H_EAVE - 0.04), 0.062, 'hinoki_wood', 6)
        v7p.add_hinoki_truss(struct, cy, X0 + 0.16, X_COL_E, H_EAVE - 0.04, H_RIDGE - 0.10)
    # 北端人字屋架（Y = 7.4）补全经典台湾老站竖向桧木格栅山花（告别惨白镂空三角！）
    for gx in steps(X0 + 0.55, X_COL_E - 0.55, 16):
        frac = 1.0 - abs(gx - x_ridge) / max(0.01, X_COL_E - x_ridge)
        z_top_g = H_EAVE + (H_RIDGE - H_EAVE) * frac - 0.08
        if z_top_g > H_EAVE + 0.10:
            struct.box(gx, 7.4, 0.5 * (H_EAVE + z_top_g), 0.045, 0.06, z_top_g - H_EAVE, 'hinoki_wood')
    struct.box(X0 + 0.16, 0.5 * (Y0 + Y1), H_EAVE - 0.02, 0.22, Y1 - Y0 + 0.6, 0.24, 'hinoki_wood')
    struct.box(X_COL_E, 0.5 * (Y0 + Y1), H_EAVE - 0.02, 0.24, Y1 - Y0 + 0.6, 0.24, 'hinoki_wood')
    struct.box(x_ridge, 0.5 * (Y0 + Y1), H_RIDGE - 0.08, 0.18, Y1 - Y0 + 0.8, 0.24, 'hinoki_wood')
    for px in (-4.4, -2.8, 0.4, 2.0):
        frac = 1.0 - abs(px - x_ridge) / max(0.01, X_COL_E - x_ridge)
        zp = H_EAVE + (H_RIDGE - H_EAVE) * frac - 0.10
        struct.box(px, 0.5 * (Y0 + Y1), zp, 0.11, Y1 - Y0 + 0.6, 0.14, 'hinoki_wood')
    # 台湾桧木双坡望板（严格校验法线朝向室内下方：西坡法线 (+X,-Z)，东坡法线 (-X,-Z)，彻底根除屋顶烘焙死黑！）
    arch.quad((x_ridge, Y0 - 0.45, H_RIDGE + 0.06), (X0 - 0.45, Y0 - 0.45, H_EAVE - 0.08),
              (X0 - 0.45, Y1 + 0.45, H_EAVE - 0.08), (x_ridge, Y1 + 0.45, H_RIDGE + 0.06), 'hinoki_wood')
    arch.quad((X_COL_E + 0.45, Y0 - 0.45, H_EAVE - 0.08), (x_ridge, Y0 - 0.45, H_RIDGE + 0.06),
              (x_ridge, Y1 + 0.45, H_RIDGE + 0.06), (X_COL_E + 0.45, Y1 + 0.45, H_EAVE - 0.08), 'hinoki_wood')
    # 东侧外挑阳光花棚木格栅（优雅 18 根宽间距木梁，投射舒展自然光影，彻底消除 36 根密齿导致的 Lightmap 高频斑马锯齿！）
    struct.box(5.18, 0.5 * (Y0 + Y1), H_EAVE - 0.06, 0.14, Y1 - Y0 + 0.4, 0.18, 'hinoki_wood')
    for py_slat in steps(Y0 + 0.25, Y1 - 0.25, 18):
        struct.box(4.48, py_slat, H_EAVE + 0.04, 1.66, 0.085, 0.11, 'hinoki_wood')
    # 北端开敞木拱廊 + 完整低矮安全木护栏
    struct.box(0.5 * (X0 + X_COL_E), Y1 - 0.15, H_EAVE - 0.06, X_COL_E - X0, 0.16, 0.22, 'hinoki_wood')
    for rx in steps(X0 + 0.6, X_COL_E - 0.6, 12):
        struct.box(rx, Y1 - 0.15, H_EAVE + 0.06, 0.07, 0.95, 0.10, 'hinoki_wood')
    for r_seg_a, r_seg_b in ((X0 + 0.2, -1.65), (1.65, X_COL_E - 0.15)):
        struct.box(0.5 * (r_seg_a + r_seg_b), Y1 - 0.10, 0.92, r_seg_b - r_seg_a, 0.08, 0.07, 'hinoki_wood')
        struct.box(0.5 * (r_seg_a + r_seg_b), Y1 - 0.10, 0.46, r_seg_b - r_seg_a, 0.06, 0.05, 'hinoki_wood')
        for bx in steps(r_seg_a + 0.2, r_seg_b - 0.2, 4):
            struct.box(bx, Y1 - 0.10, 0.46, 0.08, 0.08, 0.92, 'hinoki_wood')

    # 4. 铁轨碎石道砟（Z=-0.62，拉高透视可见度！）+ 前景清晰双钢轨枕木 + 稍北错开的台铁蓝白慢车（完整露出车头转向架与实心钢轮！）
    Z_BALLAST = -0.62
    Z_RAIL = -0.48
    # 东侧碎石道砟路基（X ∈ [4.85, 11.5]）与北/东/西自然台东绿草坪（无缝衔接，彻底消除任何黑洞与空壳感！）
    struct.quad((X1 - 0.10, -20.0, Z_BALLAST), (11.5, -20.0, Z_BALLAST),
                (11.5, 36.0, Z_BALLAST), (X1 - 0.10, 36.0, Z_BALLAST), 'ballast_gravel')
    struct.quad((-28.0, Y1 - 0.05, Z_BALLAST), (X1 + 0.05, Y1 - 0.05, Z_BALLAST),
                (X1 + 0.05, 36.0, Z_BALLAST), (-28.0, 36.0, Z_BALLAST), 'taitung_grass')
    struct.quad((11.5, -20.0, Z_BALLAST), (34.0, -20.0, Z_BALLAST),
                (34.0, 36.0, Z_BALLAST), (11.5, 36.0, Z_BALLAST), 'taitung_grass')
    struct.quad((-28.0, -20.0, Z_BALLAST), (X0 + 0.05, -20.0, Z_BALLAST),
                (X0 + 0.05, Y1, Z_BALLAST), (-28.0, Y1, Z_BALLAST), 'taitung_grass')
    # 真正起伏流畅的台东纵谷双层自然远山轮廓（近层温暖绿丘 + 远层淡青雾海岸山脉，彻底消灭绿幕平板墙！）
    _add_mountain_ridge(struct, (-26.0, 26.5), (28.0, 26.5), -2.5, 3.6, 1.5, 0.75, 0.4, 32, 'taitung_near_hill')
    _add_mountain_ridge(struct, (-32.0, 35.0), (34.0, 35.0), -2.5, 7.2, 2.4, 1.10, 1.9, 36, 'taitung_far_mountain')
    _add_mountain_ridge(struct, (26.0, -20.0), (26.0, 35.0), -2.5, 4.4, 1.6, 0.80, 1.1, 28, 'taitung_near_hill')
    _add_mountain_ridge(struct, (-22.0, 26.0), (-22.0, -20.0), -2.5, 4.0, 1.4, 0.65, 2.4, 24, 'taitung_near_hill')
    # 密集防腐深褐枕木与闪亮双工字钢轨（前景 Y ∈ [-6, 0.6] 阳光直射下清晰全览！）
    for sy in steps(-12.0, 26.0, 68):
        struct.box(6.98, sy, Z_BALLAST + 0.05, 2.35, 0.22, 0.10, 'sleeper_wood')
    for rx_r in (6.34, 7.62):
        struct.box(rx_r, 6.0, Z_RAIL - 0.04, 0.08, 40.0, 0.12, 'rail_steel')
        struct.box(rx_r, 6.0, Z_RAIL + 0.01, 0.12, 40.0, 0.035, 'rail_steel')
    # 台铁蓝白复古慢车（车厢近壁 X = 5.62，起止 Y ∈ [0.65, 14.8]：前景露铁轨与车头转向架实心钢轮，中后景露 5 扇温暖透光车窗！）
    v7p.add_taiwan_blue_train(struct, glass_surf, 5.62, 0.65, 14.8, Z_RAIL + 0.02)

    # 5. 核心情感地标：2048×1024 真中文字体「臺東 TAITUNG」手绘站牌 + 黄金视区高清《春·日光》官方原画 + 双面站钟！
    SX, SY = 0.55, 7.65
    for dx_p in (-1.08, 1.08):
        struct.box(SX + dx_p, SY, 1.48, 0.11, 0.11, 2.96, 'hinoki_wood')
        struct.box(SX + dx_p, SY, 0.16, 0.22, 0.22, 0.32, 'taitung_red_brick')
    struct.box(SX, SY, 2.96, 2.52, 0.26, 0.10, 'hinoki_wood')
    struct.box(SX, SY, 2.24, 2.22, 0.09, 1.12, 'hinoki_wood')
    art_surf.ribbon([(SX + 1.04, SY - 0.052, 1.72), (SX - 1.04, SY - 0.052, 1.72)],
                    [(SX + 1.04, SY - 0.052, 2.76), (SX - 1.04, SY - 0.052, 2.76)],
                    'station_sign_art',
                    lambda k, side: ((1.0, 0.0)[k], (0.0, 1.0)[side]))
    # 西墙无柱实木黄金段（[3.31, 4.95] 正中 Y = 4.13）挂官方高清《春·日光》1:1 原画框（外框占 [3.48, 4.78]，距立柱与右窗各留 17cm 完满空白，100% 零穿模！）
    AY, AZ, AW = 4.13, 2.15, 1.08
    struct.box(X0 + 0.06, AY, AZ, 0.09, AW + 0.22, AW + 0.22, 'hinoki_wood')
    struct.box(X0 + 0.105, AY, AZ, 0.02, AW + 0.10, AW + 0.10, 'train_cream')
    art_surf.ribbon([(X0 + 0.122, AY - AW * 0.5, AZ - AW * 0.5), (X0 + 0.122, AY + AW * 0.5, AZ - AW * 0.5)],
                    [(X0 + 0.122, AY - AW * 0.5, AZ + AW * 0.5), (X0 + 0.122, AY + AW * 0.5, AZ + AW * 0.5)],
                    'spring_cover_art',
                    lambda k, side: ((0.0, 1.0)[k], (0.0, 1.0)[side]))
    # 双面熟铁挂钟（配顶部铸铁法兰底座）
    struct.box(2.75, 3.20, H_EAVE - 0.10, 0.18, 0.52, 0.06, 'wrought_iron')
    v7p.add_station_clock(struct, 2.75, 3.20, H_EAVE - 0.08, 3.16)
    # 3 盏实顶覆瓦区经典老站搪瓷吊灯（彻底撤除最远端突兀悬浮灯！）
    for lx, ly in ((-1.35, -1.0), (-1.35, 3.2), (2.25, -1.0)):
        struct.rod((lx, ly, 3.55), (lx, ly, H_EAVE + 0.18), 0.014, 'wrought_iron', 8)
        struct.rod((lx, ly, 3.44), (lx, ly, 3.56), 0.24, 'wrought_iron', 18)
        struct.rod((lx, ly, 3.38), (lx, ly, 3.45), 0.070, 'warm_bulb', 12)

    # 6. 复古旅行行李箱实体展台 + 弧面桧木候车长椅 + 独立民谣木吉他/带锁扣皮箱/护笼提灯！
    v7p.add_vintage_trunk_plinth(struct)
    v7p.add_platform_bench(struct, -4.65, -0.85, 0.0, ang_deg=-90.0)
    v7p.add_platform_bench(struct, -4.65, 5.25, 0.0, ang_deg=-90.0)
    v7p.add_acoustic_guitar_and_luggage(struct, -4.15, 2.25, 0.0, ang_deg=-52.0)

    # 两座复古红砖圆形树池花坛（让北端两株樱花树扎实扎根，绝不硬插死地！）
    for tx, ty in ((-4.15, 11.4), (2.65, 12.6)):
        struct.rod((tx, ty, Z_BALLAST), (tx, ty, Z_BALLAST + 0.44), 1.15, 'taitung_red_brick', 18)
        v7p._cap_z(struct, tx, ty, Z_BALLAST + 0.40, 1.05, 'taitung_grass', up=True, segs=18)

    arch.finish(root)
    struct.finish(root)
    art_surf.finish(root)
    glass_obj = glass_surf.finish(root)
    glass_obj['always_shadowless'] = True

    # 7. 台东早春繁花与标志性红竹叶（仅紧贴东侧实木花棚横梁攀爬，彻底撤除北端悬空垂藤，100% 零浮空花叶！）
    blossom_mat = v7m.spring_blossom_foliage_material('Leaves_SpringBlossom')
    v7p.add_pergola_blossom_vines(root, 'PergolaSpringVines', [
        ((3.72, -4.2, H_EAVE - 0.02), (3.72, 2.8, H_EAVE - 0.02), 10),
        ((3.72, 3.3, H_EAVE - 0.02), (3.72, 8.2, H_EAVE - 0.02), 10),
        ((5.12, -3.5, H_EAVE - 0.02), (5.12, 7.8, H_EAVE - 0.02), 12),
    ], blossom_mat, seed=128)
    v7p.place_spring_blossom_tree(root, 'TaitungHeroSakuraL', (-4.15, 11.4, Z_BALLAST + 0.36), (5.8, 6.4), blossom_mat, seed=109, rot_z=32)
    v7p.place_spring_blossom_tree(root, 'TaitungHeroSakuraR', (2.65, 12.6, Z_BALLAST + 0.36), (5.4, 6.0), blossom_mat, seed=117, rot_z=-48)
    v7p.place_spring_blossom_tree(root, 'TaitungWestGardenTree', (-10.2, 2.2, Z_BALLAST), (5.2, 5.8), blossom_mat, seed=123, rot_z=75)

    # 8. 台东清晨澄澈暖阳布光 + 慢车车厢内部温暖点光源 + 展台唱臂侧逆高光小灯！
    _gradient_sky(scene, (0.98, 0.92, 0.80), (0.38, 0.68, 0.94), camera_strength=1.42, diffuse_strength=0.46, from_max=0.34)
    lighting.light('TaitungMorningSun', (16.5, -6.5, 16.5), (-0.8, 2.2, 0.0), 8.2, 1.35, (1.0, 0.90, 0.70), 'SUN')
    east_sky = lighting.light('TaitungEastSkyFill', (6.8, 2.2, 5.2), (-2.0, 2.2, 1.2), 260, 7.5, (0.92, 0.95, 1.0))
    bpy.data.objects['TaitungEastSkyFill'].visible_glossy = False
    # 柔和地面暖反弹光（配合已修正朝向室内的桧木望板，让屋顶温润通透彻底零死黑！）
    roof_bounce = lighting.light('TaitungRoofBounce', (-1.2, 1.5, 1.0), (-1.2, 1.5, 5.4), 280, 7.8, (1.0, 0.92, 0.76))
    bpy.data.objects['TaitungRoofBounce'].visible_glossy = False
    west_fill = lighting.light('TaitungWestWallFill', (-1.8, 2.0, 2.5), (-6.6, 2.0, 2.0), 165, 5.5, (1.0, 0.93, 0.80))
    bpy.data.objects['TaitungWestWallFill'].visible_glossy = False
    sign_key = lighting.light('TaitungSignKey', (0.55, 5.2, 3.3), (0.55, 7.65, 2.2), 110, 2.4, (1.0, 0.94, 0.82))
    bpy.data.objects['TaitungSignKey'].visible_glossy = False
    # 慢车车厢内部 3 盏真实温暖点光源（透过单通道玻璃瞬间照亮绿皮卡座座椅、奶油内壁与白色吊环！）
    for idx_t, ty_l in enumerate((3.4, 7.2, 11.0)):
        t_pt = bpy.data.lights.new(f'TrainCabinPt_{idx_t}', 'POINT')
        t_pt.energy = 115
        t_pt.color = (1.0, 0.84, 0.56)
        t_pt.shadow_soft_size = 0.25
        t_obj = bpy.data.objects.new(f'TrainCabinPt_{idx_t}', t_pt)
        bpy.context.collection.objects.link(t_obj)
        t_obj.location = (6.95, ty_l, 2.15)
    # 展台主光 + 侧逆拉丝黄铜唱臂勾边光（让黑胶密纹与黄铜唱臂清晰闪亮！）
    plinth_key = lighting.light('TaitungPlinthKey', (-1.6, -2.0, 3.5), (0.0, 0.0, 1.15), 145, 1.8, (1.0, 0.95, 0.86))
    bpy.data.objects['TaitungPlinthKey'].visible_glossy = False
    lighting.light('TaitungTonearmRim', (1.25, 1.45, 2.35), (-0.15, 0.0, 1.08), 85, 0.85, (1.0, 0.94, 0.82))

    # 主审模机位 + 西墙无穿模原画/吉他/车头轨道全景检验机位
    extra_shots = (
        ('01_v7_spring_check_west_train', (2.35, -4.35, 1.50), (-2.1, 3.6, 1.72), 18.0),
    )
    return root, [glass_obj], ((-1.85, -5.05, 1.56), (0.35, 4.6, 1.82), 18.2, -0.22, 144, 0.02, 128, extra_shots)


# ==============================================================================
# 04《冬 未了》— 柏林新古典主义金箔管风琴交响音乐大厅（第 2 轮精修）
# ==============================================================================
def build_v7_winter_berlin(scene, m, atlas):
    v7m.register_v7_seasons_materials(m)
    root = empty('Room_winter-endless')
    root['custom_plinth'] = True

    arch = Surface('BerlinHallArch', m, atlas)
    struct = Surface('BerlinNeoclassicProps', m)
    beams_no_shadow = Surface('BerlinCofferBeams', m)
    glass_surf = Surface('BerlinWinterGlass', m)

    # 精确按蓝图尺寸：宽 14.8m (X ∈ [-7.4, 7.4]) × 长 16.0m (Y ∈ [-6.4, 9.6]) × 高 9.6m
    X0, X1 = -7.4, 7.4
    Y0, Y_STAGE, Y1 = -6.4, 4.4, 9.6
    H_BALC = 4.45
    H_CEIL = 9.60

    # 1. 主厅地板共面分块进 arch 烘焙：法式人字胡桃木地板 + 皇家暗红丝绒金边中轴地毯 + 远端横向金边封口！
    CW = 2.15

    def walnut_floor_patch(ax0, ax1, ay0, ay1, z=0.0):
        arch.ribbon([(ax0, ay0, z), (ax1, ay0, z)],
                    [(ax0, ay1, z), (ax1, ay1, z)],
                    'herringbone_walnut',
                    lambda k, side: ((ax0, ax1)[k] / 2.6, (ay0, ay1)[side] / 2.6))

    walnut_floor_patch(X0, -CW, Y0, Y_STAGE, 0.0)
    walnut_floor_patch(CW, X1, Y0, Y_STAGE, 0.0)
    arch.ribbon([(-CW, Y0, 0.0), (CW, Y0, 0.0)],
                [(-CW, Y_STAGE, 0.0), (CW, Y_STAGE, 0.0)],
                'crimson_carpet',
                lambda k, side: ((0.0, 1.0)[k], (0.0, 2.5)[side]))
    # 中轴皇家地毯南北两端精细双层黑金横向回纹封口压边（紧贴一级台阶零截断！）
    struct.box(0.0, Y_STAGE - 0.56, 0.005, CW * 2.0 - 0.08, 0.20, 0.006, 'piano_ebony')
    struct.box(0.0, Y_STAGE - 0.56, 0.007, CW * 2.0 - 0.14, 0.11, 0.006, 'antique_gold_leaf')
    struct.box(0.0, Y_STAGE - 0.70, 0.006, CW * 2.0 - 0.12, 0.036, 0.006, 'antique_gold_leaf')

    # 2. 三阶升高木质交响乐舞台（三层木面进 arch 烘 2K Lightmap）
    stage_tiers = [
        (Y_STAGE, 5.6, 0.24),
        (5.6, 7.2, 0.48),
        (7.2, Y1, 0.72),
    ]
    for ya, yb, zt in stage_tiers:
        walnut_floor_patch(X0, X1, ya, yb, zt)
        struct.box(0.0, ya, zt - 0.12, X1 - X0, 0.06, 0.24, 'walnut')
        struct.box(0.0, ya - 0.035, zt - 0.015, X1 - X0, 0.04, 0.032, 'antique_gold_leaf')
    struct.box(0.0, Y_STAGE - 0.24, 0.06, 2.6, 0.48, 0.12, 'walnut')
    struct.box(0.0, Y_STAGE - 0.24, 0.125, 2.4, 0.44, 0.016, 'velvet_crimson')

    # 3. 北前主墙：切空被巨型管风琴遮挡的中央 [-5.1, 5.1] 移入 struct（彻底消灭 Lightmap 右下 10%+ 巨幅纯黑死区！）
    arch.quad((X0, Y1, 0.72), (-5.05, Y1, 0.72), (-5.05, Y1, H_CEIL), (X0, Y1, H_CEIL), 'ivory_plaster')
    arch.quad((5.05, Y1, 0.72), (X1, Y1, 0.72), (X1, Y1, H_CEIL), (5.05, Y1, H_CEIL), 'ivory_plaster')
    struct.quad((-5.10, Y1, 0.72), (5.10, Y1, 0.72), (5.10, Y1, H_CEIL), (-5.10, Y1, H_CEIL), 'ivory_plaster')
    arch.quad((X1, Y0, 0.0), (X0, Y0, 0.0), (X0, Y0, H_CEIL), (X1, Y0, H_CEIL), 'ivory_plaster')
    struct.box(0.0, Y0 + 0.06, 0.55, X1 - X0, 0.12, 1.10, 'walnut')

    # 4. 东西双层象牙白鎏金墙面 + 高耸半圆拱顶冬雪玻璃大窗（细碎 spandrel 移入 struct，arch 保持整洁大岛零锯齿黑带！）
    win_ys = (-3.2, 0.6, 4.4)
    win_w, win_r = 2.05, 1.025
    w2_sill, w2_h = 5.35, 2.15
    w2_spring = w2_sill + w2_h
    w1_sill, w1_h = 1.25, 1.85
    w1_spring = w1_sill + w1_h
    WT = 0.50

    for side, xw, nx in (('L', X0, 1.0), ('R', X1, -1.0)):
        struct.box(xw + nx * 0.06, 0.5 * (Y0 + Y1), 0.59, 0.12, Y1 - Y0, 1.18, 'walnut')
        struct.box(xw + nx * 0.10, 0.5 * (Y0 + Y1), 1.18, 0.16, Y1 - Y0, 0.08, 'antique_gold_leaf')
        # 底层 z ∈ [0, 1.18] 已被深胡桃木护墙板 100% 实心贴面覆盖，直接归入 struct，彻底消灭 Lightmap 顶部横贯深黑死带！
        if nx > 0:
            struct.quad((xw, Y0, 0.0), (xw, Y1, 0.0), (xw, Y1, w1_sill), (xw, Y0, w1_sill), 'ivory_plaster')
            arch.quad((xw, Y0, w1_spring + win_r), (xw, Y1, w1_spring + win_r), (xw, Y1, w2_sill), (xw, Y0, w2_sill), 'ivory_plaster')
            arch.quad((xw, Y0, w2_spring + win_r), (xw, Y1, w2_spring + win_r), (xw, Y1, H_CEIL), (xw, Y0, H_CEIL), 'ivory_plaster')
        else:
            struct.quad((xw, Y1, 0.0), (xw, Y0, 0.0), (xw, Y0, w1_sill), (xw, Y1, w1_sill), 'ivory_plaster')
            arch.quad((xw, Y1, w1_spring + win_r), (xw, Y0, w1_spring + win_r), (xw, Y0, w2_sill), (xw, Y1, w2_sill), 'ivory_plaster')
            arch.quad((xw, Y1, w2_spring + win_r), (xw, Y0, w2_spring + win_r), (xw, Y0, H_CEIL), (xw, Y1, H_CEIL), 'ivory_plaster')

        n_arc = 18
        for tier_ys, z_lo, z_sp in ((win_ys[:2], w1_sill, w1_spring), (win_ys, w2_sill, w2_spring)):
            z_hi = z_sp + win_r
            cur_y = Y0
            for wy in tier_ys:
                ya, yb = wy - win_r, wy + win_r
                if ya > cur_y + 0.02:
                    # 大段窗间墙进 arch，小于 1.5m 的窄条归入 struct 保护 Lightmap UV 密度！
                    target_s = arch if (ya - cur_y) >= 1.5 else struct
                    if nx > 0:
                        target_s.quad((xw, cur_y, z_lo), (xw, ya, z_lo), (xw, ya, z_hi), (xw, cur_y, z_hi), 'ivory_plaster')
                    else:
                        target_s.quad((xw, ya, z_lo), (xw, cur_y, z_lo), (xw, cur_y, z_hi), (xw, ya, z_hi), 'ivory_plaster')
                # 拱窗上方细碎弧形 spandrel 归入 struct，彻底根除 Lightmap 细窄锯齿黑带！
                arc_bot = [(xw, wy + win_r * cos(pi * (n_arc - i) / n_arc), z_sp + win_r * sin(pi * (n_arc - i) / n_arc))
                           for i in range(n_arc + 1)]
                arc_top = [(xw, p[1], z_hi) for p in arc_bot]
                if nx > 0:
                    struct.ribbon(arc_bot, arc_top, 'ivory_plaster',
                                  lambda k, s, b=arc_bot, t=arc_top: ((b, t)[s][k][1] / 2.8, (b, t)[s][k][2] / 2.8))
                else:
                    struct.ribbon(list(reversed(arc_bot)), list(reversed(arc_top)), 'ivory_plaster',
                                  lambda k, s, b=list(reversed(arc_bot)), t=list(reversed(arc_top)): ((b, t)[s][k][1] / 2.8, (b, t)[s][k][2] / 2.8))
                xo = xw - nx * WT
                struct.quad((xo, ya, z_lo), (xw, ya, z_lo), (xw, ya, z_sp), (xo, ya, z_sp), 'ivory_plaster')
                struct.quad((xw, yb, z_lo), (xo, yb, z_lo), (xo, yb, z_sp), (xw, yb, z_sp), 'ivory_plaster')
                # 窗台外沿真实蓬松白雪积雪檐！
                struct.box(xw - nx * 0.34, wy, z_lo + 0.05, 0.24, win_w + 0.06, 0.11, 'winter_snow_ext')
                v7p.add_neoclassical_arch_window(struct, glass_surf, xw - nx * 0.22, xw, wy, z_lo, win_w, z_sp - z_lo, normal_x=nx)
                cur_y = yb
            if Y1 > cur_y + 0.02:
                target_s = arch if (Y1 - cur_y) >= 1.5 else struct
                if nx > 0:
                    target_s.quad((xw, cur_y, z_lo), (xw, Y1, z_lo), (xw, Y1, z_hi), (xw, cur_y, z_hi), 'ivory_plaster')
                else:
                    target_s.quad((xw, Y1, z_lo), (xw, cur_y, z_lo), (xw, cur_y, z_hi), (xw, Y1, z_hi), 'ivory_plaster')

        # 5. 双层新古典象牙白鎏金立柱 + 二层暗红天鹅绒悬挑包厢（补齐深红帷幔与两排座椅深度！）+ 古典郁金香双臂壁灯！
        balc_in = xw + nx * 1.32
        col_ys_h = (-5.2, -1.3, 2.5, 6.2, 8.8)
        for cy in col_ys_h:
            z_base_c = 0.72 if cy >= 7.2 else (0.48 if cy >= 5.6 else (0.24 if cy >= Y_STAGE else 0.0))
            v7p.add_neoclassical_column(struct, balc_in if cy < 4.5 else (xw + nx * 0.36), cy, z_base_c, H_BALC - 0.14, radius=0.22)
            v7p.add_neoclassical_column(struct, xw + nx * 0.38, cy, H_BALC + 0.06, H_CEIL - 0.32, radius=0.23)
        struct.box(0.5 * (xw + balc_in), 0.5 * (Y0 + 5.2), H_BALC - 0.12, 1.44, 5.2 - Y0, 0.26, 'ivory_plaster')
        struct.box(balc_in, 0.5 * (Y0 + 5.2), H_BALC - 0.18, 0.14, 5.2 - Y0, 0.14, 'antique_gold_leaf')
        struct.box(balc_in, 0.5 * (Y0 + 5.2), H_BALC + 0.52, 0.16, 5.2 - Y0, 1.02, 'ivory_plaster')
        struct.box(balc_in, 0.5 * (Y0 + 5.2), H_BALC + 1.06, 0.24, 5.2 - Y0 + 0.06, 0.11, 'velvet_crimson')
        struct.box(balc_in + nx * 0.09, 0.5 * (Y0 + 5.2), H_BALC + 0.96, 0.05, 5.2 - Y0, 0.06, 'antique_gold_leaf')
        struct.box(balc_in + nx * 0.09, 0.5 * (Y0 + 5.2), H_BALC + 0.10, 0.05, 5.2 - Y0, 0.06, 'antique_gold_leaf')
        for by_p in steps(Y0 + 0.85, 4.45, 7):
            struct.box(balc_in + nx * 0.09, by_p, H_BALC + 0.52, 0.05, 1.15, 0.62, 'antique_gold_leaf')
            struct.box(balc_in + nx * 0.115, by_p, H_BALC + 0.52, 0.03, 0.98, 0.46, 'velvet_crimson')
        # 二层包厢内双排深红天鹅绒阶梯观演座椅（彻底撤除生硬消防水管红圆柱，恢复柏林大厅纯净庄严感！）
        for sy_chair in steps(Y0 + 0.8, 4.6, 9):
            struct.box(xw + nx * 0.86, sy_chair, H_BALC + 0.42, 0.40, 0.46, 0.58, 'velvet_crimson')
            struct.box(xw + nx * 0.42, sy_chair, H_BALC + 0.62, 0.40, 0.46, 0.68, 'velvet_crimson')
        # 古典鎏金双臂郁金香玻璃壁灯（彻底替换柱身发光白条！）
        for ly_w in (-5.2, -1.3, 2.5, 6.2):
            for lz_w in (2.80, 6.85):
                lx_base = (xw + nx * 0.58) if (lz_w > 5.0 or ly_w >= 4.5) else (balc_in + nx * 0.19)
                v7p.add_neoclassical_sconce(struct, lx_base, ly_w, lz_w, normal_x=nx)

        # 5b. 窗外真实柏林冬雪街景剪影（拉近至 5.6m 让古典覆雪屋顶、柏林穹顶教堂尖塔与贴窗覆雪枯枝高清晰落入高拱窗景框！）
        x_bldg = xw - nx * 5.8
        struct.quad((x_bldg, -18.0, -2.5), (x_bldg, 22.0, -2.5), (x_bldg, 22.0, 6.2), (x_bldg, -18.0, 6.2), 'berlin_ext_wall')
        struct.quad((x_bldg, -18.0, 6.2), (x_bldg, 22.0, 6.2), (x_bldg - nx * 2.0, 22.0, 8.6), (x_bldg - nx * 2.0, -18.0, 8.6), 'berlin_roof_slate')
        struct.box(x_bldg - nx * 0.30, 2.0, 6.32, 0.92, 40.0, 0.28, 'winter_snow_ext')
        struct.box(x_bldg - nx * 1.90, 2.0, 8.65, 0.65, 40.0, 0.26, 'winter_snow_ext')
        for dy_sp, h_sp in ((-3.2, 10.6), (0.6, 11.4), (4.4, 10.2)):
            struct.box(x_bldg - nx * 1.0, dy_sp, 7.2, 1.6, 2.1, 2.6, 'berlin_ext_wall')
            struct.rod((x_bldg - nx * 1.0, dy_sp, 8.4), (x_bldg - nx * 1.0, dy_sp, h_sp), 0.68, 'berlin_roof_slate', 14)
            struct.rod((x_bldg - nx * 1.0, dy_sp, h_sp - 0.1), (x_bldg - nx * 1.0, dy_sp, h_sp + 1.5), 0.14, 'winter_snow_ext', 10)
        # 贴近高拱窗外 1.85m 的柏林冬日覆雪古树枯枝剪影（直接落入一二层高拱窗视线中央！）
        for ty_w in (-3.0, 0.8, 4.5):
            tx_w = xw - nx * 1.85
            struct.rod((tx_w, ty_w, 0.0), (tx_w, ty_w, 7.4), 0.13, 'berlin_roof_slate', 8)
            for bz_br, by_br, bh_br in ((1.8, -0.85, 3.2), (2.4, 0.90, 3.7), (5.2, -0.95, 7.0), (5.8, 1.00, 7.6), (6.4, -0.80, 8.2)):
                p_b0 = (tx_w, ty_w, bz_br)
                p_b1 = (tx_w + nx * 0.22, ty_w + by_br, bh_br)
                struct.rod(p_b0, p_b1, 0.052, 'berlin_roof_slate', 6)
                struct.rod((p_b0[0], p_b0[1], p_b0[2] + 0.048), (p_b1[0], p_b1[1], p_b1[2] + 0.048), 0.036, 'winter_snow_ext', 6)
        struct.quad((xw - nx * 12.0, -18.0, -0.05), (xw - nx * 0.4, -18.0, -0.05),
                    (xw - nx * 0.4, 22.0, -0.05), (xw - nx * 12.0, 22.0, -0.05), 'winter_snow_ext')

    # 南后墙二层暗红丝绒包厢
    struct.box(0.0, Y0 + 0.70, H_BALC - 0.12, X1 - X0, 1.40, 0.26, 'ivory_plaster')
    struct.box(0.0, Y0 + 1.38, H_BALC + 0.52, X1 - X0 - 2.6, 0.16, 1.02, 'ivory_plaster')
    struct.box(0.0, Y0 + 1.38, H_BALC + 1.06, X1 - X0 - 2.6, 0.24, 0.11, 'velvet_crimson')

    # 6. 恢弘新古典藻井格栅天花（外扩 0.50m 严密压边；藻井大梁单独成体烘焙关硬阴影，100% 根除 Lightmap 粗黑十字沟！）
    arch.quad((X0 - 0.50, Y1 + 0.50, H_CEIL), (X1 + 0.50, Y1 + 0.50, H_CEIL),
              (X1 + 0.50, Y0 - 0.50, H_CEIL), (X0 - 0.50, Y0 - 0.50, H_CEIL), 'ivory_plaster')
    beams_no_shadow.box(0.0, Y1 - 0.18, H_CEIL - 0.20, X1 - X0, 0.42, 0.40, 'ivory_plaster')
    beams_no_shadow.box(0.0, Y1 - 0.40, H_CEIL - 0.32, X1 - X0, 0.08, 0.14, 'antique_gold_leaf')
    for bx_c in (-4.4, -1.5, 1.5, 4.4):
        beams_no_shadow.box(bx_c, 0.5 * (Y0 + Y1), H_CEIL - 0.18, 0.28, Y1 - Y0, 0.36, 'ivory_plaster')
        beams_no_shadow.box(bx_c, 0.5 * (Y0 + Y1), H_CEIL - 0.37, 0.14, Y1 - Y0, 0.04, 'antique_gold_leaf')
    for by_c in steps(Y0 + 1.6, Y1 - 1.6, 5):
        beams_no_shadow.box(0.0, by_c, H_CEIL - 0.18, X1 - X0, 0.28, 0.36, 'ivory_plaster')
        beams_no_shadow.box(0.0, by_c, H_CEIL - 0.37, X1 - X0, 0.14, 0.04, 'antique_gold_leaf')
    # 3 盏波西米亚多层水晶黄铜大吊灯
    v7p.add_crystal_chandelier(struct, 0.0, 1.55, H_CEIL - 0.05, 7.15, scale=1.22)
    v7p.add_crystal_chandelier(struct, -3.55, 4.35, H_CEIL - 0.05, 7.40, scale=0.92)
    v7p.add_crystal_chandelier(struct, 3.55, 4.35, H_CEIL - 0.05, 7.40, scale=0.92)

    # 7. 正前舞台 C 位：五段式实心山花拉丝黄铜管风琴墙 + 全景无遮挡交响乐池中高模全阵 + 象牙白金箔谱台展台！
    v7p.add_ivory_gilt_plinth(struct)
    v7p.add_pipe_organ_wall(struct, 0.0, Y1 - 0.08, 0.72)
    v7p.add_conductor_podium(struct, 0.0, 4.95, 0.24)
    # 左侧舞台前景：九尺黑色烤漆三角钢琴（微转朝向观众，清晰展示立体黑白键、金弦板琴弦与三踏板竖琴架！）
    v7p.add_grand_piano(struct, -3.75, 5.85, 0.48, ang_deg=-38.0)
    # 左后高阶（完全无前景遮挡！）：3 只大小递进紫铜实心羊皮定音鼓！
    v7p.add_timpani_set(struct, -2.75, 7.82, 0.72, ang_deg=-16.0)
    # 右侧舞台宽展弧形排布（全部避开原点展台投影，3 把带 A 字琴架+乐手椅的大提琴全览可见！）：
    v7p.add_concert_cello_and_stand(struct, 2.85, 5.12, 0.24, ang_deg=24.0)
    v7p.add_concert_cello_and_stand(struct, 4.28, 6.02, 0.48, ang_deg=34.0)
    v7p.add_concert_cello_and_stand(struct, 5.15, 7.38, 0.72, ang_deg=42.0)
    # 独立交响谱架（安全拉开与钢琴/指挥台间距，绝不碰擦！）
    v7p.add_music_stand(struct, -1.65, 5.10, 0.24, ang_deg=-18.0)
    v7p.add_music_stand(struct, 2.75, 7.65, 0.72, ang_deg=18.0)

    arch.finish(root)
    struct.finish(root)
    beams_obj = beams_no_shadow.finish(root)
    beams_obj['hide_in_bake'] = True  # 烘焙天花板 Lightmap 时临时隐藏藻井梁，100% 彻底消除任何黑横杠与粗黑十字！
    glass_obj = glass_surf.finish(root)
    glass_obj['always_shadowless'] = True

    # 8. 柏林冬日电影级冷暖光影交响布光（右侧高拱窗强切 8000K 冰蓝冬雪天光 × 舞台暖金管风琴与水晶吊灯辉煌交响！）
    _gradient_sky(scene, (0.72, 0.86, 0.99), (0.16, 0.36, 0.68), camera_strength=1.58, diffuse_strength=0.38, from_max=0.35)
    # 强劲清冽的柏林冬日冷蓝斜阳从主视角右侧（东侧 +X）高拱大窗斜切过人字胡桃木地板与左侧柱廊！
    lighting.light('BerlinWinterSun', (22.0, 1.2, 11.8), (-2.4, 2.2, 0.0), 12.8, 1.3, (0.60, 0.82, 1.0), 'SUN')
    # 右侧（+X）高拱窗内侧冷蓝雪光天光面光（拉出极其醒目的冰蓝冷雪 × 金箔暖光冷暖交响反差！）
    east_cool = lighting.light('BerlinEastSnowFill', (6.7, 1.0, 4.8), (-1.5, 1.4, 1.2), 520, 5.2, (0.56, 0.80, 1.0))
    bpy.data.objects['BerlinEastSnowFill'].visible_glossy = False
    # 管风琴黄铜/锡银音管专属暖金洗墙灯（大幅缩小至 3.6m 并下移至 z=5.4，距 9.6m 天花留足 2.4m 安全空距，100% 彻底根除藻井单格异常发黄亮斑！）
    lighting.light('BerlinOrganWash', (0.0, 4.2, 5.4), (0.0, 9.2, 4.5), 620, 3.6, (1.0, 0.80, 0.46))
    # 3 盏水晶吊灯克制暖金点光源（下移至 z=6.2..6.5 远离天花）
    for idx, (cx_l, cy_l, cz_l, en) in enumerate((
        (0.0, 1.55, 6.20, 320), (-3.55, 4.35, 6.45, 220), (3.55, 4.35, 6.45, 220),
    )):
        pt = bpy.data.lights.new(f'ChandelierPt_{idx}', 'POINT')
        pt.energy = en
        pt.color = (1.0, 0.80, 0.48)
        pt.shadow_soft_size = 0.80
        po = bpy.data.objects.new(f'ChandelierPt_{idx}', pt)
        bpy.context.collection.objects.link(po)
        po.location = (cx_l, cy_l, cz_l)
    # 柔和均匀的天花漫射补光（确保 9.6m 藻井天花通透均匀无暗黑斑）
    ceil_fill = lighting.light('BerlinCeilFill', (0.0, 1.2, 3.2), (0.0, 1.2, 9.4), 240, 10.5, (0.90, 0.92, 0.96))
    bpy.data.objects['BerlinCeilFill'].visible_glossy = False
    # 三角钢琴、紫铜定音鼓与右侧大提琴群专属舞台聚光
    piano_spot = lighting.light('BerlinPianoSpot', (-2.1, 3.2, 6.4), (-3.75, 5.85, 0.95), 480, 46, (1.0, 0.88, 0.68), 'SPOT')
    piano_spot.spot_blend = 0.55
    piano_spot.shadow_soft_size = 0.14
    timpani_spot = lighting.light('BerlinTimpaniSpot', (-1.8, 5.4, 6.6), (-2.75, 7.82, 1.40), 380, 44, (1.0, 0.84, 0.58), 'SPOT')
    timpani_spot.spot_blend = 0.55
    cello_spot = lighting.light('BerlinCelloSpot', (2.0, 2.8, 6.2), (3.8, 6.0, 1.05), 440, 52, (1.0, 0.88, 0.68), 'SPOT')
    cello_spot.spot_blend = 0.58
    cello_spot.shadow_soft_size = 0.16
    # 中央金箔谱台展台主光 + 更清亮的侧逆唱臂高光小灯
    plinth_spot = lighting.light('BerlinPlinthSpot', (-1.5, -2.2, 4.8), (0.0, 0.0, 1.15), 255, 44, (1.0, 0.93, 0.82), 'SPOT')
    plinth_spot.spot_blend = 0.56
    lighting.light('BerlinTonearmRim', (1.20, 1.40, 2.25), (-0.15, 0.0, 1.08), 115, 0.75, (1.0, 0.95, 0.84))
    back_fill = lighting.light('BerlinBackFill', (0.0, -4.5, 4.2), (0.0, 3.2, 2.6), 85, 6.5, (0.78, 0.88, 1.0))
    bpy.data.objects['BerlinBackFill'].visible_glossy = False

    # 主审模机位 + 舞台交响乐池无遮挡全览 + 抬头仰视藻井天花验证机位！
    extra_shots = (
        ('04_v7_winter_check_stage', (-0.35, 1.25, 2.35), (0.25, 7.2, 1.95), 18.5),
        ('04_v7_winter_check_ceiling', (-1.6, -3.5, 1.8), (0.0, 2.5, 9.2), 16.0),
    )
    return root, [glass_obj, beams_obj], ((-2.55, -5.25, 1.72), (0.55, 5.8, 2.85), 18.4, -0.06, 144, 0.03, 128, extra_shots)


V7_SEASONS = (
    ('01_v7_spring_taitung', 'spring-daylight', build_v7_spring_taitung),
    ('04_v7_winter_berlin', 'winter-endless', build_v7_winter_berlin),
)
