# CODEX_3D_V4_PROMPT.md — 苏打绿 3D 东方光影美术馆 (v4.0) Codex 分阶段执行工单

> **协作模式**：两阶段硬门禁（**Gate A：Blender 5.3.0 建模烘焙与 6 视角渲染验模 → 人工审图拍板 → Gate B：Three.js 网页接入、UI 画框减重与单测构建 → Antigravity 真机 WebGL 验收**）。  
> **工作区路径**：`D:\AntigravityProjects\2026-12-18\sodagreen-digital-exhibition`  
> **已归档定稿概念图**：`docs/concept-art/01_hero_atrium.jpg` ～ `08_hero_plinth.jpg`（8 张完整就绪）  
> **本机已实测 Blender 环境**：`D:\blender.exe`（Blender 5.3.0 + NVIDIA GeForce RTX 5060 Laptop GPU `OPTIX` 光追加速）

---

## 一、给用户的极简操作步骤

1. 在 **Codex 桌面端** 打开工作区：`D:\AntigravityProjects\2026-12-18\sodagreen-digital-exhibition`。
2. 先复制 **「步骤 A：Gate A 启动提示词」** 发给 Codex，等待它建完 Blender 模型、完成 Cycles OptiX 烘焙导出 GLB，并在 `docs/blender-renders/` 产出 **6 张同机位对比渲染图**后自动暂停。
3. 把 Gate A 渲染图交给你和我审看（若某棵树、光影或建筑细节不满意，直接在 Codex 里指出修改意见重跑脚本即可，此时**完全不碰网页代码**）。
4. 审模通过后，在同一 Codex 对话中复制 **「步骤 B：Gate B 续跑提示词」**，让 Codex 完成 Three.js 接入、UI 画框减重与全量构建单测，最后交由 Antigravity 启动真机浏览器完成全量验收。

---

## 二、步骤 A：Gate A 启动提示词（直接复制发给 Codex）

```text
请先完整阅读当前工作区根目录下的 `SPEC_3D_V4.md` 与 `CODEX_3D_V4_PROMPT.md`，并逐张查看 `docs/concept-art/` 下的全部 8 张定稿概念图（`01_hero_atrium.jpg` 至 `08_hero_plinth.jpg`）。

现在请只执行 **阶段一（Gate A · Blender 5.3.0 建模、Cycles OptiX 烘焙、导出 GLB 与 6 视角验模渲染）**，**本阶段先不要修改任何 `src/` 前端代码**，完成后暂停等待主控与用户审模验收。

Gate A 必须严格满足以下要求：
1. **本机实测环境**：使用 `D:\blender.exe`（Blender 5.3.0，Windows PowerShell 环境，勿用 `&&`/`||` 链式符），在 Python 构建脚本中启用 `CYCLES` + `GPU` (`OPTIX`，带自动回退) + Denoising 加速烘焙与渲染；注意 Blender 5.3 内置 Python 无 `PIL`，程序化贴图请用节点树或 `numpy` / `bpy.data.images` 生成。
2. **严格遵守 6 项跨图单一真源仲裁**（详见 `SPEC_3D_V4.md` 第 2–3 节）：
   - 全馆统一采用图 01 现代清水混凝土厚平顶深筒天井 + 齐平黑边镜面水院（彻底剔除图 02 灰瓦坡顶、木桁架、水池 3 级台阶与死隔墙；删除图 01 多余 3 根孤柱与小陶瓶）；
   - 精确对齐 `src/scene/galleryLayout.ts` 的 12 展厅圆环坐标（`R = 13.5m`，Blender Z-up 中 `X = sin(angle)*13.5, Y = cos(angle)*13.5`，`0°` 春 → `30°` 夏 → `60°` 秋 → `90°` 冬 → `120°~270°` 常设洞石弧墙 → `300°` 现场纪实 → `330°` 穿门进入图 07《池堂怪谈》厚壁黑门洞与全黑水廊）；
   - 全馆展台以图 08 为唯一真源（洞石长方雕塑柜 + L 形贯穿黄铜嵌缝 + 底部黄铜踢脚暖光 + 恒定「左齐平内嵌胡桃木黄铜唱盘 + 右黄铜双脚支架封套」、**全部取消亚克力防尘盖**、**严禁双黑胶穿帮**，拆出标准动画子节点 `VinylDisc`/`TonearmPivot`/`SleevePivot`/`SleeveFront`/`SleeveBack`/`BonusSilverDisc`）；仅《池堂怪谈》暗廊使用图 07 黑石悬浮孤岛底座变体（顶部唱盘模组与节点命名完全一致）。
3. **四境纯程序化自然造景精雕**：在 Blender 5.3 中用高质量曲线分形枝干、多片叶形 Alpha 贴图与精细置换岩石自建：春樱花斜枝 + 覆苔溪石、夏窗外青翠竹林 + 顶悬 3 黄铜空心环、秋日本红枫 + 月牙同心耙纹枯山水 + 2 块卧石、冬造型古黑松 + 斧劈深黑立峰石 + 5 连半圆石拱廊——绝不可做廉价圆球/圆锥假树。
4. **中性光影烘焙与压缩导出**：采用 1 套温润通透的中性自然天光 Cycles 光影烘焙（不烤死重度季节色偏，为 Three.js 实时四季变天留足空间），用 Blender 5.3 实测参数（`export_format='GLB'`, `export_image_format='WEBP'`, `export_draco_mesh_compression_enable=True`）导出 `public/models/museum_architecture.glb`、`plinth_standard.glb`、`plinth_pond.glb`（及必要的轻量化贴图），**`public/models/` 总包体严格 `<= 15 MB`**；并在 `.gitignore` 忽略 `*.blend`、`*.blend1` 及中间缓存目录。
5. **自动输出 6 张同机位对比渲染图**：脚本运行后自动用 Cycles OptiX 渲染 `SPEC_3D_V4.md` 第 4.4 节规定的 6 张检查图落盘至 `docs/blender-renders/`（`01_atrium_check.jpg` ～ `06_plinth_closeup_check.jpg`）。
6. **严禁触碰红线**：绝不删除或改动 `public/audio/`（104 首 `.m4a`）、`public/covers/`（22 张封面）、`src/data/albums.ts` 与既有文档。

完成后请暂停，并用简体中文汇报：脚本结构、Blender 实际运行命令与耗时、`public/models/` 各文件精确字节大小与面数统计、节点层级清单，以及 6 张验证渲染图的生成路径，等待审模放行后再进入 Gate B。
```

---

## 三、步骤 B：Gate B 续跑提示词（Gate A 审模通过后复制发给 Codex）

```text
Gate A 的 3D 建筑模型、四境自然造景与黑胶展台渲染图已审模通过！现在请继续执行 **阶段二（Gate B · Three.js 网页接入、UI 画框减重与全量构建单测）**，严格遵守 `SPEC_3D_V4.md` 第 1、5、6 节：

1. **本地 Draco 解码器与优雅加载幕布**：
   - 将 `node_modules/three/examples/jsm/libs/draco/gltf/` 拷贝至 `public/draco/`，配置 `DRACOLoader.setDecoderPath('/draco/')`（**严禁外网 CDN**）；
   - 为 `<MuseumCanvas />` 增加轻量东方纸感加载进度幕布（加载就绪柔和淡出），完整保留无 WebGL / 加载失败时的既有 2D 降级展馆。
2. **干净替换旧版 3D 几何体并接入全部实时交互**：
   - 接入 `public/models/museum_architecture.glb`、`plinth_standard.glb`（×11）与 `plinth_pond.glb`（×1），精确对齐 `galleryLayout.ts` 全部 12 展厅坐标与镜头（确保点击《池堂怪谈》平滑穿门飞入暗廊且任意拖拽视角绝不穿墙遮挡）；
   - 动态加载 22 张 `/covers/*.jpg` 到 `SleeveFront` / `SleeveBack` 与盘心；完整实现悬停预演、抽碟落盘、播放唱臂落盘与黑胶旋转、暂停抬臂缓停、复刻 180° 翻转与 Disc 2 银碟滑出（待机与播放严格遵循无双黑胶物理逻辑）；
   - 融合中性烘焙建筑与实时四季动态染光（天空球、主光色温、体积光柱、6 套柔边 3D 粒子、中央齐平水镜 `Reflector` 声波涟漪与暗廊黑水反射）；桌面端可配克制柔光后处理，移动端自动降配保 60fps；
   - 严守同源 Web Audio 声场分析与跨域音频零静音红线，以及「静谧模式」不断音乐红线。
3. **UI 浮层「画框减重」**：
   - 保留现有布局语义、功能与 WCAG AA 对比度断言，调轻顶栏、底栏与磨砂抽屉的不透明度与视觉厚度，融入温润洞石与极细拉丝黄铜视觉细节；确保桌面 `1440×900` 与移动端 `375×812` 零横向溢出、指针事件穿透正常、底端控件无遮挡。
4. **单测与构建门禁**：
   - 保留全部既有 53 项单测 100% 通过（不得删减或放宽原有断言），并补充 v4.0 资产存在性、本地 `/draco/` 文件及 `public/models/` 总包体 `<= 15 MB` 断言；
   - 完整运行并通过 `npm run typecheck`、`npm run test` 和 `npm run build`（确保 `three` 继续独立拆包），用简体中文汇报变更文件清单、包体统计与三条命令的原始通过输出，交由主控（Antigravity）启动真机浏览器进行全流程 WebGL 验收。
```

---

## 四、Codex 高频踩坑避雷速查表（实施者必看）

1. **Blender 5.3 API 变更**：不要无脑套用 Blender 3.x 旧参数；实测 `export_scene.gltf` 已原生支持 `export_image_format='WEBP'` 与 `export_draco_mesh_compression_enable=True`，Principled BSDF 准确插槽为 `Specular IOR Level`、`Coat Weight`、`Emission Color`、`Emission Strength`。
2. **Lightmap UV 通道**：在 Blender 中把基础平铺材质放在 `UVMap`（通道 0），把无重叠建筑光照烘焙 UV 放在 `UVMap_Light`（通道 1）；在 Three.js 接入时明确为建筑材质绑定 `lightMap`（自动采样 `uv1`，注意检查 glTF 导出后双 UV 通道是否保留，如未保留可在 Three.js `setAttribute('uv1', ...)` 或采用独立 Baked Lightmap 贴图）。
3. **植物 Alpha 阴影与穿帮**：樱花、红枫、黑松、竹叶务必使用 `Alpha Clip`（`alphaTest: 0.45`）而非半透明 `Alpha Blend`，否则 Three.js 实时渲染会出现叶片深度排序闪烁穿帮！
4. **暗廊门洞防遮挡**：《池堂怪谈》前墙门洞务必在 Blender 里核实与 `albumView(11)` 相机视锥及 360° 拖拽范围的净空距离，绝不可出现相机退到墙背挡住画面的情况。
5. **Windows PowerShell 5.1 语法**：终端命令禁止使用 `&&` 或 `||`，使用 `;` 衔接并检查 `$LASTEXITCODE`。
