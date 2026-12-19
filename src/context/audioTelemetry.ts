export interface AudioTelemetry {
  bass: number
  mid: number
  treble: number
  energy: number
  isRealSpectrum: boolean
}

const silence: AudioTelemetry = { bass: 0, mid: 0, treble: 0, energy: 0, isRealSpectrum: false }

function canAnalyse(src: string) {
  try {
    // 用浏览器解析后的完整来源，避免把 //host/path 或同名前缀域名当作同源。
    const url = new URL(src, document.baseURI)
    return location.origin !== 'null' && url.origin === location.origin
      && ['https:', 'http:', 'blob:'].includes(url.protocol)
  } catch {
    return false
  }
}

function band(bins: Uint8Array, start: number, end: number) {
  let sum = 0
  for (let index = start; index < end; index++) sum += bins[index]
  return sum / (255 * (end - start))
}

export class AudioTelemetryReader {
  playing = false
  private context?: AudioContext
  private media?: HTMLAudioElement
  private source?: MediaElementAudioSourceNode
  private analyser?: AnalyserNode
  private bins = new Uint8Array(128)
  private frame = { ...silence }

  attach(media: HTMLAudioElement, url: string) {
    this.release()
    if (canAnalyse(url)) {
      // 若静态地址被重定向到未授权的外域，让浏览器报告加载失败，避免无声播放。
      if (!url.startsWith('blob:')) media.crossOrigin = 'anonymous'
      this.media = media
    }
    media.src = url
    void this.resume()
  }

  async resume() {
    const media = this.media
    if (!media) return
    try {
      const context = this.context ??= new AudioContext()
      // 直接在播放手势中请求恢复。未获准时保持原生播放，不能提前接管音频。
      if (context.state !== 'running') await context.resume()
      if (media !== this.media || context.state !== 'running' || this.source) return
      const analyser = context.createAnalyser()
      analyser.fftSize = 256
      analyser.smoothingTimeConstant = 0.84
      const source = context.createMediaElementSource(media)
      // 独立直连输出，分析分支失败也不影响声音。
      source.connect(context.destination)
      this.source = source
      source.connect(analyser)
      this.analyser = analyser
    } catch {
      // Web Audio 不可用或恢复被拒绝时，仍可读取平滑的呼吸包络。
    }
  }

  // 渲染循环只读取当前帧，复用对象和频谱缓冲区，不向 React 派发帧更新。
  getAudioTelemetry = (): AudioTelemetry => {
    if (!this.playing) return silence
    const frame = this.frame
    if (this.analyser && this.context?.state === 'running') {
      try {
        this.analyser.getByteFrequencyData(this.bins)
        const width = this.context.sampleRate / this.analyser.fftSize
        const mid = Math.ceil(300 / width)
        const treble = Math.min(this.bins.length - 1, Math.ceil(4000 / width))
        frame.bass = band(this.bins, 0, mid)
        frame.mid = band(this.bins, mid, treble)
        frame.treble = band(this.bins, treble, this.bins.length)
        frame.isRealSpectrum = true
      } catch {
        this.analyser.disconnect()
        this.analyser = undefined
      }
    }
    if (!this.analyser || this.context?.state !== 'running') {
      const t = performance.now() / 1000
      frame.bass = 0.26 + 0.11 * Math.sin(t * 1.8) + 0.04 * Math.sin(t * 3.7)
      frame.mid = 0.23 + 0.09 * Math.sin(t * 1.3 + 0.7)
      frame.treble = 0.16 + 0.06 * Math.sin(t * 2.2 + 1.5)
      frame.isRealSpectrum = false
    }
    frame.energy = frame.bass * 0.4 + frame.mid * 0.4 + frame.treble * 0.2
    return frame
  }

  release() {
    this.playing = false
    this.media = undefined
    this.source?.disconnect()
    this.source = undefined
    this.analyser?.disconnect()
    this.analyser = undefined
  }

  dispose() {
    this.release()
    void this.context?.close().catch(() => {})
    this.context = undefined
  }
}
