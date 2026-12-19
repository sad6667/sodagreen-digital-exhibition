# CODEX_3D_PROMPT.md — 苏打绿 3D 四季环形美术馆升级执行工单

## 给用户的极简操作指南

1. 在 **Codex 桌面端** 打开现有项目目录：  
   `D:\AntigravityProjects\2026-12-18\sodagreen-digital-exhibition`
2. 直接复制下方代码块中的提示词发给 Codex 桌面端：

```text
请先完整阅读当前工作区根目录下的 `SPEC_3D.md` 与 `CODEX_3D_PROMPT.md`（必要时可对照既有 `SPEC.md`），然后在当前已有项目基础上就地完成「v3.0 原生 Three.js 3D 四季环形美术馆」全面升级。

务必严格遵守：
1. 绝对不得删除、修改或截断现有的 `public/audio/`（104 首完整 .m4a）、`public/covers/`（22 张高清封面）、`src/data/albums.ts`（160 首主曲 + 53 首复刻特典）及所有文档。
2. 引入原生 `three` 与 `@types/three`（禁止引入 `@react-three/fiber`、`html-to-image`、`html2canvas`），完整实现全站常驻 3D 四季环形现代美术馆（中央天窗体积光柱 + 浅水声波反射镜池 + 12 座实体 3D 唱片展台 + 抽碟上唱盘与金属唱针落盘 + 复刻 180° 翻转抽 Disc 2 银碟 + 6 套 3D 纵深柔边天气粒子 + 同源 Web Audio 实时声波驱动 + 大堂 3D 漫游与专辑页「纯享 3D 赏玩」模式 + 无 WebGL 自动 2D 降级）。
3. 完成后必须运行并通过 `npm run typecheck`、`npm run test`（既有 37 项 + 新增 3D 空间坐标与音频分析器断言）和 `npm run build`，并用简体中文汇报变更清单、核心 3D 架构说明与测试原始输出，交由主控进行真实浏览器 WebGL 审核验收。
```

---

## Codex 实施者 3D 架构与审美红线（Codex 必读）

主控架构师（Antigravity）将在你交付后启动生产预览，并在**真实浏览器中实测 WebGL 渲染画面、镜头飞跃、3D 抽碟与复刻翻盒动效、真实完整原版播放与移动端布局**。以下 7 条工程与视觉红线必须 100% 落地：

### 1. 严守既有资产与测试兼容
- **零资产损失**：`public/audio/`（104 首 `.m4a`）、`public/covers/`（22 张 `.jpg`）、`src/data/albums.ts`、`src/utils/postcardRenderer.ts`、`src/services/guestbook.ts`、`public/_redirects`、`vercel.json` 必须完整保留并正常工作。
- **单测只增不减**：`src/__tests__/exhibition.test.ts` 原有的 **37 项断言**必须 100% 继续通过（不得删除或放宽任何原有测试），并在此基础上补充：
  1. `galleryLayout.ts` 纯函数断言：12 座展台均分布于精确圆环坐标、相邻展台欧氏间距 `> 6.5m`（杜绝穿模）、每座展台均能算出合法的 `album` 镜头机位（含左侧偏移构图与居中纯享构图）及 `lobby` 朝向；
  2. `AudioPlayerContext` / `audioTelemetry` 断言：非同源外部 URL 不会错误触发 `createMediaElementSource` 导致静音，未播放时 `energy === 0`。

### 2. 美术馆级 PBR 材质与光影质感（拒绝「塑料块 + 死黑虚空」）
- 必须启用 `RoomEnvironment`（`three/examples/jsm/environments/RoomEnvironment.js`）+ `THREE.PMREMGenerator` 注入 `scene.environment`，并开启 `THREE.ACESFilmicToneMapping` + `THREE.SRGBColorSpace`。
- 必须使用 `src/scene/proceduralMaps.ts` 通过离屏 Canvas 生成程序化贴图：
  1. **黑胶密纹法线/粗糙度贴图**（让旋转黑胶呈现真实丝绸扇形反光）；
  2. **极简美术馆石材地坪粗糙度贴图**（避免单一纯色塑料地板）；
  3. **柔边粒子精灵贴图**（花瓣、雪花、微光萤火、细雨丝等，设置 `depthWrite: false` 与柔和透明度，严禁渲染生硬的方形像素点！）。
- **四季动态变天必须视觉层次分明**：《春·日光》须呈现通透明亮的台东清晨暖白/嫩绿天光与柔和丁达尔光柱，《夏 / 狂热》切入暗夜剧场炽橙光束，《秋：故事》呈现北京暖琥珀斜阳与飘落秋叶，《冬 未了》切入深蓝柏林冷雾与飞雪；通过每帧阻尼 `lerp` 丝滑过渡，绝不突兀闪烁。

### 3. 3D 实体唱片展台交互细节（`AlbumPlinth3D.ts`）
- 12 座展台全部加载 `/covers/{id}.jpg`（正面）与 `/covers/{id}-reissue.jpg`（复刻专辑背面），开启高各向异性过滤（`anisotropy`）保证斜角清晰锐利，加载异常时自动回退程序化 Canvas 封面贴图。
- **完整物理仪式感**：
  - 大堂悬停：封套微抬、黑胶探出 `0.18m`、聚光灯提亮并浮出极简空间展签；
  - 专辑焦点态：封套优雅后倾侧让，黑胶滑出落上金属唱盘；歌曲播放时 3D 金属唱针臂旋转落盘、黑胶匀速旋转；暂停时唱针抬起、黑胶带阻尼惯性缓停；
  - 复刻切换（`edition === 'reissue'`）：3D 封套执行平滑 **180° Y 轴空间翻转**显露背面复刻版封面，同时 **Disc 2 拉丝金属银碟** 从夹层滑出并轻缓自转；
  - 支持在 3D 画面空白区域拖拽 360° 俯仰端详展台（限制 polar angle 防止穿地），双击或点击「复位视角」按钮平滑回正。

### 4. Web Audio 实时声场驱动的 CORS 防静音铁律
- **生死线**：Chrome/Safari 对未带 CORS 头的跨域 `<audio>` 一旦执行 `createMediaElementSource()` 会将其**强制静音**！
- **强制实现方式**：
  - 在 `AudioPlayerContext.tsx` 中仅对**确认同源的音频 URL**（`url.startsWith('/') || url.startsWith('blob:') || url.startsWith(window.location.origin)`）惰性创建 `AudioContext` + `MediaElementAudioSourceNode` + `AnalyserNode`（注意在用户点击播放的手势周期内 `resume()` `AudioContext`）；
  - 对跨域外部音频（如 `https://audio-ssl.itunes.apple.com/...`），**绝对不调用 `createMediaElementSource()`**，直接由原生 `<audio>` 出声，同时在 `getAudioTelemetry()` 中基于 `playing` 状态与当前时间戳生成克制、平滑的多频正弦诗意呼吸能量包络；
  - `getAudioTelemetry()` 通过可读写 Ref 暴露给 `MuseumEngine.ts` 每帧零开销读取，**严禁在 60fps 循环内调用 React `setState`**。

### 5. 指针事件穿透与构图避让（极易踩坑！）
- 常驻 `<MuseumCanvas />` 固定全屏（`position: fixed; inset: 0`）。
- 顶层 UI 路由容器（尤其是 `LobbyPage` 与 `AlbumPage`）在透明区域**必须设置 `pointer-events: none`**，仅在按钮、卡片、磨砂抽屉、顶栏与底栏设置 `pointer-events: auto`，确保用户在画面开放区域可以直接滚轮穿梭、拖拽环视、悬停拾取和点击 3D 展台！
- **专辑页桌面端构图**：`AlbumPage` 右侧磨砂策展抽屉占宽约 `min(42vw, 520px)`，3D 相机在 `album` 模式下必须将展台主体精准构图在**左侧 58% 视野中心**；点击「纯享 3D 赏玩」收起右侧抽屉时，镜头平滑居中至画面 `50%` 正中，按 `Esc` 或按钮即可恢复抽屉。
- **底部双栏保护**：`MiniPlayerBar` 与 `TimelineDock` 在桌面（`1440×900`）与移动端（`375×812`）下继续保持零横向溢出、不遮挡抽屉底部「上一展厅 / 下一展厅」及表单提交按钮。

### 6. 静谧模式与无 WebGL 降级
- **静谧模式**：开启顶部「静谧模式」后，停止 3D 粒子运动、停止相机闲置呼吸微晃与声场脉冲、缩短切馆镜头过渡时长，**绝对不得暂停或静音当前播放的音乐**。
- **WebGL 不可用降级**：在 `MuseumCanvas.tsx` 中检测 WebGL 支持并捕获 `webglcontextlost` 与组件异常；不可用时平滑切换回清晰可用的 2D 降级视图，保障任何设备均可看展听歌。

### 7. Vite 构建拆包与自检命令
- 在 `vite.config.ts` 的 `manualChunks` 中为 `three` 配置独立 chunk（如 `three: ['three']`）。
- 交付前必须完整运行并通过以下全部命令（严禁跳过）：
  1. `npm run typecheck`
  2. `npm run test`
  3. `npm run build`
