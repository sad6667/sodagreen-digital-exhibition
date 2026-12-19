import type { AlbumEntry, Edition, ListenLinks, TrackItem } from '../types/exhibition'
import { recording } from './audioMatcher'

export function getListenLinks(
  track: TrackItem,
  album: AlbumEntry,
  edition: Edition = 'original',
): Required<ListenLinks> {
  const { trackId } = recording(track, album, edition)
  const artist = album.artistDisplay?.split(' ')[0] || '苏打绿'
  const label = edition === 'reissue' && album.reissue ? ' ' + album.reissue.label : ''
  const query = encodeURIComponent(artist + ' ' + track.title + label)
  const links = {
    netease: 'https://music.163.com/#/search/m/?type=1&s=' + query,
    qq: 'https://y.qq.com/n/ryqq/search?w=' + query,
    apple: trackId ? 'https://music.apple.com/cn/song/' + trackId : 'https://music.apple.com/cn/search?term=' + query,
    spotify: 'https://open.spotify.com/search/' + query,
    youtube: 'https://www.youtube.com/results?search_query=' + query,
  }
  for (const key of Object.keys(links) as (keyof ListenLinks)[]) {
    const exact = track.listenLinks?.[key]
    if (!exact) continue
    try {
      if (new URL(exact).protocol === 'https:') links[key] = exact
    } catch {
      // 无效的手填链接保留平台默认入口。
    }
  }
  return links
}
