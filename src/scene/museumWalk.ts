import * as THREE from 'three'
import { itinerary, radius, station, step } from './galleryLayout'

export const EYE_HEIGHT = 1.65
export const PLAYER_RADIUS = 0.44
export const WATER_INNER_LIMIT = 6.25 + PLAYER_RADIUS

const POND_INDEX = itinerary.findIndex(album => album.id === 'pond-fables')
const POND_ANGLE = POND_INDEX * step // 330°
const POND_COS = Math.cos(POND_ANGLE)
const POND_SIN = Math.sin(POND_ANGLE)

const POND_FRONT = 9.4
const POND_REAR = 10.3
const POND_END = 19.6
const POND_JAMB = 2.2

/** 暗廊半宽（与 scripts/blender/arch_pond.py 保持完全一致） */
export function pondHalfWidth(y: number): number {
  if (y < 13.5) {
    const dy = y - 13.5
    return Math.sqrt(Math.max(0, 3.89 * 3.89 - dy * dy))
  }
  const t = (y - 13.5) / 6.1
  return Math.max(0.8, 3.89 - 1.55 * t * t)
}

/** 世界坐标转《池堂怪谈》局部平面坐标：py 沿 330° 指向暗廊深处，px 指向面向暗廊时的右侧 */
export function toPondLocal(x: number, z: number): { px: number; py: number } {
  // 纵深方向单位向量：(sin(330°), -cos(330°)) = (-0.5, -0.8660254)
  // 右侧方向单位向量：(cos(330°), sin(330°)) = (0.8660254, -0.5)
  const py = x * POND_SIN - z * POND_COS
  const px = x * POND_COS + z * POND_SIN
  return { px, py }
}

/** 《池堂怪谈》局部坐标转世界坐标 */
export function fromPondLocal(px: number, py: number): { x: number; z: number } {
  return {
    x: px * POND_COS + py * POND_SIN,
    z: px * POND_SIN - py * POND_COS,
  }
}

/** 判断玩家是否已踏入《池堂怪谈》暗廊内 */
export function isInPondChamber(x: number, z: number): boolean {
  const { px, py } = toPondLocal(x, z)
  return py > POND_FRONT + 0.15 && Math.abs(px) < 4.2
}

/** 各方位角对应的主廊外边界半径（扣除安全碰撞半径） */
function mainOuterLimit(deg: number): number {
  const a = ((deg % 360) + 360) % 360
  if (a >= 348 || a < 15) return 15.65 - PLAYER_RADIUS // 春厅浅水渠前
  if (a < 45) return 16.94 - PLAYER_RADIUS // 夏厅矮墙槛前
  if (a < 75) return 14.8 - PLAYER_RADIUS // 秋厅枯山水前
  if (a < 105) return 14.8 - PLAYER_RADIUS // 冬厅黑水池高沿前
  if (a < 312) return 17.6 - PLAYER_RADIUS // 常设展弧与现场纪实
  return POND_FRONT - PLAYER_RADIUS // 312°~348° 暗廊前墙外侧
}

/** 推离 12 座展台碰撞盒（圆角矩形最短轴推出） */
function pushOutOfPlinths(x: number, z: number): { x: number; z: number } {
  let cx = x
  let cz = z
  for (let i = 0; i < itinerary.length; i++) {
    const { position, yaw } = station(i)
    const dx = cx - position.x
    const dz = cz - position.z
    if (dx * dx + dz * dz > 2.6 * 2.6) continue
    // 转入展台局部坐标系（局部 +Z 朝向圆心）
    const cos = Math.cos(-yaw)
    const sin = Math.sin(-yaw)
    const lx = dx * cos - dz * sin
    const lz = dx * sin + dz * cos
    const isPond = i === POND_INDEX
    const hx = (isPond ? 0.8 : 0.62) + PLAYER_RADIUS
    const hz = (isPond ? 0.46 : 0.36) + PLAYER_RADIUS
    if (Math.abs(lx) < hx && Math.abs(lz) < hz) {
      const penX = hx - Math.abs(lx)
      const penZ = hz - Math.abs(lz)
      let nlx = lx
      let nlz = lz
      // 展台背后（lz < 0）空间较窄时优先沿横向滑开，避免顶破外墙边界
      if (penX < penZ || lz < -0.1) nlx = lx >= 0 ? hx : -hx
      else nlz = lz >= 0 ? hz : -hz
      const rcos = Math.cos(yaw)
      const rsin = Math.sin(yaw)
      cx = position.x + nlx * rcos - nlz * rsin
      cz = position.z + nlx * rsin + nlz * rcos
    }
  }
  return { x: cx, z: cz }
}

/**
 * 将目标行走坐标约束在合法的可行走区域内（主廊干地面 + 《池堂怪谈》4.4m 门洞及暗廊内部），
 * 自动实现平滑贴边滑墙，避免穿墙、穿展台或落入中央水院。
 */
export function resolveWalkPosition(
  prevX: number,
  prevZ: number,
  nextX: number,
  nextZ: number,
): { x: number; z: number } {
  let x = nextX
  let z = nextZ
  const prevPond = toPondLocal(prevX, prevZ)
  const nextPond = toPondLocal(x, z)
  const portalHalf = POND_JAMB - PLAYER_RADIUS // 1.76m
  const wasInsidePond = prevPond.py > POND_FRONT - PLAYER_RADIUS && Math.abs(prevPond.px) < 4.2
  const enteringPortal = nextPond.py > POND_FRONT - PLAYER_RADIUS && Math.abs(nextPond.px) <= portalHalf

  if (wasInsidePond || enteringPortal) {
    // 在暗廊或正穿过门洞区域
    let px = nextPond.px
    let py = nextPond.py
    if (py > POND_END - PLAYER_RADIUS) py = POND_END - PLAYER_RADIUS
    if (py >= POND_FRONT - PLAYER_RADIUS && py <= POND_REAR + PLAYER_RADIUS * 0.6) {
      // 门洞通道段：严格限制在门框净宽内
      if (Math.abs(px) > portalHalf) {
        if (wasInsidePond && prevPond.py > POND_REAR) {
          // 从暗廊内部撞到门后内墙，阻止越过 REAR 墙
          py = Math.max(py, POND_REAR + PLAYER_RADIUS * 0.65)
          const w = pondHalfWidth(py) - PLAYER_RADIUS
          px = THREE.MathUtils.clamp(px, -w, w)
        } else {
          px = THREE.MathUtils.clamp(px, -portalHalf, portalHalf)
        }
      }
    } else if (py > POND_REAR + PLAYER_RADIUS * 0.6) {
      // 暗廊弧形水腔内
      const maxW = Math.max(0.6, pondHalfWidth(py) - PLAYER_RADIUS)
      px = THREE.MathUtils.clamp(px, -maxW, maxW)
    }
    const world = fromPondLocal(px, py)
    x = world.x
    z = world.z
    // 若已退回主廊外侧，再补做一次主廊水院内环检查
    if (py < POND_FRONT - PLAYER_RADIUS) {
      const r = Math.hypot(x, z)
      if (r < WATER_INNER_LIMIT) {
        const scale = WATER_INNER_LIMIT / Math.max(r, 0.001)
        x *= scale
        z *= scale
      }
    }
  } else {
    // 主廊干地面区域
    const r = Math.hypot(x, z)
    const angle = Math.atan2(x, -z)
    const deg = THREE.MathUtils.radToDeg(angle)
    const maxR = mainOuterLimit(deg)
    if (r < WATER_INNER_LIMIT) {
      const scale = WATER_INNER_LIMIT / Math.max(r, 0.001)
      x *= scale
      z *= scale
    } else if (r > maxR) {
      const scale = maxR / r
      x *= scale
      z *= scale
    }
  }

  const pushed = pushOutOfPlinths(x, z)
  if (!wasInsidePond && !enteringPortal) {
    const r = Math.hypot(pushed.x, pushed.z)
    const maxR = mainOuterLimit(THREE.MathUtils.radToDeg(Math.atan2(pushed.x, -pushed.z)))
    if (r > maxR) {
      const s = maxR / r
      return { x: pushed.x * s, z: pushed.z * s }
    }
    if (r < WATER_INNER_LIMIT) {
      const s = WATER_INNER_LIMIT / Math.max(r, 0.001)
      return { x: pushed.x * s, z: pushed.z * s }
    }
  }
  return pushed
}

/** 初次进入大堂的第一人称默认站位（站在主廊春/夏交界水院边，正望中庭天井与春厅） */
export function initialWalkPose() {
  const angle = THREE.MathUtils.degToRad(14)
  const r = 8.55
  const x = Math.sin(angle) * r
  const z = -Math.cos(angle) * r
  // 朝向春厅展台（0°）略带中庭透视
  const target = station(0).position
  const dx = target.x - x
  const dz = target.z - z
  const yaw = Math.atan2(-dx, -dz)
  return { x, z, yaw, pitch: -0.02 }
}

/** 生成面向指定展台的自然第一人称站位（用于退出专辑页或从导览切入漫步） */
export function poseFacingStation(index: number) {
  const safeIndex = THREE.MathUtils.euclideanModulo(index, itinerary.length)
  const { position } = station(safeIndex)
  const standR = safeIndex === POND_INDEX ? 10.9 : 10.65
  const dir = position.clone().setY(0).normalize()
  const rawX = dir.x * standR
  const rawZ = dir.z * standR
  const pos = resolveWalkPosition(rawX, rawZ, rawX, rawZ)
  const dx = position.x - pos.x
  const dz = position.z - pos.z
  const yaw = Math.atan2(-dx, -dz)
  return { x: pos.x, z: pos.z, yaw, pitch: -0.06 }
}

/** 第一人称漫步时智能感知当前聚焦展厅（用于四季天光联动与底部展台胶囊） */
export function findWalkFocus(x: number, z: number, lookX: number, lookZ: number): number {
  if (isInPondChamber(x, z)) return POND_INDEX
  let best = 0
  let bestScore = -Infinity
  const lookLen = Math.hypot(lookX, lookZ) || 1
  const lx = lookX / lookLen
  const lz = lookZ / lookLen
  for (let i = 0; i < itinerary.length; i++) {
    const { position } = station(i)
    const dx = position.x - x
    const dz = position.z - z
    const dist = Math.hypot(dx, dz) || 0.001
    const align = (dx * lx + dz * lz) / dist
    // 兼顾距离近和视线朝向：距离近加分，正面注视大幅加分
    const proximity = 1 / (1 + dist * 0.22)
    const score = proximity * 1.45 + Math.max(-0.2, align) * 0.95
    if (score > bestScore) {
      bestScore = score
      best = i
    }
  }
  return best
}

/** 歌词标本馆 / 留言簿打开时的 3D 景深移镜构图位（左侧完整展示水院与天井，右侧留给玻璃橱窗） */
export function showcaseCameraView(mobile: boolean, time: number) {
  const sway = Math.sin(time * 0.14) * 0.16
  const angle = THREE.MathUtils.degToRad(218) + sway
  const eye = new THREE.Vector3(Math.sin(angle) * 9.8, mobile ? 2.85 : 2.55, -Math.cos(angle) * 9.8)
  const target = new THREE.Vector3(0.4, 2.25, -1.6)
  return {
    eye,
    target,
    x: mobile ? 0.5 : 0.34,
    y: mobile ? 0.32 : 0.49,
    zoom: mobile ? 0.64 : 0.78,
  }
}

export { radius }
