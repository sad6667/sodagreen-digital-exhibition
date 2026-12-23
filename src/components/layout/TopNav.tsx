import { Link, NavLink, useLocation } from 'react-router-dom'
import { Compass, Eye, FolderOpen, Footprints, Leaf, Wind } from 'lucide-react'
import { useAudioPlayer } from '../../context/AudioPlayerContext'
import { useExhibition } from '../../context/ExhibitionContext'
import { useMuseum, type NavMode } from '../../scene/MuseumContext'

const NAV_MODES: { id: NavMode; label: string; title: string; icon: typeof Footprints }[] = [
  { id: 'walk', label: '漫步', title: '第一人称自由漫步 (WASD / 拖拽 / 点击地板)', icon: Footprints },
  { id: 'orbit', label: '导览', title: '环形轨道逐站导览', icon: Compass },
  { id: 'overview', label: '总览', title: '中庭水镜全景总览', icon: Eye },
]

export function TopNav() {
  const { openFolder, localCount } = useAudioPlayer()
  const { quiet, toggleQuiet } = useExhibition()
  const { enabled, navMode, setNavMode } = useMuseum()
  const { pathname } = useLocation()
  const library = localCount ? '本地曲库 · ' + localCount + ' 首' : '关联本地曲库'
  const showModes = enabled && pathname === '/'

  return (
    <header className="archive-head">
      <div className="head-row">
        <Link to="/" className="wordmark lg-surface lg-pill" aria-label="苏打绿音乐展馆首页">
          <img src="/stamp.svg" alt="" width={28} height={28} />
          <span>
            Sodagreen<small>EXHIBITION</small>
          </span>
        </Link>

        <nav className="head-nav lg-surface lg-pill" aria-label="展馆导航">
          <NavLink to="/" end>展馆</NavLink>
          <NavLink to="/herbarium">歌词标本馆</NavLink>
          <NavLink to="/guestbook">留言簿</NavLink>
        </nav>

        <div className="head-tools">
          {showModes && (
            <div className="mode-switch lg-surface lg-pill" role="group" aria-label="游览视角切换">
              {NAV_MODES.map(({ id, label, title, icon: Icon }) => (
                <button
                  key={id}
                  type="button"
                  title={title}
                  aria-pressed={navMode === id}
                  onClick={() => setNavMode(id)}
                >
                  <Icon size={14} />
                  <span>{label}</span>
                </button>
              ))}
            </div>
          )}

          <div className="head-utility lg-surface lg-pill">
            <button type="button" onClick={openFolder} aria-label={library} title="关联本地音乐文件夹，仅在浏览器内读取">
              <FolderOpen size={15} />
              <span>{localCount ? localCount + ' 首' : '曲库'}</span>
            </button>
            <button
              type="button"
              onClick={toggleQuiet}
              title="静谧模式只影响视觉动效，不会暂停音乐"
              aria-label="静谧模式"
              aria-pressed={quiet}
            >
              {quiet ? <Leaf size={15} /> : <Wind size={15} />}
              <span>静谧</span>
              <i />
            </button>
          </div>
        </div>
      </div>
    </header>
  )
}
