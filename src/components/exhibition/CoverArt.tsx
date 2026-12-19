import { memo, useId, useState } from 'react'
import type { AlbumEntry } from '../../types/exhibition'

type CoverProps = { album: AlbumEntry; reissue?: boolean }

export function coverImageUrl(album: AlbumEntry, reissue = false) {
  return `/covers/${album.id}${reissue && album.reissue ? '-reissue' : ''}.jpg`
}

const series = (length: number) => Array.from({ length }, (_, i) => i)

function Motif({ album, ink, light }: { album: AlbumEntry; ink: string; light: string }) {
  const { motif } = album.coverArt
  const offset = album.curationOrder
  switch (motif) {
    case 'circle':
      return <>
        <circle cx="200" cy="179" r="126" fill={light} opacity=".88" />
        {series(4).map(i => <circle key={i} cx="200" cy="179" r={136 + 6 * i} opacity=".6" />)}
        {album.season === 'spring' ? <>
          {series(90).map(i => <path key={i} d="M200 42V-82" transform={`rotate(${i * 4} 200 179)`} strokeWidth={i % 5 ? .45 : 1.35} opacity=".65" />)}
          <path fill={ink} d="M-10 210 Q70 244 130 227 T290 208 T420 173 V410 H-10 Z" />
          {series(25).map(i => <path key={i} transform={`translate(0 ${6 * i})`} d="M-10 210 Q70 244 130 227 T290 208 T420 173" />)}
          <path d="M0 196 Q68 208 183 284 T410 227 V414 H0Z" fill={ink} />
          {series(28).map(i => <path key={i} transform={`translate(0 ${5 * i})`} d="M0 196 Q68 208 183 284 T410 227" />)}
          {[47, 121, 278, 338].map((x, i) =>
            <g key={x} transform={`translate(${x} 415) rotate(${(i % 2 ? 1 : -1) * 14}) scale(${.67 + .35 * (i % 2)})`} fill={ink} strokeWidth="1.5">
              <path d="M0 0 Q-24 -130 0 -210 Q10 -178 -8 -141 Q-13 -183 0 -210" />
              {series(7).map(j => <path key={j} transform={`translate(-9 ${-58 - j * 12}) scale(${j % 2 ? -1 : 1} 1)`} d="M0 0 Q14 -43 47 -61 Q43 -29 0 0 Z M0 0 L40 -52" />)}
            </g>
          )}
        </> : <>
          {series(10).map(i => <ellipse key={i} cx="200" cy="195" rx={166 + i * 9} ry={42 + i * 3} transform="rotate(-33 200 195)" />)}
          <circle cx="332" cy="82" r="20" fill={ink} />
          <circle cx="84" cy="293" r="12" fill="currentColor" />
        </>}
      </>
    case 'lines':
      return <g transform={`rotate(${album.season ? -25 : 12} 200 200)`}>
        <circle cx="200" cy="201" r="151" fill={light} stroke="none" />
        {series(45).map(i => <path key={i} d={`M${i * 12 - 60} -120 v${270 + 91 * Math.sin(i * .18)} l-94 132 v320`} opacity=".82" stroke={i % 4 ? ink : 'currentColor'} strokeWidth={i % 4 ? 7 : 1.3} />)}
        {series(6).map(i => <path key={i} d={`M-70 ${304 + i * 9} L480 ${72 + i * 8}`} />)}
      </g>
    case 'waves':
      return <>
        <circle cx="260" cy="145" r="116" fill={light} />
        {series(5).map(i => <g key={i} transform={`translate(0 ${i * 61 + 42}) scale(${i % 2 ? 1 : -1} 1) translate(${i % 2 ? 0 : -400} 0)`}>
          <path d="M-20 54 Q43 -18 163 52 T432 38 V400 H-20Z" stroke="none" fill={i % 2 ? ink : light} opacity=".55" />
          {series(13).map(j => <path key={j} d="M-20 54 Q43 -18 163 52 T432 38" transform={`translate(0 ${j * 5}) skewY(${(offset % 5 - 2) * j * .17})`} opacity={1 - j * .044} />)}
        </g>)}
        {album.season === 'autumn' && series(8).map(i => <path key={i} d="M0 0Q-8 -28 18 -37Q22 -10 0 0L-3 7Z M0 0L15 -32" transform={`translate(${(i * 233 + 74) % 360 + 10} ${(i * 137) % 272 + 94}) rotate(${i * 76})`} fill={ink} />)}
      </>
    case 'grid':
      return <>
        {series(14).map(i => <path key={i} d={`M${i * 32} 0V400 M0 ${i * 32}H400`} opacity=".28" />)}
        {[75, 185, 324].map((x, i) => <g key={x} transform={`translate(${x} ${i === 1 ? 68 : 145})`}>
          <path d="M-198 320L0 0L200 320Z" fill={ink} />
          <path d="M-198 320L0 0L-54 320Z" fill={light} />
          {series(20).map(j => <path key={j} d={`M0 0L${-191 + 20 * j} 320 M${-9.9 * j} ${16 * j} L${-2.7 * j} ${12 * j} L${j * 10} ${j * 16}`} />)}
        </g>)}
      </>
    case 'rings':
      return <>
        <circle cx="155" cy="175" r="134" fill={light} />
        <circle cx="245" cy="218" r="131" fill={ink} opacity=".68" />
        {series(54).map(i => <ellipse key={i} cx="200" cy="199" rx="189" ry={65 + offset * 3} transform={`rotate(${i * 3.33} 200 199)`} opacity=".76" />)}
      </>
    case 'prism':
      return <g transform={`rotate(${offset * 13} 200 200)`}>
        {series(12).map(i => <path key={i} d="M200 201L120 -80L278 -80Z" transform={`rotate(${i * 30} 200 200)`} fill={i % 2 ? light : ink} opacity={i % 3 ? .7 : .27} />)}
        {series(24).map(i => <path key={i} d="M200 19L365 292H35Z" transform={`rotate(${i * 5} 200 200)`} />)}
      </g>
  }
}

export const CoverArt = memo(function CoverArt({ album, reissue = false }: CoverProps) {
  const id = useId().replace(/:/g, '')
  const [failedSrc, setFailedSrc] = useState('')
  const { coverArt } = album
  const edition = reissue ? album.reissue : undefined
  const src = coverImageUrl(album, reissue)
  const palette = (edition && coverArt.reissuePalette) || coverArt.palette
  const stamp = (edition && coverArt.reissueMonogram) || coverArt.monogram
  const artist = album.artistDisplay?.includes('鱼丁糸') ? 'OAEEN' : 'SODAGREEN'
  const year = edition?.reissueYear || album.originalYear

  if (failedSrc !== src) {
    return (
      <img
        src={src}
        alt={edition ? `${album.title}（${edition.label}）` : album.title}
        loading="lazy"
        decoding="async"
        onError={() => setFailedSrc(src)}
        style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
      />
    )
  }

  return <svg width="100%" height="100%" viewBox="0 0 400 400" aria-hidden="true" style={{ display: 'block', color: '#fffaea' }}>
    <defs>
      <linearGradient id={id + 'base'} x1="0" x2=".8" y2="1">
        {palette.map((color, i) => <stop key={i} offset={i / 2} stopColor={color} />)}
      </linearGradient>
      <linearGradient id={id + 'shade'} x1="0" x2="0" y2="1">
        <stop stopColor="#11130f" stopOpacity=".56" />
        <stop offset=".27" stopColor="#161813" stopOpacity="0" />
        <stop offset=".66" stopColor="#161813" stopOpacity="0" />
        <stop offset="1" stopColor="#11130f" stopOpacity=".73" />
      </linearGradient>
      <pattern id={id + 'dots'} width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(17)">
        <circle cx="1" cy="1" r=".7" fill="#120e0a" opacity=".25" />
        <circle cx="3" cy="3" r=".6" fill="#fff" opacity=".32" />
      </pattern>
    </defs>
    <rect width="400" height="400" fill={`url(#${id}base)`} />
    <g fill="none" stroke="currentColor" strokeWidth=".76">
      <Motif album={album} ink={palette[0]} light={palette[2]} />
    </g>
    <rect width="400" height="400" fill={`url(#${id}shade)`} />
    <rect width="400" height="400" fill={`url(#${id}dots)`} />
    <rect x="16" y="16" width="368" height="368" fill="none" stroke="currentColor" opacity=".72" />
    <g fill="currentColor" fontSize="12" fontFamily="Georgia, serif" letterSpacing="2">
      <text x="32" y="46">{artist}</text>
      <text x="368" y="46" textAnchor="end">{year}</text>
      <text x="200" y="362" textAnchor="middle" fontSize={album.enTitle.length > 30 ? 10 : 16}>{album.enTitle}</text>
      <circle cx="200" cy="198" r="65" fill="#151711" fillOpacity=".69" stroke="currentColor" strokeWidth="1.2" />
      <circle cx="200" cy="198" r="60" fill="none" stroke="currentColor" strokeWidth=".65" />
      <text x="200" y="198" dy=".35em" textAnchor="middle" fontFamily="var(--serif)" fontSize={stamp.length > 2 ? 34 : 68}>{stamp}</text>
    </g>
  </svg>
})
