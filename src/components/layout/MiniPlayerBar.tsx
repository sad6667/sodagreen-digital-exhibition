import { useEffect, useState, type CSSProperties } from 'react'
import { Link } from 'react-router-dom'
import { ArrowUpRight, FolderOpen, LoaderCircle, Pause, Play, SkipBack, SkipForward, Volume2, VolumeX, X } from 'lucide-react'
import { useAudioPlayer } from '../../context/AudioPlayerContext'
import { getListenLinks } from '../../utils/listenLinks'
import './MiniPlayerBar.css'

function formatTime(seconds: number) {
  return [Math.floor(seconds / 60), Math.floor(seconds % 60)].map(n => String(n).padStart(2, '0')).join(':')
}

function fill(value: number) {
  return { '--mp-fill': value * 100 + '%' } as CSSProperties
}

function Progress({ media }: { media?: HTMLAudioElement }) {
  const [position, setPosition] = useState(0)
  const [duration, setDuration] = useState(0)
  useEffect(() => {
    function update() {
      setPosition(media?.currentTime || 0)
      setDuration(media && Number.isFinite(media.duration) ? media.duration : 0)
    }
    update()
    media?.addEventListener('timeupdate', update)
    media?.addEventListener('durationchange', update)
    return () => {
      media?.removeEventListener('timeupdate', update)
      media?.removeEventListener('durationchange', update)
    }
  }, [media])
  const time = formatTime(position) + ' / ' + formatTime(duration)
  return (
    <div className="mp-progress">
      <input type="range" aria-label="播放进度" min={0} max={duration} step={0.1} disabled={!duration}
        aria-valuetext={time} value={position} style={fill(duration ? position / duration : 0)}
        onChange={event => {
          if (!media || !duration) return
          media.currentTime = event.target.valueAsNumber
          setPosition(media.currentTime)
        }} />
      <span>{time}</span>
    </div>
  )
}

export function MiniPlayerBar() {
  const { current, playing, loading, source, message, media, muted, volume, localCount,
    skip, toggle, toggleMute, setVolume, openFolder, dismiss } = useAudioPlayer()
  if (!current) return null
  const { track, album, edition } = current
  const reissue = edition === 'reissue' ? album.reissue : undefined
  const url = '/album/' + album.id + (reissue ? '?edition=reissue' : '')
  const artist = album.artistDisplay?.split(' ')[0] || '苏打绿'
  const links = getListenLinks(track, album, edition)
  const folder = localCount ? '本地曲库 · 已就绪 ' + localCount + ' 首' : '关联本地曲库'
  const status = loading ? '正在加载' : source || '点击重试'
  return (
    <section aria-label="唱针播放栏" className="mini-player">
      <Link to={url} className="mp-info" title={'回到展厅 · ' + album.title} aria-label={'回到展厅 ' + album.title}>
        <span aria-hidden className="mp-vinyl" data-playing={playing} />
        <span className="mp-meta" aria-live="polite">
          <strong>{track.title}</strong>
          <span>{artist} · {reissue?.label ?? '原版'}</span>
          <span className="mp-source">{status}</span>
        </span>
        <ArrowUpRight size={14} />
      </Link>
      <div className="mp-controls">
        <button aria-label="上一首" onClick={() => skip(-1)}><SkipBack size={17} /></button>
        <button aria-label={loading ? '取消加载' : playing ? '暂停' : '播放'} onClick={toggle} className="mp-play">
          {loading ? <LoaderCircle size={18} className="animate-spin" /> :
            playing ? <Pause size={17} fill="currentColor" /> : <Play size={17} fill="currentColor" />}
        </button>
        <button aria-label="下一首" onClick={() => skip(1)}><SkipForward size={17} /></button>
      </div>
      <Progress media={media} />
      <div className="mp-volume">
        <button aria-label={muted ? '取消静音' : '静音'} onClick={toggleMute}>
          {muted ? <VolumeX size={17} /> : <Volume2 size={17} />}
        </button>
        <input type="range" aria-label="音量" min={0} max={1} step={0.01} value={muted ? 0 : volume}
          style={fill(muted ? 0 : volume)} onChange={event => setVolume(event.target.valueAsNumber)} />
      </div>
      <button className="mp-folder" aria-label={folder} title={folder} onClick={openFolder}>
        <FolderOpen size={16} /><span>{folder}</span>
      </button>
      {message && (
        <div className="mp-note" role="status">
          <span>{message}</span>
          <button onClick={openFolder}>关联本地音乐文件夹</button>
          <a href={links.netease} target="_blank" rel="noopener noreferrer">网易云</a>
          <a href={links.qq} target="_blank" rel="noopener noreferrer">QQ音乐</a>
          <button onClick={dismiss} aria-label="关闭播放提示"><X size={16} /></button>
        </div>
      )}
    </section>
  )
}
