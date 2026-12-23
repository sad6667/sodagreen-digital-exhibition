import { Component, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { useLocation, useMatch, useNavigate } from 'react-router-dom'
import { useAudioPlayer, useDeckControl } from '../context/AudioPlayerContext'
import { useExhibition } from '../context/ExhibitionContext'
import { useMuseum } from './MuseumContext'
import { MuseumEngine, type FrameState, type StageMode } from './MuseumEngine'
import { itinerary } from './galleryLayout'
import './curtain.css'

class SceneBoundary extends Component<{ children: ReactNode; fallback(): void }> {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  componentDidCatch() { this.props.fallback() }
  render() { return this.state.failed ? null : this.props.children }
}

function Stage() {
  const canvas = useRef<HTMLCanvasElement>(null)
  const [progress, setProgress] = useState(0)
  const stage = useMuseum()
  const { quiet } = useExhibition()
  const { getAudioTelemetry, playing, current } = useAudioPlayer()
  const { pathname, search } = useLocation()
  const id = useMatch('/album/:id')?.params.id
  const navigate = useNavigate()
  const index = itinerary.findIndex(album => album.id === id)
  const reissue = !!itinerary[index]?.reissue && new URLSearchParams(search).get('edition') === 'reissue'
  const deck = useDeckControl(itinerary[index], reissue ? 'reissue' : 'original')

  const isShowcase = pathname === '/herbarium' || pathname === '/guestbook'
  const mode: StageMode = index >= 0
    ? 'album'
    : isShowcase
      ? 'showcase'
      : pathname === '/'
        ? stage.navMode
        : 'overview'

  const state: FrameState = {
    mode,
    index,
    pure: stage.pure,
    quiet,
    revision: stage.revision,
    reissue,
    activate: deck.activate,
    playingId: playing ? current?.album.id : undefined,
    joystick: stage.joystickRef.current,
    getAudioTelemetry,
    enter: album => navigate('/album/' + album.id),
    report: (album, hovered) => {
      stage.setFocus(album)
      stage.setHovered(hovered)
    },
    reportPond: inPond => stage.setInPond(inPond),
    reportRoomLoading: loading => stage.setRoomLoading(loading),
    reportPortal: (active, uiHidden) => {
      stage.setPortalActive(active)
      stage.setPortalUiHidden(uiHidden)
    },
    portalTelemetry: stage.portalTelemetryRef.current,
    onWalked: stage.markWalked,
    fail: () => stage.setEnabled(false),
  }
  const latest = useRef(state)
  useLayoutEffect(() => { latest.current = state })
  useLayoutEffect(() => {
    const element = canvas.current!
    const fail = () => latest.current.fail()
    const context = element.getContext('webgl2', { antialias: true, alpha: false })
    if (!context) {
      fail()
      return
    }
    element.addEventListener('webglcontextlost', fail)
    const engine = new MuseumEngine()
    let active = true
    engine.start(element, context, () => ({ ...latest.current, joystick: stage.joystickRef.current }), setProgress).catch(error => {
      if (!active) return
      console.warn('3D 展馆加载失败，切换至二维展馆', error)
      fail()
    })
    return () => {
      active = false
      element.removeEventListener('webglcontextlost', fail)
      engine.dispose()
    }
  }, [stage.joystickRef])

  return <>
    <canvas
      ref={canvas}
      className="museum-canvas"
      aria-hidden={index < 0 && !isShowcase}
      role={index >= 0 ? 'button' : undefined}
      tabIndex={index >= 0 ? 0 : -1}
      aria-label={index >= 0 ? deck.action : undefined}
      aria-disabled={deck.busy}
      onClick={() => {
        if (isShowcase) navigate('/')
      }}
      onKeyDown={event => {
        if (index >= 0 && !event.repeat && (event.key === 'Enter' || event.key === ' ')) {
          event.preventDefault()
          deck.activate()
        }
      }}
    />
    <div className="museum-curtain" data-ready={progress === 100} aria-hidden={progress === 100}>
      <div className="curtain-card" role="progressbar" aria-label="载入苏打绿线上音乐展馆" aria-valuenow={progress}>
        <p className="curtain-eyebrow">SODAGREEN · 2005 — 2025</p>
        <p className="curtain-title">苏打绿<span>线上音乐展馆</span></p>
        <div className="curtain-track"><i style={{ transform: 'scaleX(' + progress / 100 + ')' }} /></div>
        <small>{progress}%</small>
      </div>
    </div>
  </>
}

export function MuseumCanvas() {
  const { enabled, setEnabled } = useMuseum()
  return enabled ? <SceneBoundary fallback={() => setEnabled(false)}><Stage /></SceneBoundary> : null
}
