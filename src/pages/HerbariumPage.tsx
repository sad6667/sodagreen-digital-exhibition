import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowUpRight, Mail, Play, Shuffle, X } from 'lucide-react'
import { LyricPostcard } from '../components/herbarium/LyricPostcard'
import { songs } from '../components/guestbook/songs'
import { useAudioPlayer } from '../context/AudioPlayerContext'
import { useMuseum } from '../scene/MuseumContext'
import type { MoodTag } from '../types/exhibition'
import './collections.css'
import './herbarium.css'

const moods: ('全部' | MoodTag)[] = ['全部', '治愈', '雨夜', '勇气', '告别', '狂热', '日常']
const specimens = songs.filter(song => song.track.lyricQuote).map((song, index) => ({
  ...song, number: String(index + 1).padStart(2, '0'),
}))
type Specimen = typeof specimens[number]
type Selection = { item: Specimen; mode: 'draw' | 'postcard' }

function LeafPrint({ variant }: { variant: number }) {
  return <svg aria-hidden className="sg-leaf" viewBox="0 0 120 88" stroke="currentColor" strokeWidth=".9" fill="none">
    <circle cx="72" cy="43" r="33" fill="currentColor" fillOpacity=".09" stroke="none" />
    {variant === 0 ? <>
      <path d="M15 84Q57 70 100 7M47 66Q41 42 56 24Q60 47 47 66M69 47Q65 30 77 14Q83 29 69 47M52 63Q92 64 101 46Q75 46 52 63M25 80Q63 70 80 78Q50 87 25 80" />
      <path d="M47 66L55 31M69 47L76 22M53 63L95 49M25 80L72 78" />
    </> : variant === 1 ? <>
      <path d="M29 86Q62 59 69 39M49 67Q16 59 20 29Q38 48 49 67M55 61Q83 54 94 65Q78 72 55 61" />
      {Array.from({ length: 13 }, (_, i) => <ellipse key={i} transform={'rotate(' + i * 360 / 13 + ' 70 33)'} cx="70" cy="17" rx="4" ry="12" />)}
      <circle cx="70" cy="33" r="6" fill="currentColor" />
    </> : <>
      <path d="M11 84Q60 61 98 12M40 67Q42 38 57 25M64 49Q89 36 109 37" />
      {Array.from({ length: 7 }, (_, i) => <path key={i} transform={'translate(' + (47 + i * 7) + ' ' + (63 - i * 7) + ')'}
        d="M0 0Q-3 -9 4 -18Q7 -6 0 0M0 0Q14 -7 21 -5Q9 2 0 0" />)}
    </>}
  </svg>
}

function SpecimenCard({ item, makeCard, onPlay }: { item: Specimen; makeCard: () => void; onPlay?: () => void }) {
  const { playTrack } = useAudioPlayer()
  const { album, track } = item
  const play = () => {
    playTrack(track, album, item.edition)
    onPlay?.()
  }
  return <article className="sg-specimen" style={{ '--tint': album.theme.accent } as CSSProperties}>
    <div className="sg-label">
      <i className="sg-tint-dot" aria-hidden />
      <span>NO. {item.number}</span>
      <em>{track.moodTags?.join(' · ')}</em>
      <LeafPrint variant={Number(item.number) % 3} />
    </div>
    <button type="button" className="sg-quote" title={'播放 ' + track.title} onClick={play}>{track.lyricQuote}</button>
    <div className="sg-record">
      <button type="button" onClick={play} aria-label={'一键试听原曲 ' + track.title}>
        <span><Play size={13} fill="currentColor" /></span>{track.title}
      </button>
      <Link to={'/album/' + album.id} aria-label={'进入所属展厅 ' + album.title}>
        {album.title}<ArrowUpRight size={13} aria-hidden />
      </Link>
    </div>
    <button type="button" className="sg-make" onClick={makeCard}><Mail size={15} />制作为明信片</button>
  </article>
}

function SpecimenDialog({ selection, close, select }: {
  selection: Selection; close: () => void; select: (selection: Selection) => void
}) {
  const ref = useRef<HTMLDialogElement>(null)
  const { item, mode } = selection
  useEffect(() => {
    const dialog = ref.current!
    dialog.showModal()
    return () => dialog.close()
  }, [])
  return <dialog ref={ref} onCancel={close} aria-labelledby="sg-dialog-title"
    className={'sg-dialog ' + (mode === 'draw' ? 'sg-draw' : 'sg-postcard-dialog')}>
    <button className="sg-close" type="button" onClick={close} aria-label="关闭"><X size={18} /></button>
    {mode === 'draw' ? <>
      <p className="sg-caption">a verse for today</p>
      <h2 id="sg-dialog-title">今日歌词签</h2>
      <motion.div initial={{ opacity: 0, rotateY: -72 }} animate={{ opacity: 1, rotateY: 0 }}
        transition={{ duration: .58, ease: 'easeOut' }}>
        <SpecimenCard item={item} onPlay={close} makeCard={() => select({ item, mode: 'postcard' })} />
      </motion.div>
    </> : <LyricPostcard track={item.track} album={item.album} />}
  </dialog>
}

export function HerbariumPage() {
  const [params, setParams] = useSearchParams()
  const [selection, setSelection] = useState<Selection>()
  const { enabled } = useMuseum()
  const navigate = useNavigate()
  const mood = moods.find(tag => tag === params.get('mood')) ?? '全部'
  const forMood = (tag: typeof moods[number]) => tag === '全部'
    ? specimens : specimens.filter(item => item.track.moodTags?.includes(tag))
  const visible = forMood(mood)

  useEffect(() => {
    if (!enabled || selection) return
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') navigate('/')
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [enabled, selection, navigate])

  return <section className="sg-collection museum-frost lg-panel" aria-label="歌词标本馆">
    <header className="sg-collection-head">
      <div>
        <p className="sg-caption">LYRIC HERBARIUM</p>
        <h1>歌词标本馆</h1>
        <p>按心情翻阅歌词，把喜欢的一句寄给自己。</p>
      </div>
      <div className="sg-head-actions">
        <button type="button" className="sg-action" onClick={() => setSelection({
          mode: 'draw', item: visible[Math.floor(Math.random() * visible.length)],
        })}><Shuffle size={15} />今日歌词签</button>
        {enabled && (
          <button type="button" className="sg-panel-close" aria-label="返回展馆" title="返回 3D 展馆 (Esc)" onClick={() => navigate('/')}>
            <X size={17} />
          </button>
        )}
      </div>
    </header>
    <div className="sg-moods" role="group" aria-label="按心情筛选">
      {moods.map(tag => <button type="button" key={tag} aria-pressed={tag === mood}
        onClick={() => setParams(tag === '全部' ? {} : { mood: tag })}>
        {tag}<small>{forMood(tag).length}</small>
      </button>)}
    </div>
    <div className="sg-specimens">
      {visible.map(item => <SpecimenCard key={item.id} item={item}
        makeCard={() => setSelection({ mode: 'postcard', item })} />)}
    </div>
    {selection && <SpecimenDialog selection={selection} close={() => setSelection(undefined)} select={setSelection} />}
  </section>
}
