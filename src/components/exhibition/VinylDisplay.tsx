import { useEffect } from 'react'
import { animate, motion, useMotionValue } from 'framer-motion'
import { LoaderCircle, Pause, Play } from 'lucide-react'
import { useDeckControl } from '../../context/AudioPlayerContext'
import { useExhibition } from '../../context/ExhibitionContext'
import type { AlbumEntry, Edition } from '../../types/exhibition'
import { CoverArt, coverImageUrl } from './CoverArt'
import './vinyl.css'

function Tonearm({ engaged }: { engaged: boolean }) {
  return <motion.span className="tonearm" initial={false}
    animate={{ rotate: engaged ? 29 : 0 }}
    transition={{ type: 'spring', stiffness: 72, damping: 15 }}>
    <span className="tonearm-counterweight" />
    <span className="tonearm-shaft" />
    <span className="tonearm-pivot" />
    <span className="tonearm-head" />
  </motion.span>
}

export function VinylDisplay({ album, edition }: { album: AlbumEntry; edition: Edition }) {
  const { active, busy, action, activate } = useDeckControl(album, edition)
  const { quiet } = useExhibition()
  const reissue = edition === 'reissue' ? album.reissue : undefined
  const { coverArt } = album
  const mark = reissue ? coverArt.reissueMonogram : coverArt.monogram
  const palette = (reissue && coverArt.reissuePalette) || coverArt.palette
  const heading = reissue ? reissue.reissueYear + ' ' + reissue.label : album.originalYear
  const angle = useMotionValue(0)

  useEffect(() => {
    if (quiet) return
    if (active) {
      const spin = animate(angle, angle.get() + 360, { duration: 5, ease: 'linear', repeat: Infinity })
      return () => spin.stop()
    }
    // 从暂停瞬间的盘面位置继续滑行，避免跳回起始角。
    if (angle.get() !== 0) {
      const coast = animate(angle, angle.get() + 18, { duration: .5, ease: 'easeOut' })
      return () => coast.stop()
    }
  }, [active, angle, quiet])

  return <button className="vinyl-deck" type="button"
    aria-label={action}
    disabled={busy}
    onClick={activate}>
    <span className="vinyl-platter" aria-hidden="true">
      <motion.span className="vinyl-record" style={{ rotate: angle }}>
        <span className="vinyl-label" style={{
          backgroundImage: `linear-gradient(145deg, #0b0d0b59, #0b0d0b82), url(${coverImageUrl(album, !!reissue)}), linear-gradient(145deg, ${palette.join(',')})`,
          backgroundSize: 'cover',
          backgroundPosition: 'center',
        }}>
          <span>{mark}</span>
          <small>{heading}</small>
        </span>
      </motion.span>
      <span className="vinyl-pin" />
    </span>
    <span className="vinyl-sleeve" aria-hidden="true">
      <motion.span key={edition} initial={{ opacity: .35 }} animate={{ opacity: 1 }} transition={{ duration: .35 }}>
        <CoverArt album={album} reissue={!!reissue} />
      </motion.span>
    </span>
    <Tonearm engaged={active} />
    <span className="vinyl-action" aria-hidden="true">
      {busy ? <LoaderCircle className="animate-spin" /> : active ? <Pause fill="currentColor" /> : <Play fill="currentColor" />}
    </span>
  </button>
}
