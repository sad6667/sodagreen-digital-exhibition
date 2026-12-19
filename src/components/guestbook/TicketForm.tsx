import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Ticket, X } from 'lucide-react'
import { albums } from '../../data/albums'
import { issueTicket } from '../../services/guestbook'
import type { GuestbookEntry } from '../../types/exhibition'
import { normalizeTitle } from '../../utils/audioMatcher'
import { songs } from './songs'

interface Props {
  albumId: string
  onClose: () => void
  onIssued: (entry: GuestbookEntry) => void
}

export function TicketForm({ albumId, onClose, onIssued }: Props) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [theme, setTheme] = useState(albumId || albums[0].id)
  const [nickname, setNickname] = useState('')
  const [song, setSong] = useState('')
  const [message, setMessage] = useState('')
  const [expanded, setExpanded] = useState(false)
  const [active, setActive] = useState(-1)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const query = song.trim().toLowerCase()
  const key = normalizeTitle(query)
  const suggestions = songs.filter(item => item.track.title.toLowerCase().includes(query) ||
    (key && item.normalized.includes(key)))
  const messageLength = [...message.trim()].length

  useEffect(() => {
    const node = dialog.current!
    node.showModal()
    return () => node.close()
  }, [])

  const activeId = expanded ? suggestions[active]?.id : undefined
  useEffect(() => {
    if (activeId) document.getElementById(activeId)?.scrollIntoView({ block: 'nearest' })
  }, [activeId])

  function choose(item: typeof songs[number]) {
    setSong(item.track.title)
    setTheme(item.album.id)
    setExpanded(false)
    setActive(-1)
  }

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (busy) return
    if (!nickname.trim() || [...nickname.trim()].length > 20) return setError('请填写 1–20 字的观展昵称。')
    if (!song.trim()) return setError('请写下一首入坑曲或最爱的歌。')
    if (messageLength < 5 || messageLength > 180) return setError('观展寄语需要 5–180 字。')
    setBusy(true)
    try {
      onIssued(await issueTicket({ nickname, firstSong: song, albumId: theme, message }))
    } catch {
      setError('未能保存票根，请检查本机浏览器的存储权限与可用空间。')
      setBusy(false)
    }
  }

  return <dialog className="sg-dialog sg-ticket-form" ref={dialog} aria-labelledby="ticket-heading"
    onCancel={event => { event.preventDefault(); if (!busy) onClose() }}>
    <button type="button" className="sg-close" aria-label="关闭签发窗口" onClick={onClose} disabled={busy}><X size={20} /></button>
    <p className="sg-caption">admission ticket</p>
    <h2 id="ticket-heading">签发观展票根</h2>
    <form onSubmit={submit}>
      <label>观展昵称
        <input required value={nickname} placeholder="1–20 字" onChange={event => setNickname(event.target.value)} />
      </label>
      <div className="sg-song-field">
        <label htmlFor="ticket-song">我的入坑曲 / 最爱曲目</label>
        <input id="ticket-song" role="combobox" aria-controls="sg-suggestions" aria-expanded={expanded}
          aria-autocomplete="list" autoComplete="off" required value={song} placeholder="搜索馆藏曲目，也可以自由填写"
          aria-activedescendant={activeId}
          onFocus={() => setExpanded(true)} onBlur={() => setExpanded(false)}
          onChange={event => { setSong(event.target.value); setExpanded(true); setActive(-1) }}
          onKeyDown={event => {
            if (event.nativeEvent.isComposing) return
            if (event.key === 'Escape' && expanded) {
              event.preventDefault()
              setExpanded(false)
            } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
              event.preventDefault()
              const next = Math.min(suggestions.length - 1, Math.max(0, active + (event.key === 'ArrowDown' ? 1 : -1)))
              setExpanded(true)
              setActive(next)
            } else if (event.key === 'Enter' && expanded && suggestions[active]) {
              event.preventDefault()
              choose(suggestions[active])
            }
          }} />
        <div id="sg-suggestions" role="listbox" aria-label="馆藏曲目" hidden={!expanded}>
          {expanded && suggestions.map((item, index) => <div role="option" key={item.id} id={item.id}
            aria-selected={index === active} onMouseDown={event => event.preventDefault()}
            onClick={() => choose(item)}>
            <span>{item.track.title}</span>
            <small>{item.album.title}{item.edition === 'reissue' && ' · CD2'}</small>
          </div>)}
          {!suggestions.length && <div role="option" aria-disabled="true">馆藏之外，保留手填曲名</div>}
        </div>
      </div>
      <div>
        <label htmlFor="ticket-album">票根主题专辑</label>
        <select id="ticket-album" value={theme} onChange={event => setTheme(event.target.value)}>
          {albums.map(item => <option key={item.id} value={item.id}>{item.title}</option>)}
        </select>
      </div>
      <label>观展寄语 <span>{messageLength} / 180</span>
        <textarea required rows={4} value={message} placeholder="写下你与这首歌的故事，5–180 字"
          onChange={event => setMessage(event.target.value)} />
      </label>
      {error && <p className="sg-error" role="alert">{error}</p>}
      <p>票根仅保存在此浏览器，可随时撤回。</p>
      <button type="submit" disabled={busy} className="sg-action"><Ticket size={18} />{busy ? '签发中…' : '签发我的票根'}</button>
    </form>
  </dialog>
}
