import type { ParticlePreset } from '../../types/exhibition'

type Brush = (c: CanvasRenderingContext2D, t: number, i: number, r: number) => void
const tau = Math.PI * 2
function oval(c: CanvasRenderingContext2D, w: number, h = w) {
  c.beginPath()
  c.ellipse(0, 0, w, h, 0, 0, tau)
  c.fill()
}

export const presets: Record<ParticlePreset, { speed: number; drift: number; brush: Brush }> = {
  firefly: {
    speed: -6,
    drift: 2,
    brush(c, t, i, r) {
      c.globalAlpha *= 0.5 + 0.45 * Math.sin(t * 1.2 + i)
      oval(c, r)
      c.globalAlpha *= 0.18
      oval(c, r * 3)
    },
  },
  pollen: {
    speed: 9,
    drift: 6,
    brush(c, t, i, r) {
      c.rotate(i + t)
      oval(c, i % 5 ? r : r * 3, r * (0.6 + 0.35 * Math.cos(i + t)))
    },
  },
  heat: {
    speed: -28,
    drift: 1,
    brush(c, t, i, r) {
      c.globalAlpha *= 0.65 + 0.32 * Math.sin(t * 3 + i)
      c.rotate(Math.sin(t * 3 + i) * 0.3)
      oval(c, r * 0.5, r * 1.9)
    },
  },
  leaves: {
    speed: 22,
    drift: 16,
    brush(c, t, i, r) {
      c.rotate(i + t * 0.7)
      c.scale(r * 0.6, r * (0.3 + 0.5 * Math.sin(t + i)))
      c.beginPath()
      c.moveTo(-6, 0)
      c.quadraticCurveTo(-3, -5, 5, -5)
      c.lineTo(4, -0.5)
      c.lineTo(6, 4)
      c.quadraticCurveTo(-2, 5, -6, 0)
      c.fill()
      c.fillRect(-9, -0.25, 4, 0.5)
    },
  },
  snow: {
    speed: 16,
    drift: -3,
    brush(c, t, i, r) {
      c.fillStyle = 'white'
      c.globalAlpha *= 0.6 + 0.3 * Math.cos(i + t)
      oval(c, r * 1.5)
    },
  },
  rain: {
    speed: 235,
    drift: -35,
    brush(c, _t, _i, r) {
      c.lineWidth = 0.6
      c.beginPath()
      c.moveTo(0, 0)
      c.lineTo(-2 * r, 13 * r)
      c.stroke()
    },
  },
}
