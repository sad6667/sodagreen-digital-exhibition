import { readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'

const models = 'public/models'

describe('v4 展馆资产', () => {
  it.each(['museum_architecture', 'plinth_standard', 'plinth_pond'])('%s.glb 包含 glTF 2.0 网格和二进制数据', (name) => {
    const file = readFileSync(join(models, name + '.glb'))
    expect(file.toString('latin1', 0, 4)).toBe('glTF')
    expect(file.readUInt32LE(4)).toBe(2)
    expect(file.readUInt32LE(8)).toBe(file.length)
    expect(file.toString('latin1', 16, 20)).toBe('JSON')
    const bin = 20 + file.readUInt32LE(12)
    const gltf = JSON.parse(file.toString('utf8', 20, bin))
    expect(gltf.asset.version).toBe('2.0')
    expect(gltf.meshes.length).toBeGreaterThan(0)
    expect(file.toString('latin1', bin + 4, bin + 8)).toBe('BIN\0')
    expect(file.readUInt32LE(bin)).toBeGreaterThan(0)
    expect(bin + 8 + file.readUInt32LE(bin)).toBe(file.length)
  })

  it.each(['court', 'east', 'gardens', 'pond', 'roof'])('%s.webp 包含完整的 WebP 图像块', (name) => {
    const file = readFileSync(join(models, 'lightmaps', name + '.webp'))
    expect(file.toString('latin1', 0, 4)).toBe('RIFF')
    expect(file.readUInt32LE(4) + 8).toBe(file.length)
    expect(file.toString('latin1', 8, 12)).toBe('WEBP')

    // 扩展 WebP 中图像前可有 VP8X、ICCP 等块，奇数长度的块尾补一字节。
    let hasImage = false
    for (let offset = 12; offset < file.length;) {
      const type = file.toString('latin1', offset, offset + 4)
      const size = file.readUInt32LE(offset + 4)
      const data = offset + 8
      offset = data + size + (size % 2)
      expect(offset).toBeLessThanOrEqual(file.length)
      if (type === 'VP8 ') {
        expect(size).toBeGreaterThan(10)
        expect(file.toString('hex', data + 3, data + 6)).toBe('9d012a')
        hasImage = true
      } else if (type === 'VP8L') {
        expect(size).toBeGreaterThan(5)
        expect(file[data]).toBe(0x2f)
        hasImage = true
      }
    }
    expect(hasImage).toBe(true)
  })

  it('public/models 含全部子目录不超过 15 MB', () => {
    const bytes = readdirSync(models, { recursive: true, encoding: 'utf8' }).reduce((total, path) => {
      const entry = statSync(join(models, path))
      return total + (entry.isFile() ? entry.size : 0)
    }, 0)
    expect(bytes).toBeLessThanOrEqual(15_000_000)
  })

  it.each(['draco_decoder.js', 'draco_decoder.wasm', 'draco_wasm_wrapper.js'])('%s 与当前 three 的 glTF 解码器一致', (name) => {
    const local = readFileSync(join('public/draco', name))
    const source = readFileSync(join('node_modules/three/examples/jsm/libs/draco/gltf', name))
    expect(local.length).toBeGreaterThan(0)
    if (name.endsWith('.wasm')) {
      expect(local.equals(source)).toBe(true)
    } else {
      // Windows Git 检出时可能自动转换换行符。
      expect(local.toString().replaceAll('\r\n', '\n')).toBe(source.toString().replaceAll('\r\n', '\n'))
    }
  })
})
