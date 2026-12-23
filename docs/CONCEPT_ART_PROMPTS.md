# 苏打绿 3D 东方光影美术馆（v4.0）— Nano Banana 3 概念图提示词全集

> **定位**：东方自然主义光影美术馆 · 「一院四境」环形水院（灵感语汇：安藤忠雄光影几何 × 直岛地中美术馆 × 苏州博物馆水院克制留白）  
> **服务目标**：本套 8 张概念图不仅用于视觉定调，更是后续交付 **Codex（Blender Python `bpy` 建模 + Cycles 中性光影烘焙 + 导出 `<= 15 MB` 压缩 GLB）** 的建筑工程蓝图与美术真源。  
> **建议归档目录**：将你最终挑中的定稿图统一放至 `docs/concept-art/`（按 `01_*.png` ～ `08_*.png` 命名），便于直接交给 Codex 参照建模。

---

## 一、全局风格锁定规则（所有 8 张图必须遵守）

在 Nano Banana 3 中生成整套图时，请遵守以下 **4 条工程与美学纪律**，避免出现“单张很好看但进了 Blender 建不出来 / 进了网页光影打架”的返工：

1. **中性自然天光（关键！）**：为了后续在 Blender Cycles 里做**1 套轻量化中性光影烘焙**，并由 Three.js 在网页端实时完成春夏秋冬四季“变天”，概念图一律使用**通透、柔和、偏中性的清晨至正午自然建筑天光**（仅在局部扇区带极克制的材质暖/冷倾向），**不要**强行画成浓重橘红夕阳或霓虹紫蓝光。
2. **统一核心材质字典（Material DNA）**：
   - 主体墙面与展台：温润微孔浅米白洞石（warm pale limestone / honed travertine）+ 丝绒感浅暖灰清水混凝土（silky pale architectural concrete）
   - 金属与木作点缀：细拉丝暖黄铜（brushed warm brass）+ 烟熏胡桃木（smoked walnut）
   - 中庭水面：深青灰微反光石材池底 + 极薄静面浅水镜（shallow dark slate reflection pool）
3. **无遮挡开放式展陈**：12 座黑胶展台**绝不使用玻璃罩或封闭展柜**，保持四面开放，确保网页中黑胶抽碟、唱针落盘、180° 复刻翻转与 Disc 2 银碟滑出零穿模。
4. **画面洁净红线（Negative Discipline）**：所有概念图一律**无游客人物、无中文/英文文字招牌、无水印、无外露电线与商业标牌、无夸张鱼眼畸变**。

### 推荐 Nano Banana 3 一致性工作流
1. **第一步（定调）**：先用下方 **图 01（主中庭全局广角）** 跑出 2–4 张候选，挑出材质、洞石色温与空间尺度最戳你的 1 张作为 **Master Style Reference（主风格参考图）**。
2. **第二步（扩镜）**：生成 **图 02 ～ 图 07** 时，在 Nano Banana 3 中将挑好的 **图 01 设为参考图（Reference Image）**，并在提示词开头加上：
   > `Match the exact travertine stone texture, pale silky concrete finish, soft neutral architectural daylight, and serene museum atmosphere of the reference image.`
3. **第三步（英雄道具）**：生成 **图 08（黑胶展台特写）** 时，同样可挂载 **图 01** 作为材质参考，保证洞石色泽与黄铜光泽与整座美术馆完全统一。

---

## 二、8 张互补视角完整提示词包

---

### 图 01 · 主中庭全局定调广角（Hero Wide Shot）
- **用途**：整座展馆的最高美术基准（决定建筑尺度、天井切光、浅水镜面中庭与 12 展台环形排布的整体氛围）
- **建议画幅**：`16:9`（横向宽幅）
- **空间对齐参数**：中央圆形水院直径约 `11m`、环形展台分布直径 `27m`（`R = 13.5m`）、外墙直径 `36m`、挑高约 `9.5m`

#### Nano Banana 3 英文直用 Prompt（推荐直接复制）
```text
Architectural interior photography of a serene East Asian naturalistic contemporary circular music museum, inspired by Tadao Ando, Naoshima Chichu Art Museum, and Suzhou Museum minimalism. Eye-level 24mm wide-angle perspective standing on a pale honed travertine walkway looking across a grand circular sunken shallow reflection pool with dark slate bottom and thin mirrored water. Overhead, an asymmetrical sculpted circular concrete oculus skylight cuts clean, soft diagonal shafts of neutral morning daylight onto smooth curved pale warm travertine and silky board-formed light-grey architectural concrete walls. Around the wide circular gallery perimeter, minimalist monolithic carved travertine plinths are spaced generously apart in a calm ring, each holding an open square vinyl record sleeve on a slender brushed brass stand beside a refined low-profile brass and smoked walnut turntable (no glass cases). Subtle recessed architectural floor lighting softly glows beneath the plinths. In the distant curved gallery bays, understated seasonal architectural vignettes hint at four seasons: a single sculptural pale spring branch by a tall narrow light slit on the left, crisp vertical concrete louver shadows further along the arc, and serene misty stone colonnades in the far distance. Balanced soft global illumination, calm neutral-warm daylight, subtle ambient occlusion in architectural recesses, ultra-clean surfaces, museum-grade photographic realism, 8k architectural digest style, crisp natural reflections in the shallow water. Empty tranquil space, no people, no text, no logos, no clutter, no neon lights, no glass display boxes.
```

#### 中文对照说明
> 东方自然主义极简环形当代音乐美术馆室内建筑摄影（安藤忠雄、直岛地中美术馆与苏州博物馆气韵）。24mm 人眼平视广角，站在浅米白哑光洞石环形廊道上望向中央下沉式浅水镜面中庭（深青灰石底、极薄静水面）。上方为不对称几何雕塑感清水混凝土圆形天井，柔美的清晨中性自然天光沿弧形洞石与丝绒质感浅灰清水混凝土墙面切出干净斜影。宽敞的环形主廊沿圆周疏朗排布着整块切削洞石雕塑展台，每座展台顶部为无玻璃罩开放式设计，陈列拉丝黄铜细支架上的方形实体黑胶封套与黄铜烟熏胡桃木极简唱盘，台座底部透出克制柔光。远景弧形展区隐约可见极简四季建筑意象（窄高窗畔一枝春木剪影、垂直混凝土光栅影、远处清冷石柱廊）。柔和自然的全局光照、细腻建筑缝隙阴影、无人物、无文字、无杂物、无霓虹。

---

### 图 02 · 建筑俯视切面轴测蓝图（Architectural Cutaway Plan）
- **用途**：**给 Codex 写 Blender `bpy` 脚本对齐精确空间布局的关键蓝图**（锁定圆环 12 展位分布、水院台阶、天花天井开孔比例、四境扇区划分与幽暗水廊夹角）
- **建议画幅**：`16:9`（或 `4:3`）

#### Nano Banana 3 英文直用 Prompt（推荐直接复制）
```text
Clean architectural cutaway axonometric bird's-eye rendering of a circular East Asian minimalist music museum with the roof half-sliced away to clearly reveal the complete interior floor plan and spatial hierarchy. At the exact center lies a calm circular shallow dark-stone reflection pool ringed by low geometric travertine water steps. Encircling the water courtyard is a spacious pale honed limestone ring promenade where exactly 12 minimalist square carved travertine vinyl plinths are arranged in a crisp, evenly spaced 30-degree circular ring facing inward. The outer circular architectural perimeter wall is divided into four harmonious architectural quarters with restrained seasonal micro-courtyards recessed behind the walkway: Quarter 1 (Spring) with tall narrow vertical daylight slits and one delicate sculpted blossoming branch alcove; Quarter 2 (Summer) with rhythmic vertical concrete louver fins casting crisp parallel shadows; Quarter 3 (Autumn) with warm stepped sandstone folding walls and a small raked dry-gravel zen garden with one sculptural maple tree; Quarter 4 (Winter) with tall serene pale-grey stone colonnade arches and a sculpted pine silhouette, plus a quiet recessed dark-slate water alcove tucked into the outer edge for a hidden gallery. Silky pale concrete and warm travertine materials, clean soft neutral daylight from above, crisp architectural model clarity, soft ambient occlusion, studio architectural visualization, no text labels, no arrows, no annotations, no people.
```

#### 中文对照说明
> 环形东方极简音乐美术馆建筑半剖俯视轴测渲染图，屋顶半切以清晰呈现完整平面与空间层级。正中为深色石底圆形浅水镜面池与极简洞石阶梯；外围是宽敞的浅洞石环形主廊，精确等距环形排布 12 座朝向圆心的洞石黑胶展台。外圈弧形建筑划分为和谐过渡的四境微庭扇区（春：窄缝高窗与孤枝小景；夏：韵律混凝土垂直光栅墙；秋：暖砂岩阶梯折墙与枯山水砾石红枫小景；冬：高耸冷灰石拱廊与孤松剪影，另在外缘夹角隐匿一处深青石幽暗水廊）。材质统一为浅洞石与清水混凝土，柔和中性顶光，建筑模型级清晰结构，无文字标注、无箭头、无人物。

---

### 图 03 · 春·台东扇区（《春·日光》建筑与造景视角）
- **用途**：定义主展弧 0°–30° 扇区的建筑切光与「春之自然主角（外引 3D 精模参考）」
- **建议画幅**：`16:9`

#### Nano Banana 3 英文直用 Prompt（推荐直接复制）
```text
Architectural interior photography of the "Spring" gallery sector inside a serene circular East Asian minimalist museum. Curved walls of warm creamy honed travertine and pale smooth concrete feature tall, slender vertical skylight slits that cast crisp, gentle diagonal ribbons of clear morning daylight across the stone floor. Tucked beside a shallow recessed water edge along the curved wall sits a restrained Japanese-style micro-courtyard: a single sculptural moss-covered river stone and one delicate, sparse wild cherry blossom branch arching gracefully toward the sunlight, casting poetic fine shadows on the travertine wall. In the foreground on the circular stone floor stands a monolithic carved travertine display plinth with an open brass-and-walnut minimalist vinyl turntable and a square vinyl record sleeve resting on a thin brass stand. Soft neutral-warm spring daylight, airy luminous atmosphere, subtle water caustics, architectural digest photography, photorealistic materials, crisp shadows, no people, no text, no clutter, no heavy cartoon foliage.
```

#### 中文对照说明
> 东方极简环形美术馆「春」展区室内建筑摄影。温润乳白洞石与浅色清水混凝土弧墙上开出纤细修长的垂直采光缝，清澈清晨天光斜切出轻盈光带。弧墙浅水边沿嵌入一方克制的东方微庭：一块微覆青苔的天然溪石与一枝疏朗清雅的雕塑感山樱花枝探向天光，在洞石墙上投下诗意枝影。前景为整块切削洞石展台与开放式黄铜胡桃木极简黑胶唱机。通透明亮的柔和春日中性晨光，微妙水波折射光影，无人物、无文字、无拥挤廉价树丛。

---

### 图 04 · 夏·伦敦扇区（《夏 / 狂热》建筑与造景视角）
- **用途**：定义主展弧 30°–60° 扇区的混凝土光栅百叶墙与拉丝黄铜声学装置
- **建议画幅**：`16:9`

#### Nano Banana 3 英文直用 Prompt（推荐直接复制）
```text
Architectural interior photography of the "Summer" gallery sector inside a serene circular East Asian minimalist museum, matching the same pale travertine and board-formed concrete architectural language. The curved outer wall transitions into a striking architectural colonnade of deep rhythmic vertical raw concrete louver fins, filtering bright high-angle natural daylight into crisp, dramatic parallel stripes of light and shadow across the pale stone floor and curved wall. Suspended gently from the tall ceiling above the bay is a refined minimalist acoustic art sculpture made of thin concentric brushed warm brass rings catching the architectural highlights. In the foreground sits a monolithic carved pale travertine plinth with an open brass and smoked walnut vinyl turntable and a square vinyl sleeve on a thin brass stand. Crisp contrast yet clean balanced neutral daylight (no garish orange color cast), sculptural Brutalist-meets-Zen architectural elegance, subtle warm metallic glints, ultra-detailed concrete and travertine micro-texture, museum architectural photography, no people, no text, no neon.
```

#### 中文对照说明
> 东方极简环形美术馆「夏」展区室内建筑摄影，延续同一套洞石与清水混凝土建筑语汇。外弧墙化为极具雕塑张力的深凹垂直清水混凝土光栅百叶列阵，将高角度明亮日光切割成干脆利落的平行光影条纹铺过墙面与地坪。展区上方悬垂一组极细拉丝暖黄铜同心声学星环装置，捕捉高光细节。前景仍为洞石基座与开放式黄铜胡桃木黑胶展台。明暗反差利落但保持干净中性日光色温（避免廉价橙黄偏色），兼具粗野主义几何力量与东方禅意，无人物、无文字。

---

### 图 05 · 秋·北京扇区（《秋：故事》建筑与造景视角）
- **用途**：定义主展弧 60°–90° 扇区的暖砂岩折墙、枯山水砾石庭与「秋之红枫（外引 3D 精模参考）」
- **建议画幅**：`16:9`

#### Nano Banana 3 英文直用 Prompt（推荐直接复制）
```text
Architectural interior photography of the "Autumn" gallery sector inside a serene circular East Asian minimalist museum, harmonized with the museum's pale limestone and concrete palette. The curved backdrop features refined stepped folding walls in warm muted sand-grey travertine and subtle rammed-earth mineral plaster texture, creating calm geometric layers of soft light and shadow. Recessed cleanly into the stone floor along the curved wall is a dry Zen courtyard (karesansui) of finely raked pale grey-beige gravel ripples framing two weathered dark garden stones and a single slender, highly sculptural Japanese maple bonsai-scale tree with sparse delicate burnt-amber and russet leaves casting quiet shadows across the textured wall. In the foreground stands a monolithic carved travertine plinth featuring an open brushed brass and smoked walnut minimalist vinyl turntable and a square record sleeve on a brass stand. Soft low-angle neutral-warm natural daylight, poetic tranquil autumn stillness, museum-grade architectural photography, tactile stone and gravel detail, no people, no text, no dense forest clutter.
```

#### 中文对照说明
> 东方极简环形美术馆「秋」展区室内建筑摄影。弧形展墙采用温润沙灰洞石与微妙矿物质感夯土肌理折墙，层叠出沉静几何光影。墙脚地坪齐整下沉出一方极简枯山水庭院：细腻耙制出波纹的浅灰米砾石，托起两块苍润景石与一株枝干疏朗、极具东方画意雕塑感的红枫孤木（稀疏焦糖琥珀与铁锈红叶），静静投影在肌理墙面上。前景为洞石基座与黄铜胡桃木黑胶展台。柔和低角度自然中性偏暖天光，诗意宁静，无人物、无文字、无杂乱密林。

---

### 图 06 · 冬·柏林扇区（《冬 未了》建筑与造景视角）
- **用途**：定义主展弧 90°–120° 扇区的高耸静谧拱廊、冷白漫射天光与「冬之雪松/凿石（外引 3D 精模参考）」
- **建议画幅**：`16:9`

#### Nano Banana 3 英文直用 Prompt（推荐直接复制）
```text
Architectural interior photography of the "Winter" gallery sector inside a serene circular East Asian minimalist museum, continuing the unified concrete and stone architectural vocabulary. The curved gallery rises into tall, solemn pale cool-grey stone colonnade arches and monumental vertical concrete planes bathed in soft, diffused silvery-white overcast skylight from an overhead linear clerestory. Nestled in a quiet narrow reflection trough along the stone base sits a minimalist sculptural arrangement: a crisp chiseled dark monolith stone and a single stark, elegant dwarf black pine silhouette with clean architectural poise, mirrored gently on the glassy still water. In the foreground sits a monolithic carved pale travertine plinth with an open brushed brass and smoked walnut minimalist vinyl turntable and a square vinyl record sleeve on a slender brass support. Calm, solemn, contemplative architectural atmosphere, cool-neutral diffused daylight, razor-sharp stone joints and subtle ambient occlusion, reminiscent of Peter Zumthor and Tadao Ando, ultra-realistic architectural photography, no people, no text, no artificial snow piles indoors.
```

#### 中文对照说明
> 东方极简环形美术馆「冬」展区室内建筑摄影。弧廊拔高为庄重静谧的浅冷灰石材列柱拱廊与宏阔清水混凝土立面，顶部窄条高窗洒下柔和银白漫射阴天光。墙脚细长静水槽中置放极简东方造景：一块棱角克制的深色凿石立碑与一株形态峻拔清瘦的雕塑感黑松剪影，倒映于如镜静水。前景为洞石展台与黄铜胡桃木黑胶唱盘。沉静、庄严、充满交响乐厅般的建筑仪式感（彼得·卒姆托 × 安藤忠雄气韵），柔和冷中性漫射光，无人物、无文字、不在室内堆砌廉价假雪堆。

---

### 图 07 · 隐藏展室·《池堂怪谈》幽暗水廊（Hidden Alcove）
- **用途**：定义 330° 隐藏展室的幽微反差氛围（深青灰石材、低照度洗墙、水面微光涟漪）
- **建议画幅**：`16:9`

#### Nano Banana 3 英文直用 Prompt（推荐直接复制）
```text
Architectural interior photography of a secluded, contemplative hidden gallery alcove tucked at the outer curve of a minimalist East Asian museum. Transitioning from pale travertine into quiet dark honed basalt slate and charcoal architectural concrete walls, the sunken recessed chamber is framed by a narrow threshold opening. A shallow dark mirror-like water channel wraps around the floor perimeter, illuminated only by understated low-level warm-amber recessed wall-wash light and a faint, poetic muted teal-green reflection shimmering softly across the water surface. Centered on a low dark honed stone monolithic plinth above the water sits an open brushed brass and dark smoked walnut vinyl turntable with a square record sleeve on a slender brass stand, softly lit by a single tight museum overhead pin-spot. Mysterious, hushed, gallery-grade elegance (not horror, not cyberpunk, not neon), deep velvety shadow detail, authentic wet stone specular reflections, 8k architectural photography, no people, no text, no fog-machine haze.
```

#### 中文对照说明
> 隐匿于环形美术馆外廓夹角的静谧隐藏展室室内建筑摄影。材质从浅洞石自然过渡为深青灰哑光玄武岩与炭灰清水混凝土，一道克制的建筑窄门框界定空间边界。地坪四周环绕浅黑色镜面水槽，仅靠极低照度暗槽暖琥珀微光洗墙，水面荡漾着一抹幽微诗意的青碧冷光倒影。中央深色石材展台立于水畔，顶部仅一束克制的博物馆针孔射灯轻柔照亮开放式黄铜胡桃木黑胶唱机。幽微、静谧、充满美术馆级神秘感（绝非恐怖片或赛博霓虹），无人物、无文字。

---

### 图 08 · 洞石基座 × 黄铜胡桃木高定黑胶展台近景设计图（Hero Plinth）
- **用途**：**给 Codex 建 12 座通用高精度 3D 黑胶展台与唱盘模型（`AlbumPlinth3D`）的工业设计蓝图**（必须四面开放、比例优雅、清晰展示可活动部件结构）
- **建议画幅**：`4:3`（或 `16:9`）

#### Nano Banana 3 英文直用 Prompt（推荐直接复制）
```text
Studio-quality architectural product photography, clean 3/4 isometric-friendly close-up of a bespoke minimalist museum vinyl listening plinth inside a pale travertine gallery. The base is a monolithic rectangular-to-chamfered pedestal carved from warm pale porous honed travertine stone (approx 1.1m tall), with crisp micro-beveled edges, a subtle recessed shadow-gap kickplate at the floor emitting a soft warm architectural floor glow, and a hairline inlaid brushed brass accent seam. Embedded seamlessly into the flat travertine top surface is an ultra-refined, open minimalist Hi-Fi vinyl turntable inspired by Dieter Rams (Braun) and Japanese master craft: a slim smoked walnut plinth frame, a precision machined brushed brass platter holding a glossy black 12-inch vinyl record with fine concentric micro-grooves catching silky radial highlights, and a slender satin-finished brass tonearm assembly with cylindrical counterweight and a tiny matte terracotta-red cartridge tip. Positioned beside the turntable on the open stone top is a delicate angled brushed brass easel rack supporting a thick cardboard square vinyl album jacket (blank muted linen texture for art replacement), with a second glossy black vinyl disc slightly sliding out from the right side of the sleeve. Completely open-air design with NO acrylic lid, NO glass display box, and NO tangled wires. Soft neutral museum daylight from above and left, crisp material textures (honed travertine pores, brushed brass grain, dark walnut wood grain, glossy vinyl micro-grooves), clean pale stone background softly out of focus, ultra-sharp industrial design reference render, no text, no brand logos, no watermarks.
```

#### 中文对照说明
> 博物馆定制极简黑胶聆听展台 3/4 视角工业设计特写摄影。底部为整块温润浅米白微孔哑光洞石切削雕塑底座（约 1.1 米高），具备精细微倒角、底部内凹悬浮灯槽微光以及极细拉丝黄铜嵌线。台面无缝内嵌一台融合 Dieter Rams 与日本匠人美学的开放式高定 Hi-Fi 黑胶唱盘：纤薄烟熏胡桃木边框、精密拉丝黄铜转盘、带清晰同心密纹丝绸高光的 12 寸黑胶唱片、带圆柱配重块与微小红陶色唱头点缀的纤细金属唱针臂。唱盘侧旁立着极简细黄铜支架，支撑一方具有实体纸板厚度的方形唱片封套（素净空白质感以便网页动态替换 22 张真实专辑封面），一张黑胶唱片从封套右侧微微探出。**完全开放无亚克力盖、无玻璃罩、无杂乱线材**。柔和中性顶侧自然光，材质肌理纤毫毕现，无文字、无品牌 Logo。

---

## 三、四境「外引自然 3D 精模」清单元数据（双轨制配套）

根据我们拍板的双轨制方案，后续交给 Codex 建模时，建筑与 12 座展台均由 Codex 用 Blender Python 精建；以下 **4 件高有机度自然主角** 建议单独采用免费 CC0 精模（如 Poly Haven / Quixel / Sketchfab CC0）或单物体 AI 图生 3D `.glb` 放入 `assets/props/`，交由 Codex 在 Blender 中摆位并共同参与 Cycles 烘焙投影：

| 槽位 | 对应展区 | 建议资产形态 | 面数预算（导入减面后） |
| :--- | :--- | :--- | :--- |
| `prop_spring_branch.glb` | 春·台东 | 1 块微苔溪石 + 1 枝疏朗早春山樱/玉兰孤枝 | `<= 6,000` tris |
| `prop_autumn_maple.glb` | 秋·北京 | 2 块枯山水景石 + 1 株盆景尺度疏朗红枫孤木 | `<= 8,000` tris |
| `prop_winter_pine.glb` | 冬·柏林 | 1 块深色凿石立碑 + 1 株极简造型黑松孤木 | `<= 8,000` tris |
| `prop_summer_acoustics` | 夏·伦敦 | 极细拉丝黄铜同心声学星环（纯几何，Codex 直接 `bpy` 精建即可） | `<= 2,000` tris |
