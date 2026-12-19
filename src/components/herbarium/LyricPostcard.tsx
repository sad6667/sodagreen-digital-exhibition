import { useEffect, useRef, useState } from 'react'
import { Download } from 'lucide-react'
import { downloadPostcard, renderPostcard, type Postcard, type PostcardRatio } from '../../utils/postcardRenderer'

export function LyricPostcard({ album, track }: Pick<Postcard, 'album' | 'track'>) {
  const [ratio, setRatio] = useState<PostcardRatio>('1:1')
  const [signature, setSignature] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const canvas = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    let current = true
    setError('')
    document.fonts.ready.then(() => {
      if (current && canvas.current) renderPostcard(canvas.current, { album, track, signature, ratio })
    }).catch(() => setError('无法绘制预览，请检查浏览器是否支持 Canvas。'))
    return () => { current = false }
  }, [album, track, ratio, signature])

  async function save() {
    setBusy(true)
    setError('')
    try {
      await downloadPostcard({ album, track, ratio, signature })
    } catch {
      setError('导出未成功，请稍后重试。')
    } finally {
      setBusy(false)
    }
  }

  return <div className="sg-postcard">
    <div className="sg-proof">
      <canvas ref={canvas} aria-label={track.title + ' · ' + track.lyricQuote} role="img" />
    </div>
    <div className="sg-export">
      <p className="sg-caption">lyric postcard</p>
      <h2 id="sg-dialog-title">歌词明信片</h2>
      <div className="sg-ratios">
        <button type="button" aria-pressed={ratio === '1:1'} onClick={() => setRatio('1:1')}>
          1:1 方形明信片<small>1080 × 1080</small>
        </button>
        <button type="button" aria-pressed={ratio === '9:16'} onClick={() => setRatio('9:16')}>
          9:16 手机壁纸<small>1080 × 1920</small>
        </button>
      </div>
      <label>落款署名 / 日期
        <input value={signature} placeholder="选填，最多 24 字" maxLength={24}
          onChange={event => setSignature(event.target.value)} />
      </label>
      {error && <p role="alert" className="sg-error">{error}</p>}
      <button type="button" disabled={busy} className="sg-action" onClick={() => void save()}>
        <Download size={16} />{busy ? '生成中…' : '保存高清明信片 PNG'}
      </button>
    </div>
  </div>
}
