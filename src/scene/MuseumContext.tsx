import { createContext, useCallback, useContext, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { useLocation } from 'react-router-dom'
import { itinerary } from './galleryLayout'
import { createIdlePortalTelemetry, type PortalTelemetry } from './portalTransition'

export type NavMode = 'walk' | 'orbit' | 'overview'

function useStage() {
  const { pathname } = useLocation()
  const [enabled, setEnabled] = useState(true)
  const [focus, setFocus] = useState(itinerary[0])
  const [hovered, setHovered] = useState(false)
  const [pure, setPure] = useState(false)
  const [navMode, setNavMode] = useState<NavMode>('walk')
  const [inPond, setInPond] = useState(false)
  const [roomLoading, setRoomLoading] = useState(false)
  const [portalActive, setPortalActive] = useState(false)
  const [portalUiHidden, setPortalUiHidden] = useState(false)
  const [hasWalked, setHasWalked] = useState(false)
  const [revision, invalidate] = useState(0)
  const joystickRef = useRef({ x: 0, y: 0 })
  const portalTelemetryRef = useRef<PortalTelemetry>(createIdlePortalTelemetry())

  const overview = navMode === 'overview'
  const setOverview = useCallback((next: boolean) => {
    setNavMode(next ? 'overview' : 'walk')
  }, [])
  const markWalked = useCallback(() => setHasWalked(true), [])

  useLayoutEffect(() => {
    setPure(false)
    setHovered(false)
    if (pathname !== '/') {
      setNavMode(prev => (prev === 'overview' ? 'walk' : prev))
    }
  }, [pathname, enabled])
  useLayoutEffect(() => {
    document.documentElement.dataset.museum = String(enabled)
    return () => { delete document.documentElement.dataset.museum }
  }, [enabled])
  useLayoutEffect(() => {
    if (enabled && portalUiHidden) document.documentElement.dataset.portal = 'active'
    else delete document.documentElement.dataset.portal
    return () => { delete document.documentElement.dataset.portal }
  }, [enabled, portalUiHidden])
  return {
    enabled, setEnabled, focus, setFocus, hovered, setHovered,
    pure, setPure, navMode, setNavMode, overview, setOverview,
    inPond, setInPond, roomLoading, setRoomLoading,
    portalActive, setPortalActive, portalUiHidden, setPortalUiHidden, portalTelemetryRef,
    hasWalked, markWalked, joystickRef,
    revision, reset: () => invalidate(n => n + 1),
  }
}

const MuseumContext = createContext<ReturnType<typeof useStage> | null>(null)
export const useMuseum = () => useContext(MuseumContext)!

export function MuseumProvider({ children }: { children: ReactNode }) {
  const stage = useStage()
  return <MuseumContext.Provider value={stage}>{children}</MuseumContext.Provider>
}
