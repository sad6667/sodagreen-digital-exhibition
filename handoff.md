# handoff.md — 苏打绿 3D 沉浸式线上音乐展馆新窗口交接文档

> **交接日期**：2026-12-19  
> **工作区路径**：`D:\AntigravityProjects\2026-12-18\sodagreen-digital-exhibition`  
> **远程仓库**：https://github.com/sad6667/sodagreen-digital-exhibition （Public，账号 `sad6667`）  
> **当前本地预览**：http://localhost:4173/ （由旧会话后台守护进程 `vite preview --port 4173` 启动；新窗口若无法访问，在项目目录运行 `npm run preview` 即可重新拉起）  
> **原始本地无损音源来源**：`D:\苏打绿\无损flac（八张录音室专辑）`（107 个 `.flac`，2.83 GB，只读来源，勿改原盘文件）

---

## 1. 已完成阶段

1. **阶段一 · 规格定稿与权威曲库核定（v2.0 方案包）**
   - 经 `/grill-me` 对齐需求，实测验证 Apple Music / iTunes 公开接口（`country=TW`，`CORS: *`）全量目录，产出 `SPEC.md`、`docs/TRACKLIST_REFERENCE.md`（12 展厅、160 首主曲目 + 53 首复刻特典曲目、全部校准后的 `itunesCollectionId` / `itunesTrackId` / `reissueItunesTrackId` 与 35 条逐字核实金句）及 `CODEX_PROMPT.md`。
2. **阶段二 · v2.0 2D 展馆实现与真机审核**
   - 由 Codex 桌面端完成初版实现，Antigravity 完成代码审阅、35/35 单测复核及真实浏览器验收，并直接补修了大堂《池堂怪谈》暗纹标题对比度、窄屏时间轴边缘渐变遮罩与留言弹窗 `<select>` 语义结构。
3. **阶段三 · 原版完整音频转码与真实封面全量接入**
   - 从 `D:\苏打绿` 精确映射 8 张原版录音室专辑全部 **104 首曲目**（修正了《秋：故事》`16 从一片落叶开始.flac` 错位并归位至 `02.m4a`，跳过了《冬 未了》3 段静音轨），用本机 `ffmpeg` 转码为 `128kbps AAC (.m4a, -movflags +faststart)` 落盘 `public/audio/`（总计 **393.2 MB**，单首 2.5–6 MB）。
   - 提取 5 张 FLAC 内嵌封面并从 Apple Music 官方目录补齐其余 7 张原版 + 10 张复刻版，共 **22 张高清封面**落盘 `public/covers/`（约 3.2 MB）。
   - 升级 `CoverArt.tsx`、`VinylDisplay.tsx`、`AudioPlayerContext.tsx`（内置原版直连显示 `完整原版` + `VITE_AUDIO_BASE_URL` 扩展口 + 其余 4 展厅与复刻版无缝回退官方试听）及 22 封面 + 104 音频完整性单测，真机浏览器实测整首播放（如《我好想你》`05:24`、《下雨的夜晚》`04:30`）与复刻换封通过。
4. **阶段四 · GitHub CLI 接入与首次推送**
   - 已通过 `winget` 安装 `GitHub.cli` v2.108.0 并完成账号 `sad6667` 设备授权与全局 Git 署名配置（`sad6667 <357274853+sad6667@users.noreply.github.com>`）。
   - 已创建公开仓库 https://github.com/sad6667/sodagreen-digital-exhibition 并推送 `main`（commit `40bde7a`，91 个文件，`.gitignore` 已隔离 `public/audio/`、`dist/`、`node_modules/`）。注：推送时 Codex 已同步落盘 v3.0 3D 源码，因此 `40bde7a` 实际已含 3D 代码，但标签当时打成了 `v2.0-2d`。
5. **阶段五 · v3.0 原生 Three.js 3D 四季环形美术馆升级与全量验收**
   - 经 `/grill-me` 敲定 3D 架构并产出 `SPEC_3D.md` 与 `CODEX_3D_PROMPT.md`，由 Codex 桌面端完成原生 `three`（`^0.187.0`）3D 展馆改造。
   - Antigravity 已完成静态红线扫描、全量单测（53/53 通过）、生产构建（`dist/` 4.75s，独立 `three` 分包）及真实浏览器桌面端（`1440×900`）与移动端（`375×812`）WebGL 全流程验收（0 控制台报错、0 Shader 报错、0 4xx/5xx）。

---

## 2. 当前进度

- **应用状态**：v3.0 3D 沉浸式线上音乐展馆**已完成开发并通过全量验收**，本地 `dist/` 为最新构建产物。
- **最新校验结果**：
  - `npm run typecheck`：PASS（0 错误）
  - `npm run test`：PASS（3 个测试文件 / **53/53 用例通过**：`exhibition.test.ts` 37、`audioTelemetry.test.ts` 12、`galleryLayout.test.ts` 4）
  - `npm run build`：PASS（4.75s，`three` 独立分包 `137.73 kB` gzip）
  - 真机浏览器 WebGL 实测：PASS（桌面 3D 漫游、抽碟落针、完整原版实时声场、复刻 180° 翻转与银碟滑出、纯享 3D 模式、静谧模式解耦、标本馆明信片导出、留言簿票根联播、移动端 `375×812` 均通过）
- **Git 同步状态**：本地 HEAD 为 `40bde7a`，尚有 **2 个未提交修改**与 `handoff.md` 未推送至 GitHub。

---

## 3. 正在处理的文件或模块

当前无进行中的开发代码改动；仅存在以下**待用户确认同步/归档状态**的变更文件与核心关联模块：

- **本地未提交文件（`git status --short`）**：
  - `M index.html`（Codex 3D 最终微调）
  - `M src/scene/MuseumEngine.ts`（Codex 3D 最终微调）
  - `?? handoff.md`（本次交接文档）
- **核心 3D 与音频模块清单（新窗口如需继续精修时直接定位）**：
  - 3D 引擎与架构：`src/scene/MuseumCanvas.tsx`、`src/scene/MuseumEngine.ts`、`src/scene/GalleryArchitecture.ts`、`src/scene/AlbumPlinth3D.ts`、`src/scene/Atmosphere3D.ts`、`src/scene/galleryLayout.ts`、`src/scene/proceduralMaps.ts`、`src/scene/vinylMaps.ts`、`src/scene/MuseumContext.tsx`
  - 音频与实时声场：`src/context/AudioPlayerContext.tsx`、`src/context/audioTelemetry.ts`、`src/utils/audioMatcher.ts`、`src/utils/listenLinks.ts`
  - 数据与页面：`src/data/albums.ts`、`src/types/exhibition.ts`、`src/pages/LobbyPage.tsx`、`src/pages/AlbumPage.tsx`、`src/pages/HerbariumPage.tsx`、`src/pages/GuestbookPage.tsx`、`src/utils/postcardRenderer.ts`

---

## 4. 下一步任务（新窗口接手清单）

> 以下任务均需在新窗口**先向用户确认授权后再执行**，勿擅自外发或改代码：

1. **同步最新 3D 改动并修正 Git 标签**：向用户确认后，将本地未提交的 `index.html`、`src/scene/MuseumEngine.ts`（按需决定是否包含 `handoff.md`）提交并推送至 `origin/main`，同时可将远程/本地标签 `v2.0-2d` 整理或补打 `v3.0-3d`。
2. **公网/私密分享部署（如用户提出需求）**：
   - 方案 A（整包直出）：将 `dist/`（含 393 MB 完整 `.m4a`，单文件均 < 25 MB）通过 `npx wrangler pages deploy dist` 或自有静态服务器部署；
   - 方案 B（代码与音频分离）：直接用 GitHub 仓库对接 Vercel / Cloudflare Pages，同时把本地 `public/audio/` 上传至 Cloudflare R2 / OSS 并在构建环境变量配置 `VITE_AUDIO_BASE_URL`。
3. **按用户真机体验反馈做定向精修**：待用户亲自体验 http://localhost:4173/ 后，针对其提出的任何 3D 光影、视角灵敏度、移动端交互或曲库细节进行小步迭代。

---

## 5. 必须遵守的 Agent 宪法与真源文档

### 5.1 Agent 宪法与用户强约束
- **沟通语言与风格**：全程使用简体中文；先给结论与可用产物，再给关键决定、证据与未验证项；回复末尾附 1–2 行未检查项与风险提示（`ponytail` 精简原则）。
- **必须附可点击网址**：每次涉及本地预览或线上链接时，**必须直接附上裸 URL 或 Markdown 链接**（如 http://localhost:4173/ ），禁止用反引号把网址包成不可点击文本。
- **分工协作模式**：用户偏好在复杂重构时由 Antigravity 出方案并审核验收、Codex 桌面端执行实施；小改动或媒体脚本可按用户确认直接落地。
- **外发与破坏性操作门禁**：任何 `git push`、公开部署、删除/重命名、修改全局配置前必须先核实影响并获得用户明确授权；严禁使用破坏性 Git 命令（`git reset --hard`、`git clean`、`git restore`）。
- **环境约束**：本机为 Windows PowerShell 5.1（严禁使用 `&&`/`||` 链式符与 bash 专属参数）。
- **工程与资产红线**：
  - 严禁删除或覆盖 `public/audio/`（104 首 `.m4a`）、`public/covers/`（22 张封面）与既有规格文档；
  - 严禁把 `public/audio/` 推入 Git 仓库（`.gitignore` 必须保持忽略）；
  - 严禁引入 `@react-three/fiber`、`html-to-image`、`html2canvas` 与全屏实时 SVG `feTurbulence`；
  - 严禁对跨域外部 `<audio>`（如 Apple Music 试听流）挂载 `AudioContext.createMediaElementSource()`（会导致浏览器强制静音）；
  - 顶部「静谧模式」仅控制视觉动效/3D 粒子/相机微晃，**绝不可暂停或静音正在播放的音乐**；
  - 严禁省略、截断 `src/data/albums.ts` 的 160 首主曲目与 53 首复刻特典，严禁编造未核实歌词。

### 5.2 真源文档（Source of Truth）
- **3D 架构终版规格**：`SPEC_3D.md`
- **3D 实施红线与验收契约**：`CODEX_3D_PROMPT.md`
- **12 展厅权威全曲目与 iTunes ID 对照表**：`docs/TRACKLIST_REFERENCE.md`
- **v2.0 基础策展与功能规格**：`SPEC.md`

---

## 6. 验收标准

任何后续修改交付前必须全部满足：
1. **静态与单测门禁**：`npm run typecheck` 零错误、`npm run test` 全部 53+ 项单测通过（且原 37 项曲库/22 封面/104 音频/WCAG AA 对比度断言不得删减或放宽）、`npm run build` 成功且 `three` 独立拆包。
2. **真机浏览器 WebGL 实测**：
   - `1440×900` 与 `375×812` 下控制台 0 报错、0 WebGL/Shader 错误、0 HTTP 4xx/5xx；
   - 大堂 3D 滚轮/拖拽漫游流畅，悬停拾取与飞入专辑正常；
   - 专辑页 3D 展台不被右侧抽屉遮挡，点击 8 张原版专辑曲目流式播放 `完整原版`（整首完整时长且有声），复刻开关触发 180° 翻转与 Disc 2 银碟滑出，其余展厅与复刻曲目正常回退官方试听；
   - 「纯享 3D 赏玩」居中展示与恢复抽屉正常；「静谧模式」冻结 3D 粒子不断音乐；
   - 歌词标本馆（情绪筛选、盲盒、Canvas 2D `1:1`/`9:16` PNG 导出）与留言簿（签发、入坑曲联播、撤回）无退化；
   - 移动端零横向溢出，底部 `MiniPlayerBar` 与 `TimelineDock` 不遮挡底端控件。

---

## 7. 已知风险与未验证项

1. **版权与公开托管风险**：GitHub 仓库当前为 **Public**（虽已排除 393 MB `public/audio/`，但仓库内包含 `public/covers/` 的 22 张官方专辑封面）；后续若将 `dist/` 中的 104 首完整 `.m4a` 部署分享，建议仅限私密链接或小范围访问，避免公网大范围传播触发版权下架。
2. **无 WebGL 环境降级未强制实测**：`MuseumCanvas.tsx` 已实现 `getContext('webgl2')` 检测、`webglcontextlost` 监听与 `SceneBoundary` 2D 降级回退，但本机测试环境支持 WebGL2，尚未在强制禁用 GPU/WebGL 的环境中实测 2D 降级渲染。
3. **极少数非阻断细微差异**：
   - 留言簿弹窗内原生 `<select>` 在 Antigravity 内置无头 webview 中 `▼` 箭头略微折行（属内置 webview 原生 `<select>` 渲染特性，待用户在桌面 Chrome/Edge 确认是否需要改为自定义下拉）；
   - `《秋：故事》` 第 5 首《我好想你》参考表标称时长 `05:27` 与本地 FLAC 实测 `05:24` 存在 3 秒盘尾静音差异；
   - 移动端专辑页抽屉展开时，底层 `播放本专辑首曲` 按钮在无障碍树中会被标记为被抽屉遮挡（收起抽屉后恢复可见）。
4. **本地预览生命周期**：http://localhost:4173/ 依赖旧会话后台进程，新窗口若提示无法连接，在工作区运行 `npm run preview` 即可重新打开。
