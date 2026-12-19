# CODEX_PROMPT.md — Codex 桌面端执行工单与验收红线

## 给用户的极简操作指南

1. 打开 **Codex 桌面端**，将工作区（Workspace）选择为当前文件夹：  
   `D:\AntigravityProjects\2026-12-18\sodagreen-digital-exhibition`
2. 直接复制下方代码块中的提示词发送给 Codex 桌面端：

```text
请先完整阅读当前工作区根目录下的 `SPEC.md`、`docs/TRACKLIST_REFERENCE.md` 以及本指令文档 `CODEX_PROMPT.md` 的全部实施约束，然后直接在当前工作区根目录下从零搭建并 100% 完整实现「苏打绿沉浸式线上音乐展馆 (Sodagreen Digital Exhibition)」。

注意：
1. 当前目录非空，请保留现有的 `SPEC.md`、`CODEX_PROMPT.md` 和 `docs/TRACKLIST_REFERENCE.md` 不被覆盖或删除。
2. `src/data/albums.ts` 必须严格对齐 `docs/TRACKLIST_REFERENCE.md` 录入全部 12 个展厅、160 首主曲目与 53 首复刻特典曲目（含全部精确 itunesCollectionId / itunesTrackId / reissueItunesTrackId 与核定歌词金句），严禁省略任何一首歌或留 TODO。
3. 完成后必须运行并通过 `npm run typecheck`、`npm run test`（Vitest 全曲目数量与对比度断言）和 `npm run build`，并用简体中文汇报变更清单、测试原始输出与自检结果，以便主控进行真机浏览器审核。
```

---

## Codex 实施者执行契约（Codex 必读）

你是本项目的工程实施负责人。主控架构师（Antigravity）将在你交付后对本工作区执行**自动化断言审计 + 真实浏览器逐页走查与音频实测**。请严格按以下阶段与硬约束一次性高质量交付：

### 一、目录保护与脚手架初始化
1. **保留既有文档**：当前目录下已有 `SPEC.md`、`CODEX_PROMPT.md` 和 `docs/TRACKLIST_REFERENCE.md`，初始化 `package.json`、Vite、TypeScript（`strict: true`）、Tailwind CSS、Vitest 时**严禁删除或清空**上述文档。
2. **标准脚本契约**：`package.json` 中必须包含以下四个可执行脚本：
   - `"dev": "vite"`
   - `"typecheck": "tsc --noEmit"`
   - `"test": "vitest run"`
   - `"build": "tsc -b && vite build"`（或 `"tsc --noEmit && vite build"`）
3. **依赖边界**：
   - 允许安装：`react`、`react-dom`、`react-router-dom`、`framer-motion`、`lucide-react` 以及构建/测试开发依赖（`vite`、`@vitejs/plugin-react`、`typescript`、`tailwindcss` 及配套插件、`vitest`）。
   - **严禁安装**：`three`、`html-to-image`、`html2canvas`（明信片导出与背景肌理均须使用原生 Canvas 2D 实现）。

### 二、五大零妥协工程红线
1. **全曲库零偷懒（160 首主曲 + 53 首特典曲）**：
   - `src/data/albums.ts` 必须 100% 录入 `docs/TRACKLIST_REFERENCE.md` 中的 12 个展厅、160 首 `tracks` 与 53 首 `reissue.bonusTracks`。
   - 每张专辑须编写有文学质感、符合苏打绿音乐脉络的 `tagline` 与 120–220 字 `curatorEssay`（如台东日光民谣、伦敦摇滚狂热、北京秋日诗词藏头、柏林交响薛西佛斯、鱼丁糸夺回名字的复刻历程等），以及每张复刻专辑详实的 `reissue.summary` 与 `bonusHighlights`。
   - **严禁**编造未在参考表核定的歌词原文；参考表中未附 `lyricQuote` 的曲目请提供简短精炼的 `curatorNote` 或曲目版本说明，使其展开后同样具备美术馆展签质感。
2. **选歌即播双擎音频架构（`AudioPlayerContext.tsx` + `MiniPlayerBar.tsx`）**：
   - **本地曲库优先**：支持通过 `<input type="file" webkitdirectory multiple accept="audio/*" />`（兼容 TypeScript 属性扩展）让用户一键关联本地苏打绿音乐文件夹，使用 `src/utils/audioMatcher.ts` 对文件名做鲁棒归一化（剥离曲号前缀、`苏打绿 - `、括号后缀、扩展名、空格标点，并兼容常见繁简字如 `蘇打綠/苏打绿`、`無與倫比/无与伦比`、`煩惱/烦恼`、`飛魚/飞鱼`、`頻率/频率`、`時間/时间`、`過/过`、`愛/爱`、`夢/梦`、`樂/乐` 等），命中即播整首本地音频。
   - **iTunes 官方试听流精确直连**：未命中本地音频时，按当前版本状态（原版 `'original'` 或复刻版 `'reissue'`）请求 `https://itunes.apple.com/lookup?id={targetCollectionId}&entity=song&limit=200&country=TW&lang=zh_tw`，按 `targetCollectionId` 建立 `Map` 内存缓存；优先用精确 `itunesTrackId`（复刻态优先用 `reissueItunesTrackId`）匹配 `previewUrl`，未命中再回退曲名匹配或 `itunes.apple.com/search` 检索。
   - **并发竞态防护**：用户快速连点多首不同歌曲时，必须用递增 `requestId` 或 `AbortController` 丢弃过期的异步查询结果，防止旧请求覆盖新选歌曲。
   - **联动体验**：专辑主曲目、`BonusDiscCabinet`（CD2 特典曲目）、`HerbariumPage`（标本馆卡片与盲盒弹窗）、`GuestbookPage`（票根入坑曲标签）全部支持一键点播；`AlbumPage` 左侧 `VinylDisplay` 唱针落盘与黑胶旋转必须与当前专辑真实音频播放状态严格同步。
3. **离屏肌理、双层渐变与视觉静谧解耦**：
   - 用 `src/engine/textureBake.ts` 离屏 `128×128` Canvas 一次性生成 `paper` 与 `grain` 噪点贴图，禁止全屏实时 SVG `feTurbulence`。
   - 用纯色 `--bg-canvas` CSS 过渡 + 独立渐变层透明度过渡实现丝滑切馆与大堂韦瓦第四季悬停氛围预渲染。
   - 顶部导航「静谧模式」**仅控制视觉粒子与大幅动效**，开启静谧模式时不得暂停或静音正在播放的音乐。
4. **原生 Canvas 2D 明信片高清导出（`src/utils/postcardRenderer.ts`）**：
   - 支持 `1:1`（`1080×1080`）与 `9:16`（`1080×1920`）双画幅预览与 PNG 下载。
   - 绘制前 `await document.fonts.ready`，在 Canvas 上绘制主题渐变背景、程序化纸张/胶片噪点、几何艺术纹章（`circle` / `rings` / `waves` / `lines` / `grid` / `prism`）、支持中文标点避头尾的自动换行衬线体金句、曲名与专辑印章落款，通过 `canvas.toBlob` 触发可靠下载。
5. **底部双栏避让与响应式打磨**：
   - 底部同时存在 `MiniPlayerBar` 与 `TimelineDock` 时，须设计为一体式双层底栏或优雅叠放结构，并为所有页面主体留出充足底部安全距离（`pb-40` / `pb-48`），确保桌面端（1440px）与移动端（375px）均不会遮挡页面底部的「上一展厅 / 下一展厅」或表单提交按钮。

### 三、必须编写并通过的 Vitest 自动化测试
请在 `src/__tests__/exhibition.test.ts` 中至少覆盖以下真实断言：
1. **展厅与曲库完整性断言**：
   - `albums.length === 12`；
   - `curationOrder` 覆盖 `1..12` 无重复，`chronologicalOrder` 覆盖 `1..12` 无重复；
   - 每张专辑的 `tracks.length` 与 `reissue?.bonusTracks.length` 逐一精确等于 `docs/TRACKLIST_REFERENCE.md` 顶部对照表（主曲目总和 `160`，特典曲目总和 `53`）；
   - 所有曲目均具备非空 `title`、合法 `number` 与正整数 `itunesTrackId`。
2. **视觉可访问性断言**：
   - 计算全部 12 张专辑 `theme.textPrimary` 与 `theme.bg` 的 WCAG 相对亮度对比度，断言每一张专辑对比度均 `>= 4.5`。
3. **工具函数断言**：
   - `listenLinks.ts` 对任意曲目均能生成五大平台（`netease`、`qq`、`spotify`、`apple`、`youtube`）非空合法 `https://` URL；
   - `audioMatcher.ts` 能正确将 `"03. 蘇打綠 - 小情歌 (Live).flac"` 或 `"07 下雨的夜晚.mp3"` 匹配到对应曲目；
   - `guestbook.ts` 在模拟存储下能正常读取种子票根、新增递增编号票根与撤回用户票根（且禁止删除 `isSeed: true` 种子票根）。

### 四、静态部署回退配置
- 生成 `public/_redirects`（内容：`/* /index.html 200`）与 `vercel.json` SPA rewrites 配置，保证直接刷新 `/album/spring-daylight`、`/herbarium`、`/guestbook` 不出现 404。
