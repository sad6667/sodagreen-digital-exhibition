import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Link, useMatch } from 'react-router-dom'
import { ChevronLeft, ChevronRight, History, X } from 'lucide-react'
import { albums } from '../../data/albums'
import { useExhibition } from '../../context/ExhibitionContext'
import { useMuseum } from '../../scene/MuseumContext'

const chronology = [...albums].sort((a, b) => a.chronologicalOrder - b.chronologicalOrder)

export function TimelineDock() {
  const selected = useMatch('/album/:id')?.params.id
  const row = useRef<HTMLDivElement>(null)
  const wrap = useRef<HTMLDivElement>(null)
  const { quiet } = useExhibition()
  const { enabled } = useMuseum()
  const [open, setOpen] = useState(false)

  useLayoutEffect(() => {
    const el = row.current
    if (!el) return
    const node = el.querySelector<HTMLElement>('[aria-current]')
    if (node) el.scrollLeft = node.offsetLeft - (el.clientWidth - node.clientWidth) / 2
  }, [selected, open])

  useEffect(() => {
    if (!enabled || !open) return
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setOpen(false)
    }
    const onOutside = (event: PointerEvent) => {
      if (wrap.current && !wrap.current.contains(event.target as Node)) setOpen(false)
    }
    window.addEventListener('keydown', onKey)
    window.addEventListener('pointerdown', onOutside)
    return () => {
      window.removeEventListener('keydown', onKey)
      window.removeEventListener('pointerdown', onOutside)
    }
  }, [enabled, open])

  function move(dir: number) {
    row.current?.scrollBy({
      left: dir * row.current.clientWidth * 0.8,
      behavior: quiet ? 'instant' : 'smooth',
    })
  }

  if (!enabled) {
    return (
      <nav className="history-row" aria-label="编年史时空轴">
        <span>
          <History size={17} />
          时空轴
        </span>
        <button aria-label="向前滚动时空轴" onClick={() => move(-1)}>
          <ChevronLeft size={16} />
        </button>
        <div ref={row}>
          {chronology.map((a) => (
            <Link
              key={a.id}
              to={'/album/' + a.id}
              aria-current={a.id === selected ? 'page' : undefined}
              title={a.releaseDate + ' · ' + a.title}
              aria-label={a.releaseDate + ' · ' + a.title}
            >
              <i />
              {a.season && a.originalYear === '2009' ? a.releaseDate : a.originalYear}
            </Link>
          ))}
        </div>
        <button aria-label="向后滚动时空轴" onClick={() => move(1)}>
          <ChevronRight size={16} />
        </button>
      </nav>
    )
  }

  return (
    <div ref={wrap} className="timeline-popover-wrap">
      {open && (
        <nav className="history-popover lg-surface lg-pill" aria-label="编年史时空轴">
          <button type="button" className="timeline-step" aria-label="向前滚动时空轴" onClick={() => move(-1)}>
            <ChevronLeft size={15} />
          </button>
          <div ref={row} className="timeline-scroll">
            {chronology.map((a) => (
              <Link
                key={a.id}
                to={'/album/' + a.id}
                aria-current={a.id === selected ? 'page' : undefined}
                title={a.releaseDate + ' · ' + a.title}
                aria-label={a.releaseDate + ' · ' + a.title}
                onClick={() => setOpen(false)}
              >
                <span className="timeline-year">
                  {a.season && a.originalYear === '2009' ? a.releaseDate : a.originalYear}
                </span>
                <small>{a.title}</small>
              </Link>
            ))}
          </div>
          <button type="button" className="timeline-step" aria-label="向后滚动时空轴" onClick={() => move(1)}>
            <ChevronRight size={15} />
          </button>
        </nav>
      )}
      <button
        type="button"
        className="timeline-trigger lg-surface lg-pill"
        aria-expanded={open}
        aria-label={open ? '收起编年史时空轴' : '展开编年史时空轴'}
        title="编年史时空轴 (2005–2025)"
        onClick={() => setOpen(v => !v)}
      >
        {open ? <X size={16} /> : <History size={16} />}
        <span>时空轴</span>
      </button>
    </div>
  )
}
