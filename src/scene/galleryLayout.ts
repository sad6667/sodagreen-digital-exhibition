import { Vector3 } from 'three'
import { albums } from '../data/albums'

export const itinerary = [...albums].sort((a, b) => a.curationOrder - b.curationOrder)
export const step = Math.PI * 2 / itinerary.length
export const radius = 13.5
export const verticalFov = 48

export function station(index: number) {
  const angle = index * step
  const position = new Vector3(Math.sin(angle) * radius, 0, -Math.cos(angle) * radius)
  return { position, yaw: -angle }
}

export function lobbyView(index: number, mobile: boolean, pan = 0, tilt = 0) {
  const { position, yaw } = station(index)
  const eye = position.clone().multiplyScalar(mobile ? 0.24 : 0.18)
  eye.y = 2.65
  const direction = position.clone().sub(eye)
  direction.y = -1.2 + tilt
  direction.applyAxisAngle(new Vector3(0, 1, 0), pan)
  return { eye, target: direction.add(eye), x: mobile ? 0.5 : 0.55, y: mobile ? 0.44 : 0.49, yaw }
}

export function albumView(index: number, aspect: number, mobile: boolean, pure: boolean,
  azimuth = 0, elevation = 0.28) {
  const { position, yaw } = station(index)
  const target = position.setY(1.47)
  // 用离轴投影保持唱盘比例，给抽屉与移动端工具栏留出可见范围。
  const width = mobile || pure ? 1 : 0.54
  const height = mobile && !pure ? 0.3 : 0.62
  const distance = Math.max(3.65 / (aspect * width), 2.35 / height) /
    (2 * Math.tan(verticalFov * Math.PI / 360))
  const orbit = yaw + azimuth
  const offset = new Vector3(Math.sin(orbit) * Math.cos(elevation),
    Math.sin(elevation), Math.cos(orbit) * Math.cos(elevation))
  return {
    eye: target.clone().addScaledVector(offset, Math.min(distance, 3.68)),
    zoom: Math.min(1, 3.68 / distance),
    target, x: mobile || pure ? 0.5 : 0.29, y: mobile ? (pure ? 0.44 : 0.28) : 0.47,
  }
}
