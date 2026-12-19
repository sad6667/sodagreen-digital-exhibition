# SPEC.md — 苏打绿沉浸式线上音乐展馆 (Sodagreen Digital Exhibition)

> **版本状态**：架构与策展定稿版（v2.0）  
> **配套权威曲库参照**：实现 `src/data/albums.ts` 时，**必须**一字不漏严格对齐同目录下的 [`docs/TRACKLIST_REFERENCE.md`](./docs/TRACKLIST_REFERENCE.md)，严禁省略、缩写或合并任何一首曲目。

---

## 1. 项目定位与核心体验

本项目是一个献给苏打绿（Sodagreen / 鱼丁糸 Oaeen）乐迷的**美术馆级沉浸式网页音乐展馆**，以“韦瓦第四季”的感官美学为核心视觉语言，串联苏打绿全时期专辑、复刻计划与二十年现场记忆。

### 1.1 设计哲学（强制遵守）
- **展馆感而非传统流媒体后台**：弱化普通音乐工具列表的拥挤感，强调整屏主题接管、空间转场、留白呼吸感与实体黑胶唱片/歌词本内页的触感。
- **单源数据驱动，禁止硬编码单页**：全站由一份结构化单源数据（`src/data/albums.ts`）驱动，所有展厅复用同一套展厅渲染引擎、音频控制器与动态主题系统，**严禁**为每张专辑单独复制页面组件。
- **克制高级的中文美学**：杜绝廉价霓虹、过度发光、赛博朋克风与通用 SaaS 模板感。强调纸张肌理、光影层次、衬线体文艺排版与有阻尼感的细腻微交互。
- **全曲目可见与选歌即播体验**：
  - **每一首曲目完整呈现**：11 张正式专辑 100% 完整展示原版全部曲目（含韦瓦第四季中的纯音乐与口白过场曲），切换复刻版时同步呈现「Disc 2 · 复刻特典展柜」代表曲目；现场纪实特展按三大演唱会篇章呈现代表现场曲目。
  - **选到哪首歌就放哪首歌（双擎音频架构）**：点击全站任意曲目（专辑曲目单、Disc 2 特典展柜、歌词标本馆卡片、留言簿电子票根入坑曲），立即在馆内播放该曲目，并与实体黑胶唱盘转速及跨展厅悬浮唱针栏实时联动。

### 1.2 版权、音源与资源安全边界
- **仓库零盗版音频与零盗图托管**：代码仓库内**严禁**打包提交任何未授权商业 MP3/FLAC 音频文件或未授权官方封面大图。
- **合规双擎播放机制**：
  1. **本地完整曲库直连优先（整首无损/完整播放）**：支持访客在顶部导航或底部唱针栏一键**「关联本地音乐文件夹」**（基于 `<input webkitdirectory>` / File System Access API 在纯浏览器本地读取 `.mp3/.flac/.m4a/.wav/.ogg`，按曲名归一化自动匹配并创建 `URL.createObjectURL`，**零文件上传**）；同时兼容加载 `public/audio/{albumId}/{trackNumber}.mp3` 本地静态约定路径。
  2. **Apple Music / iTunes 官方公开接口开箱即用兜底**：未关联本地文件时，点击任意曲目直接通过浏览器端请求官方公开接口 `https://itunes.apple.com/lookup?id={itunesCollectionId}&entity=song&limit=200&country=TW&lang=zh_tw`（支持 `Access-Control-Allow-Origin: *` 跨域直连，按专辑维度做内存缓存）获取官方高音质 AAC 试听流（`previewUrl`）立即播放；**当展厅处于「复刻版（鱼版/苏打绿版）」状态时，自动切换请求 `reissue.itunesCollectionId` 播放复刻重录音源**。若个别短过场曲无在线试听流或网络离线，播放栏须优雅降级提示（不抛未捕获异常、不白屏崩溃），引导关联本地曲库或点击官方平台外链。
- **程序化艺术封套**：所有专辑视觉主体由**代码生成的高质感拟物艺术封面（多色渐变、几何母题、实体黑胶盘心印章与封套结构）**呈现，零图床依赖且永不破图。
- **零死链官方外链兜底**：五大官方音乐平台（网易云音乐、QQ音乐、Apple Music、Spotify、YouTube）听歌入口采用「精确链接优先 + 标准化『歌手 + 曲名』官方搜索直达链接自动生成兜底」，确保全站 100% 按钮有效可跳转。
- **歌词引用严谨性**：歌词摘录仅限核实无误的简短代表性金句引用；所有曲名与歌词须严格依据 `docs/TRACKLIST_REFERENCE.md`，**严禁编造歌词**。

---

## 2. 技术栈与工程约束

- **核心框架**：`Vite` + `React 18+` + `TypeScript`（`strict: true` 严格模式）+ `Tailwind CSS`
- **路由**：`react-router-dom`（配置 SPA 路由及未匹配路由回退至大堂）
- **动画与交互**：`framer-motion`（页面过渡、黑胶唱针阻尼物理动效、手风琴展签展开、盲盒翻转）
- **环境粒子与海报渲染**：原生 `HTML5 Canvas 2D`（**禁止引入 Three.js 等重型 3D 库**；**禁止引入 `html-to-image` / `html2canvas`**，明信片导出统一采用原生 Canvas 2D 确定性高清排版渲染器，彻底规避 Safari `foreignObject` 空白与跨域字体丢失故障）
- **图标**：`lucide-react`
- **自动化测试**：`vitest`（校验 12 展厅曲目完整性、对比度、音频归一化匹配与外链生成器）
- **留言墙存储**：`localStorage` 持久化 + 内置精选跨年代初始票根；独立封装 `src/services/guestbook.ts` 异步接口层以便未来无缝对接 Supabase。
- **部署目标**：纯前端静态构建产物（提供 `public/_redirects` 与 `vercel.json` SPA fallback 配置）。

### 目标目录结构
```text
src/
├── types/
│   └── exhibition.ts             # 严格 TypeScript 核心数据与播放器类型定义
├── data/
│   ├── albums.ts                 # 全站 12 展厅单源完整数据（严格对齐 docs/TRACKLIST_REFERENCE.md）
│   └── seedGuestbook.ts          # 留言墙 8 张跨年代初始策展票根
├── engine/
│   ├── AtmosphereCanvas.tsx      # 全局背景 Canvas 粒子容器（含 DPR 限制与视觉静谧控制）
│   ├── textureBake.ts            # 128x128 离屏 Canvas 一次性预烘焙 paper/grain 噪点贴图
│   └── particles/                # 6 种独立粒子策略（pollen/heat/leaves/snow/rain/firefly）
├── context/
│   ├── ExhibitionContext.tsx     # 当前激活专辑主题、CSS 变量注入、双层渐变过渡、视觉静谧模式
│   └── AudioPlayerContext.tsx    # 全局双擎音频播放器（本地文件夹曲库匹配 + iTunes 官方试听流缓存）
├── utils/
│   ├── listenLinks.ts            # 五大音乐平台精确链接与零死链官方搜索 URL 生成器
│   ├── audioMatcher.ts           # 本地音频文件名归一化匹配与 iTunes 曲目映射工具
│   └── postcardRenderer.ts       # 原生 Canvas 2D 歌词明信片高清排版与 PNG 导出器（1:1 / 9:16）
├── components/
│   ├── layout/
│   │   ├── TopNav.tsx            # 极简悬浮导航（大堂/标本馆/留言簿/关联本地曲库/视觉静谧开关）
│   │   ├── TimelineDock.tsx      # 底部编年史音乐时空轴（2005–2025 横向快速切馆）
│   │   └── MiniPlayerBar.tsx     # 全局跨展厅悬浮黑胶唱针播放栏（不断连续播、进度、音源徽章）
│   ├── exhibition/
│   │   ├── VinylDisplay.tsx      # 拟物实体封套 + 真实播放态同步黑胶唱盘与唱针臂 + 复刻盘心切换
│   │   ├── ReissueToggle.tsx     # 「原版 ↔ 复刻版（鱼版/苏打绿版）」阻尼实体拨动开关
│   │   ├── TrackPlaque.tsx       # 完整曲目行（点歌即播 + 手风琴展开歌词金句展签与官方外链）
│   │   └── BonusDiscCabinet.tsx  # 复刻态专属展开的「Disc 2 · 复刻特典展柜」（曲目可见且可点播）
│   ├── herbarium/
│   │   └── LyricPostcard.tsx     # 歌词明信片交互预览器与双画幅 PNG 下载面板
│   └── guestbook/
│       └── TicketCard.tsx        # 锯齿撕线电子观展票根卡片（支持点击入坑曲联动播放）
├── services/
│   └── guestbook.ts              # 留言票根读取/签发/撤回抽象层
├── pages/
│   ├── LobbyPage.tsx             # 展馆大堂（三大展区陈列 + 四季悬停氛围预渲染 + 池堂怪谈暗纹入口）
│   ├── AlbumPage.tsx             # 通用专辑沉浸展厅（路由 /album/:id）
│   ├── HerbariumPage.tsx         # 歌词标本馆（情绪筛选 + 今日盲盒 + 一键点播 + 明信片生成）
│   └── GuestbookPage.tsx         # 打粉观展留言簿（路由 /guestbook）
└── App.tsx
```

---

## 3. 视觉系统、性能优化与动态主题引擎

### 3.1 动态 CSS 变量与双层渐变平滑过渡
切换展厅或在大堂悬停「韦瓦第四季」卡片时，由 `ExhibitionContext` 将目标专辑的 `theme` 写入 `:root` CSS 变量：
- `--bg-canvas`：主背景纯色基底
- `--bg-surface`：卡片与展签半透明底色
- `--text-primary`：主文字色（**硬性要求**：与 `--bg-canvas` 满足 WCAG AA 对比度 ≥ 4.5:1）
- `--text-muted`：辅助说明、曲序、年份与注脚色
- `--accent`：强调色（正在播放态、拨动开关、印章、进度细线、分割点缀）
- `--border-subtle`：细边框色

**平滑转场避坑要求**：标准 CSS `transition: background-color 800ms ease` 无法平滑插值 `linear-gradient(...)`。全局背景须采用**「纯色基底 `background-color` 800ms 过渡 + 独立环境光径向/线性渐变层交叉透明度（`opacity`）过渡」**方案，确保深浅主题（如《春·日光》暖宣纸色切往《夏 / 狂热》暗夜炭黑）丝滑无生硬跳变。

### 3.2 字体系统与离屏预烘焙纸张肌理
- **标题/专辑名/歌词金句**：文艺中文衬线体（通过 `<link>` 非阻塞引入 Google Fonts `Noto Serif SC` 400/600/700 字重，回退链：`"Noto Serif SC", "Songti SC", "STSong", "Source Han Serif SC", serif`），适度放宽字距（`tracking-wide` / `tracking-widest`）。
- **正文/曲目单/UI 控件**：清晰无衬线体（`"Inter", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif`），中文段落行高保持 `1.75`–`1.9`，时间与曲序采用 `tabular-nums` 等宽数字对齐。
- **零掉帧肌理层（禁止全屏实时 `feTurbulence`）**：
  - 全屏实时 SVG `feTurbulence` 叠加粒子 Canvas 与毛玻璃卡片会在高分屏引发严重重绘掉帧。
  - 统一由 `src/engine/textureBake.ts` 在客户端初始化时用 `128×128` 离屏 `<canvas>` **一次性预烘焙** `paper`（柔和宣纸纤维噪点）与 `grain`（胶片颗粒噪点）的透明 PNG `dataURL`，作为 `position: fixed; inset: 0; pointer-events: none; background-repeat: repeat` 轻量纹理层；`glass` 采用冷调微高光雾面样式。

### 3.3 Canvas 环境粒子引擎与「视觉静谧模式」
实现 6 套轻量级环境粒子预设：
1. `firefly`：柔和微光呼吸漂浮（常设展代表作 / 现场纪实星海）
2. `pollen`：温暖日光浮尘与慢飘花瓣（《春·日光》《无与伦比的美丽》）
3. `heat`：上升暗金微火花与轻微热浪余烬（《夏 / 狂热》）
4. `leaves`：斜向慢飘暖褐枫杏剪影（《秋：故事》）
5. `snow`：冷冽疏密错落景深雪花（《冬 未了》）
6. `rain`：克制细雨斜丝与底部微弱水晕涟漪（《你在烦恼什么》《池堂怪谈》）

**性能与无障碍硬性规范**：
- `devicePixelRatio` 渲染上限锁死为 `Math.min(window.devicePixelRatio || 1, 2)`。
- 移动端视口（宽度 `< 768px`）粒子数量自动减半，且页面处于后台标签页（`document.hidden`）时暂停帧循环。
- 路由切换或组件卸载时必须取消 `requestAnimationFrame` 并移除 `resize` / `visibilitychange` 监听。
- 尊重系统 `prefers-reduced-motion: reduce` 初始偏好，并在顶部导航提供显式的**「静谧模式」**按钮。
- **静谧模式职责边界**：顶部「静谧模式」仅控制**视觉静谧**（关闭背景粒子动画、减弱大幅位移过渡），**绝对不得切断或静音用户主动播放的音乐**。

---

## 4. 全专辑策展矩阵与双轨看展动线

全馆划分为三大策展空间：
1. **常设展 · 纪年与回声（`prelude`）**：收录 2005–2011 年间见证苏打绿从校园独立乐团走向成熟内省的 6 张非韦瓦第主线专辑。
2. **主展厅 · 韦瓦第四季（`vivaldi`）**：以台东、伦敦、北京、柏林四座城市构筑的「春·夏·秋·冬」跨国美学工程。
3. **特展区 · 现场与隐藏展室（`special`）**：2016–2025 里程碑现场纪实，以及鱼丁糸时期的隐藏展室《池堂怪谈》。

### 4.1 十二展厅视觉与元数据矩阵

| 策展序号 | `id` (slug) | 展区 (`hall`) | 展厅/专辑名称 | 原版年份 | 视觉基调（背景 / 强调色） | 深色模式 | 肌理 | 粒子预设 | 复刻标签 | 原版 iTunes ID | 复刻版 iTunes ID |
| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :--- | :--- | :--- | :---: | :---: |
| 1 | `spring-daylight` | `vivaldi` | 《春·日光》 | 2009 | `#FBF5E6` / `#558B2F` | 否 | `paper` | `pollen` | `苏打绿版` | `1461726842` | `1747448092` |
| 2 | `summer-fever` | `vivaldi` | 《夏 / 狂热》 | 2009 | `#161110` / `#FF6E40` | 是 | `grain` | `heat` | `苏打绿版` | `1461735092` | `1764451494` |
| 3 | `autumn-story` | `vivaldi` | 《秋：故事》 | 2013 | `#F3ECE1` / `#9E472A` | 否 | `paper` | `leaves` | `苏打绿版` | `1480716925` | `1777357248` |
| 4 | `winter-endless` | `vivaldi` | 《冬 未了》 | 2015 | `#0F172A` / `#94A3B8` | 是 | `glass` | `snow` | `苏打绿版` | `1593446659` | `1795424991` |
| 5 | `sodagreen-self-titled` | `prelude` | 《苏打绿》同名专辑 | 2005 | `#F4F7F2` / `#2E7D32` | 否 | `paper` | `firefly` | `鱼版` | `1461045255` | `1600846861` |
| 6 | `little-universe` | `prelude` | 《小宇宙》 | 2006 | `#EBF3EE` / `#1F7A4C` | 否 | `paper` | `firefly` | `鱼版` | `1461046017` | `1609569245` |
| 7 | `incomparable-beauty` | `prelude` | 《无与伦比的美丽》 | 2007 | `#FAF6F0` / `#237A6B` | 否 | `paper` | `pollen` | `鱼版` | `1462002351` | `1668715920` |
| 8 | `sing-with-me` | `prelude` | 《陪我歌唱》 | 2008 | `#1E2221` / `#E0B973` | 是 | `grain` | `firefly` | `鱼版` | `1461050682` | `1671528448` |
| 9 | `once-in-a-lifetime` | `prelude` | 《十年一刻》 | 2010 | `#1D1A17` / `#D4A359` | 是 | `grain` | `firefly` | `苏打绿版` | `1461461752` | `1726886607` |
| 10 | `what-is-troubling-you` | `prelude` | 《你在烦恼什么》 | 2011 | `#ECEFF2` / `#3E5864` | 否 | `paper` | `rain` | `苏打绿版` | `1461040610` | `1726897225` |
| 11 | `live-chronicles` | `special` | 现场纪实（2016–2025） | 2016–2025 | `#0D1117` / `#34D399` | 是 | `grain` | `firefly` | 无 | `1836398066` | — |
| 12 | `pond-fables` | `special` | 隐藏展室：鱼丁糸《池堂怪谈》 | 2021 | `#102027` / `#FF7043` | 是 | `glass` | `rain` | 无 | `1585637578` | — |

### 4.2 双轨看展动线设计
- **展厅内翻页动线（`AlbumPage` 底部「← 上一展厅 / 下一展厅 →」）**：按**上表策展序号（1→12 首尾循环）**巡览，确保访客进入「韦瓦第四季」时能够**春 → 夏 → 秋 → 冬**四季一气呵成，不被中途发行的其他专辑打断空间情绪。
- **全局编年史时空轴（`TimelineDock`）**：按 **`chronologicalOrder`（2005 → 2006 → 2007 → 2008 → 2009.05 春 → 2009.09 夏 → 2010 十年一刻 → 2011 你在烦恼什么 → 2013 秋 → 2015 冬 → 2021 池堂怪谈 → 2016–2025 现场纪实）** 严格编年排列，方便打粉按时间脉络一键跳馆。

---

## 5. 核心数据模型（`src/types/exhibition.ts`）

```ts
export type HallType = 'prelude' | 'vivaldi' | 'special';
export type SeasonType = 'spring' | 'summer' | 'autumn' | 'winter';
export type ParticlePreset = 'pollen' | 'heat' | 'leaves' | 'snow' | 'rain' | 'firefly';
export type TextureType = 'paper' | 'grain' | 'glass' | 'clean';
export type ReissueLabel = '鱼版' | '苏打绿版';
export type MoodTag = '治愈' | '雨夜' | '勇气' | '告别' | '狂热' | '日常';

export interface AlbumTheme {
  bg: string;
  bgGradient: string;
  surface: string;
  textPrimary: string;
  textMuted: string;
  accent: string;
  borderSubtle: string;
  texture: TextureType;
  particle: ParticlePreset;
  isDark: boolean;
}

export interface ListenLinks {
  netease?: string;
  qq?: string;
  spotify?: string;
  apple?: string;
  youtube?: string;
}

export interface TrackItem {
  number: number;
  disc?: 1 | 2;
  title: string;
  subtitle?: string;          // 如过场口白标记、现场篇章名（"二十年一刻 Live"）等
  durationSec?: number;       // 曲目参考时长（秒）
  isInstrumental?: boolean;   // 纯音乐或环境口白过场标记
  itunesTrackId?: number;     // 原版精确 iTunes trackId（优先直连试听流）
  reissueItunesTrackId?: number; // 复刻版对应精确 iTunes trackId
  itunesCollectionId?: number;   // 跨专辑合辑（如 live-chronicles）单曲所属专辑 ID
  localPath?: string;         // 可选静态本地音频路径，如 "/audio/little-universe/03.mp3"
  lyricQuote?: string;        // 简短代表性金句（进入歌词标本馆）
  moodTags?: MoodTag[];
  curatorNote?: string;       // 策展导聆注脚
  listenLinks?: ListenLinks;
}

export interface ReissueInfo {
  label: ReissueLabel;
  reissueTitle: string;       // 如 "《不同名专辑》（同名专辑复刻版）" 或 "《春·日光（苏打绿版）》"
  reissueYear: string;        // 如 "2022" / "2023" / "2024" / "2025"
  period: string;             // 如 "复刻计划 · 鱼丁糸首发 / 苏打绿版"
  itunesCollectionId: number; // 复刻版双 CD 官方 iTunes Collection ID
  summary: string;            // 原版与复刻版的编曲、夺回团名历程与时代意义对比说明
  bonusDiscTitle: string;     // CD2 展柜标题，如 "Disc 2 · 梦幻重录与早期单曲特典" / "Disc 2 · In Summer 印夏天精选"
  bonusHighlights: string[];  // 策展亮点摘要
  bonusTracks: TrackItem[];   // CD2 代表特典曲目列表（可见且支持直接点击播放！）
}

export interface AlbumEntry {
  id: string;
  curationOrder: number;      // 展厅翻页顺序 1..12（保证韦瓦第四季连贯）
  chronologicalOrder: number; // 时空轴编年顺序 1..12（2005..2025）
  hall: HallType;
  season?: SeasonType;
  artistDisplay?: string;     // 默认 "苏打绿 Sodagreen"，《池堂怪谈》为 "鱼丁糸 Oaeen"
  title: string;
  enTitle: string;
  originalYear: string;
  releaseDate: string;        // 如 "2006.10"
  city?: string;              // 韦瓦第四季对应 台东 / 伦敦 / 北京 / 柏林
  itunesCollectionId: number; // 原版官方 iTunes Collection ID
  tagline: string;            // 一句话策展导语
  curatorEssay: string;       // 专辑策展短文（120–220 字）
  theme: AlbumTheme;
  coverArt: {
    palette: [string, string, string];
    reissuePalette?: [string, string, string]; // 切换复刻态时的微调封套色彩
    motif: 'circle' | 'rings' | 'waves' | 'lines' | 'grid' | 'prism';
    monogram: string;         // 封面中心印记字符，如 "春" / "夏" / "秋" / "冬" / "05"
    reissueMonogram?: string; // 复刻态印记，如 "鱼" / "廿"
  };
  tracks: TrackItem[];        // 100% 完整原版曲目表
  reissue?: ReissueInfo;
}

export interface GuestbookEntry {
  id: string;
  ticketNo: string;           // 如 "SG-0001"
  nickname: string;
  firstSong: string;          // 入坑曲目（支持匹配曲库一键点播）
  albumId: string;            // 关联专辑配色与展厅跳转
  message: string;
  createdAt: string;
  isSeed?: boolean;           // 内置策展票根标记（用户仅可撤回本人新增票根）
}
```

---

## 6. 页面与全局音频交互规格

### 6.1 展馆大堂 (`LobbyPage`, `/`)
- **首屏主视觉**：高留白美术馆展览海报排版，展馆主标题、策展序言，以及两个主行动入口——「步入韦瓦第四季」与「按编年巡览（跳至 2005 起点）」。
- **三大展区空间陈列**：
  - **主展厅 · 韦瓦第四季**：以四联画 / 四季节气展牌突出陈列（春·台东 / 夏·伦敦 / 秋·北京 / 冬·柏林）。桌面端鼠标悬停任一季节卡片时，全局背景与粒子引擎**平滑预渲染**为该季节氛围，移开恢复大堂素雅宣纸基调。
  - **常设展 · 纪年与回声**：6 张专辑以精致黑胶画册网格排布，呈现微型几何艺术封套、年份与导语。
  - **特展区 · 现场与番外**：展示《现场纪实（2016–2025）》；鱼丁糸《池堂怪谈》以**「半掩暗纹展签」**呈现（默认低对比微光水波与 `Oaeen · 2021` 暗印，悬停或聚焦时浮现「推开隐藏展室：池堂怪谈」，兼具彩蛋仪式感与可发现性，不设刁难谜题）。
- **编年史时空轴 (`TimelineDock`)**：置于页面底部，按 2005–2025 编年顺序排列全部 12 个展厅节点，高亮当前所在展厅，支持横向滚动与一键切馆。

### 6.2 专辑沉浸展厅 (`AlbumPage`, `/album/:id`)
- **响应式展陈布局**：桌面端左窄右宽双栏（左侧 `position: sticky` 视觉唱片台，右侧策展长卷）；移动端单栏流式布局。
- **左侧拟物黑胶唱片台（`VinylDisplay` + `ReissueToggle`）**：
  - `VinylDisplay`：代码绘制的高质感艺术封套 + 露出半张拟物黑胶唱片与金属唱针臂。**真实播放联动**：当全局播放器正在播放本专辑曲目时，唱针臂平稳落盘、黑胶匀速旋转；暂停或播放其他专辑时唱针抬起、唱盘缓停。点击黑胶唱盘可快捷触发「播放本专辑首曲 / 暂停当前播放」。
  - 展签元信息：专辑名、英文名、发行年月、录制城市（若有）、总曲目数、策展导语。
  - `ReissueToggle`：仅当 `album.reissue` 存在时显示。设计为带阻尼微动效的实体拨动开关，在**「{originalYear} 原版」**与**「{reissueYear} {reissue.label}」**之间切换。
  - **完整复刻策展态联动**：拨至复刻态时：
    1. 左侧封套印章、年份徽章与黑胶盘心标签同步切换为复刻版信息（如 2005 同名专辑同步呈现 `2022 鱼版 ·《不同名专辑》`）；
    2. 此时在曲目列表点击播放曲目，**音频引擎自动优先匹配播放复刻版重录音源**；
    3. 右侧平滑展开 **`BonusDiscCabinet`（Disc 2 · 复刻特典展柜）**。
- **右侧策展长卷（策展短文 + 100% 全曲目 `TrackPlaque` + `BonusDiscCabinet`）**：
  - 策展短文：采用实体唱片歌词本内页的衬线排版与首字/引言点缀。
  - `TrackPlaque` 全曲目列表：**一首不漏渲染 `album.tracks` 全部曲目**。
    - 每行清晰展示：两位数曲序（`01`、`02`...）、曲名（含副标题/纯音乐标记）、当前正在播放的动态声波指示器、参考时长、单曲播放/暂停按钮，以及展开箭头。
    - **交互分工清晰**：点击播放图标或曲目主标题**立即播放该曲**（同时自动展开该曲展签）；点击右侧折叠箭头可单独收起/展开展签而不打断音乐。
    - 展开后的展签内含：歌词金句（衬线体引文排版；纯音乐过场曲展示策展器乐导聆说明）、情绪标签徽章（点击可带筛选参数跳往歌词标本馆）、以及五大官方音乐平台外链按钮（网易云 / QQ音乐 / Apple Music / Spotify / YouTube）。
  - `BonusDiscCabinet`（复刻态下显示）：展示复刻计划对比说明、`bonusHighlights` 亮点标签，以及 **`reissue.bonusTracks` CD2 特典曲目列表**（每首特典曲目同样支持一键点击播放与外链跳转）。
- **展厅连贯导览**：页面底部提供「← 上一展厅：{title}」与「下一展厅：{title} →」（按 `curationOrder` 巡览），保持四季与展区连续性。

### 6.3 歌词标本馆 (`HerbariumPage`, `/herbarium`)
- **标本聚合**：自动从 `albums.ts` 提取全站所有包含 `lyricQuote` 的曲目（包括主碟与特展曲目），支持 URL 查询参数（如 `/herbarium?mood=雨夜`）。
- **情绪筛选与盲盒抽签**：
  - 顶部筛选栏：`全部` / `治愈` / `雨夜` / `勇气` / `告别` / `狂热` / `日常`（显示各分类标本计数）。
  - **「抽取今日歌词签」盲盒按钮**：点击后随机抽取一张歌词标本，以柔和立体翻转/浮现弹窗呈现，并支持一键播放该曲或直接生成明信片。
- **标本卡片交互**：每张标本卡片采用所属专辑的色彩点缀，支持**「一键试听原曲」**、「进入所属展厅」与**「制作为明信片」**。
- **原生 Canvas 2D 明信片渲染与导出器 (`LyricPostcard` + `src/utils/postcardRenderer.ts`)**：
  - 支持实时切换 **`1:1 方形明信片`（导出分辨率 `1080 × 1080`）** 与 **`9:16 手机壁纸`（导出分辨率 `1080 × 1920`）** 两种画幅，并可可选填入一行「落款署名 / 日期」。
  - 点击「保存高清明信片 PNG」时，先执行 `await document.fonts.ready`，再调用 `postcardRenderer.ts` 使用原生 Canvas 2D API 精确绘制：专辑主题渐变底色 → 程序化宣纸/胶片噪点纹理 → 专辑几何艺术母题暗纹与细线画框 → 自动断行排版的 `Noto Serif SC` 歌词金句 → 曲名、专辑名、年份与展馆印章落款 → `canvas.toBlob()` 触发无损 PNG 下载（文件名如 `sodagreen-postcard-{trackTitle}-{ratio}.png`）。

### 6.4 打粉观展留言簿 (`GuestbookPage`, `/guestbook`)
- **展陈氛围**：以美术馆出口处的「观展纪念票根墙」为视觉隐喻，内置 8 张跨越 2005–2025 不同入坑年代的初始策展票根（`src/data/seedGuestbook.ts`）。
- **筛选与检索**：支持按「全部展厅」或指定关联专辑筛选票根。
- **签发新观展电子票根表单**：
  - 输入项：
    1. **观展昵称**（必填，1–20 字）；
    2. **我的入坑曲 / 最爱曲目**（必填，提供基于全站 130+ 首曲目的输入联想下拉列表，亦允许自由手填）；
    3. **票根主题专辑**（下拉选择 12 张专辑之一，决定该票根的印章与强调色；若从联想列表选歌则自动联动选中对应专辑）；
    4. **观展寄语**（必填，5–180 字，带实时字数统计）。
  - 提交后通过 `src/services/guestbook.ts` 生成唯一递增票号（如 `SG-0009`）并写入 `localStorage`，票根带入场动效插入票根墙顶部。
- **电子票根卡片 (`TicketCard`)**：
  - 拟物美术馆门票造型：左右或上下圆孔锯齿撕线、等宽票号（`NO. SG-XXXX`）、关联专辑色彩印章、观展日期、寄语正文。
  - **入坑曲一键联播**：点击票根上的「♪ 入坑曲：《xxx》」标签，自动在全站曲库检索并调用全局播放器立即播放该曲（若为用户手填非馆藏曲目则优雅打开官方搜索页）。
  - 本人通过本机浏览器新增的票根（`!entry.isSeed`）右上角提供克制的「撤回票根」删除按钮（带二次确认态防误触）。

### 6.5 全局双擎音频播放器与悬浮唱针栏 (`AudioPlayerContext` + `MiniPlayerBar`)
- **双擎解析优先级（`playTrack(track, album, edition)`）**：
  1. **本地挂载曲库匹配**：若访客已通过「关联本地音乐文件夹」授权读取本地音频文件列表，按归一化歌名（去除括号版本后缀、空格、繁简常见差异及大小写）精确或高置信匹配本地文件；匹配命中则使用 `URL.createObjectURL(file)` 播放**整首完整版**，界面音源徽章显示 `本地完整版`。
  2. **静态本地路径探测**：若 `track.localPath` 已配置，尝试加载该静态路径。
  3. **Apple Music / iTunes 官方试听流直连**：根据当前 `edition`（`'original'` 使用 `track.itunesCollectionId || album.itunesCollectionId` 与 `track.itunesTrackId`；`'reissue'` 且存在复刻信息时使用 `album.reissue.itunesCollectionId` 与 `track.reissueItunesTrackId`），优先从专辑级 `lookup` 内存缓存中按 `trackId` → `(discNumber, trackNumber)` → 归一化繁简曲名匹配 `previewUrl`；若专辑缓存未命中，回退调用 `itunes.apple.com/search?term=蘇打綠+{title}&entity=song&country=TW` 获取 `previewUrl`。界面音源徽章显示 `官方试听 · 原版` 或 `官方试听 · 复刻版`。
  4. **优雅降级**：若网络不可达或该短过场曲无 `previewUrl`，在 `MiniPlayerBar` 显示温和提示条（3–5 秒可关闭），并提供「关联本地音乐文件夹」与「前往网易云/QQ音乐听整首」快捷入口，绝不崩溃。
- **跨展厅悬浮唱针栏 (`MiniPlayerBar`)**：
  - 与底部 `TimelineDock` 协调叠放（避免互相遮挡页面底部操作按钮，页面主体底部预留充足 `padding-bottom`）。
  - 展示：旋转迷你黑胶盘、当前曲名、歌手与专辑版本徽章、可点击/拖拽的进度细线与 `mm:ss / mm:ss` 时间、上一首 / 播放暂停 / 下一首（在当前播放专辑或当前曲目上下文内顺序切歌）、静音/音量调节、跳回当前播放专辑展厅快捷链接，以及**「关联本地曲库」按钮**（关联后显示如 `本地曲库 · 已就绪 N 首`）。

---

## 7. 工程、数据与视觉硬性验收标准

1. **构建与类型零瑕疵**：
   - `npm run typecheck`（`tsc --noEmit`）零错误，禁止滥用 `any`。
   - `npm run build` 生产打包 100% 通过，无断裂引用。
2. **全曲目 100% 完整性（核心红线）**：
   - `src/data/albums.ts` 必须完整包含 12 个展厅；其中 11 张正式专辑的 `tracks` 数量、曲序、曲名必须与 `docs/TRACKLIST_REFERENCE.md` **一首不差完全一致**（严禁出现 `// TODO`、`...` 或删减曲目）；10 张含复刻计划的专辑均须配备完整的 `reissue` 信息及 `bonusTracks` 列表。
   - 编写并通过 `Vitest` 自动化测试（`npm run test`），对 12 个展厅的曲目总数、必填字段、WCAG AA 文本对比度（`textPrimary` vs `bg` ≥ 4.5）、音频文件名归一化匹配器与五大平台外链生成器进行断言校验。
3. **真实交互与无障碍**：
   - 点击任意展厅曲目、Disc 2 特典曲目、标本馆金句或留言簿票根入坑曲均可触发播放器工作，`VinylDisplay` 转速与唱针状态同步准确。
   - 「静谧模式」开启后背景 Canvas 粒子立即停止绘制，但正在播放的音乐不受影响。
   - 明信片 `1:1` 与 `9:16` 两种画幅均能正常下载高清非空白 PNG 图片。
   - 桌面端（1440px）与移动端（375px）排版无横向溢出，底部 `MiniPlayerBar` 与 `TimelineDock` 不遮挡展厅翻页按钮。
