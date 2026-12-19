import { useState, type CSSProperties } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowUpRight, Music2, Play } from 'lucide-react'
import { useAudioPlayer } from '../../context/AudioPlayerContext'
import { albums } from '../../data/albums'
import type { GuestbookEntry } from '../../types/exhibition'
import { getListenLinks } from '../../utils/listenLinks'
import { findSong } from './songs'

interface Props {
  entry: GuestbookEntry
  fresh: boolean
  onRevoke: (id: string) => Promise<void>
}

export function TicketCard({ entry, fresh, onRevoke }: Props) {
  const [confirm, setConfirm] = useState(false)
  const { playTrack } = useAudioPlayer()
  const album = albums.find(item => item.id === entry.albumId) ?? albums[0]
  const song = findSong(entry.firstSong, entry.albumId)
  const date = new Date(entry.createdAt)
  const label = <><Music2 aria-hidden size={14} /><span>入坑曲 · {entry.firstSong}</span></>

  return <motion.article className="sg-ticket" style={{ '--tint': album.theme.accent } as CSSProperties}
    initial={fresh ? { y: -20, opacity: 0 } : false} animate={{ y: 0, opacity: 1 }}>
    <div className="sg-ticket-body">
      <div className="sg-ticket-head">
        <span>NO. {entry.ticketNo}</span>
        {!entry.isSeed && (confirm
          ? <div className="sg-ticket-confirm">
            <button type="button" onClick={() => setConfirm(false)}>取消</button>
            <button type="button" onClick={() => void onRevoke(entry.id)}>确认撤回</button>
          </div>
          : <button type="button" onClick={() => setConfirm(true)}>撤回票根</button>)}
      </div>
      <p>{entry.message}</p>
      <footer>
        <strong>{entry.nickname}</strong>
        <time dateTime={entry.createdAt}>{date.toLocaleDateString('sv-SE').replaceAll('-', '.')}</time>
      </footer>
      {song
        ? <button type="button" className="sg-ticket-song"
          onClick={() => void playTrack(song.track, song.album, song.edition)}>
          {label}<Play aria-hidden size={12} fill="currentColor" />
        </button>
        : <a className="sg-ticket-song" target="_blank" rel="noreferrer"
          href={getListenLinks({ title: entry.firstSong, number: 0 }, album).apple}
          title="前往 Apple Music 搜索">{label}<ArrowUpRight aria-label="在 Apple Music 搜索" size={14} /></a>}
    </div>
    <Link className="sg-ticket-stub" to={'/album/' + album.id} aria-label={'进入展厅 ' + album.title}>
      <span>ADMIT ONE</span>
      <b>{album.coverArt.monogram}</b>
      <strong>{album.title}</strong>
      <i aria-hidden />
    </Link>
  </motion.article>
}
