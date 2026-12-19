import * as THREE from 'three'
import type { AlbumEntry } from '../types/exhibition'

type GrooveTextures = {
  normalMap: THREE.CanvasTexture
  roughnessMap: THREE.CanvasTexture
  anisotropyMap: THREE.CanvasTexture
}

function surface(width: number, height = width) {
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('无法生成展台纹理')
  return ctx
}

function print(ctx: CanvasRenderingContext2D) {
  const texture = new THREE.CanvasTexture(ctx.canvas)
  texture.colorSpace = THREE.SRGBColorSpace
  return texture
}

// 十二个展台共用一组线性数据纹理。释放场景时同时解除缓存引用。
let grooves: GrooveTextures | undefined
export function vinylMaps(): GrooveTextures {
  if (grooves) return grooves
  const size = 768
  const relief = surface(size)
  const finish = surface(size)
  const grain = surface(size)
  const normals = relief.createImageData(size, size)
  const roughness = finish.createImageData(size, size)
  const directions = grain.createImageData(size, size)
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const i = 4 * (y * size + x)
      const dx = x + 0.5 - size / 2
      const dy = size / 2 - y - 0.5
      const r = Math.sqrt(dx * dx + dy * dy)
      const radius = r / (size / 2)
      const gap = radius > 0.97 || radius < 0.38 || (radius * 11) % 1 < 0.07
      const gradient = Math.sin(r * 2.02) * (gap ? 0.035 : 0.26)
      const nx = dx / r
      const ny = dy / r
      normals.data[i] = 127.5 * (1 + nx * gradient)
      normals.data[i + 1] = 127.5 * (1 + ny * gradient)
      normals.data[i + 2] = 127.5 * (1 + Math.sqrt(1 - gradient * gradient))
      normals.data[i + 3] = 255
      roughness.data[i + 1] = gap ? 76 : 162 + 32 * Math.cos(r * 2.02) + 15 * Math.sin(r * 0.25)
      roughness.data[i + 3] = 255
      // 方向独立于法线斜率，远看时即使沟槽被 mipmap 抹平也保留扇形反光。
      directions.data[i] = 127.5 * (1 + nx)
      directions.data[i + 1] = 127.5 * (1 + ny)
      directions.data[i + 2] = gap ? 76 : 255
      directions.data[i + 3] = 255
    }
  }
  relief.putImageData(normals, 0, 0)
  finish.putImageData(roughness, 0, 0)
  grain.putImageData(directions, 0, 0)
  const normalMap = new THREE.CanvasTexture(relief.canvas)
  normalMap.addEventListener('dispose', () => {
    if (grooves?.normalMap === normalMap) grooves = undefined
  })
  grooves = {
    normalMap,
    roughnessMap: new THREE.CanvasTexture(finish.canvas),
    anisotropyMap: new THREE.CanvasTexture(grain.canvas),
  }
  return grooves
}

function jacketPrint(album: AlbumEntry, reverse: boolean) {
  const ctx = surface(512)
  const art = album.coverArt
  const [paper, ink, accent] = reverse && art.reissuePalette ? art.reissuePalette : art.palette
  ctx.fillStyle = paper
  ctx.fillRect(0, 0, 512, 512)
  ctx.strokeStyle = ink
  for (let r = 104; r < 179; r += 7) {
    ctx.beginPath()
    ctx.arc(256, 243, r, 0, 2 * Math.PI)
    ctx.stroke()
  }
  ctx.textAlign = 'center'
  ctx.fillStyle = accent
  ctx.font = '76px serif'
  ctx.fillText(reverse && art.reissueMonogram ? art.reissueMonogram : art.monogram, 256, 266, 186)
  ctx.font = '26px serif'
  ctx.fillText(album.title, 256, 460, 450)
  ctx.font = '15px sans-serif'
  ctx.fillText(album.enTitle.toUpperCase(), 256, 46, 450)
  return ctx.canvas
}

export function albumCover(album: AlbumEntry, reverse: boolean, anisotropy: number) {
  const url = '/covers/' + album.id + (reverse ? '-reissue' : '') + '.jpg'
  const texture: THREE.Texture = reverse && !album.reissue
    ? new THREE.CanvasTexture(jacketPrint(album, true))
    : new THREE.TextureLoader().load(url, undefined, undefined, () => {
        // 保留贴图引用，封套和盘心同步回退。
        texture.image = jacketPrint(album, reverse)
        texture.needsUpdate = true
      })
  texture.colorSpace = THREE.SRGBColorSpace
  texture.anisotropy = anisotropy
  return texture
}

export function plaqueMap(album: AlbumEntry) {
  const ctx = surface(768, 128)
  ctx.fillStyle = '#d4b486'
  ctx.fillRect(0, 0, 768, 128)
  ctx.strokeStyle = '#765836'
  ctx.strokeRect(7, 7, 754, 114)
  ctx.fillStyle = '#34281d'
  ctx.font = '66px Georgia, serif'
  ctx.fillText(String(album.curationOrder).padStart(2, '0'), 32, 85)
  ctx.fillRect(135, 24, 1, 80)
  ctx.font = 'bold 36px "Songti SC", serif'
  ctx.fillText(album.title, 162, 58, 392)
  ctx.font = '18px Georgia, serif'
  ctx.fillText(album.enTitle.toUpperCase(), 164, 93, 400)
  ctx.textAlign = 'right'
  ctx.font = '32px Georgia, serif'
  ctx.fillText(album.originalYear, 733, 76, 155)
  return print(ctx)
}

export function silverPrint() {
  const ctx = surface(384)
  ctx.translate(192, 192)
  ctx.fillStyle = '#273741'
  ctx.font = 'bold 16px Georgia, serif'
  ctx.textAlign = 'center'
  for (let i = 0; i < 4; i++) {
    ctx.fillText('DISC  2', 0, -123)
    ctx.fillRect(-1, -165, 2, 13)
    ctx.rotate(Math.PI / 2)
  }
  return print(ctx)
}

// 用矩形到边缘的距离烘焙柔和的接触阴影，长条支架也能有平直的暗部。
export function contactMap() {
  const ctx = surface(128)
  const shade = ctx.createImageData(128, 128)
  for (let y = 0; y < 128; y++) {
    for (let x = 0; x < 128; x++) {
      const u = Math.max(0, Math.abs(x - 63.5) - 12) / 51
      const v = Math.max(0, Math.abs(y - 63.5) - 12) / 51
      shade.data[(y * 128 + x) * 4 + 3] = 255 * Math.max(0, 1 - Math.sqrt(u * u + v * v)) ** 1.45
    }
  }
  ctx.putImageData(shade, 0, 0)
  return print(ctx)
}

export function wallMap(album: AlbumEntry) {
  const ctx = surface(640, 756)
  const [shadow, mid, light] = album.coverArt.palette
  const permanent = album.hall === 'prelude'
  const live = album.id === 'live-chronicles'
  const glaze = ctx.createRadialGradient(320, 270, 0, 320, 370, 470)
  glaze.addColorStop(0, permanent ? '#fff1d5' : live ? '#335264' : mid)
  glaze.addColorStop(1, permanent ? '#988b7a' : live ? '#101627' : shadow)
  ctx.fillStyle = glaze
  ctx.fillRect(0, 0, 640, 756)
  ctx.strokeStyle = light
  ctx.globalAlpha = 0.52
  ctx.strokeRect(18, 12, 604, 739)
  ctx.beginPath()
  ctx.moveTo(40, 116)
  ctx.lineTo(240, 116)
  ctx.moveTo(400, 116)
  ctx.lineTo(600, 116)
  ctx.stroke()
  ctx.fillStyle = permanent ? '#443523' : light
  ctx.textAlign = 'center'
  ctx.globalAlpha = 0.9
  ctx.font = '98px Georgia, serif'
  ctx.fillText(String(album.curationOrder).padStart(2, '0'), 320, 145)
  ctx.font = '19px Georgia, serif'
  ctx.fillText(album.enTitle.toUpperCase(), 320, 194, 530)
  ctx.globalAlpha = 0.24
  for (let i = 0; i < 5; i++) {
    ctx.beginPath()
    ctx.arc(320, 485, 214 + i * 7, 0, 2 * Math.PI)
    ctx.stroke()
  }
  if (live) {
    for (let i = 0; i < 350; i++) {
      const x = Math.random() * 640
      const y = Math.random() * 756
      const size = 2 + Math.random() * 5
      const star = ctx.createRadialGradient(x, y, 0, x, y, size)
      star.addColorStop(0, '#fff')
      star.addColorStop(0.22, '#f6fff9bb')
      star.addColorStop(1, '#e3fff100')
      ctx.globalAlpha = 0.3 + Math.random() * 0.7
      ctx.fillStyle = star
      ctx.fillRect(x - size, y - size, size * 2, size * 2)
    }
  }
  return print(ctx)
}
