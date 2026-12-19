import { useEffect, useRef, useState } from 'react'
import { PenLine } from 'lucide-react'
import { TicketCard } from '../components/guestbook/TicketCard'
import { TicketForm } from '../components/guestbook/TicketForm'
import { albums } from '../data/albums'
import { seedGuestbook } from '../data/seedGuestbook'
import { listTickets, revokeTicket } from '../services/guestbook'
import type { GuestbookEntry } from '../types/exhibition'
import './collections.css'
import './guestbook.css'

export function GuestbookPage() {
  const panel = useRef<HTMLElement>(null)
  const [tickets, setTickets] = useState<GuestbookEntry[]>(seedGuestbook)
  const [filter, setFilter] = useState('')
  const [writing, setWriting] = useState(false)
  const [fresh, setFresh] = useState('')
  const [error, setError] = useState('')
  const visible = tickets.filter(entry => !filter || filter === entry.albumId)

  useEffect(() => {
    const refresh = () => listTickets().then(setTickets)
      .catch(() => setError('无法读取本机票根，暂时只展示已加载的留言。'))
    void refresh()
    window.addEventListener('storage', refresh)
    return () => window.removeEventListener('storage', refresh)
  }, [])

  async function revoke(id: string) {
    try {
      await revokeTicket(id)
      setTickets(await listTickets())
      setError('')
    } catch {
      setError('未能撤回票根，请检查浏览器存储权限。')
    }
  }

  function issued(entry: GuestbookEntry) {
    setFilter('')
    setTickets(previous => [entry, ...previous])
    setFresh(entry.id)
    setError('')
    setWriting(false)
    panel.current?.scrollTo(0, 0)
    window.scrollTo(0, 0)
  }

  return <section ref={panel} className="sg-collection museum-frost" aria-label="打粉观展留言簿">
    <header className="sg-collection-head">
      <div>
        <p className="sg-caption">the guestbook</p>
        <h1>打粉观展留言簿</h1>
        <p>哪一首歌，让你第一次听见苏打绿？</p>
      </div>
      <button className="sg-action" type="button" onClick={() => setWriting(true)}><PenLine size={17} />签发观展票根</button>
    </header>
    <div className="sg-ticket-filters">
      <h2>观展纪念票根墙 <small aria-live="polite">{visible.length} 张</small></h2>
      <select value={filter} aria-label="按展厅筛选票根" onChange={event => setFilter(event.target.value)}>
        <option value="">全部展厅</option>
        {albums.map(item => <option value={item.id} key={item.id}>{item.title}</option>)}
      </select>
    </div>
    {error && <p className="sg-error" role="alert">{error}</p>}
    <div className="sg-ticket-grid">
      {visible.map(entry => <TicketCard key={entry.id} entry={entry} fresh={fresh === entry.id} onRevoke={revoke} />)}
    </div>
    {!visible.length && <p className="sg-empty">这间展厅还没有票根。来写下第一张吧。</p>}
    {writing && <TicketForm albumId={filter} onIssued={issued} onClose={() => setWriting(false)} />}
  </section>
}
