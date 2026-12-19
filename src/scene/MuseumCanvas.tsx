import { Component, useLayoutEffect, useRef, type ReactNode } from 'react'
import { useLocation, useMatch, useNavigate } from 'react-router-dom'
import { useAudioPlayer, useDeckControl } from '../context/AudioPlayerContext'
import { useExhibition } from '../context/ExhibitionContext'
import { useMuseum } from './MuseumContext'
import { MuseumEngine, type FrameState } from './MuseumEngine'
import { itinerary } from './galleryLayout'

class SceneBoundary extends Component<{ children: ReactNode, fallback(): void }> {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  componentDidCatch() { this.props.fallback() }
  render() { return this.state.failed ? null : this.props.children }
}

function Stage() {
  const canvas = useRef<HTMLCanvasElement>(null)
  const stage = useMuseum()
  const { quiet } = useExhibition()
  const { getAudioTelemetry, playing, current } = useAudioPlayer()
  const { pathname, search } = useLocation()
  const id = useMatch('/album/:id')?.params.id
  const navigate = useNavigate()
  const index = itinerary.findIndex(album => album.id === id)
  const reissue = !!itinerary[index]?.reissue && new URLSearchParams(search).get('edition') === 'reissue'
  const deck = useDeckControl(itinerary[index], reissue ? 'reissue' : 'original')
  const state: FrameState = {
    mode: index >= 0 ? 'album' : pathname === '/' && !stage.overview ? 'lobby' : 'atrium',
    index, pure: stage.pure, quiet, revision: stage.revision,
    reissue, activate: deck.activate,
    playingId: playing ? current?.album.id : undefined, getAudioTelemetry,
    enter: album => navigate('/album/' + album.id),
    report: (album, hovered) => {
      stage.setFocus(album)
      stage.setHovered(hovered)
    },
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
    try {
      engine.start(element, context, () => latest.current)
    } catch (error) {
      console.error(error)
      fail()
    }
    return () => {
      element.removeEventListener('webglcontextlost', fail)
      engine.dispose()
    }
  }, [])
  return <canvas ref={canvas} className="museum-canvas" aria-hidden={index < 0}
    role={index >= 0 ? 'button' : undefined} tabIndex={index >= 0 ? 0 : -1}
    aria-label={index >= 0 ? deck.action : undefined} aria-disabled={deck.busy}
    onKeyDown={event => {
      if (index >= 0 && !event.repeat && (event.key === 'Enter' || event.key === ' ')) {
        event.preventDefault()
        deck.activate()
      }
    }} />
}

export function MuseumCanvas() {
  const { enabled, setEnabled } = useMuseum()
  return enabled ? <SceneBoundary fallback={() => setEnabled(false)}><Stage /></SceneBoundary> : null
}
