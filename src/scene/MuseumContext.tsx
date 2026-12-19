import { createContext, useContext, useLayoutEffect, useState, type ReactNode } from 'react'
import { useLocation } from 'react-router-dom'
import { itinerary } from './galleryLayout'

function useStage() {
  const { pathname } = useLocation()
  const [enabled, setEnabled] = useState(true)
  const [focus, setFocus] = useState(itinerary[0])
  const [hovered, setHovered] = useState(false)
  const [pure, setPure] = useState(false)
  const [overview, setOverview] = useState(false)
  const [revision, invalidate] = useState(0)
  useLayoutEffect(() => {
    setPure(false)
    setOverview(false)
    setHovered(false)
  }, [pathname, enabled])
  useLayoutEffect(() => {
    document.documentElement.dataset.museum = String(enabled)
    return () => { delete document.documentElement.dataset.museum }
  }, [enabled])
  return {
    enabled, setEnabled, focus, setFocus, hovered, setHovered,
    pure, setPure, overview, setOverview, revision, reset: () => invalidate(n => n + 1),
  }
}

const MuseumContext = createContext<ReturnType<typeof useStage> | null>(null)
export const useMuseum = () => useContext(MuseumContext)!

export function MuseumProvider({ children }: { children: ReactNode }) {
  const stage = useStage()
  return <MuseumContext.Provider value={stage}>{children}</MuseumContext.Provider>
}
