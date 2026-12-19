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
import { MuseumProvider } from './scene/MuseumContext'
import { MuseumCanvas } from './scene/MuseumCanvas'

function Gallery() {
  const { pathname } = useLocation()
  const { quiet } = useExhibition()
  return (
    <>
      <MuseumCanvas />
      <TopNav />
      <motion.main
        id="visit"
        key={pathname}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: quiet ? 0.1 : 0.45, ease: 'easeOut' }}
      >
        <Routes>
          <Route path="/" element={<LobbyPage />} />
          <Route path="/album/:id" element={<AlbumPage />} />
          <Route path="/herbarium" element={<HerbariumPage />} />
          <Route path="/guestbook" element={<GuestbookPage />} />
          <Route path="*" element={<Navigate replace to="/" />} />
        </Routes>
      </motion.main>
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
