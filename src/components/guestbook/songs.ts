import { albums } from '../../data/albums'
import { normalizeTitle } from '../../utils/audioMatcher'

export const songs = albums.flatMap(album => [
  ...album.tracks.map(track => ({ album, track, edition: 'original' as const })),
  ...(album.reissue?.bonusTracks ?? []).map(track => ({ album, track, edition: 'reissue' as const })),
]).map(song => ({
  ...song,
  id: song.album.id + '-' + song.edition + '-' + song.track.number,
  normalized: normalizeTitle(song.track.title),
}))

// 完整曲名保留 Live、复刻等版本标记，同名录音再优先匹配票根的主题专辑。
export function findSong(title: string, albumId: string) {
  const exact = songs.filter(song => song.track.title.toLowerCase() === title.toLowerCase())
  const key = normalizeTitle(title)
  const matches = exact.length || !key ? exact : songs.filter(song => song.normalized === key)
  return matches.find(song => song.album.id === albumId)
    ?? matches.find(song => song.edition === 'original' && !/[（(]/.test(song.track.title))
    ?? matches[0]
}
