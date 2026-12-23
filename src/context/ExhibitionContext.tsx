import { createContext, useContext, useLayoutEffect, useState, type ReactNode } from 'react'
import { useLocation, useMatch } from 'react-router-dom'
import { MotionConfig, motion, AnimatePresence } from 'framer-motion'
import type { AlbumEntry, AlbumTheme } from '../types/exhibition'
import { albums } from '../data/albums'
import { textures } from '../engine/textureBake'
import { AtmosphereCanvas } from '../engine/AtmosphereCanvas'
import { useMuseum } from '../scene/MuseumContext'
import { getThemeRoomSpec } from '../scene/themeRooms/roomSpecs'

const lobby: AlbumTheme = {
  bg: '#f8f7ee',
  bgGradient: 'radial-gradient(ellipse at 78% 25%, #e7ecd5a8, transparent 55%)',
  surface: '#fffef6bf',
  textPrimary: '#193e32',
  textMuted: '#52675c',
  accent: '#356a47',
  borderSubtle: '#2a533634',
  texture: 'paper',
  particle: 'firefly',
  isDark: false,
}

const ExhibitionContext = createContext<{
  preview: (a?: AlbumEntry) => void
  quiet: boolean
  toggleQuiet: () => void
} | null>(null)

export const useExhibition = () => useContext(ExhibitionContext)!

export function ExhibitionProvider({ children }: { children: ReactNode }) {
  const [hover, setHover] = useState<AlbumEntry>()
  const { enabled, focus, inPond } = useMuseum()
  const [quiet, setQuiet] = useState(() => matchMedia('(prefers-reduced-motion: reduce)').matches)
  const { pathname } = useLocation()
  const match = useMatch('/album/:id')
  const album = pathname === '/' ? (enabled ? focus : hover) : albums.find((a) => a.id === match?.params.id)
  const theme = album?.theme ?? lobby
  const isShowcase = pathname === '/herbarium' || pathname === '/guestbook'
  const roomDark = match?.params.id ? getThemeRoomSpec(match.params.id).darkGlass : false
  const darkGlass = enabled && !isShowcase && (match ? roomDark : inPond)
  useLayoutEffect(() => {
    window.scrollTo(0, 0)
    setHover(undefined)
  }, [pathname])
  useLayoutEffect(() => {
    const root = document.documentElement
    root.dataset.quiet = String(quiet)
    root.dataset.glassTone = darkGlass ? 'dark' : 'light'
    root.style.colorScheme = (enabled ? darkGlass : theme.isDark) ? 'dark' : 'light'
    const props = {
      'bg-canvas': theme.bg,
      'bg-surface': theme.surface,
      'text-primary': theme.textPrimary,
      'text-muted': theme.textMuted,
      accent: theme.accent,
      'border-subtle': theme.borderSubtle,
    }
    for (const [key, value] of Object.entries(props)) root.style.setProperty('--' + key, value)
    document.title = (album && match ? album.title + ' · ' : '') + '苏打绿 · 线上音乐展馆'
  }, [theme, quiet, album, match?.params.id, enabled, darkGlass])
  return (
    <ExhibitionContext.Provider value={{ preview: setHover, quiet, toggleQuiet: () => setQuiet((v) => !v) }}>
      <MotionConfig reducedMotion={quiet ? 'always' : 'never'}>
        {!enabled && <div className="fixed inset-0 pointer-events-none -z-10" aria-hidden>
          <AnimatePresence>
            <motion.div
              key={theme.bg}
              className="absolute inset-0"
              style={{ backgroundImage: theme.bgGradient }}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: quiet ? 0.12 : 0.8 }}
            />
          </AnimatePresence>
          <div className="absolute inset-0" style={{ backgroundImage: textures[theme.texture] }} />
          {!quiet && <AtmosphereCanvas key={pathname} theme={theme} />}
        </div>}
        {children}
      </MotionConfig>
    </ExhibitionContext.Provider>
  )
}
