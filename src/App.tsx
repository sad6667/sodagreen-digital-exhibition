import { Navigate, Route, Routes, useLocation } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ExhibitionProvider, useExhibition } from './context/ExhibitionContext'
import { AudioPlayerProvider } from './context/AudioPlayerContext'
import { TopNav } from './components/layout/TopNav'
import { MiniPlayerBar } from './components/layout/MiniPlayerBar'
import { TimelineDock } from './components/layout/TimelineDock'
import { LobbyPage } from './pages/LobbyPage'
import { AlbumPage } from './pages/AlbumPage'
import { GuestbookPage } from './pages/GuestbookPage'
import { HerbariumPage } from './pages/HerbariumPage'
import { MuseumProvider, useMuseum } from './scene/MuseumContext'
import { MuseumCanvas } from './scene/MuseumCanvas'
import { WalkJoystick } from './scene/WalkJoystick'
import { PortalOverlay } from './scene/PortalOverlay'

function Gallery() {
  const { pathname } = useLocation()
  const { quiet } = useExhibition()
  const { enabled, pure } = useMuseum()
  const isLobby = pathname === '/'
  const isRoomWalk = pathname.startsWith('/album/') && pure
  return (
    <>
      <MuseumCanvas />
      <PortalOverlay />
      <TopNav />
      <motion.main
        id="visit"
        key={pathname}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: quiet ? 0.1 : 0.36, ease: 'easeOut' }}
      >
        <Routes>
          <Route path="/" element={<LobbyPage />} />
          <Route path="/album/:id" element={<AlbumPage />} />
          <Route path="/herbarium" element={<HerbariumPage />} />
          <Route path="/guestbook" element={<GuestbookPage />} />
          <Route path="*" element={<Navigate replace to="/" />} />
        </Routes>
      </motion.main>
      {enabled && (isLobby || isRoomWalk) && <WalkJoystick />}
      <footer className="gallery-base">
        <MiniPlayerBar />
        <TimelineDock />
      </footer>
    </>
  )
}

export function App() {
  return (
    <MuseumProvider>
      <ExhibitionProvider>
        <AudioPlayerProvider>
          <Gallery />
        </AudioPlayerProvider>
      </ExhibitionProvider>
    </MuseumProvider>
  )
}
