"""使用本机真实 Chrome HTML5 Canvas + Windows 系统真中文字体，离线生成 v7.0 展室高精美术贴图。

输出目录：scripts/blender/cache/v7_art/
- taitung_station_sign.png (2048x1024)：01《春·日光》台铁复古手绘「臺東 TAITUNG」双站牌
- taitung_trunk_stickers.png (1024x512)：01 复古行李箱展台正面旅行车票与邮戳贴纸
- berlin_sheet_music.png (1024x768)：04《冬 未了》柏林交响乐团微米黄双页总谱贴图
- self_titled_poster_wall.png (2048x1024)：05《苏打绿（同名）》台北青春排练室复古演出海报墙
- self_titled_crate_stickers.png (1024x512)：05 贴纸木箱展台正面演出票根与乐队贴纸
- soda_fridge_header.png (1024x256)：05 荧光绿苏打水玻璃门冰柜顶部灯箱牌
- campus_chalkboard.png (1024x512)：05 台北排练室墨绿粉笔手写歌单黑板
- cosmos_star_chart.png (2048x1024)：06《小宇宙》复古天文台古典铜版星图档案卷轴
- monet_full_moon.png (1024x1024)：07《无与伦比的美丽》莫奈油画感柔光白昼满月贴图
- opera_plaque_09.png (2048x768)：09《十年一刻》东方戏台深朱漆描金木匾
- opera_poster_09.png (1024x1536)：09 复古戏院演出水单海报
- gallery_paintings_10.png (2048x768)：10《你在烦恼什么》台北纯白艺术画廊三联画作
- arena_led_screen_11.png (2048x1024)：11《现场纪实》台北小巨蛋青绿巡演主屏幕画面
- arena_case_badge_11.png (1024x384)：11 演唱会控台飞行箱巡演铭牌贴纸
- pond_crt_screens_12.png (1024x1024)：12《池堂怪谈》复古 CRT 老电视 2x2 波普怪谈画面
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent.parent.parent
OUT_DIR = ROOT / 'scripts' / 'blender' / 'cache' / 'v7_art'
OUT_DIR.mkdir(parents=True, exist_ok=True)

HTML = r"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8" />
<style>
  html, body { margin: 0; padding: 0; background: transparent; }
  canvas { display: block; }
</style>
</head>
<body>
<canvas id="sign" width="2048" height="1024"></canvas>
<canvas id="stickers" width="1024" height="512"></canvas>
<canvas id="score" width="1024" height="768"></canvas>
<canvas id="posters05" width="2048" height="1024"></canvas>
<canvas id="crate05" width="1024" height="512"></canvas>
<canvas id="fridge05" width="1024" height="256"></canvas>
<canvas id="chalk05" width="1024" height="512"></canvas>
<canvas id="starchart06" width="2048" height="1024"></canvas>
<canvas id="moon07" width="1024" height="1024"></canvas>
<canvas id="plaque09" width="2048" height="768"></canvas>
<canvas id="poster09" width="1024" height="1536"></canvas>
<canvas id="gallery10" width="2048" height="768"></canvas>
<canvas id="arena11" width="2048" height="1024"></canvas>
<canvas id="case11" width="1024" height="384"></canvas>
<canvas id="crt12" width="1024" height="1024"></canvas>
<script>
function addPaperNoise(ctx, w, h, alpha) {
  const img = ctx.getImageData(0, 0, w, h);
  const d = img.data;
  let seed = 1337;
  for (let i = 0; i < d.length; i += 4) {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const n = ((seed >>> 24) / 255 - 0.5) * alpha;
    d[i] = Math.max(0, Math.min(255, d[i] + n));
    d[i + 1] = Math.max(0, Math.min(255, d[i + 1] + n));
    d[i + 2] = Math.max(0, Math.min(255, d[i + 2] + n));
  }
  ctx.putImageData(img, 0, 0);
}

// 1. 01《春·日光》台东复古铁道手绘木站牌 (2048x1024)
(function drawStationSign() {
  const c = document.getElementById('sign');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;

  // 温润复古奶油搪瓷底色 + 轻微四角日晒旧化暗晕
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#f5eedc');
  bg.addColorStop(0.62, '#efe5cd');
  bg.addColorStop(1, '#e6d8b9');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // 经典台铁深孔雀蓝外框与细内框
  const blue = '#1b3f6b';
  const blueSoft = '#2c5b8c';
  ctx.strokeStyle = blue;
  ctx.lineWidth = 34;
  ctx.strokeRect(26, 26, W - 52, H - 52);
  ctx.lineWidth = 8;
  ctx.strokeRect(64, 64, W - 128, H - 128);

  // 底部 34% 温柔水彩台东海岸山脉与春海日出插画带
  ctx.save();
  ctx.beginPath();
  ctx.rect(68, 635, W - 136, H - 703);
  ctx.clip();

  const sky = ctx.createLinearGradient(0, 635, 0, H - 68);
  sky.addColorStop(0, '#f6e8c8');
  sky.addColorStop(0.55, '#f2d9b2');
  sky.addColorStop(1, '#d8e3dc');
  ctx.fillStyle = sky;
  ctx.fillRect(68, 635, W - 136, H - 703);

  // 淡暖朝阳半升于山海间
  const sun = ctx.createRadialGradient(1024, 790, 20, 1024, 790, 175);
  sun.addColorStop(0, 'rgba(245, 176, 82, 0.92)');
  sun.addColorStop(0.45, 'rgba(244, 188, 108, 0.52)');
  sun.addColorStop(1, 'rgba(244, 188, 108, 0)');
  ctx.fillStyle = sun;
  ctx.beginPath();
  ctx.arc(1024, 790, 175, 0, Math.PI * 2);
  ctx.fill();

  // 远山层（青黛薄雾）
  ctx.fillStyle = '#7e9c92';
  ctx.beginPath();
  ctx.moveTo(68, H);
  for (let x = 68; x <= W - 68; x += 16) {
    const t = x / W;
    const y = 768 - 44 * Math.sin(t * Math.PI * 2.5 + 0.3) - 24 * Math.cos(t * Math.PI * 5.1);
    ctx.lineTo(x, y);
  }
  ctx.lineTo(W - 68, H);
  ctx.closePath();
  ctx.fill();

  // 近山纵谷绿丘
  ctx.fillStyle = '#537a5b';
  ctx.beginPath();
  ctx.moveTo(68, H);
  for (let x = 68; x <= W - 68; x += 16) {
    const t = x / W;
    const y = 835 - 32 * Math.sin(t * Math.PI * 3.1 - 0.7) - 14 * Math.sin(t * Math.PI * 7.2);
    ctx.lineTo(x, y);
  }
  ctx.lineTo(W - 68, H);
  ctx.closePath();
  ctx.fill();

  // 太平洋柔波
  ctx.fillStyle = '#3c6e8c';
  ctx.beginPath();
  ctx.moveTo(68, H);
  for (let x = 68; x <= W - 68; x += 14) {
    const y = 895 + 7 * Math.sin(x * 0.025);
    ctx.lineTo(x, y);
  }
  ctx.lineTo(W - 68, H);
  ctx.closePath();
  ctx.fill();

  // 几朵细腻春樱点缀左右山角
  const blossoms = [[190, 740, 22], [250, 705, 16], [1850, 735, 22], [1790, 698, 16]];
  for (const [bx, by, br] of blossoms) {
    ctx.fillStyle = '#e89ba8';
    for (let k = 0; k < 5; k++) {
      const a = (k * Math.PI * 2) / 5;
      ctx.beginPath();
      ctx.arc(bx + Math.cos(a) * br * 0.62, by + Math.sin(a) * br * 0.62, br * 0.48, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = '#f6d170';
    ctx.beginPath();
    ctx.arc(bx, by, br * 0.28, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();

  // 横向经典台铁复古深蓝分界线
  ctx.fillStyle = blue;
  ctx.fillRect(68, 626, W - 136, 12);

  // 顶部台东慢车小标眉
  ctx.fillStyle = blueSoft;
  ctx.font = '600 44px "Microsoft JhengHei", "SimSun", serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('臺灣鐵路  ·  各站停靠  ·  日光慢車', W / 2, 136);

  // 中央主站名：「臺 東」 + 英文 TAITUNG
  ctx.fillStyle = '#153257';
  ctx.font = '700 228px "KaiTi", "DFKai-SB", "PMingLiU", "SimSun", serif';
  ctx.fillText('臺   東', W / 2, 338);

  ctx.fillStyle = '#254a73';
  ctx.font = '700 66px "Georgia", "Times New Roman", serif';
  ctx.fillText('T  A  I  T  U  N  G', W / 2, 515);

  // 左右邻站指标（经典台铁左右箭头排版）
  ctx.fillStyle = blue;
  // 左箭头 + 鹿野
  ctx.beginPath();
  ctx.moveTo(148, 395);
  ctx.lineTo(222, 348);
  ctx.lineTo(222, 376);
  ctx.lineTo(318, 376);
  ctx.lineTo(318, 414);
  ctx.lineTo(222, 414);
  ctx.lineTo(222, 442);
  ctx.closePath();
  ctx.fill();
  ctx.textAlign = 'left';
  ctx.font = '700 72px "Microsoft JhengHei", "SimSun", serif';
  ctx.fillText('鹿 野', 345, 382);
  ctx.font = '600 34px "Georgia", serif';
  ctx.fillStyle = '#486581';
  ctx.fillText('Luye', 348, 438);

  // 右箭头 + 知本
  ctx.fillStyle = blue;
  ctx.beginPath();
  ctx.moveTo(W - 148, 395);
  ctx.lineTo(W - 222, 348);
  ctx.lineTo(W - 222, 376);
  ctx.lineTo(W - 318, 376);
  ctx.lineTo(W - 318, 414);
  ctx.lineTo(W - 222, 414);
  ctx.lineTo(W - 222, 442);
  ctx.closePath();
  ctx.fill();
  ctx.textAlign = 'right';
  ctx.font = '700 72px "Microsoft JhengHei", "SimSun", serif';
  ctx.fillText('知 本', W - 345, 382);
  ctx.font = '600 34px "Georgia", serif';
  ctx.fillStyle = '#486581';
  ctx.fillText('Zhiben', W - 348, 438);

  // 轻微老搪瓷边角风化暗晕与颗粒
  const vig = ctx.createRadialGradient(W / 2, H / 2, W * 0.25, W / 2, H / 2, W * 0.65);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(1, 'rgba(66,46,24,0.16)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);
  addPaperNoise(ctx, W, H, 11);
})();

// 2. 01 复古行李箱展台正面车票与邮戳贴纸图集 (1024x512, 3张拼图)
(function drawTrunkStickers() {
  const c = document.getElementById('stickers');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  ctx.fillStyle = '#8b5e34';
  ctx.fillRect(0, 0, W, H);

  // 左：复古台东普通快车车票 (0..340)
  ctx.save();
  ctx.fillStyle = '#efe3c6';
  ctx.fillRect(14, 24, 312, 464);
  ctx.strokeStyle = '#1b3f6b';
  ctx.lineWidth = 10;
  ctx.strokeRect(28, 38, 284, 436);
  ctx.fillStyle = '#1b3f6b';
  ctx.fillRect(28, 38, 284, 78);
  ctx.fillStyle = '#f7efe0';
  ctx.textAlign = 'center';
  ctx.font = '700 36px "Microsoft JhengHei", serif';
  ctx.fillText('臺東慢車票', 170, 88);
  ctx.fillStyle = '#1e3550';
  ctx.font = '700 58px "KaiTi", "SimSun", serif';
  ctx.fillText('春·日光', 170, 210);
  ctx.fillStyle = '#b4483a';
  ctx.font = '700 34px "Georgia", serif';
  ctx.fillText('NO. 01 · TAITUNG', 170, 290);
  ctx.strokeStyle = '#b4483a';
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(60, 336);
  ctx.lineTo(280, 336);
  ctx.stroke();
  ctx.fillStyle = '#4a5568';
  ctx.font = '600 28px "Microsoft JhengHei", serif';
  ctx.fillText('各站停靠 · 普快', 170, 405);
  ctx.restore();

  // 中：绿色复古行李航空/铁路签条 (342..682)
  ctx.save();
  ctx.fillStyle = '#2d5740';
  ctx.fillRect(356, 24, 312, 464);
  ctx.strokeStyle = '#e8d7a6';
  ctx.lineWidth = 8;
  ctx.strokeRect(374, 42, 276, 428);
  ctx.fillStyle = '#f4e8c4';
  ctx.textAlign = 'center';
  ctx.font = '700 44px "Georgia", serif';
  ctx.fillText('SPRING', 512, 130);
  ctx.font = '700 38px "Georgia", serif';
  ctx.fillText('DAYLIGHT', 512, 185);
  // 太阳圆徽
  ctx.fillStyle = '#e8a846';
  ctx.beginPath();
  ctx.arc(512, 295, 58, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#2d5740';
  ctx.font = '700 42px "KaiTi", serif';
  ctx.fillText('臺東', 512, 310);
  ctx.fillStyle = '#e8d7a6';
  ctx.font = '600 28px "Georgia", serif';
  ctx.fillText('EAST COAST LINE', 512, 415);
  ctx.restore();

  // 右：暖珊瑚红复古圆邮戳贴纸 (684..1024)
  ctx.save();
  ctx.fillStyle = '#f3e6cc';
  ctx.fillRect(698, 24, 312, 464);
  ctx.strokeStyle = '#b94338';
  ctx.lineWidth = 10;
  ctx.beginPath();
  ctx.arc(854, 256, 128, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.arc(854, 256, 108, 0, Math.PI * 2);
  ctx.stroke();
  ctx.fillStyle = '#b94338';
  ctx.textAlign = 'center';
  ctx.font = '700 46px "KaiTi", serif';
  ctx.fillText('臺東驛', 854, 232);
  ctx.font = '700 32px "Georgia", serif';
  ctx.fillText('2009 · 05', 854, 286);
  ctx.font = '600 24px "Georgia", serif';
  ctx.fillText('SODAGREEN', 854, 330);
  ctx.restore();

  addPaperNoise(ctx, W, H, 14);
})();

// 3. 04《冬 未了》柏林交响乐团微米黄双页总谱贴图 (1024x768)
(function drawSheetMusic() {
  const c = document.getElementById('score');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;

  // 温暖微旧象牙羊皮乐谱纸（绝不刺眼死白！）
  const bg = ctx.createLinearGradient(0, 0, W, 0);
  bg.addColorStop(0, '#dfd4ba');
  bg.addColorStop(0.47, '#eae1cb');
  bg.addColorStop(0.50, '#bfb297');
  bg.addColorStop(0.53, '#eae1cb');
  bg.addColorStop(1, '#ddd1b6');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // 左右两页排布 6 组真实五线谱、小节竖线与错落音符符杠
  let seed = 4201;
  const rand = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return (seed >>> 0) / 4294967296;
  };
  for (const pageX of [52, 558]) {
    const pw = 414;
    // 页眉标题
    ctx.fillStyle = '#2d261f';
    ctx.textAlign = 'center';
    ctx.font = 'italic 700 24px "Georgia", serif';
    ctx.fillText(pageX < 300 ? 'WINTER ENDLESS' : 'BERLIN SYMPHONY', pageX + pw / 2, 58);
    for (let s = 0; s < 6; s++) {
      const sy = 104 + s * 106;
      ctx.strokeStyle = 'rgba(48, 40, 32, 0.72)';
      ctx.lineWidth = 1.6;
      for (let l = 0; l < 5; l++) {
        ctx.beginPath();
        ctx.moveTo(pageX, sy + l * 10);
        ctx.lineTo(pageX + pw, sy + l * 10);
        ctx.stroke();
      }
      // 小节线
      for (let b = 0; b <= 4; b++) {
        const bx = pageX + (b / 4) * pw;
        ctx.beginPath();
        ctx.moveTo(bx, sy);
        ctx.lineTo(bx, sy + 40);
        ctx.stroke();
      }
      // 精致音符与符尾
      ctx.fillStyle = '#241e18';
      for (let n = 0; n < 14; n++) {
        const nx = pageX + 26 + n * 28 + (rand() - 0.5) * 6;
        const ny = sy + Math.floor(rand() * 9) * 5;
        ctx.beginPath();
        ctx.ellipse(nx, ny, 5.2, 3.8, -0.35, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#241e18';
        ctx.lineWidth = 1.8;
        ctx.beginPath();
        ctx.moveTo(nx + 4.5, ny);
        ctx.lineTo(nx + 4.5, ny - 26);
        ctx.stroke();
        if (n % 2 === 1) {
          ctx.lineWidth = 3.2;
          ctx.beginPath();
          ctx.moveTo(nx - 23.5, ny - 24);
          ctx.lineTo(nx + 4.5, ny - 26);
          ctx.stroke();
        }
      }
    }
  }
  addPaperNoise(ctx, W, H, 9);
})();

// 4. 05《苏打绿（同名）》台北校园社团复古演出海报拼接墙 (2048x1024)
(function drawPosters05() {
  const c = document.getElementById('posters05');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  // 温暖复古软木/灰白墙底
  ctx.fillStyle = '#ddd3be';
  ctx.fillRect(0, 0, W, H);

  function drawTape(x, y, w, h, rot) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(rot);
    ctx.fillStyle = 'rgba(245, 236, 200, 0.72)';
    ctx.fillRect(-w / 2, -h / 2, w, h);
    ctx.restore();
  }

  // 海报 1（左）：2005 台北首发 Live
  ctx.save();
  ctx.translate(360, 510);
  ctx.rotate(-0.025);
  ctx.fillStyle = '#1b5c42';
  ctx.fillRect(-280, -420, 560, 840);
  ctx.strokeStyle = '#f2e8cc';
  ctx.lineWidth = 14;
  ctx.strokeRect(-252, -392, 504, 784);
  // 气泡圆点
  for (const [bx, by, br] of [[-130, -180, 48], [140, -110, 62], [-90, 90, 36], [115, 165, 52], [0, -250, 26]]) {
    ctx.fillStyle = 'rgba(138, 232, 168, 0.25)';
    ctx.beginPath();
    ctx.arc(bx, by, br, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = '#f6eed7';
  ctx.textAlign = 'center';
  ctx.font = '700 34px "Georgia", serif';
  ctx.fillText('TAIPEI INDIE LIVE · 2005', 0, -310);
  ctx.font = '700 116px "KaiTi", "Microsoft JhengHei", serif';
  ctx.fillStyle = '#b4f8c8';
  ctx.fillText('蘇打綠', 0, -90);
  ctx.font = '700 54px "Georgia", serif';
  ctx.fillStyle = '#f6eed7';
  ctx.fillText('SODAGREEN', 0, 12);
  ctx.fillStyle = '#f2b84b';
  ctx.fillRect(-190, 68, 380, 8);
  ctx.font = '600 44px "Microsoft JhengHei", serif';
  ctx.fillStyle = '#f6eed7';
  ctx.fillText('同名專輯  校園巡迴首演', 0, 165);
  ctx.font = '600 34px "Georgia", serif';
  ctx.fillStyle = '#cbead6';
  ctx.fillText('THE WALL · TAIPEI · 09.03', 0, 270);
  ctx.restore();
  drawTape(170, 110, 110, 32, -0.45);
  drawTape(540, 100, 110, 32, 0.42);

  // 海报 2（中）：海洋音乐祭 · 飞鱼
  ctx.save();
  ctx.translate(1024, 515);
  ctx.rotate(0.015);
  ctx.fillStyle = '#f4ead2';
  ctx.fillRect(-300, -430, 600, 860);
  ctx.fillStyle = '#24748c';
  ctx.fillRect(-272, -402, 544, 460);
  // 太阳与海波
  ctx.fillStyle = '#f2a444';
  ctx.beginPath();
  ctx.arc(0, -190, 115, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#144c63';
  ctx.beginPath();
  ctx.moveTo(-272, 58);
  for (let x = -272; x <= 272; x += 24) {
    ctx.lineTo(x, -40 + 18 * Math.sin(x * 0.032));
  }
  ctx.lineTo(272, 58);
  ctx.closePath();
  ctx.fill();
  ctx.textAlign = 'center';
  ctx.fillStyle = '#183c4d';
  ctx.font = '700 108px "KaiTi", "SimSun", serif';
  ctx.fillText('飛  魚', 0, 185);
  ctx.font = '700 42px "Microsoft JhengHei", serif';
  ctx.fillStyle = '#24748c';
  ctx.fillText('貢寮海洋音樂祭 · 盛夏青春', 0, 280);
  ctx.font = '600 32px "Georgia", serif';
  ctx.fillStyle = '#5a6b73';
  ctx.fillText('FLYING FISH · SUMMER SOUND', 0, 350);
  ctx.restore();
  drawTape(1024, 88, 130, 34, 0.03);

  // 海报 3（右）：政大金旋奖 · 窥 / 频率
  ctx.save();
  ctx.translate(1688, 510);
  ctx.rotate(-0.02);
  ctx.fillStyle = '#e86f38';
  ctx.fillRect(-276, -420, 552, 840);
  ctx.fillStyle = '#1f2622';
  ctx.fillRect(-248, -392, 496, 784);
  ctx.strokeStyle = '#6ce09a';
  ctx.lineWidth = 8;
  ctx.strokeRect(-220, -364, 440, 728);
  ctx.textAlign = 'center';
  ctx.fillStyle = '#f5d27a';
  ctx.font = '700 40px "Microsoft JhengHei", serif';
  ctx.fillText('政大金旋獎 · 樂團社團聯展', 0, -270);
  ctx.fillStyle = '#6ce09a';
  ctx.font = '700 112px "Microsoft JhengHei", serif';
  ctx.fillText('頻  率', 0, -60);
  ctx.fillStyle = '#f2ede0';
  ctx.font = '600 28px "Georgia", serif';
  ctx.fillText('FREQUENCY · PEEK · OH OH', 0, 55);
  // 复古声波折线
  ctx.strokeStyle = '#e86f38';
  ctx.lineWidth = 7;
  ctx.beginPath();
  for (let x = -180; x <= 180; x += 12) {
    const y = 175 + Math.sin(x * 0.09) * 44 * Math.cos(x * 0.015);
    if (x === -180) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.stroke();
  ctx.fillStyle = '#c8d6cc';
  ctx.font = '600 32px "Microsoft JhengHei", serif';
  ctx.fillText('週五晚間 19:30 · 社辦排練室', 0, 305);
  ctx.restore();
  drawTape(1510, 105, 110, 32, -0.35);
  drawTape(1865, 110, 110, 32, 0.38);

  addPaperNoise(ctx, W, H, 14);
})();

// 5. 05 贴纸木箱展台正面贴纸图集 (1024x512)
(function drawCrateStickers05() {
  const c = document.getElementById('crate05');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  ctx.fillStyle = '#8b6238';
  ctx.fillRect(0, 0, W, H);

  // 左：荧光绿苏打瓶盖圆贴
  ctx.save();
  ctx.fillStyle = '#1b6b46';
  ctx.fillRect(16, 24, 308, 464);
  ctx.strokeStyle = '#9cf5b8';
  ctx.lineWidth = 12;
  ctx.beginPath();
  ctx.arc(170, 256, 126, 0, Math.PI * 2);
  ctx.stroke();
  ctx.fillStyle = '#9cf5b8';
  ctx.textAlign = 'center';
  ctx.font = '700 58px "KaiTi", serif';
  ctx.fillText('蘇打綠', 170, 244);
  ctx.font = '700 30px "Georgia", serif';
  ctx.fillText('EST. 2001 · TAIPEI', 170, 304);
  ctx.restore();

  // 中：Live House 入场票根
  ctx.save();
  ctx.fillStyle = '#f5e8c8';
  ctx.fillRect(356, 24, 312, 464);
  ctx.fillStyle = '#d95b38';
  ctx.fillRect(374, 42, 276, 92);
  ctx.fillStyle = '#fff9ec';
  ctx.textAlign = 'center';
  ctx.font = '700 40px "Georgia", serif';
  ctx.fillText('LIVE PASS', 512, 102);
  ctx.fillStyle = '#1e2c26';
  ctx.font = '700 56px "Microsoft JhengHei", serif';
  ctx.fillText('飛魚之夜', 512, 232);
  ctx.font = '600 32px "Georgia", serif';
  ctx.fillStyle = '#2d6a4f';
  ctx.fillText('NO. 05 · 2005.09', 512, 316);
  ctx.font = '600 28px "Microsoft JhengHei", serif';
  ctx.fillStyle = '#555';
  ctx.fillText('台北 · 青春排練室', 512, 404);
  ctx.restore();

  // 右：独立乐团黄色闪电标贴
  ctx.save();
  ctx.fillStyle = '#24302c';
  ctx.fillRect(698, 24, 310, 464);
  ctx.strokeStyle = '#f2c14e';
  ctx.lineWidth = 10;
  ctx.strokeRect(716, 42, 274, 428);
  ctx.fillStyle = '#f2c14e';
  ctx.textAlign = 'center';
  ctx.font = '700 48px "Georgia", serif';
  ctx.fillText('SODA', 853, 185);
  ctx.fillText('GREEN', 853, 250);
  ctx.fillStyle = '#7bf1a8';
  ctx.font = '700 34px "Microsoft JhengHei", serif';
  ctx.fillText('頻率 · 窺 · 空氣', 853, 345);
  ctx.restore();

  addPaperNoise(ctx, W, H, 13);
})();

// 6. 05 荧光绿苏打水玻璃门冰柜灯箱头 (1024x256)
(function drawFridgeHeader05() {
  const c = document.getElementById('fridge05');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  const g = ctx.createLinearGradient(0, 0, W, H);
  g.addColorStop(0, '#0f5e3e');
  g.addColorStop(0.5, '#1d8a58');
  g.addColorStop(1, '#0e5236');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = '#c8ffe0';
  ctx.lineWidth = 10;
  ctx.strokeRect(16, 16, W - 32, H - 32);
  ctx.fillStyle = '#eafff2';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '700 84px "Georgia", serif';
  ctx.fillText('SODA GREEN', W / 2, 102);
  ctx.fillStyle = '#a8ffd0';
  ctx.font = '700 42px "Microsoft JhengHei", serif';
  ctx.fillText('蘇 打 綠 冰 涼 汽 水  ·  TAIPEI 2005', W / 2, 192);
})();

// 6b. 05 台北排练室墨绿粉笔手写歌单黑板 (1024x512)
(function drawChalkboard05() {
  const c = document.getElementById('chalk05');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  ctx.fillStyle = '#182b22';
  ctx.fillRect(0, 0, W, H);
  // 柔和粉笔擦拭云雾痕
  for (let i = 0; i < 18; i++) {
    const gx = 90 + (i * 57) % (W - 180);
    const gy = 80 + (i * 89) % (H - 160);
    const rad = 75 + (i % 4) * 35;
    const g = ctx.createRadialGradient(gx, gy, 5, gx, gy, rad);
    g.addColorStop(0, 'rgba(235, 240, 232, 0.055)');
    g.addColorStop(1, 'rgba(235, 240, 232, 0)');
    ctx.fillStyle = g;
    ctx.fillRect(gx - rad, gy - rad, rad * 2, rad * 2);
  }
  ctx.strokeStyle = 'rgba(240, 242, 232, 0.55)';
  ctx.lineWidth = 3;
  ctx.strokeRect(26, 26, W - 52, H - 52);
  ctx.fillStyle = 'rgba(244, 246, 236, 0.85)';
  ctx.font = '700 38px "KaiTi", "Microsoft JhengHei", serif';
  ctx.fillText('★ 2005 排練歌單 SETLIST', 64, 92);
  ctx.fillStyle = 'rgba(244, 246, 236, 0.72)';
  ctx.font = '600 30px "KaiTi", "Microsoft JhengHei", serif';
  const songs = ['01. 後悔莫及  (G - D - Em - C)', '02. 飛魚  (C - G - Am - F)', '03. 頻率  (BPM 128 · 吉他清音)', '04. 窺  (Demo 1999)', '05. 空氣中的視聽與幻覺'];
  songs.forEach((s, idx) => ctx.fillText(s, 72, 162 + idx * 62));
  // 右侧粉笔小音符与和弦图
  ctx.fillStyle = 'rgba(182, 240, 198, 0.78)';
  ctx.font = '700 34px "Georgia", serif';
  ctx.fillText('CHORDS: C · G · Am · F', 610, 165);
  ctx.strokeStyle = 'rgba(244, 230, 170, 0.65)';
  ctx.lineWidth = 3;
  for (let l = 0; l < 5; l++) {
    ctx.beginPath();
    ctx.moveTo(610, 235 + l * 18);
    ctx.lineTo(945, 235 + l * 18);
    ctx.stroke();
  }
  ctx.fillStyle = 'rgba(244, 230, 170, 0.78)';
  ctx.font = 'italic 600 30px "Georgia", serif';
  ctx.fillText('Sodagreen Studio · Taipei', 615, 395);
  addPaperNoise(ctx, W, H, 12);
})();

// 7. 06《小宇宙》复古天文台古典铜版星图档案卷轴 (2048x1024)
(function drawStarChart06() {
  const c = document.getElementById('starchart06');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  // 深藏青靛蓝羊皮星图底色
  const bg = ctx.createRadialGradient(W / 2, H / 2, 80, W / 2, H / 2, W * 0.62);
  bg.addColorStop(0, '#132645');
  bg.addColorStop(0.65, '#0c1a33');
  bg.addColorStop(1, '#071021');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // 古典鎏金双边框
  ctx.strokeStyle = '#d4af5e';
  ctx.lineWidth = 14;
  ctx.strokeRect(28, 28, W - 56, H - 56);
  ctx.lineWidth = 4;
  ctx.strokeRect(52, 52, W - 104, H - 104);

  // 左右南北半球双星盘
  const centers = [[560, 528], [1488, 528]];
  const R = 365;
  for (const [cx, cy] of centers) {
    for (const r of [R, R * 0.86, R * 0.62, R * 0.36]) {
      ctx.strokeStyle = r === R ? '#e2c275' : 'rgba(212, 175, 94, 0.42)';
      ctx.lineWidth = r === R ? 5 : 2;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.stroke();
    }
    // 12 宫放射经线
    for (let k = 0; k < 12; k++) {
      const a = (k * Math.PI * 2) / 12;
      ctx.strokeStyle = 'rgba(212, 175, 94, 0.34)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R);
      ctx.stroke();
    }
    // 倾斜黄道椭圆
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(0.32);
    ctx.strokeStyle = '#f2d388';
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.ellipse(0, 0, R * 0.82, R * 0.56, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  // 随机古典星点与星座金连线
  let seed = 606;
  const rand = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return (seed >>> 0) / 4294967296;
  };
  for (const [cx, cy] of centers) {
    const stars = [];
    for (let i = 0; i < 65; i++) {
      const a = rand() * Math.PI * 2;
      const rr = Math.sqrt(rand()) * (R * 0.82);
      const sx = cx + Math.cos(a) * rr;
      const sy = cy + Math.sin(a) * rr;
      stars.push([sx, sy]);
      ctx.fillStyle = rand() > 0.3 ? '#fff3cc' : '#a8d4ff';
      ctx.beginPath();
      ctx.arc(sx, sy, 2.2 + rand() * 3.8, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.strokeStyle = 'rgba(242, 211, 136, 0.55)';
    ctx.lineWidth = 1.8;
    for (let i = 0; i < 24; i++) {
      const a = stars[i];
      const b = stars[(i + 1) % stars.length];
      if (Math.hypot(a[0] - b[0], a[1] - b[1]) < 150) {
        ctx.beginPath();
        ctx.moveTo(a[0], a[1]);
        ctx.lineTo(b[0], b[1]);
        ctx.stroke();
      }
    }
  }

  // 顶部古典双语标题
  ctx.fillStyle = '#f0d284';
  ctx.textAlign = 'center';
  ctx.font = '700 54px "KaiTi", "SimSun", serif';
  ctx.fillText('小 宇 宙 天 文 星 圖 檔 案', W / 2, 118);
  ctx.font = '600 28px "Georgia", serif';
  ctx.fillStyle = '#c8b07a';
  ctx.fillText('ATLAS COELESTIS · LITTLE UNIVERSE · MCMXCVI – MMVI', W / 2, 946);
  addPaperNoise(ctx, W, H, 10);
})();

// 8. 07《无与伦比的美丽》莫奈油画感柔光白昼满月贴图 (1024x1024)
(function drawMonetMoon07() {
  const c = document.getElementById('moon07');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  // 温暖奶金象牙白油画月面底色
  const g = ctx.createRadialGradient(W * 0.45, H * 0.45, 40, W * 0.5, H * 0.5, W * 0.55);
  g.addColorStop(0, '#fffcf2');
  g.addColorStop(0.65, '#f6eedc');
  g.addColorStop(1, '#e8ddc6');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  // 柔和印象派月海笔触暗晕（极克制、温柔梦幻）
  let seed = 707;
  const rand = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return (seed >>> 0) / 4294967296; };
  for (let i = 0; i < 42; i++) {
    const mx = rand() * W;
    const my = rand() * H;
    const mr = 45 + rand() * 110;
    const mg = ctx.createRadialGradient(mx, my, 4, mx, my, mr);
    mg.addColorStop(0, 'rgba(186, 174, 152, 0.14)');
    mg.addColorStop(1, 'rgba(186, 174, 152, 0)');
    ctx.fillStyle = mg;
    ctx.beginPath();
    ctx.arc(mx, my, mr, 0, Math.PI * 2);
    ctx.fill();
  }
  addPaperNoise(ctx, W, H, 8);
})();

// 9. 09《十年一刻》东方戏台深朱漆描金木匾 (2048x768)
(function drawOperaPlaque09() {
  const c = document.getElementById('plaque09');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  // 深沉温润朱漆大红底色（四角略微沉暗）
  const bg = ctx.createRadialGradient(W * 0.5, H * 0.48, 80, W * 0.5, H * 0.5, W * 0.62);
  bg.addColorStop(0, '#6a1216');
  bg.addColorStop(0.65, '#4c0b0e');
  bg.addColorStop(1, '#2b0507');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);
  // 细木纹横丝
  ctx.strokeStyle = 'rgba(255, 198, 120, 0.035)';
  ctx.lineWidth = 2;
  for (let y = 18; y < H; y += 9) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(W, y + Math.sin(y * 0.04) * 4);
    ctx.stroke();
  }
  // 描金双框与古典角纹
  ctx.strokeStyle = '#e6be6a';
  ctx.lineWidth = 18;
  ctx.strokeRect(42, 42, W - 84, H - 84);
  ctx.strokeStyle = '#c89742';
  ctx.lineWidth = 6;
  ctx.strokeRect(76, 76, W - 152, H - 152);
  // 四角古典云雷回纹装饰
  for (const [cx, cy, sx, sy] of [[76, 76, 1, 1], [W - 76, 76, -1, 1], [76, H - 76, 1, -1], [W - 76, H - 76, -1, -1]]) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(sx, sy);
    ctx.strokeStyle = '#e8c474';
    ctx.lineWidth = 7;
    ctx.beginPath();
    ctx.moveTo(0, 82); ctx.lineTo(52, 82); ctx.lineTo(52, 30); ctx.lineTo(24, 30); ctx.lineTo(24, 54);
    ctx.moveTo(82, 0); ctx.lineTo(82, 52); ctx.lineTo(30, 52);
    ctx.stroke();
    ctx.restore();
  }
  // 中央鎏金大字「十年一刻」（左右充足留白 > 18%）
  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const goldGrad = ctx.createLinearGradient(0, H * 0.25, 0, H * 0.78);
  goldGrad.addColorStop(0, '#fff0ba');
  goldGrad.addColorStop(0.45, '#e8be62');
  goldGrad.addColorStop(1, '#b8832a');
  ctx.shadowColor = 'rgba(0, 0, 0, 0.72)';
  ctx.shadowBlur = 18;
  ctx.shadowOffsetY = 8;
  ctx.fillStyle = goldGrad;
  ctx.font = 'bold 268px "STKaiti", "KaiTi", "DFKai-SB", "BiauKai", serif';
  ctx.fillText('十 年 一 刻', W * 0.5, H * 0.49);
  ctx.restore();
  // 底部淡金细英文副标
  ctx.fillStyle = 'rgba(236, 198, 122, 0.84)';
  ctx.textAlign = 'center';
  ctx.font = '600 32px Georgia, "Times New Roman", serif';
  ctx.fillText('O N C E   I N   A   L I F E T I M E   ·   S O D A G R E E N', W * 0.5, H * 0.80);
  // 右侧竖排题款
  ctx.fillStyle = 'rgba(236, 198, 122, 0.78)';
  ctx.font = '500 34px "STKaiti", "KaiTi", serif';
  const colRight = ['蘇', '打', '綠', '二', '〇', '一', '〇'];
  colRight.forEach((ch, idx) => ctx.fillText(ch, W - 165, 190 + idx * 54));
  // 左侧朱砂小印章
  ctx.fillStyle = '#b92622';
  ctx.fillRect(138, 430, 64, 126);
  ctx.strokeStyle = '#f2d38a';
  ctx.lineWidth = 4;
  ctx.strokeRect(142, 434, 56, 118);
  ctx.fillStyle = '#fae7b6';
  ctx.font = 'bold 34px "STKaiti", "KaiTi", serif';
  ctx.fillText('一', 170, 475);
  ctx.fillText('刻', 170, 526);
  addPaperNoise(ctx, W, H, 10);
})();

// 10. 09《十年一刻》复古戏院演出水单海报 (1024x1536)
(function drawOperaPoster09() {
  const c = document.getElementById('poster09');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#f3e5c8');
  bg.addColorStop(1, '#e4cfab');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);
  // 暗红复古边框
  ctx.strokeStyle = '#7c191b';
  ctx.lineWidth = 22;
  ctx.strokeRect(48, 48, W - 96, H - 96);
  ctx.strokeStyle = '#b88635';
  ctx.lineWidth = 5;
  ctx.strokeRect(78, 78, W - 156, H - 156);
  // 顶部幕布色块
  ctx.fillStyle = '#6f1417';
  ctx.fillRect(108, 118, W - 216, 190);
  ctx.fillStyle = '#f6df9e';
  ctx.textAlign = 'center';
  ctx.font = 'bold 92px "STKaiti", "KaiTi", serif';
  ctx.fillText('十 年 一 刻', W * 0.5, 224);
  ctx.font = '500 28px Georgia, serif';
  ctx.fillText('SODAGREEN · THEATRE EDITION', W * 0.5, 278);
  // 中央戏台圆窗光晕插画
  ctx.save();
  ctx.beginPath();
  ctx.arc(W * 0.5, 620, 235, 0, Math.PI * 2);
  const cg = ctx.createRadialGradient(W * 0.5, 590, 20, W * 0.5, 620, 235);
  cg.addColorStop(0, '#f4c56e');
  cg.addColorStop(0.55, '#b83c2a');
  cg.addColorStop(1, '#4c0e11');
  ctx.fillStyle = cg;
  ctx.fill();
  ctx.lineWidth = 8;
  ctx.strokeStyle = '#c89844';
  ctx.stroke();
  // 古典齿轮剪影
  ctx.translate(W * 0.5, 620);
  ctx.strokeStyle = 'rgba(255, 236, 185, 0.72)';
  ctx.lineWidth = 10;
  ctx.beginPath(); ctx.arc(0, 0, 128, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, 0, 62, 0, Math.PI * 2); ctx.stroke();
  for (let i = 0; i < 12; i++) {
    const a = i * Math.PI / 6;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * 62, Math.sin(a) * 62);
    ctx.lineTo(Math.cos(a) * 155, Math.sin(a) * 155);
    ctx.stroke();
  }
  ctx.restore();
  // 下半戏目表
  ctx.fillStyle = '#5c1416';
  ctx.font = 'bold 44px "STKaiti", "KaiTi", serif';
  ctx.fillText('— 臺 北 劇 場 精 選 曲 目 —', W * 0.5, 950);
  ctx.fillStyle = '#3b241a';
  ctx.font = '500 38px "STKaiti", "KaiTi", serif';
  const tracks = ['壹 · 蟬想   貳 · 飛魚', '參 · 日光   肆 · 十年一刻', '伍 · 笑鬧人間   陸 · 追追追'];
  tracks.forEach((t, i) => ctx.fillText(t, W * 0.5, 1045 + i * 74));
  ctx.fillStyle = '#8b2420';
  ctx.font = '600 30px "Microsoft YaHei", sans-serif';
  ctx.fillText('可能耗盡一生  只為那一刻的綻放', W * 0.5, 1345);
  addPaperNoise(ctx, W, H, 12);
})();

// 11. 10《你在烦恼什么》台北纯白艺术画廊三联治愈画作 (2048x768)
(function drawGalleryPaintings10() {
  const c = document.getElementById('gallery10');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  ctx.fillStyle = '#f6f3ec';
  ctx.fillRect(0, 0, W, H);
  const panels = [
    { x: 0, w: 678 },
    { x: 685, w: 678 },
    { x: 1370, w: 678 },
  ];
  // 左幅：雨后台北天晴与彩色漂浮气球水彩
  {
    const { x, w } = panels[0];
    const sky = ctx.createLinearGradient(x, 0, x, H);
    sky.addColorStop(0, '#c8e4f0');
    sky.addColorStop(0.65, '#eef5f4');
    sky.addColorStop(1, '#f7eee0');
    ctx.fillStyle = sky;
    ctx.fillRect(x, 0, w, H);
    // 柔和远山与台北檐影
    ctx.fillStyle = 'rgba(136, 174, 168, 0.35)';
    ctx.beginPath();
    ctx.moveTo(x, H); ctx.lineTo(x, H * 0.72);
    ctx.quadraticCurveTo(x + w * 0.35, H * 0.58, x + w * 0.72, H * 0.70);
    ctx.lineTo(x + w, H * 0.64); ctx.lineTo(x + w, H); ctx.closePath(); ctx.fill();
    // 漂浮马卡龙气球
    const balloons = [
      [x + 190, 290, 62, '#f29e91'],
      [x + 340, 215, 74, '#88ccb4'],
      [x + 485, 310, 56, '#f6d17a'],
      [x + 280, 395, 48, '#9ec5e8'],
    ];
    balloons.forEach(([bx, by, r, col]) => {
      ctx.strokeStyle = 'rgba(110, 118, 120, 0.55)';
      ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.moveTo(bx, by + r); ctx.quadraticCurveTo(bx + 18, by + r + 95, bx - 6, by + r + 190); ctx.stroke();
      const bg = ctx.createRadialGradient(bx - r * 0.3, by - r * 0.3, r * 0.1, bx, by, r);
      bg.addColorStop(0, '#ffffff');
      bg.addColorStop(0.28, col);
      bg.addColorStop(1, col);
      ctx.fillStyle = bg;
      ctx.beginPath(); ctx.ellipse(bx, by, r * 0.9, r * 1.06, 0, 0, Math.PI * 2); ctx.fill();
    });
    ctx.fillStyle = '#4c656e';
    ctx.textAlign = 'center';
    ctx.font = '500 28px "Microsoft YaHei", sans-serif';
    ctx.fillText('雨 後 天 晴 · 氣 球 升 空', x + w * 0.5, H - 62);
  }
  // 中幅：策展主画——温柔色块与字体排版
  {
    const { x, w } = panels[1];
    ctx.fillStyle = '#faf7f0';
    ctx.fillRect(x, 0, w, H);
    // 柔和水彩晕染圆
    const blobs = [
      [x + 230, 310, 190, 'rgba(130, 198, 174, 0.38)'],
      [x + 435, 390, 175, 'rgba(242, 186, 134, 0.34)'],
      [x + 340, 230, 150, 'rgba(164, 204, 228, 0.34)'],
    ];
    blobs.forEach(([bx, by, r, col]) => {
      const g = ctx.createRadialGradient(bx, by, 10, bx, by, r);
      g.addColorStop(0, col);
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(bx, by, r, 0, Math.PI * 2); ctx.fill();
    });
    ctx.strokeStyle = 'rgba(165, 146, 118, 0.45)';
    ctx.lineWidth = 3;
    ctx.strokeRect(x + 46, 46, w - 92, H - 92);
    ctx.fillStyle = '#2d454c';
    ctx.textAlign = 'center';
    ctx.font = '600 68px "Microsoft YaHei", "PingFang TC", serif';
    ctx.fillText('你在煩惱什麼', x + w * 0.5, H * 0.45);
    ctx.fillStyle = '#6c858c';
    ctx.font = '500 26px Georgia, serif';
    ctx.fillText("WHAT'S TROUBLING YOU · 2011", x + w * 0.5, H * 0.56);
    ctx.fillStyle = '#8b7a62';
    ctx.font = '400 26px "Microsoft YaHei", sans-serif';
    ctx.fillText('沒有不會謝的花  沒有不會退的浪', x + w * 0.5, H * 0.68);
  }
  // 右幅：敞开的金铜鸟笼与飞向天光的自由剪影鸟
  {
    const { x, w } = panels[2];
    const bg = ctx.createLinearGradient(x, 0, x + w, H);
    bg.addColorStop(0, '#f7f1e3');
    bg.addColorStop(0.55, '#e7f2f0');
    bg.addColorStop(1, '#d3e5ea');
    ctx.fillStyle = bg;
    ctx.fillRect(x, 0, w, H);
    // 简约金线鸟笼轮廓
    const cx = x + w * 0.44, cy = H * 0.56;
    ctx.strokeStyle = '#b48a46';
    ctx.lineWidth = 5;
    ctx.beginPath(); ctx.arc(cx, cy - 80, 115, Math.PI, 0); ctx.stroke();
    ctx.strokeRect(cx - 115, cy - 80, 230, 185);
    for (let dx = -75; dx <= 75; dx += 37.5) {
      ctx.beginPath(); ctx.moveTo(cx + dx, cy - 185); ctx.lineTo(cx + dx, cy + 105); ctx.stroke();
    }
    // 飞出笼外向右上振翅的几只暖青色飞鸟
    ctx.fillStyle = '#477c86';
    for (const [bx, by, sc] of [[cx + 140, 250, 1.0], [cx + 210, 175, 0.85], [cx + 105, 165, 0.72]]) {
      ctx.beginPath();
      ctx.moveTo(bx - 30 * sc, by + 6 * sc);
      ctx.quadraticCurveTo(bx - 8 * sc, by - 22 * sc, bx, by);
      ctx.quadraticCurveTo(bx + 12 * sc, by - 26 * sc, bx + 32 * sc, by - 4 * sc);
      ctx.quadraticCurveTo(bx + 8 * sc, by - 8 * sc, bx, by + 8 * sc);
      ctx.quadraticCurveTo(bx - 10 * sc, by - 6 * sc, bx - 30 * sc, by + 6 * sc);
      ctx.fill();
    }
    ctx.fillStyle = '#536d73';
    ctx.textAlign = 'center';
    ctx.font = '500 28px "Microsoft YaHei", sans-serif';
    ctx.fillText('敞 開 籠 門 · 溫 柔 釋 懷', x + w * 0.5, H - 62);
  }
  addPaperNoise(ctx, W, H, 7);
})();

// 12. 11《现场纪实》台北小巨蛋青绿巡演巨型舞台主屏 (2048x1024)
(function drawArenaScreen11() {
  const c = document.getElementById('arena11');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  // 深邃场馆墨蓝青黑底
  const bg = ctx.createRadialGradient(W * 0.5, H * 0.42, 40, W * 0.5, H * 0.5, W * 0.62);
  bg.addColorStop(0, '#0f4c46');
  bg.addColorStop(0.45, '#072426');
  bg.addColorStop(1, '#030d10');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);
  // 放射舞台追光束
  ctx.save();
  ctx.translate(W * 0.5, H * 0.92);
  for (let i = -5; i <= 5; i++) {
    const a = i * 0.145;
    ctx.save();
    ctx.rotate(a);
    const beam = ctx.createLinearGradient(0, 0, 0, -H * 1.15);
    beam.addColorStop(0, 'rgba(64, 240, 178, 0.28)');
    beam.addColorStop(1, 'rgba(64, 240, 178, 0.0)');
    ctx.fillStyle = beam;
    ctx.beginPath();
    ctx.moveTo(-26, 0); ctx.lineTo(-105, -H * 1.15); ctx.lineTo(105, -H * 1.15); ctx.lineTo(26, 0); ctx.closePath();
    ctx.fill();
    ctx.restore();
  }
  ctx.restore();
  // 底部音频频谱青绿光柱
  let s = 1101;
  const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return (s >>> 0) / 4294967296; };
  for (let i = 0; i < 64; i++) {
    const bx = 140 + i * ((W - 280) / 64);
    const distC = Math.abs(i - 31.5) / 32;
    const bh = (1 - distC * 0.72) * (60 + rnd() * 145);
    const bg2 = ctx.createLinearGradient(0, H - 120 - bh, 0, H - 120);
    bg2.addColorStop(0, '#a7f3d0');
    bg2.addColorStop(0.5, '#10b981');
    bg2.addColorStop(1, 'rgba(16, 185, 129, 0.12)');
    ctx.fillStyle = bg2;
    ctx.fillRect(bx, H - 120 - bh, 18, bh);
  }
  // 中心发光主标题（左右留白 >= 12%）
  ctx.save();
  ctx.textAlign = 'center';
  ctx.shadowColor = '#34d399';
  ctx.shadowBlur = 32;
  ctx.fillStyle = '#eafff5';
  ctx.font = 'bold 126px "Microsoft YaHei", "Segoe UI", sans-serif';
  ctx.fillText('現 場 紀 實', W * 0.5, H * 0.39);
  ctx.shadowBlur = 18;
  ctx.fillStyle = '#6ee7b7';
  ctx.font = '600 44px "Segoe UI", Arial, sans-serif';
  ctx.fillText('SODAGREEN  ·  LIVE CHRONICLES  ·  TAIPEI ARENA', W * 0.5, H * 0.51);
  ctx.shadowBlur = 0;
  ctx.fillStyle = 'rgba(209, 250, 229, 0.82)';
  ctx.font = '500 32px "Microsoft YaHei", sans-serif';
  ctx.fillText('360° 萬 人 青 綠 螢 光 星 海  ·  交 響 與 搖 滾 的 永 恆 瞬 間', W * 0.5, H * 0.60);
  ctx.restore();
  // 细边框灯带
  ctx.strokeStyle = 'rgba(52, 211, 153, 0.65)';
  ctx.lineWidth = 6;
  ctx.strokeRect(44, 44, W - 88, H - 88);
})();

// 13. 11《现场纪实》控台飞行箱正面巡演贴标 (1024x384)
(function drawArenaCaseBadge11() {
  const c = document.getElementById('case11');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  ctx.fillStyle = '#101417';
  ctx.fillRect(0, 0, W, H);
  // 左贴标：金属巡演编号牌
  ctx.fillStyle = '#1b2728';
  ctx.fillRect(28, 36, 286, 312);
  ctx.strokeStyle = '#34d399';
  ctx.lineWidth = 6;
  ctx.strokeRect(28, 36, 286, 312);
  ctx.fillStyle = '#a7f3d0';
  ctx.textAlign = 'center';
  ctx.font = 'bold 34px "Segoe UI", sans-serif';
  ctx.fillText('STAGE MIXER', 171, 118);
  ctx.fillStyle = '#10b981';
  ctx.font = 'bold 78px "Segoe UI", sans-serif';
  ctx.fillText('NO.11', 171, 224);
  ctx.fillStyle = '#d1fae5';
  ctx.font = '600 24px "Segoe UI", sans-serif';
  ctx.fillText('TAIPEI ARENA', 171, 294);
  // 中贴标：苏打绿青绿巡演主铭牌
  ctx.fillStyle = '#0c2924';
  ctx.fillRect(344, 36, 336, 312);
  ctx.strokeStyle = '#6ee7b7';
  ctx.lineWidth = 6;
  ctx.strokeRect(344, 36, 336, 312);
  ctx.fillStyle = '#ecfdf5';
  ctx.font = 'bold 54px "Microsoft YaHei", sans-serif';
  ctx.fillText('現場紀實', 512, 148);
  ctx.fillStyle = '#34d399';
  ctx.font = 'bold 30px "Segoe UI", sans-serif';
  ctx.fillText('SODAGREEN LIVE', 512, 212);
  ctx.fillStyle = '#a7f3d0';
  ctx.font = '500 24px "Segoe UI", sans-serif';
  ctx.fillText('FOH CONSOLE CASE', 512, 286);
  // 右贴标：警示易碎航运标
  ctx.fillStyle = '#d97706';
  ctx.fillRect(710, 36, 286, 312);
  ctx.fillStyle = '#111827';
  ctx.fillRect(724, 50, 258, 72);
  ctx.fillStyle = '#fef3c7';
  ctx.font = 'bold 34px "Segoe UI", sans-serif';
  ctx.fillText('FRAGILE', 853, 98);
  ctx.fillStyle = '#111827';
  ctx.font = 'bold 32px "Segoe UI", sans-serif';
  ctx.fillText('AUDIO MASTER', 853, 198);
  ctx.font = 'bold 26px "Segoe UI", sans-serif';
  ctx.fillText('DO NOT DROP', 853, 254);
  ctx.fillText('LIVE TOUR 360°', 853, 304);
})();

// 14. 12《池堂怪谈》复古 CRT 老电视 2x2 波普怪谈画面 (1024x1024)
(function drawPondCRTScreens12() {
  const c = document.getElementById('crt12');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  const hw = W / 2, hh = H / 2;

  // 格 1（左上）：复古 SMPTE 彩条 + CH-12 池堂怪談
  {
    const cols = ['#d8d8d8', '#e6c93a', '#35d0c8', '#39c66a', '#c94ac9', '#db4343', '#2e55d4'];
    const bw = hw / cols.length;
    cols.forEach((col, i) => {
      ctx.fillStyle = col;
      ctx.fillRect(i * bw, 0, bw + 1, hh * 0.72);
    });
    ctx.fillStyle = '#0b181b';
    ctx.fillRect(0, hh * 0.72, hw, hh * 0.28);
    ctx.fillStyle = '#5eead4';
    ctx.textAlign = 'center';
    ctx.font = 'bold 52px "Microsoft YaHei", sans-serif';
    ctx.fillText('CH-12 池堂怪談', hw * 0.5, hh * 0.88);
  }
  // 格 2（右上）：青绿荧光荷叶波纹与奇幻夜池雷达
  {
    ctx.save();
    ctx.translate(hw, 0);
    const bg = ctx.createRadialGradient(hw * 0.5, hh * 0.5, 20, hw * 0.5, hh * 0.5, hw * 0.65);
    bg.addColorStop(0, '#104c47');
    bg.addColorStop(1, '#061517');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, hw, hh);
    ctx.strokeStyle = 'rgba(94, 234, 212, 0.55)';
    ctx.lineWidth = 4;
    for (const r of [65, 125, 185]) {
      ctx.beginPath(); ctx.arc(hw * 0.5, hh * 0.46, r, 0, Math.PI * 2); ctx.stroke();
    }
    // 发光荷叶剪影
    ctx.fillStyle = '#2dd4bf';
    ctx.beginPath();
    ctx.moveTo(hw * 0.5, hh * 0.46);
    ctx.arc(hw * 0.5, hh * 0.46, 108, 0.35, Math.PI * 2 - 0.25);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#ff944d';
    ctx.beginPath(); ctx.arc(hw * 0.5 - 24, hh * 0.44, 22, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#ccfbf1';
    ctx.textAlign = 'center';
    ctx.font = 'bold 38px "Segoe UI", sans-serif';
    ctx.fillText('POND FABLES · 2021', hw * 0.5, hh - 42);
    ctx.restore();
  }
  // 格 3（左下）：复古电视雪花噪点 + 暖橘波普同心圆环
  {
    ctx.save();
    ctx.translate(0, hh);
    ctx.fillStyle = '#15191d';
    ctx.fillRect(0, 0, hw, hh);
    let seed = 1212;
    const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return (seed >>> 0) / 4294967296; };
    for (let y = 0; y < hh; y += 6) {
      for (let x = 0; x < hw; x += 8) {
        const v = Math.floor(35 + rnd() * 145);
        ctx.fillStyle = `rgb(${v},${v + 8},${v + 12})`;
        ctx.fillRect(x, y, 8, 6);
      }
    }
    ctx.fillStyle = 'rgba(10, 18, 22, 0.72)';
    ctx.fillRect(54, 150, hw - 108, 210);
    ctx.strokeStyle = '#ff8a4c';
    ctx.lineWidth = 7;
    ctx.strokeRect(54, 150, hw - 108, 210);
    ctx.fillStyle = '#ffb36b';
    ctx.textAlign = 'center';
    ctx.font = 'bold 48px "Segoe UI", sans-serif';
    ctx.fillText('NO SIGNAL', hw * 0.5, 240);
    ctx.fillStyle = '#5eead4';
    ctx.font = 'bold 34px "Microsoft YaHei", sans-serif';
    ctx.fillText('怪 談 頻 道 訊 號 中 斷', hw * 0.5, 312);
    ctx.restore();
  }
  // 格 4（右下）：波普霓虹示波器波形与标题
  {
    ctx.save();
    ctx.translate(hw, hh);
    ctx.fillStyle = '#091118';
    ctx.fillRect(0, 0, hw, hh);
    ctx.strokeStyle = 'rgba(45, 212, 191, 0.22)';
    ctx.lineWidth = 2;
    for (let g = 32; g < hw; g += 48) {
      ctx.beginPath(); ctx.moveTo(g, 0); ctx.lineTo(g, hh); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, g); ctx.lineTo(hw, g); ctx.stroke();
    }
    ctx.strokeStyle = '#5eead4';
    ctx.lineWidth = 7;
    ctx.beginPath();
    for (let x = 24; x < hw - 24; x += 6) {
      const y = hh * 0.45 + Math.sin(x * 0.045) * 84 + Math.cos(x * 0.11) * 32;
      if (x === 24) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.strokeStyle = '#ff8a4c';
    ctx.lineWidth = 5;
    ctx.beginPath();
    for (let x = 24; x < hw - 24; x += 6) {
      const y = hh * 0.48 + Math.cos(x * 0.036) * 58;
      if (x === 24) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.fillStyle = '#ff9d5c';
    ctx.textAlign = 'center';
    ctx.font = 'bold 46px "Microsoft YaHei", sans-serif';
    ctx.fillText('魚 丁 糸 · 池 堂 夜 話', hw * 0.5, hh - 56);
    ctx.restore();
  }
  // 全局 CRT 扫描线叠层
  ctx.fillStyle = 'rgba(0, 0, 0, 0.20)';
  for (let y = 0; y < H; y += 4) {
    ctx.fillRect(0, y, W, 2);
  }
})();
window.__ART_READY__ = true;
</script>
</body>
</html>
"""

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page(viewport={'width': 2200, 'height': 1200})
        page.set_content(HTML)
        page.wait_for_function('window.__ART_READY__ === true')
        for cid, fname in (
            ('sign', 'taitung_station_sign.png'),
            ('stickers', 'taitung_trunk_stickers.png'),
            ('score', 'berlin_sheet_music.png'),
            ('posters05', 'self_titled_poster_wall.png'),
            ('crate05', 'self_titled_crate_stickers.png'),
            ('fridge05', 'soda_fridge_header.png'),
            ('chalk05', 'campus_chalkboard.png'),
            ('starchart06', 'cosmos_star_chart.png'),
            ('moon07', 'monet_full_moon.png'),
            ('plaque09', 'opera_plaque_09.png'),
            ('poster09', 'opera_poster_09.png'),
            ('gallery10', 'gallery_paintings_10.png'),
            ('arena11', 'arena_led_screen_11.png'),
            ('case11', 'arena_case_badge_11.png'),
            ('crt12', 'pond_crt_screens_12.png'),
        ):
            out_path = OUT_DIR / fname
            page.locator(f'#{cid}').screenshot(path=str(out_path))
            print(f'SAVED {out_path} ({out_path.stat().st_size} bytes)')
        browser.close()

if __name__ == '__main__':
    main()
