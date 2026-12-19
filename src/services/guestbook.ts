import { seedGuestbook } from '../data/seedGuestbook'
import type { GuestbookEntry } from '../types/exhibition'

const storageKey = 'sodagreen.guestbook.v1'
type TicketInput = Pick<GuestbookEntry, 'nickname' | 'firstSong' | 'albumId' | 'message'>
interface Ledger {
  lastNumber: number
  entries: GuestbookEntry[]
}

function isEntry(entry: GuestbookEntry) {
  return entry && !entry.isSeed && /^visitor-\d+$/.test(entry.id) &&
    /^SG-\d+$/.test(entry.ticketNo) && typeof entry.firstSong === 'string' &&
    typeof entry.nickname === 'string' && typeof entry.albumId === 'string' &&
    typeof entry.message === 'string' && typeof entry.createdAt === 'string'
}

function readLedger(): Ledger {
  const raw = globalThis.localStorage.getItem(storageKey)
  if (raw === null) return { lastNumber: seedGuestbook.length, entries: [] }
  const ledger: Ledger = JSON.parse(raw)
  if (!Number.isSafeInteger(ledger?.lastNumber) || ledger.lastNumber < seedGuestbook.length ||
      !Array.isArray(ledger.entries) || !ledger.entries.every(isEntry)) {
    throw new Error('本机票根记录异常，已保留原始记录。')
  }
  return ledger
}

// 同源多标签页签发与撤回共用写锁，计数和内容放在同一次写入中。
async function update<T>(change: (ledger: Ledger) => T): Promise<T> {
  const commit = () => {
    const ledger = readLedger()
    const result = change(ledger)
    globalThis.localStorage.setItem(storageKey, JSON.stringify(ledger))
    return result
  }
  return globalThis.navigator?.locks
    ? navigator.locks.request(storageKey, commit)
    : commit()
}

export async function listTickets(): Promise<GuestbookEntry[]> {
  return [...readLedger().entries, ...seedGuestbook.map(entry => ({ ...entry }))]
}

export async function issueTicket(input: TicketInput): Promise<GuestbookEntry> {
  const nickname = input.nickname.trim()
  const message = input.message.trim()
  const firstSong = input.firstSong.trim()
  if (!nickname || [...nickname].length > 20 || !firstSong || !input.albumId ||
      [...message].length < 5 || [...message].length > 180) {
    throw new Error('请检查昵称、入坑曲、主题专辑及寄语长度。')
  }
  return update(ledger => {
    const number = ++ledger.lastNumber
    const entry: GuestbookEntry = {
      id: 'visitor-' + number,
      ticketNo: 'SG-' + String(number).padStart(4, '0'),
      createdAt: new Date().toISOString(),
      nickname, message, firstSong, albumId: input.albumId,
    }
    ledger.entries.unshift(entry)
    return entry
  })
}

export async function revokeTicket(id: string): Promise<boolean> {
  if (!/^visitor-\d+$/.test(id)) return false
  return update(ledger => {
    const index = ledger.entries.findIndex(entry => entry.id === id && !entry.isSeed)
    if (index < 0) return false
    ledger.entries.splice(index, 1)
    return true
  })
}
