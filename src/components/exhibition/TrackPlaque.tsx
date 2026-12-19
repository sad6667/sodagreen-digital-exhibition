import { useId } from 'react'
import { Link } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import { ArrowUpRight, ChevronDown, LoaderCircle, Pause, Play } from 'lucide-react'
import { useAudioPlayer } from '../../context/AudioPlayerContext'
import { useExhibition } from '../../context/ExhibitionContext'
import type { AlbumEntry, Edition, TrackItem } from '../../types/exhibition'
import { getListenLinks } from '../../utils/listenLinks'

export type PlaqueState = {
  expanded?: TrackItem
  onExpand: (track?: TrackItem) => void
}

type TrackProps = { track: TrackItem; album: AlbumEntry; edition: Edition }

const platforms = [
  ['netease', '网易云音乐'], ['qq', 'QQ音乐'], ['apple', 'Apple Music'],
  ['spotify', 'Spotify'], ['youtube', 'YouTube'],
] as const

function TrackDetails({ track, album, edition }: TrackProps) {
  const links = getListenLinks(track, album, edition)
  return <div className="track-notes">
    {track.lyricQuote && <blockquote>{track.lyricQuote}</blockquote>}
    {track.curatorNote && <p>{track.curatorNote}</p>}
    {track.moodTags?.length ? <div className="track-moods">
      {track.moodTags.map(mood => <Link key={mood} to={`/herbarium?mood=${encodeURIComponent(mood)}`}>{mood}</Link>)}
    </div> : null}
    <div className="track-platforms">
      {platforms.map(([key, name]) => <a key={key} href={links[key]} target="_blank" rel="noopener noreferrer">
        {name}<ArrowUpRight size={13} aria-hidden />
      </a>)}
    </div>
  </div>
}

const twoPlaces = (num: number) => String(num).padStart(2, '0')

export function TrackPlaque({ track, album, edition, expanded, onExpand }: TrackProps & PlaqueState) {
  const { current, playing, loading, toggle, playTrack } = useAudioPlayer()
  const { quiet } = useExhibition()
  const detailsId = useId()
  const open = expanded === track
  const selected = current?.album.id === album.id && current.edition === edition &&
    (current.track === track || (track.itunesTrackId != null && current.track.itunesTrackId === track.itunesTrackId))
  const active = selected && playing
  const busy = selected && loading
  const seconds = track.durationSec
  const interlude = track.subtitle?.includes('口白') || track.title.includes('口白')

  function play() {
    onExpand(track)
    if (selected) toggle()
    else playTrack(track, album, edition)
  }

  return <div className="track-plaque" data-active={active}>
    <div className="track-line">
      <button className="track-main" type="button" onClick={play} disabled={busy}
        aria-label={`${busy ? '正在载入' : active ? '暂停' : '播放'} ${track.title}`}>
        <span className="track-index">{twoPlaces(track.number)}</span>
        <span>
          <span className="track-title">{track.title}</span>
          {track.isInstrumental && <span className="track-type">{interlude ? '口白' : '纯音乐'}</span>}
          {track.subtitle && <span className="track-subtitle">{track.subtitle}</span>}
        </span>
        {active && <span className="track-wave" aria-hidden><i /><i /><i /><i /></span>}
        <span className="track-time">{seconds ? twoPlaces(Math.floor(seconds / 60)) + ':' + twoPlaces(seconds % 60) : '—'}</span>
        <span className="track-icon" aria-hidden>
          {busy ? <LoaderCircle className="animate-spin" size={16} /> : active ? <Pause size={15} fill="currentColor" /> : <Play size={14} fill="currentColor" />}
        </span>
      </button>
      <button className="track-fold" type="button" aria-expanded={open} aria-controls={open ? detailsId : undefined}
        aria-label={`${open ? '收起' : '展开'}《${track.title}》展签`} onClick={() => onExpand(open ? undefined : track)}>
        <ChevronDown size={18} aria-hidden />
      </button>
    </div>
    <AnimatePresence initial={false}>
      {open && <motion.div id={detailsId} style={{ overflow: 'hidden' }}
        initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}
        transition={{ duration: quiet ? 0 : .28, ease: [.23, .7, .3, 1] }}>
        <TrackDetails track={track} album={album} edition={edition} />
      </motion.div>}
    </AnimatePresence>
  </div>
}
