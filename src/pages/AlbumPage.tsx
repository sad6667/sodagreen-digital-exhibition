import { Fragment, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Link, Navigate, useParams, useSearchParams } from 'react-router-dom'
import { AnimatePresence } from 'framer-motion'
import { ArrowDown, ArrowLeft, ArrowRight, ChevronDown, Footprints, ListMusic, RotateCcw } from 'lucide-react'
import { useMuseum } from '../scene/MuseumContext'
import { albums } from '../data/albums'
import type { AlbumEntry, TrackItem } from '../types/exhibition'
import { VinylDisplay } from '../components/exhibition/VinylDisplay'
import { ReissueToggle } from '../components/exhibition/ReissueToggle'
import { TrackPlaque } from '../components/exhibition/TrackPlaque'
import { BonusDiscCabinet } from '../components/exhibition/BonusDiscCabinet'
import '../components/exhibition/album.css'
import './drawer.css'

const itinerary = [...albums].sort((a, b) => a.curationOrder - b.curationOrder)
const halls = { vivaldi: '韦瓦第四季', prelude: '纪年与回声', special: '现场与番外' }

function Neighbours({ album }: { album: AlbumEntry }) {
  const index = itinerary.indexOf(album)
  const previous = itinerary[(index + itinerary.length - 1) % itinerary.length]
  const next = itinerary[(index + 1) % itinerary.length]
  return <nav className="room-neighbours" aria-label="相邻展厅">
    <Link to={`/album/${previous.id}`}>
      <span><ArrowLeft size={17} aria-hidden />上一展厅</span>{previous.title}
    </Link>
    <Link to={`/album/${next.id}`}>
      <span>下一展厅<ArrowRight size={17} aria-hidden /></span>{next.title}
    </Link>
  </nav>
}

function chapter(album: AlbumEntry, i: number) {
  const track = album.tracks[i]
  const previous = album.tracks[i - 1]
  if (album.id === 'live-chronicles') {
    const act = track.subtitle?.split(' · ')[0]
    if (act && !previous?.subtitle?.startsWith(act)) return act
  }
  if (track.disc === 2 && previous?.disc !== 2) return 'Disc 2 · 交响乐章'
}

function Room({ album }: { album: AlbumEntry }) {
  const { enabled, pure, setPure, reset } = useMuseum()
  const [params, setParams] = useSearchParams()
  const [expanded, onExpand] = useState<TrackItem>()
  const booklet = useRef<HTMLDivElement>(null)
  const reissue = params.get('edition') === 'reissue' ? album.reissue : undefined
  const edition = reissue ? 'reissue' : 'original'
  const plaques = { expanded, onExpand }

  // 首次点歌会显示播放栏，抽屉变矮后仍让所选曲目留在视野中。
  useLayoutEffect(() => {
    if (!enabled || !expanded) return
    const row = booklet.current?.querySelector('.track-fold[aria-expanded=true]')?.closest('.track-line')
    row?.scrollIntoView({ block: 'nearest' })
  }, [enabled, expanded])

  useEffect(() => {
    if (!enabled || !pure) return
    function exit(event: KeyboardEvent) {
      if (event.key === 'Escape') setPure(false)
    }
    window.addEventListener('keydown', exit)
    return () => window.removeEventListener('keydown', exit)
  }, [enabled, pure, setPure])

  function changeEdition(selected: boolean) {
    const next = new URLSearchParams(params)
    if (selected) next.set('edition', 'reissue')
    else next.delete('edition')
    setParams(next, { replace: true, preventScrollReset: true })
    onExpand(undefined)
  }

  const toggle = album.reissue && <ReissueToggle originalYear={album.originalYear} reissue={album.reissue}
    selected={!!reissue} onChange={changeEdition} />
  const notes = <h2 id="essay-title">策展手记 <span lang="en">Liner Notes</span></h2>
  const essay = <p className="room-essay">{album.curatorEssay}</p>

  return <>
    {enabled && <div className="museum-tools" role="group" aria-label="展室操作">
      <div className="museum-frost">
        <Link className="tool-link" to="/" title="穿越返回时光主廊"><ArrowLeft size={14} />返回主廊</Link>
        <button type="button" aria-pressed={pure} aria-controls="room-drawer" onClick={() => setPure(!pure)}>
          {pure ? <><ListMusic size={15} />回到展台</> : <><Footprints size={15} />漫步展室</>}
        </button>
        <button type="button" onClick={reset}><RotateCcw size={14} />复位</button>
      </div>
      {pure && toggle && <div className="museum-frost">{toggle}</div>}
    </div>}
    <article id="room-drawer" className="album-room museum-frost" inert={enabled && pure}>
    <div className="room-layout">
      <header className="room-label">
        <div className="room-catalogue">
          <span>Nº {String(album.curationOrder).padStart(2, '0')} &nbsp; / &nbsp; {halls[album.hall]}</span>
          <span>{album.artistDisplay || '苏打绿 Sodagreen'}</span>
        </div>
        {!enabled && <VinylDisplay album={album} edition={edition} />}
        <div className="room-title">
          <h1>{album.title}</h1>
          <span>{album.enTitle}</span>
        </div>
        <div className="room-meta">
          <span>{reissue ? reissue.reissueYear + ' ' + reissue.label : album.releaseDate}</span>
          {album.city && <span>{album.city}</span>}
          <span>{album.tracks.length} 首{reissue ? ` ＋ ${reissue.bonusTracks.length} 首特典` : ''}</span>
        </div>
        <p className="room-tagline">{album.tagline}</p>
        {toggle}
        {reissue && <div className="edition-note">
          <span>{reissue.reissueTitle}</span>
          <a href="#bonus">特典展柜 <ArrowDown size={14} aria-hidden /></a>
        </div>}
      </header>
      <div className="room-booklet" ref={booklet}>
        {enabled ? <details className="room-notes">
          <summary>{notes}<ChevronDown size={16} /></summary>
          {essay}
        </details> : <section aria-labelledby="essay-title">{notes}{essay}</section>}
        <section aria-labelledby="tracks-title">
          <h2 id="tracks-title">曲目单 <span lang="en">Tracklist</span></h2>
          {album.tracks.map((track, i) => {
            const heading = chapter(album, i)
            return <Fragment key={track.number}>
              {heading && <h3>{heading}</h3>}
              <TrackPlaque track={track} album={album} edition={edition} {...plaques} />
            </Fragment>
          })}
        </section>
        <AnimatePresence initial={false}>
          {reissue && <BonusDiscCabinet album={album} {...plaques} />}
        </AnimatePresence>
      </div>
    </div>
    <Neighbours album={album} />
  </article>
  </>
}

export function AlbumPage() {
  const { id } = useParams()
  const album = itinerary.find(entry => entry.id === id)
  return album ? <Room key={album.id} album={album} /> : <Navigate to="/" replace />
}
