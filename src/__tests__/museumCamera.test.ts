import { describe, expect, it } from 'vitest'
import { PerspectiveCamera, Vector3 } from 'three'
import { itinerary, station, verticalFov } from '../scene/galleryLayout'
import { exhibitView, flightPath } from '../scene/museumCamera'

const pond = itinerary.findIndex(album => album.id === 'pond-fables')
const up = new Vector3(0, 1, 0)
const axis = station(pond)
const local = (point: Vector3) => point.clone().applyAxisAngle(up, -axis.yaw)

describe('展台取景', () => {
  it.each([
    { width: 375, height: 812, pure: false, top: 103, bottom: 812 * 0.44, right: 375 },
    { width: 375, height: 812, pure: true, top: 155, bottom: 645, right: 375 },
    { width: 1440, height: 900, pure: false, top: 131, bottom: 782, right: 1440 * 0.58 },
    { width: 1440, height: 900, pure: true, top: 131, bottom: 782, right: 1440 },
  ])('抽碟外沿和柜脚避开界面 $width × $height 纯享 $pure', ({ width, height, pure, top, bottom, right }) => {
    const mobile = width < 768
    const camera = new PerspectiveCamera(verticalFov, width / height, 0.04, 120)
    const bounds = { left: width, right: 0, top: height, bottom: 0 }
    for (const index of [0, 1, 2, 3, pond]) {
      const { yaw, position } = station(index)
      const points: Vector3[] = []
      const island = index === pond
      for (const x of [-1, 1]) for (const z of [-1, 1]) {
        points.push(new Vector3(x * (island ? 0.8 : 0.62), 0, z * (island ? 0.46 : 0.36)))
      }
      // 抽出后向观众平移，旋至水平之前右边缘最远到达 x = 1.14 m。
      for (let n = 0; n < 32; n++) {
        const angle = n * Math.PI / 16
        points.push(new Vector3(0.9 + 0.24 * Math.cos(angle),
          (island ? 1.31 : 1.47) + 0.24 * Math.sin(angle), 0.18 - 0.05 * Math.sin(angle)))
      }
      for (const point of points) point.applyAxisAngle(up, yaw).add(position)
      for (const pitch of [-0.42, -0.21, 0, 0.2, 0.4, 0.6, 0.8, 1.04]) {
        for (let n = 0; n < 72; n++) {
          const view = exhibitView(index, camera.aspect, mobile, pure, n * Math.PI / 36, pitch)
          camera.position.copy(view.eye)
          camera.lookAt(view.target)
          camera.zoom = view.zoom
          camera.setViewOffset(width, height, width * (0.5 - view.x), height * (0.5 - view.y), width, height)
          camera.updateMatrixWorld()
          for (const point of points) {
            const projected = point.clone().project(camera)
            const x = (1 + projected.x) * width / 2
            const y = (1 - projected.y) * height / 2
            bounds.left = Math.min(bounds.left, x)
            bounds.right = Math.max(bounds.right, x)
            bounds.top = Math.min(bounds.top, y)
            bounds.bottom = Math.max(bounds.bottom, y)
          }
        }
      }
    }
    expect(bounds.left).toBeGreaterThan(0)
    expect(bounds.right).toBeLessThan(right)
    expect(bounds.top).toBeGreaterThan(top)
    expect(bounds.bottom).toBeLessThan(bottom)
  })
})

it('秋冬展台背后环绕避开树冠', () => {
  for (const index of [2, 3]) {
    for (const pitch of [-0.42, -0.21, 0, 0.2]) {
      const view = exhibitView(index, 1.6, false, false, Math.PI - 0.42, pitch)
      expect(view.eye.distanceTo(view.target) + 0.022 + 0.04).toBeLessThan(2.086)
    }
  }
})

it('夏厅高角度环绕和离场低于黄铜环下沿', () => {
  const summer = itinerary.findIndex(album => album.id === 'summer-fever')
  const exit = exhibitView(pond, 1.6, false, false, 0, 0).eye
  let highest = 0
  for (const pitch of [0.6, 0.8, 1.026, 1.04]) {
    const { eye } = exhibitView(summer, 1.6, false, false, 0, pitch)
    eye.y += 0.022
    const route = flightPath(eye, exit, pond)
    for (const point of route.getSpacedPoints(180)) highest = Math.max(highest, point.y)
  }
  expect(highest).toBeLessThan(3.36 - 0.04)
})

describe('暗廊机位与穿门路径', () => {
  it.each([[1440, 900], [375, 812]])('任意方向环绕时镜头留在门后 %i × %i', (width, height) => {
    for (const pure of [true, false]) {
      for (const pitch of [-0.42, 0, 1.04]) {
        for (let n = 0; n < 72; n++) {
          const { eye, target } = exhibitView(pond, width / height, width < 768, pure, n * Math.PI / 36, pitch)
          expect(-local(eye).z).toBeGreaterThan(10.3 + 0.04)
          expect(eye.y).toBeGreaterThan(0.04 + 0.022)
          // Gate A 验证过的建筑净空球也覆盖俯仰极限和呼吸位移。
          expect(eye.distanceTo(axis.position.clone().setY(1.47)) + 0.022).toBeLessThan(3.68)
          expect(target.y).toBeCloseTo(0.88 + 0.07)
        }
      }
    }
  })

  it('相邻或跨厅进出时路径穿过厚门净空', () => {
    const entrance = exhibitView(pond, 1.6, false, false, 0, 0).eye
    for (const [index] of itinerary.entries()) {
      if (index === pond) continue
      const room = exhibitView(index, 1.6, false, false, 0, 0).eye
      const rear = exhibitView(pond, 1.6, false, true, Math.PI, -0.42).eye
      for (const path of [flightPath(room, entrance, pond), flightPath(rear, room, index)]) {
        const crossing = path.getSpacedPoints(180).map(local)
          .filter(point => -point.z >= 9.36 && -point.z <= 10.34 && Math.abs(point.x) < 2.9)
        expect(crossing.length).toBeGreaterThan(0)
        for (const point of crossing) {
          expect(Math.abs(point.x)).toBeLessThan(2.2 - 0.04)
          expect(point.y).toBeLessThan(3.8 - 0.04)
        }
      }
    }
  })
})
