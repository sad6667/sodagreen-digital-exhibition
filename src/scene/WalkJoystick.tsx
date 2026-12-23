import { useRef, useState } from 'react'
import { useMuseum } from './MuseumContext'

const MAX_RADIUS = 34

/** 移动端第一人称漫步虚拟摇杆（Apple Liquid Glass 极简悬浮风格） */
export function WalkJoystick() {
  const { navMode, pure, joystickRef, markWalked } = useMuseum()
  const [knob, setKnob] = useState({ x: 0, y: 0, active: false })
  const origin = useRef<{ id: number; x: number; y: number } | null>(null)

  if (navMode !== 'walk' && !pure) return null

  function update(clientX: number, clientY: number) {
    if (!origin.current) return
    const dx = clientX - origin.current.x
    const dy = clientY - origin.current.y
    const dist = Math.hypot(dx, dy)
    const clamped = Math.min(dist, MAX_RADIUS)
    const angle = Math.atan2(dy, dx)
    const kx = dist > 0.5 ? Math.cos(angle) * clamped : 0
    const ky = dist > 0.5 ? Math.sin(angle) * clamped : 0
    joystickRef.current = { x: kx / MAX_RADIUS, y: -ky / MAX_RADIUS }
    setKnob({ x: kx, y: ky, active: true })
  }

  function release() {
    origin.current = null
    joystickRef.current = { x: 0, y: 0 }
    setKnob({ x: 0, y: 0, active: false })
  }

  return (
    <div
      className="walk-joystick lg-surface"
      data-active={knob.active}
      role="group"
      aria-label="移动摇杆"
      onPointerDown={event => {
        if (origin.current) return
        event.stopPropagation()
        event.currentTarget.setPointerCapture(event.pointerId)
        const rect = event.currentTarget.getBoundingClientRect()
        origin.current = {
          id: event.pointerId,
          x: rect.left + rect.width / 2,
          y: rect.top + rect.height / 2,
        }
        markWalked()
        update(event.clientX, event.clientY)
      }}
      onPointerMove={event => {
        if (origin.current?.id !== event.pointerId) return
        event.stopPropagation()
        update(event.clientX, event.clientY)
      }}
      onPointerUp={event => {
        if (origin.current?.id !== event.pointerId) return
        event.stopPropagation()
        release()
      }}
      onPointerCancel={release}
      onLostPointerCapture={release}
    >
      <span
        className="walk-joystick-knob"
        style={{ transform: `translate3d(${knob.x}px, ${knob.y}px, 0)` }}
      />
    </div>
  )
}
