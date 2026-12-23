# handoff.md — 苏打绿 3D 沉浸式线上音乐展馆新窗口交接文档 (v7.0 全馆 12 室满贯上线 Gate B PASS · 待 Git 定版提交或 P2 收官抛光)

> **交接日期**：2026-12-22  
> **工作区路径**：`D:\AntigravityProjects\2026-12-18\sodagreen-digital-exhibition`  
> **远程仓库**：https://github.com/sad6667/sodagreen-digital-exhibition （Public，账号 `sad6667`）  
> **当前本地预览**：http://127.0.0.1:4178/ （由 `vite preview --host 127.0.0.1 --port 4178 --strictPort` 提供，已挂载最新 `dist/`；新窗口若端口断开，在项目目录运行 `npm run preview` 即可重新打开）  
> **本机已实测 Blender 环境**：`D:\blender.exe`（Blender 5.3.0，搭载 NVIDIA GeForce RTX 5060 Laptop GPU `OPTIX` 光追烘焙；内置 Python 无 `PIL`，程序化贴图用节点树/`numpy`，含真中文字体的美术贴图用本机 Chrome HTML5 Canvas 离线生成至 `scripts/blender/cache/v7_art/`）  
> **本机已实测 WebGL 自动化验收环境**：`D:\python\python.exe` 已安装 `playwright`，可直接启动本机真实 Chrome（`channel="chrome"` + `--use-gl=angle --use-angle=d3d11 --enable-webgl --ignore-gpu-blocklist`）执行桌面 `1440×900` / 移动 `375×812` 双端硬件 WebGL 截图与网络/控制台/溢出验收（当内置 `browser` 子智能体因未开启 `chrome://inspect/#remote-debugging` 缺少 `DevToolsActivePort` 时，作为获授权的真机 WebGL 验收通道）  
> **原始本地无损音源来源**：`D:\苏打绿\无损flac（八张录音室专辑）`（107 个 `.flac`，2.83 GB，只读来源，勿改原盘文件）

---

## 1. 已完成阶段

1. **阶段一 · 规格定稿与权威曲库核定（v2.0 方案包）**
   - 对齐需求并实测验证 Apple Music / iTunes 公开接口（`country=TW`，`CORS: *`），产出 `SPEC.md`、[docs/TRACKLIST_REFERENCE.md](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/docs/TRACKLIST_REFERENCE.md)（12 展厅、160 首主曲目 + 53 首复刻特典、全部校准 iTunes ID 与 35 条逐字核实金句）及 `CODEX_PROMPT.md`。
2. **阶段二 · v2.0 2D 展馆实现与真机审核**
   - 完成 2D 展馆实现、35/35 单测复核与真实浏览器验收。
3. **阶段三 · 原版完整音频转码与真实封面全量接入**
   - 从 `D:\苏打绿` 精确映射 8 张原版录音室专辑全部 **104 首曲目**，转码为 `128kbps AAC (.m4a, -movflags +faststart)` 落盘 `public/audio/`（393.2 MB）；提取与补齐全部 **22 张高清封面**落盘 `public/covers/`（约 3.2 MB），真机实测整首播放与复刻换封通过。
4. **阶段四 · GitHub CLI 接入与 v3.0 同步推送**
   - 推送 `main` 至公开仓库并完成 v3.0 同步提交（HEAD `05566bd`，已打 `v2.0-2d`、`v3.0-3d` 标签）。
5. **阶段五 · v3.0 原生 Three.js 3D 四季环形美术馆升级与验收**
   - 完成原生 `three`（`^0.187.0`）3D 展馆首版改造并通过 53/53 单测与真机 WebGL 验收。
6. **阶段六 · v4.0 东方自然主义光影美术馆视觉定调与概念图归档**
   - 敲定「东方自然主义光影美术馆 · 一院四境单环开敞水院 · 中性天光 Cycles 烘焙 · 洞石黄铜开放黑胶展台」方向；归档 8 张定稿概念图至 `docs/concept-art/01_hero_atrium.jpg` ～ `08_hero_plinth.jpg`；产出 [SPEC_3D_V4.md](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/SPEC_3D_V4.md) 与 [CODEX_3D_V4_PROMPT.md](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/CODEX_3D_V4_PROMPT.md)。
7. **阶段七 · v4.0 Gate A & Gate B：Blender 5.3 主廊建模烘焙与全量真机验收**
   - 完成 `scripts/blender/` 可复现无头构建管线，导出 `public/models/`（3 个 Draco+WebP `.glb` + 5 张 Lightmap，共 **6.09 MB**）与 6 张审模图 `docs/blender-renders/`，两轮审模与 Gate B 终验通过。
8. **阶段八 · v4.5 第一人称自由漫步 × Apple Liquid Glass UI 重构 × 空间橱窗升级**
   - 新增 [museumWalk.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/museumWalk.ts) 与 [WalkJoystick.tsx](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/WalkJoystick.tsx)，支持 `1.65m` 人眼高度漫步、拖拽环视、点击地板移动、移动端摇杆；新增 [liquid-glass.css](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/styles/liquid-glass.css) 完成光感自适应液态玻璃重构。
9. **阶段九～十三 · v5.0 双场景架构 + v6.0 清丑 + v6.0 前 2 批（01–08）建模烘焙与双端上线**
   - 完成 [ThemeRoomManager.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/ThemeRoomManager.ts) 按需懒加载与显存释放、[portalTransition.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/portalTransition.ts) + [PortalOverlay.tsx](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/PortalOverlay.tsx) 三段式 3D 空间穿梭、以及 v6.0 01–08 基础展室上线。
10. **阶段十四～十五 · v7.0 方向拍板 + 首批标杆室（02《夏 / 狂热》& 03《秋：故事》）上线通过 Gate A & Gate B**
    - 锁定全馆 12 室「电影级实景片场 × 十二种迥异建筑流派 × 极致豪华博物馆档（单室预算 `<= 10 MB`）」定版蓝图；落地 `customPlinth?: boolean` 通用定制实体展台架构；完成 02（伦敦红砖工业摇滚录音室，`0.94 MB`）与 03（北京深秋朱漆青砖四合院书阁，`1.60 MB`）双端 Gate B PASS。
11. **阶段十六 · v7.0 第 1 批补齐韦瓦第四季（01《春·日光》& 04《冬 未了》）正式上线通过 Gate A & Gate B（本会话刚完成！）**
    - **管线能力升级**：
      - 在 [build_rooms.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/build_rooms.py) 注册 `--batch v7_seasons`，支持 `room_root['custom_plinth'] = True` 自动在离线 Cycles 审模图隐藏旧洞石柜身（所见即所得），并支持 `extra_shots` 多机位无遮挡审模；
      - 新增 [generate_v7_art.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/generate_v7_art.py)，通过本机 Chrome HTML5 Canvas + Windows 正版中文字体离线生成 2048×1024 台东复古站牌、旅行车票/邮戳贴纸与双页五线谱总谱贴图落盘 `scripts/blender/cache/v7_art/`。
    - **01《春·日光》(`spring-daylight`，`2.40 MB`，Lightmap `p99 = 0.748`，Gate A `8.8/10 PASS` · Gate B `PASS`)**：
      - 台东复古木造慢车月台 & 阳光花棚：磨石子方格地坪 + 暖红砖收边带 + 复古编织藤席共面进 `arch` 烘焙；台湾桧木人字屋架与外扩压边斜顶棚（法线朝内）+ 18 根舒展阳光花棚格栅 + 紧贴粗藤的粉白春樱与标志性红竹叶；双层起伏台东纵谷远山与红砖树池樱树；前景清晰露出碎石道砟、枕木、双钢轨及台铁经典蓝白「蓝皮普快」慢车车厢（转向架实心钢轮、单通道透光车窗、车厢暖灯与对坐绿皮卡座/拉环）；2048×1024 真字体「臺東 TAITUNG（← 鹿野 / 知本 →）」手绘站牌、西墙无穿模《春·日光》高清原画、实心双面熟铁站钟、候车长椅、独立民谣吉他/带锁皮箱/护笼提灯，以及带精准 `WalnutDeck` 嵌槽与复古车票邮戳贴纸的**复古木旅行行李箱实体展台**。
    - **04《冬 未了》(`winter-endless`，`1.00 MB`，Lightmap `p99 = 0.699`，Gate A `9.0/10 PASS` · Gate B `PASS`)**：
      - 柏林新古典主义金箔管风琴交响音乐大厅（`14.8m×16.0m×9.6m`）：法式人字胡桃木地板 + 皇家暗红金边丝绒中轴地毯 + 三阶升高交响舞台共面进 `arch` 烘焙；双层象牙白鎏金柱廊、深酒红天鹅绒阶梯包厢、双臂郁金香磨砂壁灯、高拱冬雪玻璃大窗（窗外柏林覆雪古典屋顶/尖塔与雪枝剪影，8000K 冷蓝冬阳 × 3000K 暖金吊灯交响对比）；5×5 鎏金藻井天花（外扩压边零漏光、大梁 `hide_in_bake=True` 零黑杠）与 3 盏多层波西米亚水晶大吊灯；正前舞台五段式 61 根显式封顶拉丝黄铜/锡银管风琴音管墙（实心象牙白雕塑山花 + 完整三层键盘/音栓/脚键盘演奏台）；乐池九尺黑色烤漆三角钢琴（立体黑白键、金弦板与琴弦、三踏板竖琴架）、3 只实心羊皮紫铜定音鼓、3 把带黑钢 A 字琴架/古典酒红乐手椅/全细节 F 孔琴弦的大提琴、双页五线谱谱架、指挥台，以及**象牙白金箔谱台式实体展台**。
    - **串行门禁与双端真机验收全绿**：`npm run typecheck` 0 错、`npm run test` **7 文件 88/88 通过**、`npm run build` 4.40s；桌面 `1440×900`（9 帧）+ 移动 `375×812`（4 帧）真实 Chrome RTX 5060 D3D11 WebGL2 **0 控制台报错、0 页面报错、0 HTTP >= 400、全部 01/04 资产 200、双端 0 横向溢出、移动端左下摇杆 0 压盖定制展台、连续往返切室 `01→04→02→03→01→04` 上下文健康**；独立 Gate B 审图官逐帧核查全部 13 帧达成 **0 P0、0 P1** 正式 PASS。
12. **阶段十七 · v7.0 第 2 批（05–08）& 第 3 批（09–12）全量建成上线并完成全馆 12 室 Gate B 总验收（本会话刚完成！）**
    - **全馆 12 室建模烘焙与前端接入满贯**：
      - 第 2 批 [v7_early.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_early.py)：05《苏打绿（同名）》（台北绿意青春排练室，`1.54 MB`）、06《小宇宙》（复古蒸汽朋克天文台，`0.85 MB`）、07《无与伦比的美丽》（莫奈睡莲玻璃花房，无绵羊无毛线，`1.81 MB`）、08《陪我歌唱》（深胡桃木声学雨夜琴房，`1.49 MB`）；
      - 第 3 批 [v7_classic.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_classic.py)：09《十年一刻》（东方戏台红绒时光剧场，`0.63 MB`）、10《你在烦恼什么》（雨后台北纯白拱顶艺术画廊，`1.99 MB`）、11《现场纪实》（小巨蛋万人青绿荧光海体育馆，`0.54 MB`）、12《池堂怪谈》（超现实波普魔幻池塘剧场，`0.58 MB`，0.88m 定制展台精准贴合）；
      - 全部 12 室均已注册进 `BLENDER_ROOM_IDS`、启用 `customPlinth: true` 与精准漫步碰撞边界；`public/rooms/` 总计 24 个文件（12 `.glb` + 12 张 2K Lightmap `.webp`）共 **16.21 MB**。
    - **全馆串行门禁与 05–12 双端真机 GPU WebGL 终验全绿**：
      - 串行门禁：`npm run typecheck` 0 错 → `npm run test` **7 文件 88/88 通过** → `npm run build` 4.89s；
      - 双端真机验收（桌面 `1440×900` 12 帧 + 移动 `375×812` 4 帧，RTX 5060 D3D11 WebGL2）：**0 控制台报错、0 页面报错、0 HTTP >= 400、05–12 全部 16 个资产 200 OK、双端 0 横向溢出、连续往返切室 `05→09→12` 上下文健康**；
      - 两位独立只读 Gate B 审图官逐帧核查全部 16 帧达成 **0 P0、0 P1** 正式 PASS（05 `8.8`、06 `8.7`、07 `8.6`、08 `9.1`、09 `9.1`、10 `9.2`、11 `9.0`、12 `9.3`）。

---

## 2. 当前进度

- **精确停点（v7.0 全馆 12 室满贯上线且全部通过 Gate B 终验 · 0 P0 / 0 P1 · 待定版 Git 提交或按需做 P2 抛光）**：
  - 全馆 12 室全部达成 v7.0 Gate B PASS：
    - **第 1 批（韦瓦第四季 01–04）**：01《春·日光》（`2.32 MB`）、02《夏 / 狂热》（`0.85 MB`）、03《秋：故事》（`1.48 MB`）、04《冬 未了》（`0.89 MB`）；
    - **第 2 批（早期四专 05–08）**：05《苏打绿（同名）》（`1.54 MB`）、06《小宇宙》（`0.85 MB`）、07《无与伦比的美丽》（`1.81 MB`）、08《陪我歌唱》（`1.49 MB`）；
    - **第 3 批（十周年与新篇章 09–12）**：09《十年一刻》（`0.63 MB`）、10《你在烦恼什么》（`1.99 MB`）、11《现场纪实》（`0.54 MB`）、12《池堂怪谈》（`0.58 MB`）。
  - **工程健康度**：
    - `public/models/` 主廊总包体：**6.09 MB**（守住 `<= 15 MB` 强断言）；
    - `public/rooms/` 12 室 `.glb` + 2K Lightmap 总包体：**16.21 MB**（单室均远低于 `<= 10 MB` 预算）；
    - 前端门禁 88/88 全绿，`dist/` 为最新构建且挂在 http://127.0.0.1:4178/；
    - **Git 状态**：本地 HEAD 仍停在 `05566bd`（`tag: v3.0-3d`），v4.0 ～ v7.0 全部 12 室变更均在本地工作区，**未提交也未推送 GitHub**（`.gitignore` 已严格排除 `public/audio/`、`scripts/blender/cache/`、`*.blend`、`*.blend1`）。

---

## 3. 正在处理的文件或模块

当前工作区处于**零未完成编辑、可干净编译通过**的稳定态。核心模块盘点如下（标 `★` 为新窗口下一步核心操作区）：

- **本会话刚更新并稳定通过 Gate B 的模块**：
  - [v7_materials.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_materials.py)（★ v7.0 专属 1024×1024 PBR 材质库，已含 01–04 全套配方；后续 05–12 继续在此扩展）
  - [v7_props.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_props.py)（★ v7.0 中高模道具与实体定制展台库，已含 01–04 全套道具与 4 座定制展台模板）
  - [v7_seasons.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_seasons.py)（01 & 04 源码，已终审 PASS，勿轻易破坏）
  - [v7_showcase.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_showcase.py)（02 & 03 标杆室源码，已终审 PASS，勿轻易破坏）
  - [generate_v7_art.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/generate_v7_art.py)（★ 本地 Chrome Canvas 离线高精真字体艺术贴图生成器；后续 05 乐队海报/霓虹牌、06 星图、09 戏台匾额、12 复古 CRT 屏幕画面均可在此一键扩展）
  - [build_rooms.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/build_rooms.py)（★ 已支持 `v7_pilot` / `v7_seasons`、`root['custom_plinth']` 自动隐旧洞石柜身与 `extra_shots` 多机位审模；下一步注册 `v7_early` 与 `v7_classic`）
  - [roomSpecs.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/themeRooms/roomSpecs.ts)（★ 01–04 已全面启用 `customPlinth: true`、新流派 `subtitle`、左前黄金 `walkSpawn` 与精准碰撞；后续每批同步 05–08 与 09–12，并将 09–12 加入 `BLENDER_ROOM_IDS`）
  - [roomEffects.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/themeRooms/roomEffects.ts)（★ 后续同步 05–08 粒子与 08 增强夜雨丝，以及 09–12 专属物理粒子）
  - [themeRooms.test.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/__tests__/themeRooms.test.ts)（★ 后续同步 05–08 新碰撞断言与 09–12 `BLENDER_ROOM_IDS` 校验）
- **下一阶段即将新建的 Blender 模块**：
  - `scripts/blender/rooms/v7_early.py`（★ 第 2 批新建：重铸 05–07 + 豪华精装 08；参考现有 `scripts/blender/rooms/early_rooms.py` 保留 08 深胡桃木雨夜琴房 8.8 分骨架）
  - `scripts/blender/rooms/v7_classic.py`（第 3 批新建：从零新建 09–12）
- **稳定保留的既有前端与只读资产（勿擅动）**：
  - `src/scene/AlbumPlinth3D.ts`、`src/scene/ThemeRoomManager.ts`、`src/scene/MuseumEngine.ts`、`src/scene/portalTransition.ts`、`src/scene/PortalOverlay.tsx`、`src/scene/GalleryArchitecture.ts`、`src/scene/WaterMirror.ts`、`src/scene/museumWalk.ts`、`src/styles/liquid-glass.css`、`src/data/albums.ts`
  - `public/models/`（6.09 MB）、`public/draco/`、`public/covers/`（22 张）、`public/audio/`（104 首 `.m4a`）

---

## 4. 下一步任务（新窗口接手清单）

> **强约束**：修改任何代码前，必须先输出完整改动方案并等待用户确认后再动手。新窗口第一回合可直接精炼复述 **第 2 批（05–08 早期四专重铸与豪华精装）** 改动方案请用户确认，确认后即刻开建。

### 4.1 其余 8 座已锁定的「一室一流派」最终蓝图（严禁改回混凝土/洞石风）
- **第 2 批 · 早期四专重铸与豪华精装（优先开工 · 用户定制组合）**：
  - **05《苏打绿（同名）》(`sodagreen-self-titled`)**：复古大学社团 / 台北绿意青春排练室（老木地板 + 暖白砖木墙面、满墙复古演出海报与官方高清《苏打绿》封面、发光荧光绿苏打水玻璃门冰柜、乐队排练器材与谱架、老木百叶窗斜射午后台北暖阳、**贴纸木箱实体展台**）。
  - **06《小宇宙》(`little-universe`)**：复古蒸汽朋克天文台 × 星图档案库（铜肋天文观测穹顶、环绕星图档案书架配旋转滑动黄铜书梯、穹顶下巨大多层同心旋转黄铜星象仪 + 悬浮发光宇宙星系玻璃球、古铜折射天文望远镜、**黄铜星仪台实体展台**）。
  - **07《无与伦比的美丽》(`incomparable-beauty`)**：油画感莫奈睡莲玻璃花房 × 繁花瀑布 × 悬浮巨型白昼满月 × 室内睡莲水景池与法式铸铁花茶凉亭（**严禁含绵羊与毛线**，**铸铁雕花玻璃花几实体展台**）。
  - **08《陪我歌唱》(`sing-with-me`)**：保留 8.8 分深胡桃木雨夜琴房竖格栅与落地大窗骨架（参考 `scripts/blender/rooms/early_rooms.py`），豪华增配高精度立式钢琴与琴凳、整墙暖背光黑胶唱片柜、复古焦糖真皮沙发茶几、发光真空管功放、乐谱架与**深胡桃木琴柜实体展台**，并适当增强窗外夜雨丝存在感。
- **第 3 批 · 十周年与新篇章从零新建**：
  - **09《十年一刻》(`once-in-a-lifetime`)**：东方戏台红绒剧场 × 后台好莱坞灯泡化妆镜与巨型黄铜时光齿轮（**红漆描金戏台箱实体展台**）。
  - **10《你在烦恼什么》(`what-is-troubling-you`)**：雨后台北纯白拱顶艺术画廊 × 复古磨石子花砖、彩色漂浮气球、悬空金铜鸟笼与窗边实木大提琴（**雕塑石膏画廊台实体展台**）。
  - **11《现场纪实》(`live-chronicles`)**：台北小巨蛋 360° 万人青绿荧光海环形体育馆 × 交响乐池阶梯与舞台追光桁架（**演唱会控台飞行箱实体展台**）。
  - **12《池堂怪谈》(`pond-fables`)**：超现实波普魔幻池塘剧场（无限墨色镜面池塘、巨型发光奇幻荷叶、堆叠闪烁的复古 CRT 老电视机塔、扭曲霓虹与悬浮阶梯；**注意 12 号 `pond=True` 定制展台高度基线为 `0.88m` 而非 `1.04m`**）。

### 4.2 v7.0 展室一次过审 9 条黄金避坑模板（经 01–04 实战验证，务必全部套用！）
1. **定制实体展台 + `customPlinth: true` + `root['custom_plinth'] = True`**：Blender 直接建完整实体展台，顶板严格在 `x ∈ [-0.555, 0.152], y ∈ [-0.277, 0.277]` 留 `z = 1.014` 唱盘嵌槽、右半与四边齐平 `z = 1.039` 稳托黄铜画架（12 号 `pond=True` 整体下移 `0.16m`）；底脚略抬 `0.04–0.055m` 防箱底在 Lightmap 烘出死黑硬方框；审模与前端同步隐藏旧洞石柜身。
2. **地板与地毯/甬路共面无重叠进 `arch` 烘 2K Lightmap**：所有大件家具与展台直接落于 `arch` 地坪上，自然获得真实 Cycles 落地接触阴影与 AO，零“浮贴感”、零黑框鬼影。
3. **窗外景扎实接地 & 屋顶望板法线朝内且外扩压边**：远景底扎入地下 `z = -2.5`、用多频起伏山脊/城市剪影告别纯色平板墙、屋顶/天花 `Surface.quad` 务必校验叉积法线朝向室内并外扩 `0.45–0.50m` 压边，彻底杜绝底缝浮空、屋顶死黑与抬头漏光缝。
4. **Lightmap 防死黑区/亮格/黑杠铁律**：被巨型家具或实心护墙 100% 遮挡的墙面切出 `arch` 归入 `struct`；细碎 spandrel/退化三角不进 `arch`；所有室内面光/点光源必须距离天花板 `>= 1.5m` 绝不可插穿天花面；天花藻井大梁可独立成体并设 `hide_in_bake = True`。
5. **左前黄金漫步出生位 (`x < 0, yaw < 0`)**：天然让中央原点展台落于屏幕中偏右下，移动端 `375×812` 左下虚拟摇杆 100% 落空地零压盖。
6. **实心封盖 & 控清漆防掠射泛白**：`Surface.rod()` 无端盖，所有鼓皮/钟面/唱片/音管顶/钢轮均需显式封盖（复用 `v7_props._cap_z/_cap_x`）；深色实木/大漆 `Coat Weight <= 0.06`、`roughness >= 0.48`；丝绒压低明度并加 `Sheen Weight` 告别塑料粉。
7. **真字体美术贴图离线生成**：站牌、海报、车票、乐谱、匾额等含文字/精细插画的贴图一律扩展 `generate_v7_art.py` 用本机 Chrome HTML5 Canvas + 系统正版字体生成高清 PNG 落盘 `scripts/blender/cache/v7_art/`，绝不留无字简笔画或程序化假字。
8. **透明玻璃与双面透光植物命名约定**：单通道玻璃材质须命名为 `'SalonLowEGlass'` 或 `'Clerestory'` 且对象打 `always_shadowless = True`；花叶图集材质须以 `'Leaves_'` 开头（`ThemeRoomManager.ts` 自动启双面与 `alphaTest=0.45`）；垂挂藤蔓枝条须加粗可见（`>= 0.018m`），花叶紧贴枝条防浮空。
9. **多机位无遮挡审模**：善用 `build_rooms.py` 的 `extra_shots` 字段，在 Gate A 首轮即同步输出主视角 + 侧视/舞台/天花仰视检验图，一次扫清死角。

---

## 5. 必须遵守的 Agent 宪法与真源文档

### 5.1 Agent 宪法与最高铁律
1. **全程使用简体中文**：思考过程与所有回复一律使用简体中文（代码、命令、路径、变量名、日志和报错原文保持原样）；先给结论和可用产物，末尾按 `ponytail` 规则附 1–2 行未检查项与风险提示。
2. **先出方案，确认后再改代码**：修改任何代码前，必须先输出完整改动方案并等待用户确认后再动手。
3. **遵循项目规范，严禁擅改无关代码**：保持现有目录结构与模块边界，绝不擅自改动无关代码。
4. **高危操作必须暂停并授权**：删除文件、修改核心配置、`git push`、公开发布及破坏性 Git 操作（`git reset --hard`、`git clean`、`git restore`）前必须暂停并获明确授权。
5. **工具、格式与环境约束**：
   - 网址用裸 URL 或 Markdown 链接（禁止反引号包裹网址）；文件引用用 `file:///` Markdown 链接（Windows 正斜杠路径）；
   - Windows PowerShell 5.1 环境（禁用 `&&`/`||` 链式符与 bash 专属语法，用 `; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }` 串行）；
   - Blender 无头运行命令示例：`& "D:\blender.exe" --background --factory-startup --python scripts/blender/rooms/build_rooms.py -- --batch v7_early --out-dir docs/blender-renders/v7_early`；
   - 批量审图（离线 Cycles 图 & 真机 WebGL 截图）**必须委派只读 `research` 子智能体返回纯文本结论**，严禁将大量图片直接读入主会话导致 Prompt Cache 失效与 TTFT 飙升；
   - `vitest` 与 `vite build` 严禁并发，必须串行执行；
   - 对话轮数超过 ~15 轮或完成一整批验收后，及时提示用户使用 `/compact` 精简上下文或开启新窗口交接。
6. **项目与审美硬红线**：
   - 严禁再做同质化洞石/混凝土壳体或简模方块道具；
   - 严禁将新展室 `.glb` 放入 `public/models/`（必须放独立 `public/rooms/`，保护 `museumAssets.test.ts` 的 `<= 15 MB` 强断言）；
   - 严禁删改 `public/audio/`（104 首 `.m4a`）、`public/covers/`（22 张）、`public/models/`（6.09 MB）、`public/draco/`、`src/data/albums.ts` 与既有 88 项单测；
   - 严禁将 `public/audio/`、`*.blend`、`*.blend1`、`scripts/blender/cache/` 推入 Git；
   - 严禁引入 `@react-three/fiber`、`html2canvas`、`html-to-image`、全屏实时 `feTurbulence` 或外网 Draco CDN；
   - 严禁对跨域外部 `<audio>` 挂 `createMediaElementSource()`；「静谧模式」绝不可暂停或静音音乐；保留 2D 无 WebGL 降级兜底；保留三向 3D 空间穿梭决策（零白胶囊无框空气字幕、零附加音效、穿梭期隐 HUD 留 `.mini-player` 常驻）。

### 5.2 真源文档与核心参考源码（Source of Truth）
- **v4.0 美术馆架构与 Blender 规范**：[SPEC_3D_V4.md](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/SPEC_3D_V4.md)
- **v4.0 工单与避雷表**：[CODEX_3D_V4_PROMPT.md](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/CODEX_3D_V4_PROMPT.md)
- **12 展厅权威全曲目与 iTunes ID 对照表**：[docs/TRACKLIST_REFERENCE.md](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/docs/TRACKLIST_REFERENCE.md)
- **标准黑胶展台精确尺寸源（定制实体顶板嵌槽基准）**：[plinth_hero.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/plinth_hero.py)（`WalnutDeck` 嵌槽 `[-0.555, 0.152] × [-0.277, 0.277], z = 1.014`，画架脚面 `z = 1.040`；`pond=True` 整体低 `0.16m`）
- **v7.0 电影片场标杆管线源码**：[build_rooms.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/build_rooms.py)、[generate_v7_art.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/generate_v7_art.py)、[v7_materials.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_materials.py)、[v7_props.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_props.py)、[v7_showcase.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_showcase.py)、[v7_seasons.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/v7_seasons.py)、[early_rooms.py](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/scripts/blender/rooms/early_rooms.py)（08 骨架参考）
- **前端定制展台与展室接入真源**：[AlbumPlinth3D.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/AlbumPlinth3D.ts)、[ThemeRoomManager.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/ThemeRoomManager.ts)、[roomSpecs.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/themeRooms/roomSpecs.ts)、[roomEffects.ts](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/themeRooms/roomEffects.ts)、[PortalOverlay.tsx](file:///D:/AntigravityProjects/2026-12-18/sodagreen-digital-exhibition/src/scene/PortalOverlay.tsx)

---

## 6. 验收标准

1. **v7.0 Gate A（Blender 离线建模与独立审模门禁）**：
   - `build_rooms.py` 无头一键复现跑通，Lightmap `p99 <= 0.92`，实景与 Lightmap 光向 100% 一致，0 穿模、0 漏天缝、0 摩尔纹、0 AO 鬼影、0 异常亮格；
   - 豪华博物馆档单室 `.glb` + 2K Lightmap 总包体 `<= 10 MB`；
   - 独立只读严苛审图官综合评分 **`>= 8.5 / 10` 且 `0 P0`**，无积木/塑料廉价感且彻底去同质化。
2. **v7.0 Gate B（网页集成、串行门禁与双端真机 WebGL 验收）**：
   - 串行运行：`npm run typecheck`（0 错误）→ `npm run test`（7 文件 88+ 用例全绿）→ `npm run build`（构建成功）；
   - 桌面 `1440×900` 与移动 `375×812` 实机 GPU WebGL：0 控制台报错、0 页面报错、0 WebGL/Shader 错误、0 HTTP >= 400、移动端 0 横向溢出 0 控件重叠；
   - 独立只读审图官逐帧核查双端截图达 **0 P0、0 P1**（重点覆盖：定制展台实体顶面零露洞石/零穿模、黑胶落盘唱臂贴合、家具落地阴影、窗外景零漏缝、抬头零漏光、穿梭字幕可读、移动端左下摇杆零压盖展台、连续切室显存释放无泄漏）。

---

## 7. 已知风险与未验证项

1. **内置 `browser` 子智能体依赖本机 Chrome 远程调试**：
   - 本机默认 Chrome Profile 未开启 `chrome://inspect/#remote-debugging`（缺失 `DevToolsActivePort`），导致 `browser` 子智能体无法直接连入；已实测 `D:\python\python.exe` + `playwright` 启动本机真实 Chrome GPU WebGL 可完整替代并顺利跑通双端验收（注意：3D 模式下时空轴切换需先点击 `button.timeline-trigger` 展开再点 `nav.history-popover a[href="/album/<id>"]`）。
2. **全馆 12 室终审记录的极轻微 P2 观察项（均不阻断 Gate B，可按需统一抛光）**：
   - **全馆交互 P2**：跨厅续播时（如在 01 播歌后切入 04），非当前播放专辑的展台唱盘亦同步落盘/落针（可将触发条件收窄为 `playing && currentTrack.albumId === currentRoom.albumId`）；加载页 `100%` 进度条视觉填充略滞后；抽屉曲目单底沿偶露半行截断；移动端漫步态顶部三层胶囊占高约 21%–23%。
   - **01–04 视觉 P2**：01 特写态远景站牌上半部略被顶部次级栏遮挡、吊灯顶卡箍偏浅灰；04 右下地板窗影略偏亮、管风琴山花尖顶距藻井横梁间距偏紧；03 敞厅抬头仰视左朱漆梁右侧立面有轻微暖白掠射；02 移动端漫步最左边界切入远景返听音箱边角。
   - **05–08 视觉 P2**：05 角落白色苏打水冰柜机身受光略平；06 悬吊星象仪中心浅蓝星球偏哑光平涂；07 正面有一根深棕色细横杆横穿满月焦点且远景地平线偏平涂；08 左侧黑色立式钢琴暗部轮廓可微补高光。
   - **09–12 视觉 P2**：09 后台化妆镜面偏灰渐变、封套白边略亮；10 左侧首条拱肋与天窗框略硬接；11 看台荧光棒偏白可增强青绿饱和度；12 深黑展台柜身暗部对比略沉。
   - **性能维度**：均基于静态多态截图与自动化断言，未做长时听歌连续 FPS/显存曲线压测。
3. **12 号《池堂怪谈》定制展台尺寸基线不同**：
   - `plinth_hero.py` 中 `pond=True` 的底座高度为 `0.88m`（其余 11 室为 `1.04m`），构建第 3 批 12 号展室定制展台时务必按 `0.88m` 对齐 `DeckAssembly` 高度。
4. **未提交体量与 Public 仓库合规风险**：
   - 本地累计包含 v4.0 ～ v7.0 前 4 室全部未提交变更，远程仓库为 **Public**；12 室全部收官定版提交前务必请示 `docs/concept-art/`、`docs/blender-renders/` 与 `public/rooms/` 的仓库策略，严禁将 `public/audio/` 与 `scripts/blender/cache/` 推入 Git。
5. **本地预览服务生命周期**：
   - http://127.0.0.1:4178/ 挂在后台预览进程中，若新窗口连接断开，在项目目录运行 `npm run preview` 即可重新拉起。
