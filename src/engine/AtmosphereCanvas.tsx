import { useEffect, useRef } from 'react'
import { presets } from './particles'
import type { AlbumTheme } from '../types/exhibition'

export function AtmosphereCanvas({ theme }: { theme: AlbumTheme }) {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const canvas = ref.current!
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    const { speed, drift, brush } = presets[theme.particle]
    const dots = Array.from({ length: 74 }, () => ({
      x: Math.random(),
      y: Math.random(),
      r: Math.random() * 1.7 + 0.6,
    }))
    let w = 0,
      h = 0,
      frame = 0,
      t = 0,
      last = 0
    function resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      w = window.innerWidth
      h = window.innerHeight
      canvas.width = w * dpr
      canvas.height = h * dpr
      ctx!.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    function draw(now: number) {
      t += Math.min(50, now - last) / 1000
      last = now
      const c = ctx!
      c.clearRect(0, 0, w, h)
      c.fillStyle = c.strokeStyle = theme.accent
      const count = w < 768 ? dots.length / 2 : dots.length
      for (let i = 0; i < count; i++) {
        const { x, y, r } = dots[i]
        const distance = t * (r + 0.65) * 0.6
        const a = (((x * w + drift * distance + Math.sin(i + t * 0.5) * 12) % w) + w) % w
        const b = (((y * h + speed * distance) % h) + h) % h
        c.save()
        c.translate(a, b)
        c.globalAlpha = 0.35
        brush(c, t, i, r)
        if (theme.particle === 'rain' && b < 42) {
          c.translate(-6, h - 45 - b)
          c.globalAlpha = 0.24 * (1 - b / 42)
          c.beginPath()
          c.ellipse(0, 0, b * 0.42, b * 0.09, 0, 0, Math.PI * 2)
          c.stroke()
        }
        c.restore()
      }
      frame = requestAnimationFrame(draw)
    }
    function visibility() {
      cancelAnimationFrame(frame)
      if (!document.hidden) frame = requestAnimationFrame(draw)
    }
    resize()
    visibility()
    window.addEventListener('resize', resize)
    document.addEventListener('visibilitychange', visibility)
    return () => {
      cancelAnimationFrame(frame)
      window.removeEventListener('resize', resize)
      document.removeEventListener('visibilitychange', visibility)
    }
  }, [theme])
  return <canvas ref={ref} className="fixed inset-0 w-full h-full pointer-events-none" aria-hidden />
}
