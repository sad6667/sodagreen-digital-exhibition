import { motion } from 'framer-motion'
import { useExhibition } from '../../context/ExhibitionContext'
import type { AlbumEntry } from '../../types/exhibition'
import { TrackPlaque, type PlaqueState } from './TrackPlaque'

export function BonusDiscCabinet({ album, ...state }: PlaqueState & { album: AlbumEntry }) {
  const { quiet } = useExhibition()
  const { reissue } = album
  if (!reissue) return null
  return <motion.section className="bonus-cabinet" id="bonus" aria-labelledby="bonus-title"
    initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}
    transition={{ duration: quiet ? 0 : .42, ease: 'easeOut' }}>
    <div className="room-kicker">{reissue.period}</div>
    <h2 id="bonus-title">Disc 2 · 复刻特典展柜</h2>
    <p>{reissue.summary}</p>
    <ul>
      {reissue.bonusHighlights.map(label => <li key={label}>{label}</li>)}
    </ul>
    <h3>{reissue.bonusDiscTitle}</h3>
    {reissue.bonusTracks.map(track =>
      <TrackPlaque key={track.number} track={track} album={album} edition="reissue" {...state} />
    )}
  </motion.section>
}
