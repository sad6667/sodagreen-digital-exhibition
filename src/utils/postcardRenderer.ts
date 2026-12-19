import type { AlbumEntry, TrackItem } from '../types/exhibition'

export type PostcardRatio = '1:1' | '9:16'
export interface Postcard {
  album: AlbumEntry
  track: TrackItem
  ratio: PostcardRatio
  signature: string
}

const serif = '"Noto Serif SC", "Songti SC", "STSong", "Source Han Serif SC", serif'
let grain: HTMLCanvasElement | undefined

function texture() {
  if (grain) return grain
  grain = document.createElement('canvas')
  grain.width = grain.height = 128
  const ctx = grain.getContext('2d')!
  const pixels = ctx.createImageData(128, 128)
  // 固定种子使预览和导出使用完全相同的纸纹。
  let seed = 2005
  for (let i = 0; i < pixels.data.length; i += 4) {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
    pixels.data.fill(seed & 0x80000000 ? 255 : 0, i, i + 3)
    pixels.data[i + 3] = seed >>> 27
  }
  ctx.putImageData(pixels, 0, 0)
  return grain
}

function ornament(ctx: CanvasRenderingContext2D, { coverArt, theme }: AlbumEntry) {
  ctx.save()
  ctx.translate(860, 210)
  ctx.rotate(-.21)
  ctx.strokeStyle = theme.accent
  ctx.globalAlpha = .23
  ctx.lineWidth = 1.6
  for (let i = 0; i < 19; i++) {
    const offset = i * 16
    ctx.beginPath()
    switch (coverArt.motif) {
      case 'circle':
        ctx.arc(i * 6, -i * 3, 220 - 6 * i, 0, Math.PI * 2)
        break
      case 'rings':
        ctx.arc(0, 0, 72 + offset * .63, 0, Math.PI * 2)
        break
      case 'waves':
        ctx.moveTo(-470, offset - 180)
        ctx.bezierCurveTo(-230, offset - 340, -140, offset + 30, 310, offset - 160)
        break
      case 'grid':
        ctx.moveTo(-186, offset - 138)
        ctx.lineTo(186, offset - 138)
        ctx.moveTo(offset - 144, -184)
        ctx.lineTo(offset - 144, 184)
        break
      case 'lines':
        ctx.moveTo(-320 + offset, 218)
        ctx.lineTo(offset, -260)
        break
      case 'prism':
        ctx.rotate(.044)
        ctx.moveTo(0, -223)
        ctx.lineTo(193, 111)
        ctx.lineTo(-193, 111)
        ctx.closePath()
        break
    }
    ctx.stroke()
  }
  ctx.restore()
}

function wrapQuote(ctx: CanvasRenderingContext2D, text: string, width: number) {
  // 英文单词保持完整，左括号随下字，句末标点随上字。
  const tokens = text.match(/[“‘（《「『【(]*(?:[A-Za-z]+(?:['’][A-Za-z]+)*|.)[。，、！？：；”’）》」』】,.!?:;)]*/gu) ?? []
  const lines: string[] = []
  let line = ''
  for (const token of tokens) {
    if (line && ctx.measureText(line + token).width > width) {
      lines.push(line.trim())
      line = ''
    }
    if (line || token.trim()) line += token
  }
  if (line.trim()) lines.push(line.trim())
  return lines
}

export function renderPostcard(canvas: HTMLCanvasElement, { album, track, signature, ratio }: Postcard) {
  const { theme, coverArt } = album
  const height = ratio === '1:1' ? 1080 : 1920
  canvas.width = 1080
  canvas.height = height
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Canvas 2D 不可用')
  ctx.fillStyle = theme.bg
  ctx.fillRect(0, 0, 1080, height)
  const wash = ctx.createLinearGradient(50, height, 1000, 0)
  wash.addColorStop(0, coverArt.palette[0])
  wash.addColorStop(.45, theme.bg)
  wash.addColorStop(1, coverArt.palette[1])
  ctx.fillStyle = wash
  ctx.globalAlpha = .27
  ctx.fillRect(0, 0, 1080, height)
  ctx.fillStyle = ctx.createPattern(texture(), 'repeat') ?? theme.bg
  ctx.globalAlpha = theme.texture === 'paper' ? .52 : .72
  ctx.fillRect(0, 0, 1080, height)
  ornament(ctx, album)
  ctx.strokeStyle = theme.accent
  ctx.lineWidth = 2
  ctx.globalAlpha = .52
  ctx.strokeRect(48, 48, 984, height - 96)
  ctx.fillStyle = theme.textPrimary
  ctx.globalAlpha = 1
  ctx.font = '22px Georgia, serif'
  ctx.fillText('S O D A G R E E N    /    L Y R I C   H E R B A R I U M', 112, 143)

  const quote = track.lyricQuote ?? ''
  const size = [...quote].length > 42 ? 50 : 57
  ctx.font = '600 ' + size + 'px ' + serif
  const lines = wrapQuote(ctx, quote, 852)
  const start = height * .455 - (lines.length - 1) * size * .89
  lines.forEach((line, index) => ctx.fillText(line, 110, start + index * size * 1.78, 858))
  ctx.fillStyle = theme.accent
  ctx.font = '135px Georgia, serif'
  ctx.fillText('“', 104, start - 40)
  ctx.fillRect(112, height - 316, 78, 3)

  ctx.fillStyle = theme.textPrimary
  ctx.font = '600 37px ' + serif
  ctx.fillText(track.title, 110, height - 244, 688)
  ctx.font = '28px ' + serif
  ctx.fillText(album.title + '   /   ' + album.originalYear, 110, height - 187, 688)
  ctx.font = '25px ' + serif
  ctx.fillText(signature.trim() || '苏打绿 · 线上音乐展馆', 110, height - 111, 688)
  ctx.translate(897, height - 183)
  ctx.rotate(-.09)
  ctx.strokeStyle = ctx.fillStyle = theme.isDark ? '#f69479' : '#a43a27'
  ctx.lineWidth = 5
  ctx.strokeRect(-66, -66, 132, 132)
  ctx.lineWidth = 1
  ctx.strokeRect(-57, -57, 114, 114)
  ctx.textAlign = 'center'
  ctx.font = '600 49px ' + serif
  ctx.fillText(coverArt.monogram, 0, 7, 98)
  ctx.font = '19px ' + serif
  ctx.fillText('歌词标本馆', 0, 40)
}

export async function downloadPostcard(options: Postcard) {
  await document.fonts.ready
  const canvas = document.createElement('canvas')
  renderPostcard(canvas, options)
  const blob = await new Promise<Blob | null>(resolve => canvas.toBlob(resolve, 'image/png'))
  if (!blob?.size) throw new Error('PNG 导出失败')
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = 'sodagreen-postcard-' + options.track.title.replace(/[\\/:*?"<>|]/g, '-') +
    '-' + options.ratio.replace(':', 'x') + '.png'
  document.body.append(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(link.href), 30000)
}
