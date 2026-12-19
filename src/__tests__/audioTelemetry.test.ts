import { afterEach, describe, expect, it, vi } from 'vitest'
import { AudioTelemetryReader } from '../context/audioTelemetry'

const origin = 'https://museum.test'
const media = () => ({ crossOrigin: null } as HTMLAudioElement)

function fixture() {
  const source = { connect: vi.fn(), disconnect: vi.fn() }
  const analyser = {
    fftSize: 0,
    smoothingTimeConstant: 0,
    disconnect: vi.fn(),
    getByteFrequencyData: vi.fn((bins: Uint8Array) => {
      bins.fill(255, 0, 2)
      bins.fill(102, 2, 22)
      bins.fill(0, 22)
    }),
  }
  const context = {
    state: 'running',
    sampleRate: 48000,
    destination: {},
    createMediaElementSource: vi.fn(() => source),
    createAnalyser: vi.fn(() => analyser),
    resume: vi.fn(async () => {}),
    close: vi.fn(async () => {}),
  }
  const createContext = vi.fn(class { constructor() { return context } })
  vi.stubGlobal('AudioContext', createContext)
  vi.stubGlobal('location', new URL(origin))
  vi.stubGlobal('document', { baseURI: origin + '/album/1' })
  return { reader: new AudioTelemetryReader(), createContext, context, source, analyser }
}

afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

describe('音乐声场', () => {
  it.each([
    'https://audio-ssl.itunes.apple.com/preview.m4a',
    '//cdn.test/preview.m4a',
    'https://museum.test.other.test/audio',
    'https://museum.test@other.test/audio',
    'https://museum.test:444/audio',
    'blob:https://other.test/file',
  ])('外部源 %s 始终原生播放，仅播放中提供呼吸包络', async url => {
    const { reader, context, createContext } = fixture()
    const audio = media()
    reader.attach(audio, url)
    expect(audio.src).toBe(url)
    expect(audio.crossOrigin).toBeNull()
    expect(reader.getAudioTelemetry().energy).toBe(0)
    await reader.resume()
    reader.playing = true
    const now = vi.spyOn(performance, 'now').mockReturnValue(0)
    const { energy, isRealSpectrum } = reader.getAudioTelemetry()
    expect(isRealSpectrum).toBe(false)
    expect(energy).toBeGreaterThan(0)
    now.mockReturnValue(500)
    expect(reader.getAudioTelemetry().energy).not.toBe(energy)
    reader.playing = false
    expect(reader.getAudioTelemetry().energy).toBe(0)
    expect(context.createMediaElementSource).not.toHaveBeenCalled()
    expect(createContext).not.toHaveBeenCalled()
  })

  it.each(['/audio/01.m4a', origin + '/audio/01.m4a', 'blob:' + origin + '/file'])(
    '同源 %s 读取实际频带、直连输出，恢复播放不重复连接', async url => {
      const { reader, context, source, analyser } = fixture()
      const audio = media()
      const read = reader.getAudioTelemetry
      reader.attach(audio, url)
      await reader.resume()
      expect(context.createMediaElementSource).toHaveBeenCalledExactlyOnceWith(audio)
      expect(source.connect.mock.calls).toEqual([[context.destination], [analyser]])
      expect(analyser).toMatchObject({ fftSize: 256, smoothingTimeConstant: 0.84 })
      expect(read().energy).toBe(0)
      reader.playing = true
      expect(read()).toMatchObject({ bass: 1, mid: 0.4, treble: 0, isRealSpectrum: true })
      expect(read().energy).toBeCloseTo(0.56)
      reader.playing = false
      expect(read().energy).toBe(0)
      reader.attach(media(), '//other.test/preview')
      reader.playing = true
      expect(read().isRealSpectrum).toBe(false)
      expect(source.disconnect).toHaveBeenCalledOnce()
      expect(analyser.disconnect).toHaveBeenCalledOnce()
      expect(context.createMediaElementSource).toHaveBeenCalledOnce()
      reader.dispose()
      expect(context.close).toHaveBeenCalledOnce()
      expect(read().energy).toBe(0)
    },
  )

  it('手势内立即请求恢复，异步返回时不会接管已切换的音源', async () => {
    const { reader, context } = fixture()
    context.state = 'suspended'
    reader.attach(media(), '/audio/01.m4a')
    expect(context.resume).toHaveBeenCalledOnce()
    reader.attach(media(), 'https://other.test/preview')
    context.state = 'running'
    await Promise.resolve()
    expect(context.createMediaElementSource).not.toHaveBeenCalled()
  })

  it('恢复失败时保留原生输出，下一次手势可重试', async () => {
    const { reader, context } = fixture()
    context.state = 'suspended'
    context.resume.mockRejectedValueOnce(new Error('blocked'))
    reader.attach(media(), '/audio/01.m4a')
    await Promise.resolve()
    reader.playing = true
    expect(context.createMediaElementSource).not.toHaveBeenCalled()
    expect(reader.getAudioTelemetry().isRealSpectrum).toBe(false)
    context.resume.mockImplementationOnce(async () => { context.state = 'running' })
    await reader.resume()
    expect(reader.getAudioTelemetry().isRealSpectrum).toBe(true)
  })

  it('频谱读取失败仅停用分析，保留连接到扬声器的音频', () => {
    const { reader, analyser, source } = fixture()
    reader.attach(media(), '/audio/01.m4a')
    reader.playing = true
    analyser.getByteFrequencyData.mockImplementationOnce(() => { throw new Error('unavailable') })
    expect(reader.getAudioTelemetry().isRealSpectrum).toBe(false)
    expect(reader.getAudioTelemetry().energy).toBeGreaterThan(0)
    expect(source.disconnect).not.toHaveBeenCalled()
  })
})
