import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, ArrowUpRight, Footprints, History, MapPin, Disc3, Orbit } from 'lucide-react'
import { albums } from '../data/albums'
import { useMuseum } from '../scene/MuseumContext'
import { getThemeRoomSpec } from '../scene/themeRooms/roomSpecs'
import { useExhibition } from '../context/ExhibitionContext'
import { Landscape } from '../engine/Landscape'
import { CoverArt } from '../components/exhibition/CoverArt'
import './lobby.css'

const seasons = albums.filter((a) => a.hall === 'vivaldi')
const early = albums.filter((a) => a.hall === 'prelude')
const special = albums.filter((a) => a.hall === 'special')
function Heading({ name, index, title, en }: { name: string; index: string; title: string; en: string }) {
  return (
    <div className="section-label">
      <span>{index}</span>
      <small>{name}</small>
      <i />
      <h2>{title}</h2>
      <em>{en}</em>
      <b />
    </div>
  )
}

export function LobbyPage() {
  const { enabled, focus, hovered, navMode, setNavMode, inPond, hasWalked } = useMuseum()
  const [introTimedOut, setIntroTimedOut] = useState(false)

  useEffect(() => {
    if (!enabled || hasWalked) return
    const timer = window.setTimeout(() => setIntroTimedOut(true), 5200)
    return () => window.clearTimeout(timer)
  }, [enabled, hasWalked])

  if (!enabled) return <LobbyArchive />

  const overview = navMode === 'overview'
  const introHidden = hasWalked || introTimedOut || overview

  return (
    <section className="museum-lobby" aria-label="展馆大堂">
      <header className="museum-intro" data-faded={introHidden}>
        <div className="intro-pill lg-surface lg-pill">
          <span>2005 — 2025</span>
          <h1>苏打绿 · 线上音乐展馆</h1>
          <p>从台东的日光，到柏林的雪</p>
        </div>
      </header>

      <div className="museum-caption" aria-live="polite">
        {overview && !hovered ? (
          <button type="button" className="caption-pill lg-surface lg-pill" onClick={() => setNavMode('walk')}>
            <Orbit size={18} />
            <span className="caption-info">
              <small>回到第一人称自由漫步</small>
              <strong>中庭水镜总览</strong>
            </span>
            <em className="caption-cta">开始漫步<ArrowRight size={14} /></em>
          </button>
        ) : (
          <Link className="caption-pill lg-surface lg-pill" to={'/album/' + focus.id} data-hovered={hovered}>
            <span className="caption-num">{String(focus.curationOrder).padStart(2, '0')}</span>
            <span className="caption-info">
              <small>
                {inPond ? '已步入隐藏暗廊' : getThemeRoomSpec(focus.id).subtitle} · {focus.originalYear}
              </small>
              <strong>
                {focus.id === 'pond-fables' && !inPond ? '隐藏展室：' : ''}
                {focus.title}
              </strong>
            </span>
            <em className="caption-cta">穿越进入<ArrowUpRight size={14} /></em>
          </Link>
        )}

        {!overview && (
          <p className="caption-hint lg-surface lg-pill">
            <Footprints size={13} />
            {navMode === 'walk' ? (
              <>
                <span className="hint-desktop">WASD 漫步 · 拖拽环视 · 点击地板前行 · E 进入展厅</span>
                <span className="hint-mobile">拖拽环视 · 点击地板或左下摇杆漫步</span>
              </>
            ) : (
              <>
                <span className="hint-desktop">滚轮切换展厅 · 拖拽环视</span>
                <span className="hint-mobile">左右滑动切换展厅</span>
              </>
            )}
          </p>
        )}
      </div>
    </section>
  )
}

function LobbyArchive() {
  const { preview } = useExhibition()
  return (
    <div className="lobby">
      <section className="overture">
        <Landscape view="lobby" />
        <div className="prologue">
          <p className="years">
            <i /> SODAGREEN <span>2005 — 2025</span>
          </p>
          <h1>
            苏打绿<sup>廿年</sup>
            <strong>线上音乐展馆</strong>
          </h1>
          <p className="intro">
            从台东的日光，到柏林的雪。
            <br />
            穿过十二座展厅，听见苏打绿的二十年。
          </p>
          <div className="entrances">
            <Link to={'/album/' + seasons[0].id}>
              步入韦瓦第四季
              <ArrowRight size={17} />
            </Link>
            <Link to={'/album/' + early[0].id} title="从 2005 年开始">
              <History size={16} />
              按编年巡览
            </Link>
          </div>
        </div>
      </section>
      <div className="hall-list">
        <section>
          <Heading name="主展厅" index="01" title="韦瓦第四季" en="Vivaldi Project" />
          <div className="seasons">
            {seasons.map((a, i) => (
              <Link
                key={a.id}
                to={'/album/' + a.id}
                className={'season ' + a.season}
                onPointerEnter={(e) => {
                  if (e.pointerType === 'mouse') preview(a)
                }}
                onPointerLeave={() => preview()}
                onFocus={(e) => {
                  if (e.currentTarget.matches(':focus-visible')) preview(a)
                }}
                onBlur={() => preview()}
              >
                <Landscape view={a.season!} />
                <small>
                  VOL. 0{i + 1} <span>/</span> {a.originalYear}
                </small>
                <h3>{a.title}</h3>
                <div>
                  <span>
                    <MapPin size={14} />
                    {a.city}
                  </span>
                  <ArrowUpRight size={21} />
                </div>
              </Link>
            ))}
          </div>
        </section>
        <section>
          <Heading name="常设展" index="02" title="纪年与回声" en="Early Records" />
          <div className="early-records">
            {early.map((a) => (
              <Link key={a.id} to={'/album/' + a.id}>
                <div className="sleeve">
                  <CoverArt album={a} />
                </div>
                <small>{a.releaseDate}</small>
                <h3>
                  {a.title}
                  <ArrowUpRight size={17} />
                </h3>
                <p>{a.tagline}</p>
              </Link>
            ))}
          </div>
        </section>
        <section>
          <Heading name="特展区" index="03" title="现场与番外" en="Beyond the Studio" />
          <div className="encore">
            {special.map((a) => (
              <Link key={a.id} to={'/album/' + a.id} className={a.id}>
                <small>
                  {a.artistDisplay || '苏打绿 Sodagreen'} · {a.originalYear}
                </small>
                <h3>
                  {a.id === 'pond-fables' ? '推开隐藏展室：' : ''}
                  {a.title}
                  <ArrowUpRight />
                </h3>
              </Link>
            ))}
          </div>
        </section>
        <p className="colophon">
          <Disc3 size={16} /> SODAGREEN　·　DIGITAL EXHIBITION
        </p>
      </div>
    </div>
  )
}
