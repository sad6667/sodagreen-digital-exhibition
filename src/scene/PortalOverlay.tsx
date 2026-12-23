import { useEffect, useRef } from 'react'
import { albums } from '../data/albums'
import { useMuseum } from './MuseumContext'
import { getThemeRoomSpec, type RoomParticleKind } from './themeRooms/roomSpecs'
import './portal.css'

type MotifShape = 'petal' | 'bamboo' | 'maple' | 'ginkgo' | 'snow' | 'rain' | 'spark'

interface WarpTheme {
  title: string
  subtitle: string
  dark: boolean
  veilCore: string
  veilEdge: string
  rayA: string
  rayB: string
  motifA: string
  motifB: string
  shape: MotifShape
  louvered: boolean
}

function hexToRgb(hex: number): [number, number, number] {
  return [(hex >> 16) & 255, (hex >> 8) & 255, hex & 255]
}

function rgba(rgb: [number, number, number], a: number) {
  return `rgba(${rgb[0]}, ${rgb[1]}, ${rgb[2]}, ${a})`
}

function resolveMotif(albumId: string | undefined, kind?: RoomParticleKind): MotifShape {
  if (albumId === 'spring-daylight' || kind === 'cherry') return 'petal'
  if (albumId === 'summer-fever') return 'spark'
  if (albumId === 'autumn-story') return 'ginkgo'
  if (kind === 'maple') return 'maple'
  if (albumId === 'winter-endless' || kind === 'snow') return 'snow'
  if (kind === 'rain') return 'rain'
  return 'spark'
}

function resolveWarpTheme(albumId?: string): WarpTheme {
  if (!albumId) {
    return {
      title: '时光主廊',
      subtitle: '东方光影水院',
      dark: false,
      veilCore: 'rgba(249, 247, 241, 0.96)',
      veilEdge: 'rgba(232, 238, 232, 0.88)',
      rayA: '255, 250, 238',
      rayB: '176, 208, 192',
      motifA: '255, 252, 244',
      motifB: '154, 196, 174',
      shape: 'spark',
      louvered: false,
    }
  }
  const album = albums.find(a => a.id === albumId)
  const spec = getThemeRoomSpec(albumId)
  const colA = hexToRgb(spec.particleColorA)
  const colB = hexToRgb(spec.particleColorB)
  const fog = hexToRgb(spec.fogColor)
  const sun = hexToRgb(spec.sunColor)
  const dark = spec.darkGlass

  if (albumId === 'spring-daylight') {
    return {
      title: album?.title ?? '春·日光',
      subtitle: spec.subtitle,
      dark: false,
      veilCore: 'rgba(255, 248, 240, 0.96)',
      veilEdge: 'rgba(247, 232, 224, 0.9)',
      rayA: '255, 238, 208',
      rayB: '255, 198, 214',
      motifA: '255, 182, 202',
      motifB: '255, 246, 244',
      shape: 'petal',
      louvered: false,
    }
  }
  if (albumId === 'summer-fever') {
    return {
      title: album?.title ?? '夏 / 狂热',
      subtitle: spec.subtitle,
      dark: true,
      veilCore: 'rgba(54, 28, 22, 0.95)',
      veilEdge: 'rgba(22, 13, 12, 0.93)',
      rayA: '255, 198, 126',
      rayB: '234, 108, 54',
      motifA: '255, 184, 102',
      motifB: '255, 234, 196',
      shape: 'spark',
      louvered: false,
    }
  }
  if (albumId === 'autumn-story') {
    return {
      title: album?.title ?? '秋：故事',
      subtitle: spec.subtitle,
      dark: false,
      veilCore: 'rgba(253, 247, 232, 0.98)',
      veilEdge: 'rgba(235, 215, 182, 0.94)',
      rayA: '255, 224, 152',
      rayB: '198, 72, 52',
      motifA: '230, 168, 36',
      motifB: '250, 218, 94',
      shape: 'ginkgo',
      louvered: false,
    }
  }
  if (albumId === 'winter-endless') {
    return {
      title: album?.title ?? '冬 未了',
      subtitle: spec.subtitle,
      dark: true,
      veilCore: 'rgba(30, 42, 54, 0.94)',
      veilEdge: 'rgba(14, 22, 31, 0.92)',
      rayA: '214, 236, 255',
      rayB: '148, 196, 242',
      motifA: '226, 242, 255',
      motifB: '255, 255, 255',
      shape: 'snow',
      louvered: false,
    }
  }
  if (albumId === 'sodagreen-self-titled') {
    return {
      title: album?.title ?? '苏打绿',
      subtitle: spec.subtitle,
      dark: false,
      veilCore: 'rgba(242, 250, 254, 0.96)',
      veilEdge: 'rgba(202, 228, 242, 0.9)',
      rayA: '255, 246, 226',
      rayB: '104, 184, 226',
      motifA: '122, 204, 228',
      motifB: '255, 255, 255',
      shape: 'spark',
      louvered: false,
    }
  }
  if (albumId === 'little-universe') {
    return {
      title: album?.title ?? '小宇宙',
      subtitle: spec.subtitle,
      dark: true,
      veilCore: 'rgba(18, 28, 52, 0.95)',
      veilEdge: 'rgba(9, 15, 30, 0.92)',
      rayA: '255, 224, 168',
      rayB: '164, 206, 255',
      motifA: '255, 214, 146',
      motifB: '212, 234, 255',
      shape: 'spark',
      louvered: false,
    }
  }
  if (albumId === 'incomparable-beauty') {
    return {
      title: album?.title ?? '无与伦比的美丽',
      subtitle: spec.subtitle,
      dark: false,
      veilCore: 'rgba(246, 250, 242, 0.96)',
      veilEdge: 'rgba(216, 230, 218, 0.9)',
      rayA: '255, 240, 204',
      rayB: '132, 188, 128',
      motifA: '92, 156, 98',
      motifB: '255, 242, 206',
      shape: 'bamboo',
      louvered: false,
    }
  }
  if (albumId === 'sing-with-me') {
    return {
      title: album?.title ?? '陪我歌唱',
      subtitle: spec.subtitle,
      dark: true,
      veilCore: 'rgba(28, 24, 24, 0.95)',
      veilEdge: 'rgba(13, 19, 32, 0.93)',
      rayA: '255, 210, 142',
      rayB: '138, 184, 238',
      motifA: '154, 198, 246',
      motifB: '255, 216, 154',
      shape: 'rain',
      louvered: false,
    }
  }

  return {
    title: album?.title ?? '',
    subtitle: spec.subtitle,
    dark,
    veilCore: dark
      ? rgba([Math.round(fog[0] * 0.6 + 10), Math.round(fog[1] * 0.6 + 12), Math.round(fog[2] * 0.6 + 15)], 0.95)
      : rgba([Math.min(255, fog[0] + 22), Math.min(255, fog[1] + 22), Math.min(255, fog[2] + 20)], 0.95),
    veilEdge: dark ? rgba(fog, 0.9) : rgba(fog, 0.86),
    rayA: `${sun[0]}, ${sun[1]}, ${sun[2]}`,
    rayB: `${colA[0]}, ${colA[1]}, ${colA[2]}`,
    motifA: `${colA[0]}, ${colA[1]}, ${colA[2]}`,
    motifB: `${colB[0]}, ${colB[1]}, ${colB[2]}`,
    shape: resolveMotif(albumId, spec.particleKind),
    louvered: false,
  }
}

interface RaySeed {
  angle: number
  phase: number
  speed: number
  width: number
  length: number
  alt: boolean
}

interface MotifSeed {
  angle: number
  phase: number
  speed: number
  size: number
  spin: number
  alt: boolean
}

function createSeeds() {
  const rays: RaySeed[] = []
  for (let i = 0; i < 68; i++) {
    rays.push({
      angle: (i / 68) * Math.PI * 2 + (Math.random() - 0.5) * 0.08,
      phase: Math.random(),
      speed: 0.72 + Math.random() * 0.9,
      width: 0.9 + Math.random() * 1.9,
      length: 0.14 + Math.random() * 0.24,
      alt: i % 3 === 0,
    })
  }
  const motifs: MotifSeed[] = []
  for (let i = 0; i < 48; i++) {
    motifs.push({
      angle: Math.random() * Math.PI * 2,
      phase: Math.random(),
      speed: 0.62 + Math.random() * 0.85,
      size: 6 + Math.random() * 11,
      spin: (Math.random() - 0.5) * 5.2,
      alt: i % 2 === 0,
    })
  }
  return { rays, motifs }
}

function drawMotif(ctx: CanvasRenderingContext2D, shape: MotifShape, size: number) {
  if (shape === 'petal') {
    ctx.beginPath()
    ctx.moveTo(0, -size * 0.85)
    ctx.bezierCurveTo(size * 0.65, -size * 0.95, size * 0.72, size * 0.45, 0, size * 0.9)
    ctx.bezierCurveTo(-size * 0.72, size * 0.45, -size * 0.65, -size * 0.95, 0, -size * 0.85)
    ctx.fill()
  } else if (shape === 'bamboo') {
    ctx.beginPath()
    ctx.moveTo(0, -size * 1.35)
    ctx.quadraticCurveTo(size * 0.36, 0, 0, size * 1.35)
    ctx.quadraticCurveTo(-size * 0.36, 0, 0, -size * 1.35)
    ctx.fill()
  } else if (shape === 'maple') {
    ctx.beginPath()
    const s = size * 0.95
    ctx.moveTo(0, -s)
    ctx.lineTo(s * 0.24, -s * 0.38)
    ctx.lineTo(s * 0.85, -s * 0.46)
    ctx.lineTo(s * 0.44, 0)
    ctx.lineTo(s * 0.76, s * 0.42)
    ctx.lineTo(s * 0.16, s * 0.34)
    ctx.lineTo(0, s * 0.88)
    ctx.lineTo(-s * 0.16, s * 0.34)
    ctx.lineTo(-s * 0.76, s * 0.42)
    ctx.lineTo(-s * 0.44, 0)
    ctx.lineTo(-s * 0.85, -s * 0.46)
    ctx.lineTo(-s * 0.24, -s * 0.38)
    ctx.closePath()
    ctx.fill()
  } else if (shape === 'ginkgo') {
    const s = size * 0.95
    ctx.beginPath()
    ctx.moveTo(0, s * 0.28)
    ctx.lineTo(-s * 1.02, -s * 0.36)
    ctx.bezierCurveTo(-s * 0.88, -s * 0.72, -s * 0.42, -s * 0.84, -s * 0.08, -s * 0.80)
    ctx.lineTo(0, -s * 0.73)
    ctx.lineTo(s * 0.08, -s * 0.80)
    ctx.bezierCurveTo(s * 0.42, -s * 0.84, s * 0.88, -s * 0.72, s * 1.02, -s * 0.36)
    ctx.closePath()
    ctx.fill()
    // 标志性细长银杏叶柄
    ctx.fillRect(-s * 0.06, s * 0.24, s * 0.12, s * 0.68)
  } else if (shape === 'rain') {
    ctx.fillRect(-size * 0.1, -size * 1.5, size * 0.2, size * 3)
  } else {
    ctx.beginPath()
    ctx.arc(0, 0, size * (shape === 'snow' ? 0.55 : 0.42), 0, Math.PI * 2)
    ctx.fill()
  }
}

/** 3D 空间穿梭专属的径向光流 + 一室一景微粒 Canvas 层与无框空气字幕（空闲时 0 帧开销） */
export function PortalOverlay() {
  const { enabled, portalActive, portalTelemetryRef } = useMuseum()
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const titleWrapRef = useRef<HTMLDivElement>(null)
  const subtitleRef = useRef<HTMLElement>(null)
  const headingRef = useRef<HTMLElement>(null)
  const waitRef = useRef<HTMLSpanElement>(null)
  const seedsRef = useRef<ReturnType<typeof createSeeds> | null>(null)

  useEffect(() => {
    if (!enabled || !portalActive) return
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    if (!seedsRef.current) seedsRef.current = createSeeds()

    let width = 1
    let height = 1
    let dpr = 1
    const resize = () => {
      dpr = Math.min(window.devicePixelRatio || 1, 1.5)
      width = window.innerWidth || 1
      height = window.innerHeight || 1
      canvas.width = Math.round(width * dpr)
      canvas.height = Math.round(height * dpr)
    }
    resize()
    window.addEventListener('resize', resize)

    let raf = 0
    let last = performance.now()
    let flowClock = 0
    let lastAlbumId: string | undefined = '__init__'
    let theme = resolveWarpTheme(portalTelemetryRef.current.targetAlbumId)

    const renderFrame = (now: number) => {
      const dt = Math.min((now - last) / 1000, 0.08)
      last = now
      const tel = portalTelemetryRef.current

      if (tel.targetAlbumId !== lastAlbumId) {
        lastAlbumId = tel.targetAlbumId
        theme = resolveWarpTheme(tel.targetAlbumId)
        if (subtitleRef.current) subtitleRef.current.textContent = theme.subtitle
        if (headingRef.current) headingRef.current.textContent = theme.title
        if (titleWrapRef.current) titleWrapRef.current.dataset.dark = String(theme.dark)
      }

      // 推进光流时间（入室正向外涌，退室柔和内敛，弱网巡航时保持轻盈低速流动）
      const speedMul = tel.waiting ? 0.55 : 0.75 + tel.warp * 1.45
      flowClock += dt * speedMul * (tel.direction === 'exit' ? -0.78 : 1)

      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      ctx.clearRect(0, 0, width, height)

      const diag = Math.hypot(width, height) * 0.62
      const vanishX = tel.direction === 'switch'
        ? width * (0.5 - tel.sideSign * 0.16)
        : width * 0.5
      const vanishY = height * 0.48

      // 1. 峰值呼吸光晕核 + 边缘柔暗角（平滑包裹场景置换，绝不生硬闪白）
      if (tel.veil > 0.004 || tel.warp > 0.01) {
        const veilAlpha = Math.max(tel.veil, tel.warp * 0.22)
        const grad = ctx.createRadialGradient(vanishX, vanishY, diag * 0.06, vanishX, vanishY, diag * 1.15)
        grad.addColorStop(0, theme.veilCore)
        grad.addColorStop(0.58, theme.veilEdge)
        grad.addColorStop(1, theme.veilEdge)
        ctx.save()
        ctx.globalAlpha = Math.min(1, veilAlpha)
        ctx.fillStyle = grad
        ctx.fillRect(0, 0, width, height)
        ctx.restore()
      }

      if (!tel.quietFade && tel.warp > 0.015) {
        const { rays, motifs } = seedsRef.current!

        // 2. 边缘轻暗角吸力（增强空间推进纵深）
        const vig = ctx.createRadialGradient(vanishX, vanishY, diag * 0.28, vanishX, vanishY, diag * 1.08)
        vig.addColorStop(0, 'rgba(0,0,0,0)')
        vig.addColorStop(1, theme.dark
          ? `rgba(4, 10, 16, ${0.42 * tel.warp})`
          : `rgba(24, 34, 28, ${0.14 * tel.warp})`)
        ctx.fillStyle = vig
        ctx.fillRect(0, 0, width, height)

        // 夏厅额外叠加极克制的竖向光栅日光丝韵律
        if (theme.louvered) {
          ctx.save()
          const bands = 14
          for (let i = 0; i < bands; i++) {
            const p = ((i / bands + flowClock * 0.16) % 1 + 1) % 1
            const bx = p * width
            const alpha = Math.sin(p * Math.PI) * 0.14 * tel.warp
            ctx.fillStyle = `rgba(${theme.rayA}, ${alpha})`
            ctx.fillRect(bx, 0, Math.max(2, width * 0.012), height)
          }
          ctx.restore()
        }

        // 3. 径向速度光丝
        ctx.save()
        ctx.lineCap = 'round'
        for (const r of rays) {
          const depth = ((r.phase + flowClock * r.speed) % 1 + 1) % 1
          const eased = depth * depth
          const r0 = diag * (0.08 + eased * 0.92)
          const r1 = r0 + diag * r.length * (0.35 + tel.warp * 0.85) * (0.4 + depth)
          const cos = Math.cos(r.angle)
          const sin = Math.sin(r.angle)
          const x0 = vanishX + cos * r0
          const y0 = vanishY + sin * r0
          const x1 = vanishX + cos * r1
          const y1 = vanishY + sin * r1
          const alpha = Math.sin(depth * Math.PI) * tel.warp * (theme.dark ? 0.56 : 0.48)
          if (alpha < 0.01) continue
          const lineGrad = ctx.createLinearGradient(x0, y0, x1, y1)
          const rgb = r.alt ? theme.rayB : theme.rayA
          lineGrad.addColorStop(0, `rgba(${rgb}, 0)`)
          lineGrad.addColorStop(0.55, `rgba(${rgb}, ${alpha})`)
          lineGrad.addColorStop(1, `rgba(${rgb}, 0)`)
          ctx.strokeStyle = lineGrad
          ctx.lineWidth = r.width * (0.55 + depth * 0.9)
          ctx.beginPath()
          ctx.moveTo(x0, y0)
          ctx.lineTo(x1, y1)
          ctx.stroke()
        }
        ctx.restore()

        // 4. 一室一景 3D 透视加速掠过微粒（花瓣 / 竹叶 / 红枫 / 柔雪 / 光点）
        ctx.save()
        for (const m of motifs) {
          const depth = ((m.phase + flowClock * m.speed * 0.92) % 1 + 1) % 1
          const dist = diag * (0.10 + Math.pow(depth, 1.75) * 1.05)
          const mx = vanishX + Math.cos(m.angle) * dist
          const my = vanishY + Math.sin(m.angle) * dist
          const alpha = Math.sin(depth * Math.PI) * tel.warp * (0.38 + 0.45 * depth)
          if (alpha < 0.015) continue
          const sz = m.size * (0.35 + depth * 1.35)
          ctx.save()
          ctx.translate(mx, my)
          ctx.rotate(m.angle + flowClock * m.spin)
          ctx.fillStyle = `rgba(${m.alt ? theme.motifB : theme.motifA}, ${alpha})`
          drawMotif(ctx, theme.shape, sz)
          ctx.restore()
        }
        ctx.restore()
      }

      // 4.5 亮色无框空气字幕背后极柔羽化暖白空气光晕（零底框/零白胶囊，确保深色文字在复杂 3D 背景前清晰可读）
      if (!theme.dark && tel.titleAlpha > 0.01) {
        const rx = Math.max(width * 0.32, 260)
        const ry = Math.max(height * 0.22, 140)
        const haloR = Math.max(rx, ry)
        const halo = ctx.createRadialGradient(width * 0.5, height * 0.5, 0, width * 0.5, height * 0.5, haloR)
        halo.addColorStop(0, `rgba(253, 248, 236, ${(0.88 * tel.titleAlpha).toFixed(3)})`)
        halo.addColorStop(0.52, `rgba(252, 246, 232, ${(0.52 * tel.titleAlpha).toFixed(3)})`)
        halo.addColorStop(1, 'rgba(252, 246, 232, 0)')
        ctx.save()
        ctx.fillStyle = halo
        ctx.fillRect(0, 0, width, height)
        ctx.restore()
      }

      // 5. 同步极简无框空气字幕（零底框，随景深柔和虚实浮动）
      if (titleWrapRef.current) {
        titleWrapRef.current.style.opacity = String(tel.titleAlpha.toFixed(3))
        titleWrapRef.current.style.transform = `scale(${tel.titleScale.toFixed(4)})`
        titleWrapRef.current.style.filter = tel.titleBlur > 0.15 ? `blur(${tel.titleBlur.toFixed(2)}px)` : 'none'
      }
      if (waitRef.current) {
        waitRef.current.style.opacity = tel.waiting ? '0.68' : '0'
      }

      raf = requestAnimationFrame(renderFrame)
    }

    raf = requestAnimationFrame(renderFrame)
    return () => {
      cancelAnimationFrame(raf)
      window.removeEventListener('resize', resize)
    }
  }, [enabled, portalActive, portalTelemetryRef])

  if (!enabled || !portalActive) return null

  return (
    <div className="portal-overlay" aria-hidden>
      <canvas ref={canvasRef} className="portal-canvas" />
      <div ref={titleWrapRef} className="portal-air-title" data-dark="false">
        <small ref={subtitleRef} />
        <strong ref={headingRef} />
        <span ref={waitRef} className="portal-wait">载入光影空间…</span>
      </div>
    </div>
  )
}
