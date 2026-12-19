import { useLayoutEffect, useRef } from 'react'
import { Link, useMatch } from 'react-router-dom'
import { History, ChevronLeft, ChevronRight } from 'lucide-react'
import { albums } from '../../data/albums'
import { useExhibition } from '../../context/ExhibitionContext'

const chronology = [...albums].sort((a, b) => a.chronologicalOrder - b.chronologicalOrder)
export function TimelineDock() {
  const selected = useMatch('/album/:id')?.params.id
  const row = useRef<HTMLDivElement>(null)
  const { quiet } = useExhibition()
  useLayoutEffect(() => {
    const el = row.current!
    const node = el.querySelector<HTMLElement>('[aria-current]')
    if (node) el.scrollLeft = node.offsetLeft - (el.clientWidth - node.clientWidth) / 2
  }, [selected])
  function move(dir: number) {
    row.current?.scrollBy({
      left: dir * row.current.clientWidth * 0.8,
      behavior: quiet ? 'instant' : 'smooth',
    })
  }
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
