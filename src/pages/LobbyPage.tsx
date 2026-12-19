import { Link } from 'react-router-dom'
import { ArrowRight, ArrowUpRight, History, MapPin, Disc3, Orbit, MoveHorizontal } from 'lucide-react'
import { albums } from '../data/albums'
import { useMuseum } from '../scene/MuseumContext'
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
  const { enabled, focus, hovered, overview, setOverview } = useMuseum()
  if (!enabled) return <LobbyArchive />
  const halls = { vivaldi: '韦瓦第四季', prelude: '纪年与回声', special: '现场与番外' }
  return <section className="museum-lobby" aria-label="展馆大堂">
    <header className="museum-intro">
      <p>2005 <i /> 2025</p>
      <h1>苏打绿<sup>廿年</sup><span>线上音乐展馆</span></h1>
      <div>从台东的日光，到柏林的雪。</div>
      <nav aria-label="快速入馆">
        <Link to={'/album/' + seasons[0].id}>步入韦瓦第四季<ArrowRight size={15} /></Link>
        <Link to={'/album/' + early[0].id}><History size={15} />按编年巡览</Link>
        <button type="button" aria-pressed={overview} onClick={() => setOverview(!overview)}>
          <Orbit size={16} />{overview ? '返回主廊' : '总览中庭'}
        </button>
      </nav>
    </header>
    <div className="museum-caption" aria-live="polite">
      {overview && !hovered ? (
        <button type="button" className="museum-frost" onClick={() => setOverview(false)}>
          <Orbit size={28} /><span>中庭水镜<small>返回主廊</small></span><ArrowRight size={18} />
        </button>
      ) : (
        <Link className="museum-frost" to={'/album/' + focus.id} data-hovered={hovered}>
          <em>{String(focus.curationOrder).padStart(2, '0')}</em>
          <span>
            <small>{halls[focus.hall]}　/　{focus.originalYear}{focus.city && ' · ' + focus.city}</small>
            {focus.id === 'pond-fables' && '推开隐藏展室：'}{focus.title}
          </span>
          <strong>进入展厅<ArrowUpRight size={16} /></strong>
        </Link>
      )}
      {!overview && <p>
        <MoveHorizontal size={16} />
        <span>滚轮切换展厅　·　拖拽环视</span>
        <span>左右滑动切换展厅</span>
      </p>}
    </div>
  </section>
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
