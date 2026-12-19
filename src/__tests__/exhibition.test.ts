import { existsSync, readFileSync, statSync } from 'node:fs'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { albums } from '../data/albums'
import { bundledOriginalAlbums } from '../context/AudioPlayerContext'
import { matchLocalFile, normalizeTitle, recording, resolvePreview } from '../utils/audioMatcher'
import { getListenLinks } from '../utils/listenLinks'
import { issueTicket, listTickets, revokeTicket } from '../services/guestbook'

const reference = readFileSync('docs/TRACKLIST_REFERENCE.md', 'utf8')
const sections = reference.split(/^## 展厅 \d+：/m).slice(1)
const counts = [
  [12, 5],
  [14, 5],
  [16, 5],
  [19, 6],
  [11, 6],
  [11, 5],
  [10, 5],
  [16, 6],
  [14, 5],
  [11, 5],
  [15, 0],
  [11, 0],
]
const all = albums.flatMap((a) => a.tracks.concat(a.reissue?.bonusTracks ?? []))

function luminance(hex: string) {
  expect(hex).toMatch(/^#[0-9a-f]{6}$/i)
  return [1, 3, 5]
    .map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
    .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0)
}

describe('展馆目录', () => {
  it('12 座展厅、两条完整动线、160 首主曲、53 首特典、35 份歌词标本', () => {
    expect(albums).toHaveLength(12)
    expect(new Set(albums.map((a) => a.id)).size).toBe(12)
    expect(albums.map((a) => a.curationOrder)).toEqual(Array.from({ length: 12 }, (_, i) => i + 1))
    expect(albums.map((a) => a.chronologicalOrder)).toEqual([5, 6, 9, 10, 1, 2, 3, 4, 7, 8, 12, 11])
    expect(albums.flatMap((a) => a.tracks)).toHaveLength(160)
    expect(albums.flatMap((a) => a.reissue?.bonusTracks ?? [])).toHaveLength(53)
    expect(all.filter((t) => t.lyricQuote)).toHaveLength(35)
    for (const t of all) {
      expect(t.title.trim()).toBeTruthy()
      for (const value of [t.number, t.itunesTrackId, t.durationSec]) {
        expect(Number.isInteger(value)).toBe(true)
        expect(value).toBeGreaterThan(0)
      }
      expect(t.lyricQuote || t.curatorNote?.trim()).toBeTruthy()
    }
  })
  albums.forEach((a, i) => {
    it(a.title + ' · 逐行与参考表比对', () => {
      const section = sections[i]
      expect(section.startsWith('`' + a.id + '`')).toBe(true)
      expect(a.tagline.trim()).toBeTruthy()
      expect(a.curatorEssay.length).toBeGreaterThanOrEqual(120)
      expect(a.curatorEssay.length).toBeLessThanOrEqual(220)
      expect(a.itunesCollectionId).toBe(Number(section.match(/itunesCollectionId`\*\*：`(\d+)/)?.[1]))
      const bonus = a.reissue?.bonusTracks ?? []
      expect([a.tracks.length, bonus.length]).toEqual(counts[i])
      if (i < 10) {
        expect(a.reissue?.itunesCollectionId).toBe(Number(section.match(/itunesCollectionId`: `(\d+)/)?.[1]))
        expect(a.reissue?.summary).toBeTruthy()
        expect(a.reissue?.bonusHighlights.length).toBeGreaterThan(0)
      } else expect(a.reissue).toBeUndefined()
      const rows = section.split(/\r?\n/).filter((line) => /^\| \d+ \|/.test(line))
      expect(rows).toHaveLength(a.tracks.length)
      rows.forEach((line, j) => {
        const t = a.tracks[j]
        const [, number, title, ...rest] = line.split('|').map((v) => v.replaceAll('`', '').trim())
        const subtitle = i === 10 ? rest.shift() : line.match(/subtitle: '([^']+)'/)?.[1]
        expect([t.number, t.title, t.subtitle, t.durationSec]).toEqual([
          +number,
          title,
          subtitle,
          Number(rest.shift()),
        ])
        if (i === 10) expect(t.itunesCollectionId).toBe(Number(rest.shift()))
        expect(t.itunesTrackId).toBe(Number(rest.shift()))
        expect(t.reissueItunesTrackId).toBe(i < 10 ? Number(rest.shift()) : undefined)
        expect(Boolean(t.isInstrumental)).toBe(line.includes('isInstrumental: true'))
        expect(t.lyricQuote).toBe(line.match(/金句\*\*：`"(.+?)"`/)?.[1])
        const moods = line.match(/\['(.+?)'\]/)?.[1]
        expect(t.moodTags).toEqual(moods?.split("', '"))
      })
      const extras = [...section.matchAll(/^(\d+)\. `([^`]+)` — `(\d+)s` (.*)itunesTrackId: (\d+)/gm)]
      expect(extras).toHaveLength(bonus.length)
      extras.forEach(([, num, title, seconds, flags, id], j) => {
        expect(bonus[j]).toMatchObject({
          number: +num,
          title,
          durationSec: +seconds,
          disc: 2,
          itunesTrackId: +id,
        })
        expect(Boolean(bonus[j].isInstrumental)).toBe(flags.includes('isInstrumental: true'))
      })
    })
    it(a.title + ' · WCAG AA 主文字对比度 ≥ 4.5', () => {
      const [dark, light] = [a.theme.bg, a.theme.textPrimary].map(luminance).sort((x, y) => x - y)
      expect((light + 0.05) / (dark + 0.05)).toBeGreaterThanOrEqual(4.5)
    })
  })
})

afterEach(() => vi.unstubAllGlobals())
describe('唱针与听歌入口', () => {
  it('五大 HTTPS 链接覆盖全部版本并保留精确链接', () => {
    for (const a of albums)
      for (const t of [...a.tracks, ...(a.reissue?.bonusTracks ?? [])]) {
        for (const edition of ['original', 'reissue'] as const) {
          const links = getListenLinks(t, a, edition)
          for (const p of ['qq', 'apple', 'youtube', 'netease', 'spotify'] as const) {
            const u = new URL(links[p])
            expect(u.protocol).toBe('https:')
            expect(u.hostname).toBeTruthy()
          }
          expect(links.apple).toContain(String(recording(t, a, edition).trackId))
        }
      }
    const qq = 'https://y.qq.com/n/ryqq/songDetail/abc'
    expect(getListenLinks({ ...all[0], listenLinks: { qq } }, albums[0]).qq).toBe(qq)
  })
  it('曲号、艺人、繁简、版本、多种文件扩展名与同名消歧', () => {
    const files = [
      '03. 蘇打綠 - 小情歌 (Live).flac',
      '07 下雨的夜晚.mp3',
      '小情歌（苏打绿版）.m4a',
      '飛魚.ogg',
      '频率.wav',
    ].map((name) => new File([], name))
    const love = albums[5].tracks[2]
    expect(matchLocalFile([files[0]], love)).toBe(files[0])
    expect(matchLocalFile(files, albums[3].tracks[6])).toBe(files[1])
    expect(matchLocalFile(files, love, 'reissue')).toBe(files[2])
    expect(matchLocalFile(files, albums[4].tracks[1])).toBe(files[3])
    expect(matchLocalFile(files, albums[4].tracks[6])).toBe(files[4])
    expect(matchLocalFile(files, albums[2].tracks[2])).toBeUndefined()
    expect(normalizeTitle('無與倫比 煩惱 飛魚 頻率 時間 過 愛 夢 樂')).toBe(
      '无与伦比烦恼飞鱼频率时间过爱梦乐',
    )
  })
  it('同名曲目按原版、复刻和特典录音分别匹配，不依赖文件顺序', () => {
    const original = new File([], '03. 蘇打綠 - 小情歌.flac')
    const reissue = new File([], '小情歌（蘇打綠版）.m4a')
    const bonus = new File([], 'CD2-05 蘇打綠 - 小情歌【故事未了版】.mp3')
    const live = new File([], '小情歌 (Live).ogg')
    const love = albums[5].tracks[2]
    const winter = albums[3].reissue!.bonusTracks[4]
    const files = [reissue, live, original, bonus]
    for (const order of [files, [...files].reverse()]) {
      expect(matchLocalFile(order, winter, 'reissue')).toBe(bonus)
      expect(matchLocalFile(order, love, 'original')).toBe(original)
      expect(matchLocalFile(order, love, 'reissue')).toBe(reissue)
      expect(matchLocalFile(order, albums[8].tracks[8], 'original')).toBe(live)
      expect(matchLocalFile(order, albums[8].tracks[8], 'reissue')).toBe(reissue)
    }
  })
  it('无眠台语原版与国语版的完整曲名优先于宽松匹配', () => {
    const original = new File([], '10. 蘇打綠 - 無眠.flac')
    const mandarin = new File([], '14 無眠（國語版）.mp3')
    for (const order of [[mandarin, original], [original, mandarin]]) {
      expect(matchLocalFile(order, albums[1].tracks[9])).toBe(original)
      expect(matchLocalFile(order, albums[8].tracks[13])).toBe(mandarin)
    }
  })
  it('读取目录中的现场标记和展签中的语言信息', () => {
    const live = new File([], '09 小情歌.flac')
    const original = new File([], '03 小情歌.flac')
    Object.defineProperty(live, 'webkitRelativePath', { value: '音樂/十年一刻 Live/09 小情歌.flac' })
    Object.defineProperty(original, 'webkitRelativePath', { value: '音樂/小宇宙/03 小情歌.flac' })
    const mandarin = new File([], '14 無眠（國語版）.flac')
    const taiwanese = new File([], '10 無眠（臺語版）.flac')
    expect(matchLocalFile([mandarin], albums[1].tracks[9])).toBeUndefined()
    expect(matchLocalFile([taiwanese], albums[8].tracks[13])).toBeUndefined()
    const files = [live, original, mandarin, taiwanese]
    for (const order of [files, [...files].reverse()]) {
      expect(matchLocalFile(order, albums[5].tracks[2])).toBe(original)
      expect(matchLocalFile(order, albums[8].tracks[8])).toBe(live)
      expect(matchLocalFile(order, albums[1].tracks[9])).toBe(taiwanese)
      expect(matchLocalFile(order, albums[8].tracks[13])).toBe(mandarin)
    }
  })
  it('曲名相同且场次仅在目录可见时，区分录音室、十年与二十年现场', () => {
    const files = ['小宇宙/03 小情歌（原版）.wav', '十年一刻 Live/09 小情歌.wav', '二十年一刻 Live/11 小情歌.wav']
      .map(path => Object.defineProperty(new File([], path.split('/')[1]), 'webkitRelativePath', { value: path }))
    for (const order of [files, [...files].reverse()]) {
      expect(matchLocalFile(order, albums[5].tracks[2])).toBe(files[0])
      expect(matchLocalFile(order, albums[8].tracks[8])).toBe(files[1])
      expect(matchLocalFile(order, albums[10].tracks[10])).toBe(files[2])
    }
  })
  it('文件名中的明确语种优先于曲库分类，目录标记就近匹配', () => {
    for (const path of ['國語流行/蘇打綠/無眠（臺語版）.flac', '國語流行/臺語版/無眠.flac']) {
      const file = Object.defineProperty(new File([], path.split('/').at(-1)!), 'webkitRelativePath', { value: path })
      expect(matchLocalFile([file], albums[1].tracks[9])).toBe(file)
      expect(matchLocalFile([file], albums[8].tracks[13])).toBeUndefined()
    }
  })
  it('跨合辑复刻命中、冬季增轨、特典与现场 ID', async () => {
    const winter = albums[3],
      live = albums[10]
    expect(recording(winter.tracks[6], winter, 'reissue')).toEqual({
      collectionId: 1795424991,
      trackId: 1795425004,
    })
    expect(recording(winter.reissue!.bonusTracks[4], winter, 'reissue').trackId).toBe(1795425186)
    expect(recording(live.tracks[3], live, 'original')).toEqual({
      collectionId: 1830927060,
      trackId: 1830927292,
    })
    const lookup = vi.fn(async (url: string) => ({
      ok: true,
      json: async () => ({
        results: [
          {
            trackId: url.includes('1609569245') ? 1609569670 : 1,
            trackNumber: 9,
            discNumber: 1,
            previewUrl: 'https://example.org/' + (url.includes('1609569245') ? 'correct' : 'wrong'),
          },
        ],
      }),
    }))
    vi.stubGlobal('fetch', lookup)
    const preview = () =>
      resolvePreview(albums[8].tracks[8], albums[8], 'reissue', albums, new AbortController().signal)
    expect(await Promise.all([preview(), preview()])).toEqual(Array(2).fill('https://example.org/correct'))
    expect(lookup).toHaveBeenCalledTimes(2)
  })
  it('断网不抛异常，不缓存失败响应，取消后不选择旧歌', async () => {
    const mock = vi.fn().mockRejectedValue(new Error('offline'))
    vi.stubGlobal('fetch', mock)
    const controller = new AbortController()
    const preview = () => resolvePreview(all[0], albums[0], 'original', albums, controller.signal)
    expect(await preview()).toBeUndefined()
    expect(mock.mock.calls[1][0]).toContain('/search?')
    mock.mockResolvedValue({
      ok: true,
      json: async () => ({
        results: [{ trackId: all[0].itunesTrackId, previewUrl: 'https://example.org/preview' }],
      }),
    })
    const pending = preview()
    controller.abort()
    expect(await pending).toBeUndefined()
    expect(mock).toHaveBeenCalledTimes(3)
  })
})

describe('观展票根', () => {
  it('持久化、递增编号、撤回不复用、保护种子票根与拒绝空白留言', async () => {
    const data = new Map<string, string>()
    vi.stubGlobal('localStorage', {
      getItem: (key: string) => data.get(key) ?? null,
      setItem: (key: string, value: string) => data.set(key, value),
    })
    const seeds = await listTickets()
    expect(seeds).toHaveLength(8)
    expect(seeds.every((t) => t.isSeed)).toBe(true)
    expect(await revokeTicket(seeds[0].id)).toBe(false)
    const input = { nickname: '听众', firstSong: '日光', albumId: albums[0].id, message: '想留住这段日光。' }
    await expect(issueTicket({ ...input, message: '    ' })).rejects.toThrow()
    const first = await issueTicket(input)
    expect(first.ticketNo).toBe('SG-0009')
    expect((await listTickets())[0]).toEqual(first)
    expect(await revokeTicket(first.id)).toBe(true)
    expect(await listTickets()).toEqual(seeds)
    expect((await issueTicket(input)).ticketNo).toBe('SG-0010')
  })
})

describe('内置封面与原版完整音频资源', () => {
  it('全部 12 张原版封面与 10 张复刻版封面已落盘 public/covers/', () => {
    let coverCount = 0
    for (const album of albums) {
      const original = `public/covers/${album.id}.jpg`
      expect(existsSync(original), original).toBe(true)
      expect(statSync(original).size).toBeGreaterThan(10_000)
      coverCount++
      if (album.reissue) {
        const reissue = `public/covers/${album.id}-reissue.jpg`
        expect(existsSync(reissue), reissue).toBe(true)
        expect(statSync(reissue).size).toBeGreaterThan(10_000)
        coverCount++
      }
    }
    expect(coverCount).toBe(22)
  })

  it('8 张原版录音室专辑全部 104 首完整 .m4a 音频已落盘 public/audio/', () => {
    let audioCount = 0
    for (const album of albums) {
      if (!bundledOriginalAlbums.has(album.id)) continue
      for (const track of album.tracks) {
        const file = `public/audio/${album.id}/${String(track.number).padStart(2, '0')}.m4a`
        expect(existsSync(file), file).toBe(true)
        expect(statSync(file).size).toBeGreaterThan(20_000)
        audioCount++
      }
    }
    expect(audioCount).toBe(104)
  })
})
