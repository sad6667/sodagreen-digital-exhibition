import { CurvePath, LineCurve3, MathUtils, QuadraticBezierCurve3, Vector3 } from 'three'
import { albumView, itinerary, station, step } from './galleryLayout'

export function exhibitView(index: number, aspect: number, mobile: boolean, pure: boolean,
  azimuth: number, pitch: number) {
  const id = itinerary[index].id
  const pond = id === 'pond-fables'
  const angle = pond ? 0 : mobile ? 0.18 : 0.42
  // 桌面纯享只需水平居中，播放栏依旧占用底部空间。手机收起抽屉后才放大。
  const fullHeight = mobile && pure
  const elevation = 0.42 + pitch
  const view = albumView(index, aspect, mobile, fullHeight, angle + azimuth, elevation)
  if (pure) view.x = 0.5
  // 近景取景范围按实体柜宽收紧。镜头环绕半径小于门后净空，窄屏通过焦距适配。
  // 夏厅最低铜环距焦点 2.25 m。秋枫和冬松探到柜后，最近枝叶距焦点 2.09 m。
  // 沿视线收近并缩短焦距，为透视放大的近侧边缘留余量。
  const behind = -Math.cos(angle + azimuth) * Math.cos(elevation)
  let distance = 2.4
  if (id === 'summer-fever') distance -= 0.28 * MathUtils.smoothstep(elevation, 0.8, 1.2)
  if (id === 'autumn-story' || id === 'winter-endless') {
    distance -= 0.5 * MathUtils.smoothstep(behind, 0.25, 0.65)
  }
  const original = view.eye.distanceTo(view.target)
  view.eye.sub(view.target).setLength(distance)
  view.target.y -= pond ? 0.52 : 0.36
  view.eye.add(view.target)
  // 俯视时抽出的唱片会扫到画面上方。为唱片外缘、踢脚和底部播放器留出空间。
  const overhead = MathUtils.smoothstep(pitch, 0, 1.04)
  const low = MathUtils.smoothstep(-pitch, 0.15, 0.42)
  const framing = mobile ? 0.99 - 0.19 * overhead - 0.16 * low : 1.19 - 0.2 * overhead - 0.11 * low
  const margin = 1 - (2.4 - distance) * 0.24
  view.zoom *= distance / original * margin * (fullHeight ? 1.2 : framing)
  view.y = fullHeight ? 0.45 : mobile ? 0.235 + 0.04 * overhead : 0.42 + 0.06 * overhead
  return view
}

function approach(index: number) {
  return station(index).position.setLength(8).setY(2.6)
}

// 先沿展台轴线退出，再在水院上方换向。所有转弯都发生在半径 9.4 m 的门墙以内。
export function flightPath(from: Vector3, to: Vector3, destination: number) {
  const path = new CurvePath<Vector3>()
  let start = from.clone()
  if (Math.hypot(from.x, from.z) > 9) {
    const nearest = Math.round(Math.atan2(from.x, -from.z) / step)
    const exit = approach(nearest)
    // 从展台背后离场时先抬过封套，穿过门楣前回落。
    path.add(new QuadraticBezierCurve3(start, start.clone().setY(3.2), exit))
    start = exit
  }
  if (destination >= 0) {
    const entry = approach(destination)
    const turn = Math.min(1, entry.distanceTo(start) * 0.45)
    if (turn > 0.01) {
      const before = start.clone().sub(entry).setLength(turn).add(entry)
      const after = to.clone().sub(entry).setLength(turn).add(entry)
      path.add(new LineCurve3(start, before))
      path.add(new QuadraticBezierCurve3(before, entry, after))
      start = after
    }
  }
  path.add(new LineCurve3(start, to.clone()))
  return path
}
