import { useLayoutEffect, useRef } from 'react'
import type { SeasonType } from '../types/exhibition'

type View = SeasonType | 'lobby'
const tau = 2 * Math.PI
const { sin, cos } = Math

// 用固定种子铺设山脊、林线和印刷颗粒。只在画幅初次挂载时绘制。
function paint(canvas: HTMLCanvasElement, view: View) {
  const hero = view === 'lobby'
  const w = hero ? 960 : 360,
    h = hero ? 520 : 320
  const density = Math.min(window.devicePixelRatio || 1, 2)
  canvas.width = w * density
  canvas.height = h * density
  const c = canvas.getContext('2d', { willReadFrequently: true })!
  c.scale(density, density)
  let seed = 4035
  function rand() {
    seed = (seed * 16807) % 2147483647
    return seed / 2147483647
  }
  function gradient(top: number, bottom: number, ...colors: string[]) {
    const g = c.createLinearGradient(0, top, 0, bottom)
    colors.forEach((color, i) => g.addColorStop(i / (colors.length - 1), color))
    return g
  }
  function disk(x: number, y: number, r: number, color: string | CanvasGradient) {
    c.fillStyle = color
    c.beginPath()
    c.arc(x, y, r, 0, tau)
    c.fill()
  }
  function stroke(color: string, width: number) {
    c.lineWidth = width
    c.strokeStyle = color
    c.stroke()
  }
  function path(d: string, color: string) {
    c.fillStyle = color
    c.fill(new Path2D(d))
  }
  function flock(x: number, y: number, size: number, n: number, color: string) {
    for (let i = 0; i < n; i++) {
      c.save()
      c.translate(x + rand() * size * 13, y + rand() * size * 7)
      c.rotate(rand() - 0.6)
      const span = ((rand() * 0.65 + 0.35) * size) / 10
      c.scale(span, span)
      path('M-13 -5 Q-6 -5 0 0 Q4 -7 14 -7 Q6 -5 1 3 L-2 2 Q-7 -4 -13 -5', color)
      c.restore()
    }
  }
  function sparkle(x: number, y: number, r: number, color: string) {
    c.save()
    c.translate(x, y)
    c.scale(r, r)
    path('M0 -1 Q.05 -.09 .74 0 Q.05 .09 0 1 Q-.05 .09 -.74 0 Q-.05 -.09 0 -1', color)
    c.restore()
  }
  function record(x: number, y: number, r: number) {
    c.save()
    c.translate(x, y)
    const vinyl = c.createConicGradient(0.18, 0, 0)
    const gloss = [
      '#121d1b',
      '#293330',
      '#616963',
      '#333e3b',
      '#192523',
      '#0f1817',
      '#202a27',
      '#111816',
      '#091211',
      '#121d1b',
    ]
    for (let flip = 0; flip < 2; flip++)
      gloss.forEach((col, i) => vinyl.addColorStop((flip + i / 9) * 0.5, col))
    disk(0, 0, r + 1, '#081511')
    disk(0, 0, r, vinyl)
    for (let i = r - 1; i > r * 0.34; i -= 1.26) {
      c.beginPath()
      c.arc(0, 0, i, 0, tau)
      stroke(
        rand() > 0.51 ? '#e5ead7' + (19 + Math.floor(rand() * 44)).toString(16) : '#00000070',
        rand() * 0.55 + 0.24,
      )
    }
    for (const s of [0.98, 0.84, 0.71, 0.58, 0.44, 0.36]) {
      c.beginPath()
      c.arc(0, 0, r * s, 0, tau)
      stroke('#060c0c99', 2.6)
      stroke('#dbdebd80', 0.47)
    }
    disk(0, 0, r * 0.345, '#f7ecca')
    c.save()
    c.clip()
    disk(0, -12, 30, '#db773a')
    path('M-80 20 Q-52 -25 -21 2 T80 -8 V80 H-80Z', '#bdc497')
    path('M-80 -8 Q-60 -12 -10 23 Q0 26 38 11 T80 12 V80 H-80Z', '#628865')
    path('M-80 32 Q-55 51 0 31 T80 26 V80 H-80Z', '#2c5944')
    c.restore()
    c.beginPath()
    c.arc(0, 0, r * 0.314, 0, tau)
    stroke('#564c2c70', 0.8)
    c.textAlign = 'center'
    c.font = 'bold 8px Georgia'
    c.fillStyle = '#434831'
    c.fillText('S O D A G R E E N', 0, -47)
    disk(0, 0, 7, '#f7ebc8')
    disk(0, 0, 4, '#0c1712')
    c.restore()
  }
  function ridge(base: number, amp: number, col: string, fog: string, trees = 0) {
    const phase = rand() * 7
    const edge: number[] = []
    let walk = 0
    c.beginPath()
    c.moveTo(0, h)
    for (let x = 0; x <= w; x++) {
      walk = walk * 0.97 + rand() - 0.5
      const t = x / w
      const y =
        base +
        amp *
          (sin(t * 8 + phase) * 0.62 +
            sin(t * 17 - phase) * 0.25 +
            cos(t * 31 + phase) * 0.09 +
            sin(t * 69) * 0.04) +
        walk * 1.3
      edge.push(y)
      c.lineTo(x, y)
    }
    c.lineTo(w, h)
    c.fillStyle = gradient(base - amp * 0.55, base + amp * 1.42, col, fog)
    c.fill()
    if (!trees) return
    c.fillStyle = col
    for (let x = 0; x < w; x++) {
      const y = edge[x]
      const s = trees * (0.18 + rand() ** 3) * (0.62 + 0.34 * sin(x * 0.048))
      c.globalAlpha = 0.35 + rand() * 0.6
      c.beginPath()
      c.moveTo(x - s * 0.24, y + 3)
      for (let j = 0; j < 8; j++) c.lineTo(x - (8 - j) * s * 0.04 * rand(), y - (s * j) / 8)
      c.lineTo(x, y - s)
      for (let j = 7; j >= 0; j--) c.lineTo(x + (8 - j) * s * 0.04 * rand(), y - (s * j) / 8)
      c.lineTo(x + s * 0.24, y + 3)
      c.fill()
    }
    c.globalAlpha = 1
  }
  function grass(x: number, y: number, length: number, color: string) {
    c.save()
    c.translate(x, y)
    c.rotate(-0.85 + rand() * 1.5)
    c.scale(length / 100, length / 100)
    c.beginPath()
    c.moveTo(0, 0)
    c.quadraticCurveTo(7, -50, -10, -100)
    stroke(color, 0.85)
    for (let i = 0; i < 10; i++) {
      c.translate(i % 2 ? -1 : 0, 0)
      c.save()
      c.translate(-0.002 * i ** 3, -30 - i * 7)
      c.scale(i % 2 ? 1 : -1, 1)
      c.rotate(rand() * 0.56)
      path('M0 0 Q6 -15 26 -20 Q17 -4 0 0', color)
      c.restore()
    }
    c.restore()
  }

  if (hero) {
    const sky = c.createRadialGradient(568, 270, 80, 568, 270, 448)
    sky.addColorStop(0, '#f9dc87')
    sky.addColorStop(0.47, '#eadfa2a8')
    sky.addColorStop(1, '#d1e1c000')
    c.fillStyle = sky
    c.fillRect(0, 0, w, h)
    for (const r of [223, 239, 295]) {
      c.beginPath()
      c.arc(564, 266, r, 0, tau)
      stroke('#ad884a90', 0.68)
    }
    for (let i = 0; i < 106; i++) {
      const a = rand() * tau
      const r = 241 + rand() * 180
      disk(564 + cos(a) * r, 266 + sin(a) * r, rand() * 1.8, '#ab843f99')
    }
    for (const p of [
      [324, 170, 8],
      [762, 131, 7],
      [825, 205, 11],
      [374, 84, 11],
      [676, 56, 5],
    ])
      sparkle(p[0], p[1], p[2], '#ab843f')
    record(564, 266, 201)
    flock(204, 120, 15, 7, '#243d32')
    flock(756, 230, 11, 4, '#243d32')
    ridge(335, 86, '#95ad8c', '#f8f4d8')
    ridge(368, 63, '#789a80', '#f0f1d7', 10)
    ridge(426, 90, '#49785f', '#e5eac8', 19)
    ridge(469, 61, '#2c604c', '#97ae7a', 36)
    ridge(499, 56, '#184537', '#4f7651', 58)
    for (let i = 0; i < 52; i++)
      grass(800 + rand() * 185, 548, 60 + rand() * 156, rand() > 0.35 ? '#173d31' : '#547448')
    for (let i = 0; i < 70; i++) grass(170 + rand() * 305, 550, 45 + rand() * 83, '#345539')
    for (let i = 0; i < 190; i++)
      disk(104 + rand() * 856, 393 + rand() * 136, rand() * 2.1, rand() > 0.45 ? '#fff4bd' : '#e9ba5a')
    for (let i = 0; i < 9; i++) sparkle(rand() * 720 + 200, 412 + rand() * 87, rand() * 6 + 3, '#ffefc6')
  } else {
    const spring = view === 'spring',
      summer = view === 'summer',
      autumn = view === 'autumn'
    const sky = {
      spring: ['#c0d6ae', '#f5e79b', '#f9e98e'],
      summer: ['#902f23', '#ed5927', '#ffad42'],
      autumn: ['#f0c695', '#facc87', '#e6883a'],
      winter: ['#112843', '#415c80', '#b1b6cc'],
    }[view]
    c.fillStyle = gradient(0, 240, ...sky)
    c.fillRect(0, 0, w, h)
    if (view === 'winter') for (let i = 0; i < 90; i++) disk(rand() * w, rand() * 160, rand(), '#fffbe6')
    disk(
      259,
      114,
      summer ? 69 : autumn ? 48 : spring ? 47 : 34,
      autumn ? '#d15126' : summer ? '#ffc04f' : '#fff7ce',
    )
    if (spring) {
      flock(155, 82, 7, 6, '#416149')
      ridge(173, 51, '#8fa66a', '#efe59b')
      ridge(201, 46, '#517e58', '#d1d981', 10)
      ridge(252, 47, '#89a436', '#d7c457', 5)
      ridge(300, 40, '#245d40', '#4e9145', 12)
      for (let i = 0; i < 370; i++)
        disk(rand() * w, 259 + rand() * 75, rand() * 2.2, i % 2 ? '#fffbe0' : '#f3c046')
    } else if (autumn) {
      ridge(166, 28, '#bc6941', '#f4b869')
      ridge(190, 34, '#a84728', '#d78342', 13)
      flock(144, 58, 6, 6, '#672718')
      for (let i = 0; i < 3; i++) {
        c.save()
        c.translate(245, 130 + i * 17)
        c.scale(1 + i * 0.28, 1)
        path('M-32 5 Q-13 8 0 -12 Q16 9 32 5 L23 11 H16 V26 H-16 V11 H-24Z', '#602817')
        c.restore()
      }
      ridge(225, 45, '#7f3017', '#bd4c19', 25)
      ridge(290, 48, '#64281c', '#862415', 40)
      for (let i = 0; i < 42; i++) grass(rand() * w, 336, rand() * 78 + 23, i % 2 ? '#a62f13' : '#cb5416')
    } else if (summer) {
      for (let i = 0; i < 35; i++) {
        const x = rand() * w
        c.fillStyle = '#d03c18a1'
        c.fillRect(x, 126 + rand() * 80, rand() * 90, rand() * 4)
      }
      flock(156, 70, 6, 4, '#6a2017')
      c.fillStyle = '#a22c20'
      for (let i = 0; i < w; i += 6) c.fillRect(i, 182 + rand() * 35, 10, 100)
      path('M222 271V140H219L226 125V114L231 107L234 74L237 107L242 114V125L249 140H246V270Z', '#50201e')
      disk(234, 154, 8, '#f7af52')
      path('M233 147V155L239 157V155L235 153V147Z', '#471e1e')
      for (let i = 0; i < 36; i++) {
        c.fillStyle = '#62201b'
        c.fillRect(i * 10, 207 + rand() * 16, 14, 95)
        c.fillRect(i * 10, 193 + rand() * 21, 3, 22)
      }
      ridge(264, 24, '#451e21', '#211920')
    } else {
      ridge(193, 27, '#526485', '#a2adbb')
      c.fillStyle = '#354b60'
      for (let i = 0; i < w; i += 10) c.fillRect(i, 198 + rand() * 20, 12, 100)
      path('M242 218L246 64L249 218Z', '#263b50')
      disk(245.5, 143, 8, '#263b50')
      ridge(230, 20, '#f2efdb', '#7996ac', 17)
      ridge(264, 27, '#273e57', '#456986', 68)
      ridge(313, 24, '#142d45', '#32445e', 54)
      for (let i = 0; i < 235; i++) disk(rand() * w, rand() * h, rand() * 1.7, '#ffffffa8')
    }
  }
  const image = c.getImageData(0, 0, canvas.width, canvas.height)
  const pixels = image.data
  for (let j = 0; j < pixels.length; j += 4) {
    const v = (rand() + rand() - 1) * (hero ? 30 : 36)
    for (let k = 0; k < 3; k++) pixels[j + k] += v
  }
  c.putImageData(image, 0, 0)
}

export function Landscape({ view }: { view: View }) {
  const ref = useRef<HTMLCanvasElement>(null)
  useLayoutEffect(() => {
    paint(ref.current!, view)
  }, [view])
  return <canvas ref={ref} aria-hidden className={'print-art art-' + view} />
}
