import type { AlbumEntry, Edition, TrackItem } from '../types/exhibition'

// 只折叠曲目和常见文件标签涉及的繁简字，保留「一」「一一」等短曲名。
const simplified = new Map(
  ('臺台 蘇苏 綠绿 魚鱼 無无 與与 倫伦 煩烦 惱恼 飛飞 頻频 時时 間间 過过 愛爱 夢梦 樂乐 ' +
   '車车 經经 們们 噴喷 內内 異异 戲戏 後后 點点 聲声 詩诗 蟬蝉 圍围 園园 熱热 動动 來来 ' +
   '開开 戰战 歐欧 電电 話话 給给 從从 葉叶 獨独 處处 閒闲 說说 見见 裡里 裏里 個个 靜静 騰腾 ' +
   '華华 戀恋 豔艳 艷艳 對对 殺杀 線线 館馆 諾诺 舉举 牆墙 風风 適适 潑泼 嚴严 練练 習习 ' +
   '雙双 攝摄 視视 聽听 覺觉 鱒鳟 復复 暫暂 號号 揹背 墜坠 這这 單单 簡简 麗丽 藍蓝 ' +
   '隻只 於于 遲迟 羅罗 門门 傷伤 盪荡 遊游 遺遗 邊边 場场 別别 紅红 牽牵 國国 願愿 歡欢 ' +
   '恆恒 額额 寫写 夠够 結结 溫温 繭茧 當当 連连 會会 讓让 親亲 製制 煙烟 島岛 ' +
   '氣气 終终 參参 盡尽 頭头 轉转 腦脑 實实 樸朴 贏赢 雲云 語语 記记 窺窥 種种 ' +
   '麼么 響响 閱阅 憶忆 繼继 題题 認认 雖虽 媽妈 證证 維维 義义 嶼屿 錄录 ' +
   '蘋苹 極极 兩两 錯错 諒谅 沒没 淚泪 聯联 貝贝 變变').split(' ').map(pair => [pair.charAt(0), pair.charAt(1)]),
)

export const audioExtension = /\.(?:mp3|flac|m4a|wav|ogg)$/i
const artist = /^(?:(?:苏打绿|鱼丁糸)\s*)?(?:sodagreen|oaeen)\s*[-–—_.:\s]+|^(?:苏打绿|鱼丁糸)\s*[-–—_.:\s]+/
const sequence = /^(?:(?:cd|disc)\s*\d+\s*[-_. ]+)?(?:\d[-.])?\d{1,3}[\s._、:–—-]+/

function fold(value: string) {
  return value.normalize('NFKC').toLowerCase().replace(/[\u3400-\u9fff]/g, char => simplified.get(char) ?? char)
}

function titleStem(name: string) {
  return fold(name.split(/[/\\]/).pop() ?? '')
    .replace(audioExtension, '').trim()
    .replace(sequence, '').replace(artist, '').replace(sequence, '')
}

function titleKey(stem: string) {
  return stem.replace(/[^\p{L}\p{N}]/gu, '')
}

function baseTitle(stem: string) {
  return titleKey(stem.replace(/(?:\s*(?:\([^()]*\)|\[[^\]]*\]|【[^】]*】))+$/, ''))
}

export function normalizeTitle(name: string): string {
  return baseTitle(titleStem(name))
}

const reissue = /鱼版|鱼丁糸版|苏打绿版|复刻|重录|reissue/
const live = /live\b|现场|故事未了|二十年一刻|印夏天/
function performance(value: string) {
  if (value.includes('二十年一刻')) return 'anniversary'
  if (value.includes('故事未了')) return 'symphony'
  if (/live\s*in\s*summer|印夏天/.test(value)) return 'summer'
  return live.test(value) ? 'live' : 'studio'
}

export function matchLocalFile(files: File[], track: TrackItem, edition: Edition = 'original'): File | undefined {
  const requested = titleStem(track.title)
  const title = baseTitle(requested)
  if (!title) return
  const fullTitle = titleKey(requested)
  const wantsReissue = edition === 'reissue' || reissue.test(requested)
  // 特典等曲名自带录音标记。若复刻另有音轨，原曲的 Live 等标记可能已不适用。
  const replaced = edition === 'reissue' && track.reissueItunesTrackId !== undefined
    && track.reissueItunesTrackId !== track.itunesTrackId
  const language = (requested + ' ' + fold(track.subtitle ?? '')).match(/台语|国语/)?.[0]
  const target = performance(requested)
  const preferRecording = fullTitle !== title && !replaced
  let match: File | undefined
  let highest = -1
  for (const file of files) {
    if (!audioExtension.test(file.name)) continue
    const name = titleStem(file.name)
    if (baseTitle(name) !== title) continue
    const version = fold(file.webkitRelativePath || file.name)
    const exact = titleKey(name) === fullTitle
    const sameEdition = reissue.test(version) === wantsReissue
    const session = performance(version)
    // 由文件名向父目录取最近的标记，避免上层曲库分类覆盖文件语种。
    const fileLanguage = version.match(/台语|国语/g)?.at(-1)
    // 已标明的异语版本不替代原曲，留给静态路径或官方试听处理。
    if (language && fileLanguage && language !== fileLanguage) continue
    // 从高到低按录音标记、版本、具体场次、现场属性、完整曲名排序。
    const score = [
      Boolean(language && fileLanguage),
      preferRecording && exact && target === session,
      target === session && target !== 'live' && target !== 'studio',
      sameEdition,
      session === target,
      (session === 'studio') === (target === 'studio'),
      exact,
    ].reduce((rank, matched) => rank * 2 + Number(matched), 0)
    if (score > highest) {
      highest = score
      match = file
    }
  }
  return match
}

export function recording(track: TrackItem, album: AlbumEntry, edition: Edition) {
  if (edition === 'reissue' && album.reissue) {
    return {
      collectionId: album.reissue.itunesCollectionId,
      trackId: track.reissueItunesTrackId ?? track.itunesTrackId,
    }
  }
  return { collectionId: track.itunesCollectionId ?? album.itunesCollectionId, trackId: track.itunesTrackId }
}

interface Song {
  trackId?: number
  collectionId?: number
  discNumber?: number
  trackNumber?: number
  trackName?: string
  artistName?: string
  previewUrl?: string
}

const collections = new Map<number, Promise<Song[]>>()

// 试听地址过期或解码失败时，只清理包含该地址的专辑，下一次点播会重新查询。
export function invalidatePreview(url: string) {
  for (const [id, request] of collections) {
    request.then(songs => {
      if (collections.get(id) === request && songs.some(song => song.previewUrl === url)) collections.delete(id)
    })
  }
}

async function requestSongs(query: string): Promise<Song[]> {
  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), 7000)
  try {
    const response = await fetch('https://itunes.apple.com/' + query, { signal: controller.signal })
    if (!response.ok) return []
    const data = await response.json()
    if (!Array.isArray(data?.results)) return []
    return data.results.filter((item: Song) => item && typeof item.previewUrl === 'string' && item.previewUrl.startsWith('https://'))
  } catch {
    return []
  } finally {
    clearTimeout(timeout)
  }
}

function lookup(id: number) {
  const existing = collections.get(id)
  if (existing) return existing
  const request = requestSongs('lookup?id=' + id + '&entity=song&limit=200&country=TW&lang=zh_tw')
  collections.set(id, request)
  // 共享同一专辑的在途请求，但断网或空响应不阻塞之后的重试。
  request.then(songs => { if (!songs.length) collections.delete(id) })
  return request
}

// 复刻合辑会借用其他主碟或特典的音轨，也有保留原版的器乐曲。
function otherCollection(catalogue: AlbumEntry[], id: number, selected: number) {
  for (const album of catalogue) {
    const original = album.tracks.find(item => item.itunesTrackId === id)
    if (original) return original.itunesCollectionId ?? album.itunesCollectionId
    const reissue = album.reissue
    if (!reissue || reissue.itunesCollectionId === selected) continue
    if (reissue.bonusTracks.some(item => item.itunesTrackId === id)
      || album.tracks.some(item => item.reissueItunesTrackId === id && item.disc !== 2 && !live.test(fold(item.title)))) {
      return reissue.itunesCollectionId
    }
  }
}

export async function resolvePreview(
  track: TrackItem, album: AlbumEntry, edition: Edition, catalogue: AlbumEntry[], signal: AbortSignal,
): Promise<string | undefined> {
  const { collectionId, trackId } = recording(track, album, edition)
  const exact = (song: Song) => trackId !== undefined && song.trackId === trackId
  const songs = await lookup(collectionId)
  if (signal.aborted) return
  const match = songs.find(exact)
  if (match) return match.previewUrl

  const other = edition === 'reissue' && trackId ? otherCollection(catalogue, trackId, collectionId) : undefined
  if (other && other !== collectionId) {
    const alternate = (await lookup(other)).find(exact)
    if (signal.aborted) return
    if (alternate) return alternate.previewUrl
  } else {
    // 曲序可能因现场合辑、增轨而错位，不能只按数字取歌。
    const names = songs.filter(song => song.trackName && normalizeTitle(song.trackName) === normalizeTitle(track.title))
    const samePosition = names.find(song => song.discNumber === (track.disc ?? 1) && song.trackNumber === track.number)
    if (samePosition || names.length === 1) return (samePosition ?? names[0]).previewUrl
  }
  const artist = album.artistDisplay?.includes('鱼丁糸') ? '魚丁糸' : '蘇打綠'
  const term = new URLSearchParams({ term: artist + ' ' + track.title })
  const results = await requestSongs('search?' + term + '&entity=song&country=TW')
  if (signal.aborted) return
  const titleMatch = results.find(song => song.trackName && normalizeTitle(song.trackName) === normalizeTitle(track.title)
    && (!song.collectionId || song.collectionId === (other ?? collectionId))
    && (!song.artistName || /苏打绿|鱼丁糸|sodagreen|oaeen/.test(fold(song.artistName))))
  return (results.find(exact) ?? titleMatch)?.previewUrl
}
