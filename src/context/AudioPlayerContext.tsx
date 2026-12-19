import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import { albums } from '../data/albums'
import type { AlbumEntry, Edition, TrackItem } from '../types/exhibition'
import { audioExtension, invalidatePreview, matchLocalFile, resolvePreview } from '../utils/audioMatcher'
import { AudioTelemetryReader, type AudioTelemetry } from './audioTelemetry'

interface Selection {
  track: TrackItem
  album: AlbumEntry
  edition: Edition
}

interface AudioPlayer {
  current?: Selection
  media?: HTMLAudioElement
  playing: boolean
  loading: boolean
  source: string
  message: string
  volume: number
  muted: boolean
  localCount: number
  getAudioTelemetry(): AudioTelemetry
  playTrack(track: TrackItem, album: AlbumEntry, edition?: Edition): void
  toggle(): void
  skip(direction: 1 | -1): void
  setVolume(value: number): void
  toggleMute(): void
  openFolder(): void
  dismiss(): void
}

const AudioContext = createContext<AudioPlayer | null>(null)

export function useAudioPlayer() {
  const context = useContext(AudioContext)
  if (!context) throw new Error('useAudioPlayer 需要置于 AudioPlayerProvider 内')
  return context
}

export function useDeckControl(album: AlbumEntry | undefined, edition: Edition) {
  const { current, playing, loading, playTrack, toggle } = useAudioPlayer()
  const onDeck = !!album && current?.album.id === album.id
  const active = onDeck && playing
  const busy = onDeck && loading
  const resume = onDeck && current.edition === edition
  const action = busy ? '正在载入 ' + current.track.title
    : active ? '暂停播放' : resume ? '继续播放' : '播放本专辑首曲'
  function activate() {
    if (!album || busy) return
    if (active || resume) toggle()
    else playTrack(album.tracks[0], album, edition)
  }
  return { active, busy, action, activate }
}

export const bundledOriginalAlbums = new Set([
  'sodagreen-self-titled',
  'little-universe',
  'incomparable-beauty',
  'spring-daylight',
  'summer-fever',
  'what-is-troubling-you',
  'autumn-story',
  'winter-endless',
])

const audioBase = (import.meta.env.VITE_AUDIO_BASE_URL || '/audio').replace(/\/+$/, '')

interface Candidate {
  label: string
  isPreview?: boolean
  load: () => Promise<string | undefined> | string
}

function adjacent({ track, album, edition }: Selection, direction: number, wrap: boolean) {
  const list = edition === 'reissue' ? [...album.tracks, ...(album.reissue?.bonusTracks ?? [])] : album.tracks
  const index = list.findIndex(item => item === track || (item.itunesTrackId && item.itunesTrackId === track.itunesTrackId))
  const next = index + direction
  return list[wrap ? (next + list.length) % list.length : next]
}

export function AudioPlayerProvider({ children }: { children: ReactNode }) {
  const input = useRef<HTMLInputElement>(null)
  const files = useRef<File[]>([])
  const request = useRef<AbortController | null>(null)
  const output = useRef({ volume: 0.8, muted: false })
  const telemetry = useRef<AudioTelemetryReader | null>(null)
  const reader = telemetry.current ??= new AudioTelemetryReader()
  const [levels, setLevels] = useState(output.current)
  const [localCount, setLocalCount] = useState(0)
  const [current, setCurrent] = useState<Selection>()
  const [media, setMedia] = useState<HTMLAudioElement>()
  const [playing, setIsPlaying] = useState(false)
  const [loading, setLoading] = useState(false)
  const [source, setSource] = useState('')
  const [message, setMessage] = useState('')

  function setPlaying(value: boolean) {
    reader.playing = value
    setIsPlaying(value)
  }

  useEffect(() => () => {
    request.current?.abort()
    reader.dispose()
  }, [reader])
  useEffect(() => {
    if (!message) return
    const id = window.setTimeout(() => setMessage(''), 4500)
    return () => window.clearTimeout(id)
  }, [message])

  function adjust(volume: number, muted: boolean) {
    output.current = { volume, muted }
    setLevels(output.current)
    if (media) Object.assign(media, output.current)
  }

  function playTrack(track: TrackItem, album: AlbumEntry, edition: Edition = 'original') {
    request.current?.abort()
    const controller = new AbortController()
    request.current = controller
    const { signal } = controller
    const bonus = album.reissue?.bonusTracks.some(item => item === track ||
      (item.itunesTrackId && item.itunesTrackId === track.itunesTrackId))
    if (bonus) edition = 'reissue'
    const selection = { track, album, edition }
    setCurrent(selection)
    setMedia(undefined)
    setPlaying(false)
    setLoading(true)
    setSource('')
    setMessage('')

    const file = matchLocalFile(files.current, track, edition)
    const staticUrl = track.localPath || (edition === 'original' && bundledOriginalAlbums.has(album.id)
      ? `${audioBase}/${album.id}/${String(track.number).padStart(2, '0')}.m4a`
      : undefined)
    const candidates: Candidate[] = []
    if (file) candidates.push({ label: '本地完整版', load: () => URL.createObjectURL(file) })
    if (staticUrl) candidates.push({ label: '完整原版', load: () => staticUrl })
    candidates.push({
      label: '官方试听 · ' + (edition === 'reissue' ? '复刻版' : '原版'),
      isPreview: true,
      load: () => resolvePreview(track, album, edition, albums, signal),
    })

    async function trySource() {
      while (!signal.aborted && candidates.length) {
        const candidate = candidates.shift()!
        try {
          const result = candidate.load()
          const url = typeof result === 'string' ? result : await result
          if (signal.aborted) return
          if (!url) continue
          attach(url, candidate.label, Boolean(candidate.isPreview))
          return
        } catch {
          // 损坏的文件、无权限或暂时断网时，继续下一个来源。
        }
      }
      if (signal.aborted) return
      setLoading(false)
      setMessage('暂时无法播放，请重试或关联本地曲库')
    }

    function attach(url: string, label: string, isPreview: boolean) {
      const audio = new Audio()
      Object.assign(audio, output.current)
      const listeners = new AbortController()
      const opts = { signal: listeners.signal }
      let timer = window.setTimeout(failed, 15000)
      function release() {
        listeners.abort()
        reader.release()
        window.clearTimeout(timer)
        signal.removeEventListener('abort', release)
        audio.pause()
        audio.removeAttribute('src')
        audio.load()
        if (url.startsWith('blob:')) URL.revokeObjectURL(url)
      }
      function failed() {
        if (listeners.signal.aborted) return
        release()
        if (isPreview) invalidatePreview(url)
        setMedia(undefined)
        setPlaying(false)
        setSource('')
        setLoading(true)
        void trySource()
      }
      signal.addEventListener('abort', release, { once: true })
      audio.addEventListener('error', failed, opts)
      audio.addEventListener('playing', () => {
        window.clearTimeout(timer)
        setLoading(false)
        setPlaying(true)
      }, opts)
      audio.addEventListener('waiting', () => {
        if (audio.paused) return
        window.clearTimeout(timer)
        timer = window.setTimeout(failed, 15000)
        setPlaying(false)
        setLoading(true)
      }, opts)
      audio.addEventListener('pause', () => {
        window.clearTimeout(timer)
        setPlaying(false)
        setLoading(false)
      }, opts)
      audio.addEventListener('ended', () => {
        setPlaying(false)
        setLoading(false)
        const next = adjacent(selection, 1, false)
        if (next) playTrack(next, album, edition)
      }, opts)
      setMedia(audio)
      setSource(label)
      reader.attach(audio, url)
      audio.play().catch((error: Error) => {
        if (listeners.signal.aborted || error.name === 'AbortError') return
        if (error.name !== 'NotAllowedError') return failed()
        window.clearTimeout(timer)
        setLoading(false)
        setMessage('请点按播放键继续')
      })
    }
    void trySource()
  }

  function toggle() {
    if (!current) return
    if (loading && !media) {
      request.current?.abort()
      setLoading(false)
    } else if (!media) {
      playTrack(current.track, current.album, current.edition)
    } else if (!media.paused) {
      media.pause()
    } else {
      const signal = request.current?.signal
      setMessage('')
      setLoading(true)
      void reader.resume()
      media.play().catch((error: Error) => {
        if (signal?.aborted || error.name === 'AbortError' || media.error) return
        setLoading(false)
        setMessage('请再次点按播放键')
      })
    }
  }

  function skip(direction: 1 | -1) {
    if (!current) return
    const next = adjacent(current, direction, true)
    if (next) playTrack(next, current.album, current.edition)
  }

  return (
    <AudioContext.Provider value={{
      current, media, playing, loading, source, message, localCount, ...levels, playTrack, toggle, skip,
      getAudioTelemetry: reader.getAudioTelemetry,
      openFolder: () => input.current?.click(),
      dismiss: () => setMessage(''),
      setVolume: value => adjust(value, value === 0),
      toggleMute: () => adjust(levels.volume || 0.8, !levels.muted),
    }}>
      <input type="file" hidden multiple accept="audio/*" ref={input} {...{ webkitdirectory: '' }}
        onChange={event => {
          const list = Array.from(event.currentTarget.files ?? []).filter(file => audioExtension.test(file.name))
          event.currentTarget.value = ''
          files.current = list
          setLocalCount(list.length)
          if (current && matchLocalFile(list, current.track, current.edition)) {
            playTrack(current.track, current.album, current.edition)
          }
        }}
      />
      {children}
    </AudioContext.Provider>
  )
}
