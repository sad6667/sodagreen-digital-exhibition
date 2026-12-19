function bake(fiber: boolean) {
  const tile = document.createElement('canvas')
  tile.width = tile.height = 128
  const ctx = tile.getContext('2d')!
  const pixels = ctx.createImageData(128, 128)
  for (let i = 0; i < pixels.data.length; i += 4) {
    const value = Math.random() > 0.52 ? 255 : 0
    pixels.data.fill(value, i, i + 3)
    pixels.data[i + 3] = Math.random() * (fiber ? 9 : 14)
  }
  ctx.putImageData(pixels, 0, 0)
  if (fiber) {
    ctx.strokeStyle = '#50381212'
    ctx.lineWidth = 0.42
    for (let i = 0; i < 210; i++) {
      const x = Math.random() * 128,
        y = Math.random() * 128
      ctx.beginPath()
      ctx.moveTo(x, y)
      ctx.quadraticCurveTo(x + 1, y + 2, x + Math.random() * 6, y + Math.random() * 7 - 4)
      ctx.stroke()
    }
  }
  return 'url(' + tile.toDataURL() + ')'
}

export const textures = {
  paper: bake(true),
  grain: bake(false),
  glass: 'linear-gradient(125deg,#aacdf812, transparent 33%, #d4ebff06)',
  clean: 'none',
}
