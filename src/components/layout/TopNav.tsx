import { Link, NavLink } from 'react-router-dom'
import { FolderOpen, Wind, Leaf } from 'lucide-react'
import { useAudioPlayer } from '../../context/AudioPlayerContext'
import { useExhibition } from '../../context/ExhibitionContext'

export function TopNav() {
  const { openFolder, localCount } = useAudioPlayer()
  const { quiet, toggleQuiet } = useExhibition()
  const library = localCount ? '本地曲库 · 已就绪 ' + localCount + ' 首' : '关联本地曲库'
  return (
    <header className="archive-head">
      <div className="head-row">
        <Link to="/" className="wordmark" aria-label="苏打绿音乐展馆首页">
          <img src="/stamp.svg" alt="" width={40} height={40} />
          <span>
            Sodagreen<small>DIGITAL EXHIBITION</small>
          </span>
        </Link>
        <nav aria-label="展馆导航">
          <NavLink to="/" end>
            展馆大堂
          </NavLink>
          <NavLink to="/herbarium">歌词标本馆</NavLink>
          <NavLink to="/guestbook">留言簿</NavLink>
        </nav>
        <div className="head-tools">
          <button onClick={openFolder} aria-label={library} title="关联本地音乐文件夹，仅在浏览器内读取">
            <FolderOpen size={17} />
            <span>{library}</span>
          </button>
          <button
            onClick={toggleQuiet}
            title="静谧模式只影响视觉动效"
            aria-label="静谧模式"
            aria-pressed={quiet}
          >
            {quiet ? <Leaf size={17} /> : <Wind size={17} />}
            <span>静谧模式</span>
            <i />
          </button>
        </div>
      </div>
    </header>
  )
}
