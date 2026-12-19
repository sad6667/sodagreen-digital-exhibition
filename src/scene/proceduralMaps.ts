import * as THREE from 'three'
import type { ParticlePreset } from '../types/exhibition'

export { vinylMaps } from './vinylMaps'

function canvas2D(size: number) {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = size
  const context = canvas.getContext('2d')
  if (!context) throw new Error('无法生成展馆材质贴图')
  return context
}

// 线性灰度图，细砂颗粒叠加几层周期石纹，使重复铺设的边缘连续。
export function stoneMap(): THREE.CanvasTexture {
  const ctx = canvas2D(512)
  const image = ctx.createImageData(512, 512)
  for (let y = 0; y < 512; y++) {
    const v = y * Math.PI / 256
    for (let x = 0; x < 512; x++) {
      const u = x * Math.PI / 256
      const vein = Math.sin(4 * u + 8 * v + Math.sin(3 * v) + 0.6 * Math.sin(u * 7 + v * 15))
      const gray = 178 + 22 * vein + 13 * Math.sin(9 * u + v * 17) + 90 * (Math.random() - 0.5)
      const index = (y * 512 + x) * 4
      image.data[index] = image.data[index + 1] = image.data[index + 2] = gray
      image.data[index + 3] = 255
    }
  }
  ctx.putImageData(image, 0, 0)
  const texture = new THREE.CanvasTexture(ctx.canvas)
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping
  return texture
}

// 圆形地坪采用平面 UV，一张静态光照图容纳嵌缝、柱脚与展台的接触阴影。
export function pavementMap(radius: number, plinthRadius: number) {
  const ctx = canvas2D(1024)
  ctx.translate(512, 512)
  ctx.scale(512 / radius, 512 / radius)
  const wash = ctx.createRadialGradient(0, 0, 4, 0, 0, radius)
  wash.addColorStop(0, '#989898')
  wash.addColorStop(0.11, '#ffffff')
  wash.addColorStop(0.4, '#dedede')
  wash.addColorStop(0.9, '#b7b7b7')
  wash.addColorStop(1, '#767676')
  ctx.fillStyle = wash
  ctx.fillRect(-radius, -radius, 2 * radius, 2 * radius)

  function shadow(x: number, y: number, width: number, height: number) {
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(width, height)
    const gradient = ctx.createRadialGradient(0, 0, 0, 0, 0, 1)
    gradient.addColorStop(0, 'rgba(0,0,0,.92)')
    gradient.addColorStop(0.42, 'rgba(0,0,0,.56)')
    gradient.addColorStop(1, 'rgba(0,0,0,0)')
    ctx.fillStyle = gradient
    ctx.fillRect(-1, -1, 2, 2)
    ctx.restore()
  }
  ctx.lineWidth = 0.014
  ctx.strokeStyle = 'rgba(30,26,20,.65)'
  for (const r of [5.55, 6.2, 8, 10, 12, 15, 17.7]) {
    ctx.beginPath()
    ctx.arc(0, 0, r, 0, Math.PI * 2)
    ctx.stroke()
  }
  for (let i = 0; i < 24; i++) {
    if (i % 2 === 0) shadow(0, -plinthRadius, 2.15, 1.35)
    ctx.rotate(Math.PI / 24)
    shadow(0, -17.95, 0.77, 0.96)
    ctx.beginPath()
    ctx.moveTo(0, -5.55)
    ctx.lineTo(0, -radius)
    ctx.stroke()
    ctx.rotate(Math.PI / 24)
  }
  return new THREE.CanvasTexture(ctx.canvas)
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
