import * as THREE from 'three'
import type { ParticlePreset } from '../types/exhibition'

function canvas2D(size: number) {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = size
  const context = canvas.getContext('2d')
  if (!context) throw new Error('无法生成展馆材质贴图')
  return context
}

export type SpriteKind = ParticlePreset | 'petal'

export function particleMap(kind: SpriteKind) {
  const ctx = canvas2D(96)
  ctx.translate(48, 48)
  if (kind === 'leaves' || kind === 'petal') {
    const shape = kind === 'leaves'
      ? 'M0 -41 L7 -22 L15 -28 L12 -7 L32 -18 L29 -8 L42 -6 L24 10 L28 15 L3 21 L2 39 L-2 39 L-3 21 L-28 15 L-24 10 L-42 -6 L-29 -8 L-32 -18 L-12 -7 L-15 -28 L-7 -22 Z'
      : 'M0 -28 C20 -48 43 -10 0 39 C-43 -10 -20 -48 0 -28'
    const gradient = ctx.createLinearGradient(-32, -32, 26, 22)
    gradient.addColorStop(0, '#ffffff')
    gradient.addColorStop(1, '#ffffff65')
    ctx.fillStyle = gradient
    ctx.shadowBlur = 4
    ctx.shadowColor = '#ffffffad'
    ctx.filter = 'blur(1px)'
    ctx.fill(new Path2D(shape))
  } else {
    if (kind === 'rain') ctx.scale(0.23, 1)
    const glow = ctx.createRadialGradient(0, 0, 0, 0, 0, 46)
    glow.addColorStop(0, '#ffffff')
    glow.addColorStop(kind === 'snow' ? 0.46 : 0.16, '#ffffffcc')
    glow.addColorStop(0.62, '#ffffff24')
    glow.addColorStop(1, '#ffffff00')
    ctx.fillStyle = glow
    ctx.fillRect(-48, -48, 96, 96)
  }
  return new THREE.CanvasTexture(ctx.canvas)
}
