import { describe, expect, it } from 'vitest'
import { PerspectiveCamera, Vector3 } from 'three'
import { albumView, itinerary, lobbyView, station, verticalFov } from '../scene/galleryLayout'

describe('四季环廊', () => {
  it('十二座展台按策展顺序等距朝内，含末座到首座', () => {
    expect(itinerary).toHaveLength(12)
    itinerary.forEach((album, i) => {
      expect(album.curationOrder).toBe(i + 1)
      const { position, yaw } = station(i)
      expect(position.length()).toBeCloseTo(13.5, 9)
      expect(position.y).toBe(0)
      const next = station((i + 1) % 12).position
      expect(position.distanceTo(next)).toBeGreaterThan(6.5)
      expect(position.angleTo(next)).toBeCloseTo(Math.PI / 6, 9)
      const normal = new Vector3(Math.sin(yaw), 0, Math.cos(yaw))
      expect(normal.dot(position)).toBeCloseTo(-13.5, 9)
    })
  })

  it('漫游视线对准每座展台并在跨圈后回到原位', () => {
    for (const mobile of [true, false]) {
      itinerary.forEach((_, i) => {
        const { eye, target } = lobbyView(i, mobile)
        expect(target.distanceTo(station(i).position.setY(1.45))).toBeCloseTo(0)
        expect(eye.y).toBeGreaterThan(0)
        expect(eye.distanceTo(lobbyView(i - 12, mobile).eye)).toBeCloseTo(0)
      })
    }
  })

  it.each([[1440, 900], [375, 812]])('投影与抽屉避让 %i × %i', (width, height) => {
    const camera = new PerspectiveCamera(verticalFov, width / height, 0.04, 120)
    for (const pure of [false, true]) {
      itinerary.forEach((_, i) => {
        const mobile = width < 768
        const view = albumView(i, width / height, mobile, pure)
        expect(view.eye.y).toBeGreaterThan(0)
        camera.position.copy(view.eye)
        camera.lookAt(view.target)
        camera.zoom = view.zoom
        camera.setViewOffset(width, height, width * (0.5 - view.x), height * (0.5 - view.y), width, height)
        camera.updateMatrixWorld()
        const point = station(i).position.setY(1.47).project(camera)
        expect((point.x + 1) / 2).toBeCloseTo(mobile || pure ? 0.5 : 0.29)
        expect((1 - point.y) / 2).toBeCloseTo(mobile ? (pure ? 0.44 : 0.28) : 0.47)
        expect(Math.abs(point.z)).toBeLessThan(1)
        for (const side of [-1.55, 1.55]) {
          const edge = new Vector3(side, 0, 0).applyAxisAngle(new Vector3(0, 1, 0), station(i).yaw)
          edge.add(view.target).project(camera)
          expect(edge.x).toBeGreaterThan(-1)
          expect(edge.x).toBeLessThan(mobile || pure ? 1 : 0.16)
        }
      })
    }
  })
})
