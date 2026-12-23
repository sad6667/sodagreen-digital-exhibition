import * as THREE from 'three'
import { PLAYER_RADIUS } from '../museumWalk'

export type RoomArchitectureId =
  | 'spring-pavilion'
  | 'summer-theater'
  | 'autumn-courtyard'
  | 'winter-cathedral'
  | 'coast-pier'
  | 'star-observatory'
  | 'firefly-forest'
  | 'rain-salon'
  | 'opera-stage'
  | 'glass-conservatory'
  | 'arena-ocean'
  | 'endless-pond'

export type RoomParticleKind =
  | 'cherry'
  | 'embers'
  | 'maple'
  | 'snow'
  | 'fish'
  | 'stardust'
  | 'firefly'
  | 'warmdust'
  | 'sparks'
  | 'rain'
  | 'crowd'
  | 'pond'

export type CinematicWeatherId =
  | 'spring-blossom'
  | 'summer-louver'
  | 'autumn-maple'
  | 'winter-hall'
  | 'coast-breeze'
  | 'cosmos-stardust'
  | 'beauty-forest'
  | 'salon-rain'
  | 'opera-embers'
  | 'gallery-breeze'
  | 'arena-ocean'
  | 'pond-fables'

export interface RoomWalkSpawn {
  x: number
  z: number
  yaw: number
  pitch?: number
}

/** 已完成 Gate A 烘焙并导出独立 GLB 的 Blender 大师展室（全馆 12 室满贯） */
export const BLENDER_ROOM_IDS = [
  'spring-daylight',
  'summer-fever',
  'autumn-story',
  'winter-endless',
  'sodagreen-self-titled',
  'little-universe',
  'incomparable-beauty',
  'sing-with-me',
  'once-in-a-lifetime',
  'what-is-troubling-you',
  'live-chronicles',
  'pond-fables',
] as const

const BLENDER_ROOM_SET = new Set<string>(BLENDER_ROOM_IDS)

export function hasBlenderRoom(albumId: string): boolean {
  return BLENDER_ROOM_SET.has(albumId)
}

export interface ThemeRoomSpec {
  id: string
  architecture: RoomArchitectureId
  subtitle: string
  darkGlass: boolean
  walkRadius: number
  skyTop: number
  skyHorizon: number
  skyBottom: number
  starField: boolean
  fogColor: number
  fogDensity: number
  sunColor: number
  sunPos: [number, number, number]
  sunIntensity: number
  ambientSky: number
  ambientGround: number
  ambientIntensity: number
  accentGlow: number
  beamColor: number
  beamOpacity: number
  beamCount: number
  beamTilt: number
  floorColor: number
  floorRoughness: number
  floorMetalness: number
  pulseColor: number
  particleKind: RoomParticleKind
  particleCount: number
  particleColorA: number
  particleColorB: number
  particleSize: number
  particleSpeed: number
  particleOpacity: number
  bakedLightFactor?: number
  customPlinth?: boolean
  exhibitAngle?: number
  walkSpawn?: RoomWalkSpawn
  cinematicWeather?: CinematicWeatherId
}

export const THEME_ROOM_SPECS: Record<string, ThemeRoomSpec> = {
  'spring-daylight': {
    id: 'spring-daylight',
    architecture: 'spring-pavilion',
    subtitle: '台东复古木造慢车月台',
    darkGlass: false,
    walkRadius: 9.2,
    skyTop: 0x5ca4e6,
    skyHorizon: 0xf7e8c9,
    skyBottom: 0xd4e2cf,
    starField: false,
    fogColor: 0xf2e8d4,
    fogDensity: 0.0028,
    sunColor: 0xffe4b3,
    sunPos: [16.5, 16.5, 6.5],
    sunIntensity: 1.55,
    ambientSky: 0xf4f8fc,
    ambientGround: 0x9b8f74,
    ambientIntensity: 0.78,
    accentGlow: 0xf4a9b8,
    beamColor: 0xffe9b8,
    beamOpacity: 0.16,
    beamCount: 6,
    beamTilt: 0.24,
    floorColor: 0xd8d1be,
    floorRoughness: 0.54,
    floorMetalness: 0.06,
    pulseColor: 0x7cb342,
    particleKind: 'cherry',
    particleCount: 2400,
    particleColorA: 0xffb8c9,
    particleColorB: 0xfff5f2,
    particleSize: 0.22,
    particleSpeed: 0.095,
    particleOpacity: 0.92,
    bakedLightFactor: 0.9,
    customPlinth: true,
    exhibitAngle: -0.34,
    walkSpawn: { x: -1.85, z: 4.95, yaw: -0.22, pitch: 0.03 },
    cinematicWeather: 'spring-blossom',
  },
  'summer-fever': {
    id: 'summer-fever',
    architecture: 'summer-theater',
    subtitle: '伦敦红砖工业摇滚录音室',
    darkGlass: true,
    walkRadius: 9.4,
    skyTop: 0x3b4e68,
    skyHorizon: 0xe89458,
    skyBottom: 0x32221b,
    starField: false,
    fogColor: 0x3a261e,
    fogDensity: 0.0038,
    sunColor: 0xffc780,
    sunPos: [-24.0, 9.2, -2.2],
    sunIntensity: 1.65,
    ambientSky: 0xffd9b0,
    ambientGround: 0x422a20,
    ambientIntensity: 0.68,
    accentGlow: 0xe67e38,
    beamColor: 0xffc780,
    beamOpacity: 0.2,
    beamCount: 8,
    beamTilt: 0.22,
    floorColor: 0x463022,
    floorRoughness: 0.52,
    floorMetalness: 0.08,
    pulseColor: 0xe86b35,
    particleKind: 'embers',
    particleCount: 2600,
    particleColorA: 0xffc780,
    particleColorB: 0xffe9c2,
    particleSize: 0.16,
    particleSpeed: 0.19,
    particleOpacity: 0.95,
    bakedLightFactor: 0.9,
    customPlinth: true,
    exhibitAngle: 0.34,
    walkSpawn: { x: -1.65, z: 5.15, yaw: -0.24, pitch: 0.04 },
    cinematicWeather: 'summer-louver',
  },
  'autumn-story': {
    id: 'autumn-story',
    architecture: 'autumn-courtyard',
    subtitle: '北京深秋朱漆青砖四合院书阁',
    darkGlass: false,
    walkRadius: 9.0,
    skyTop: 0x3375d1,
    skyHorizon: 0xc2dbf5,
    skyBottom: 0xd8cdb8,
    starField: false,
    fogColor: 0xe6dcc8,
    fogDensity: 0.0028,
    sunColor: 0xffe0a8,
    sunPos: [16.5, 12.6, -18.0],
    sunIntensity: 1.65,
    ambientSky: 0xeef5fc,
    ambientGround: 0x8b7760,
    ambientIntensity: 0.78,
    accentGlow: 0xe0a22e,
    beamColor: 0xffd98a,
    beamOpacity: 0.16,
    beamCount: 6,
    beamTilt: 0.32,
    floorColor: 0x5c5b58,
    floorRoughness: 0.66,
    floorMetalness: 0.04,
    pulseColor: 0xd99b26,
    particleKind: 'maple',
    particleCount: 2200,
    particleColorA: 0xe6a825,
    particleColorB: 0xfad85c,
    particleSize: 0.28,
    particleSpeed: 0.11,
    particleOpacity: 0.95,
    bakedLightFactor: 0.9,
    customPlinth: true,
    exhibitAngle: -0.32,
    walkSpawn: { x: -1.85, z: 4.55, yaw: -0.22, pitch: 0.03 },
    cinematicWeather: 'autumn-maple',
  },
  'winter-endless': {
    id: 'winter-endless',
    architecture: 'winter-cathedral',
    subtitle: '柏林鎏金管风琴交响大厅',
    darkGlass: true,
    walkRadius: 9.4,
    skyTop: 0x3b6ca8,
    skyHorizon: 0xc2ddf5,
    skyBottom: 0x627c98,
    starField: false,
    fogColor: 0x344456,
    fogDensity: 0.0024,
    sunColor: 0xbfe0ff,
    sunPos: [22.0, 11.8, -1.2],
    sunIntensity: 1.55,
    ambientSky: 0xd4e6fa,
    ambientGround: 0x563e30,
    ambientIntensity: 0.72,
    accentGlow: 0xd8a856,
    beamColor: 0xaad4ff,
    beamOpacity: 0.18,
    beamCount: 7,
    beamTilt: 0.22,
    floorColor: 0x4b2f20,
    floorRoughness: 0.46,
    floorMetalness: 0.08,
    pulseColor: 0x93c5fd,
    particleKind: 'snow',
    particleCount: 3200,
    particleColorA: 0xe3f1ff,
    particleColorB: 0xffffff,
    particleSize: 0.17,
    particleSpeed: 0.125,
    particleOpacity: 0.92,
    bakedLightFactor: 0.9,
    customPlinth: true,
    exhibitAngle: -0.32,
    walkSpawn: { x: -2.35, z: 5.05, yaw: -0.24, pitch: 0.08 },
    cinematicWeather: 'winter-hall',
  },
  'sodagreen-self-titled': {
    id: 'sodagreen-self-titled',
    architecture: 'coast-pier',
    subtitle: '台北绿意青春排练室',
    darkGlass: false,
    walkRadius: 9.0,
    skyTop: 0x4c9ae0,
    skyHorizon: 0xdbe9f2,
    skyBottom: 0x6f9664,
    starField: false,
    fogColor: 0xe6e0cf,
    fogDensity: 0.0022,
    sunColor: 0xffebb8,
    sunPos: [-20.0, 11.5, 4.5],
    sunIntensity: 1.55,
    ambientSky: 0xf4f2e8,
    ambientGround: 0x7a654a,
    ambientIntensity: 0.78,
    accentGlow: 0x34b378,
    beamColor: 0xfff0cc,
    beamOpacity: 0.14,
    beamCount: 5,
    beamTilt: 0.24,
    floorColor: 0x8a643e,
    floorRoughness: 0.56,
    floorMetalness: 0.04,
    pulseColor: 0x2ea870,
    particleKind: 'warmdust',
    particleCount: 1800,
    particleColorA: 0xffe8b5,
    particleColorB: 0x9cf0b8,
    particleSize: 0.16,
    particleSpeed: 0.06,
    particleOpacity: 0.88,
    bakedLightFactor: 0.9,
    customPlinth: true,
    exhibitAngle: -0.34,
    walkSpawn: { x: -2.15, z: 4.65, yaw: -0.26, pitch: 0.04 },
    cinematicWeather: 'coast-breeze',
  },
  'little-universe': {
    id: 'little-universe',
    architecture: 'star-observatory',
    subtitle: '复古蒸汽朋克天文台',
    darkGlass: true,
    walkRadius: 9.2,
    skyTop: 0x061028,
    skyHorizon: 0x162e60,
    skyBottom: 0x070d1e,
    starField: true,
    fogColor: 0x0e1830,
    fogDensity: 0.0038,
    sunColor: 0xd4e8ff,
    sunPos: [3.0, 16.0, -4.0],
    sunIntensity: 1.48,
    ambientSky: 0x9ec4f5,
    ambientGround: 0x3d2a1c,
    ambientIntensity: 0.74,
    accentGlow: 0xf4c77b,
    beamColor: 0xbfdbfe,
    beamOpacity: 0.14,
    beamCount: 5,
    beamTilt: 0.15,
    floorColor: 0x3c2416,
    floorRoughness: 0.46,
    floorMetalness: 0.08,
    pulseColor: 0x34d399,
    particleKind: 'stardust',
    particleCount: 2800,
    particleColorA: 0xffe2a8,
    particleColorB: 0xd4ebff,
    particleSize: 0.14,
    particleSpeed: 0.06,
    particleOpacity: 0.92,
    bakedLightFactor: 0.96,
    customPlinth: true,
    exhibitAngle: -0.34,
    walkSpawn: { x: -2.15, z: 5.25, yaw: -0.24, pitch: 0.12 },
    cinematicWeather: 'cosmos-stardust',
  },
  'incomparable-beauty': {
    id: 'incomparable-beauty',
    architecture: 'firefly-forest',
    subtitle: '莫奈睡莲玻璃花房',
    darkGlass: false,
    walkRadius: 9.0,
    skyTop: 0x76b0e0,
    skyHorizon: 0xf0e0d4,
    skyBottom: 0x7a9e6e,
    starField: false,
    fogColor: 0xe6e4da,
    fogDensity: 0.0028,
    sunColor: 0xffe6bd,
    sunPos: [16.0, 10.5, -12.0],
    sunIntensity: 1.58,
    ambientSky: 0xf2f4ea,
    ambientGround: 0x7a7d66,
    ambientIntensity: 0.78,
    accentGlow: 0xf0a8c0,
    beamColor: 0xfff0d4,
    beamOpacity: 0.16,
    beamCount: 6,
    beamTilt: 0.18,
    floorColor: 0xc8bfa8,
    floorRoughness: 0.56,
    floorMetalness: 0.04,
    pulseColor: 0x4ade80,
    particleKind: 'firefly',
    particleCount: 2000,
    particleColorA: 0xffc6d6,
    particleColorB: 0xfff4d6,
    particleSize: 0.18,
    particleSpeed: 0.05,
    particleOpacity: 0.94,
    bakedLightFactor: 0.9,
    customPlinth: true,
    exhibitAngle: -0.34,
    walkSpawn: { x: -2.35, z: 4.65, yaw: -0.26, pitch: 0.06 },
    cinematicWeather: 'beauty-forest',
  },
  'sing-with-me': {
    id: 'sing-with-me',
    architecture: 'rain-salon',
    subtitle: '深胡桃木声学雨夜琴房',
    darkGlass: true,
    walkRadius: 8.8,
    skyTop: 0x050a1a,
    skyHorizon: 0x0c1830,
    skyBottom: 0x070c16,
    starField: false,
    fogColor: 0x121824,
    fogDensity: 0.0055,
    sunColor: 0x8eb8f5,
    sunPos: [-2.5, 12.0, -8.8],
    sunIntensity: 1.15,
    ambientSky: 0xe6bc84,
    ambientGround: 0x2a2018,
    ambientIntensity: 0.74,
    accentGlow: 0xf5b963,
    beamColor: 0xffcf82,
    beamOpacity: 0.15,
    beamCount: 5,
    beamTilt: 0.12,
    floorColor: 0x261d17,
    floorRoughness: 0.24,
    floorMetalness: 0.18,
    pulseColor: 0xe0b973,
    particleKind: 'warmdust',
    particleCount: 1900,
    particleColorA: 0xffcf87,
    particleColorB: 0x8ab8ee,
    particleSize: 0.13,
    particleSpeed: 0.05,
    particleOpacity: 0.86,
    bakedLightFactor: 0.94,
    customPlinth: true,
    exhibitAngle: -0.34,
    walkSpawn: { x: -2.35, z: 4.75, yaw: -0.26, pitch: 0.05 },
    cinematicWeather: 'salon-rain',
  },
  'once-in-a-lifetime': {
    id: 'once-in-a-lifetime',
    architecture: 'opera-stage',
    subtitle: '东方戏台红绒时光剧场',
    darkGlass: true,
    walkRadius: 9.2,
    skyTop: 0x1a090c,
    skyHorizon: 0x4c1d18,
    skyBottom: 0x140809,
    starField: false,
    fogColor: 0x261010,
    fogDensity: 0.0032,
    sunColor: 0xffd28a,
    sunPos: [-4.5, 11.5, -5.5],
    sunIntensity: 1.48,
    ambientSky: 0xf5be7a,
    ambientGround: 0x2b1210,
    ambientIntensity: 0.76,
    accentGlow: 0xe6a15c,
    beamColor: 0xffc66e,
    beamOpacity: 0.16,
    beamCount: 6,
    beamTilt: 0.2,
    floorColor: 0x2a1814,
    floorRoughness: 0.36,
    floorMetalness: 0.14,
    pulseColor: 0xd4a359,
    particleKind: 'sparks',
    particleCount: 2200,
    particleColorA: 0xffca70,
    particleColorB: 0xff8a5c,
    particleSize: 0.15,
    particleSpeed: 0.11,
    particleOpacity: 0.9,
    bakedLightFactor: 0.94,
    customPlinth: true,
    exhibitAngle: -0.34,
    walkSpawn: { x: -2.25, z: 4.85, yaw: -0.24, pitch: 0.06 },
    cinematicWeather: 'opera-embers',
  },
  'what-is-troubling-you': {
    id: 'what-is-troubling-you',
    architecture: 'glass-conservatory',
    subtitle: '雨后台北纯白拱顶艺术画廊',
    darkGlass: false,
    walkRadius: 9.0,
    skyTop: 0x62a4d4,
    skyHorizon: 0xe6f1f5,
    skyBottom: 0xb8cdd6,
    starField: false,
    fogColor: 0xe2ecef,
    fogDensity: 0.0022,
    sunColor: 0xfff2dc,
    sunPos: [16.0, 9.5, -12.0],
    sunIntensity: 1.52,
    ambientSky: 0xf0f6fa,
    ambientGround: 0x8d887e,
    ambientIntensity: 0.80,
    accentGlow: 0x64a89e,
    beamColor: 0xedf6ff,
    beamOpacity: 0.15,
    beamCount: 5,
    beamTilt: 0.24,
    floorColor: 0xcfcac0,
    floorRoughness: 0.34,
    floorMetalness: 0.06,
    pulseColor: 0x549692,
    particleKind: 'warmdust',
    particleCount: 2000,
    particleColorA: 0xfff5e0,
    particleColorB: 0xd0eef8,
    particleSize: 0.16,
    particleSpeed: 0.06,
    particleOpacity: 0.86,
    bakedLightFactor: 0.88,
    customPlinth: true,
    exhibitAngle: -0.34,
    walkSpawn: { x: -2.25, z: 4.75, yaw: -0.29, pitch: 0.05 },
    cinematicWeather: 'gallery-breeze',
  },
  'live-chronicles': {
    id: 'live-chronicles',
    architecture: 'arena-ocean',
    subtitle: '小巨蛋万人青绿荧光海体育馆',
    darkGlass: true,
    walkRadius: 9.6,
    skyTop: 0x040d10,
    skyHorizon: 0x0c282a,
    skyBottom: 0x040b0e,
    starField: true,
    fogColor: 0x08191b,
    fogDensity: 0.0024,
    sunColor: 0x86f5ce,
    sunPos: [0, 14, -5],
    sunIntensity: 1.42,
    ambientSky: 0x4ae0ad,
    ambientGround: 0x0b1c1f,
    ambientIntensity: 0.72,
    accentGlow: 0x10b981,
    beamColor: 0x34d399,
    beamOpacity: 0.18,
    beamCount: 8,
    beamTilt: 0.24,
    floorColor: 0x12191c,
    floorRoughness: 0.32,
    floorMetalness: 0.24,
    pulseColor: 0x34d399,
    particleKind: 'crowd',
    particleCount: 3000,
    particleColorA: 0x10b981,
    particleColorB: 0xa7f3d0,
    particleSize: 0.20,
    particleSpeed: 0.04,
    particleOpacity: 0.92,
    bakedLightFactor: 0.94,
    customPlinth: true,
    exhibitAngle: -0.34,
    walkSpawn: { x: -2.25, z: 5.25, yaw: -0.28, pitch: 0.08 },
    cinematicWeather: 'arena-ocean',
  },
  'pond-fables': {
    id: 'pond-fables',
    architecture: 'endless-pond',
    subtitle: '超现实波普魔幻池塘剧场',
    darkGlass: true,
    walkRadius: 9.4,
    skyTop: 0x050e12,
    skyHorizon: 0x112b32,
    skyBottom: 0x040a0d,
    starField: false,
    fogColor: 0x09181d,
    fogDensity: 0.0032,
    sunColor: 0xaef6ec,
    sunPos: [-3.5, 11.5, -6.5],
    sunIntensity: 1.38,
    ambientSky: 0x5ab8b2,
    ambientGround: 0x0e191c,
    ambientIntensity: 0.70,
    accentGlow: 0xff8a4c,
    beamColor: 0x86f0e2,
    beamOpacity: 0.14,
    beamCount: 4,
    beamTilt: 0.08,
    floorColor: 0x0b1416,
    floorRoughness: 0.36,
    floorMetalness: 0.18,
    pulseColor: 0x2dd4bf,
    particleKind: 'pond',
    particleCount: 1900,
    particleColorA: 0x5eead4,
    particleColorB: 0xffa85c,
    particleSize: 0.16,
    particleSpeed: 0.055,
    particleOpacity: 0.9,
    bakedLightFactor: 0.94,
    customPlinth: true,
    exhibitAngle: -0.32,
    walkSpawn: { x: -1.65, z: 3.38, yaw: -0.35, pitch: -0.10 },
    cinematicWeather: 'pond-fables',
  },
}

export function getThemeRoomSpec(albumId: string): ThemeRoomSpec {
  return THEME_ROOM_SPECS[albumId] ?? THEME_ROOM_SPECS['spring-daylight']
}

function pushOutBox(x: number, z: number, x0: number, x1: number, z0: number, z1: number, pad: number) {
  const lx = x0 - pad
  const rx = x1 + pad
  const fz = z0 - pad
  const nz = z1 + pad
  if (x <= lx || x >= rx || z <= fz || z >= nz) return { x, z }
  const dxL = x - lx
  const dxR = rx - x
  const dzF = z - fz
  const dzN = nz - z
  const m = Math.min(dxL, dxR, dzF, dzN)
  if (m === dxL) return { x: lx, z }
  if (m === dxR) return { x: rx, z }
  if (m === dzF) return { x, z: fz }
  return { x, z: nz }
}

/** 独立主题展室内的第一人称行走边界：按真实建筑干地坪约束并柔和推出中央黑胶展台碰撞盒 */
export function resolveRoomWalk(
  nextX: number,
  nextZ: number,
  walkRadius: number,
  isPond: boolean,
  roomId?: string,
): { x: number; z: number } {
  let x = nextX
  let z = nextZ
  const pad = PLAYER_RADIUS + 0.08

  if (roomId === 'winter-endless') {
    // 04 柏林鎏金管风琴交响大厅主厅干地坪（避开东西双层包厢立柱列 X=±5.75 与前方三阶交响舞台 Z=-4.15）
    x = THREE.MathUtils.clamp(x, -5.75 + pad, 5.75 - pad)
    z = THREE.MathUtils.clamp(z, -4.15 + pad, 5.85 - pad)
  } else if (roomId === 'summer-fever') {
    // 02 伦敦红砖工业摇滚录音室（内缩避开音箱墙、吉他群与红砖柱垛，另避开架子鼓与调音台）
    x = THREE.MathUtils.clamp(x, -6.35 + pad, 5.15 - pad)
    z = THREE.MathUtils.clamp(z, -6.15 + pad, 5.85 - pad)
    ;({ x, z } = pushOutBox(x, z, -4.2, -1.9, -4.7, -2.4, pad))
    ;({ x, z } = pushOutBox(x, z, 3.65, 5.2, -1.25, 0.35, pad))
    x = THREE.MathUtils.clamp(x, -6.35 + pad, 5.15 - pad)
    z = THREE.MathUtils.clamp(z, -6.15 + pad, 5.85 - pad)
  } else if (roomId === 'autumn-story') {
    // 03 北京深秋四合院敞厅青砖地坪（锁在前檐内侧防浮空越入下沉中庭，并避开书案、博古架、四折屏风与雅几）
    x = THREE.MathUtils.clamp(x, -6.2 + pad, 6.2 - pad)
    z = THREE.MathUtils.clamp(z, -3.55 + pad, 5.05 - pad)
    ;({ x, z } = pushOutBox(x, z, -4.55, -2.95, -0.45, 1.15, pad))
    ;({ x, z } = pushOutBox(x, z, -5.05, -3.55, -3.1, -1.75, pad))
    ;({ x, z } = pushOutBox(x, z, 1.15, 3.25, -2.15, -0.75, pad))
    ;({ x, z } = pushOutBox(x, z, 4.48, 5.42, 0.08, 1.02, pad))
    x = THREE.MathUtils.clamp(x, -6.2 + pad, 6.2 - pad)
    z = THREE.MathUtils.clamp(z, -3.55 + pad, 5.05 - pad)
  } else if (roomId === 'spring-daylight') {
    // 01 台东复古木造慢车月台干地坪（严防跌落东侧铁轨 X>3.35 或穿出北端站牌，并避开西侧两张候车长椅与吉他皮箱）
    x = THREE.MathUtils.clamp(x, -6.15 + pad, 3.35 - pad)
    z = THREE.MathUtils.clamp(z, -7.25 + pad, 5.75 - pad)
    ;({ x, z } = pushOutBox(x, z, -5.1, -4.2, -0.25, 1.95, pad))
    ;({ x, z } = pushOutBox(x, z, -4.85, -3.45, -2.85, -1.65, pad))
    ;({ x, z } = pushOutBox(x, z, -5.1, -4.2, -6.35, -4.15, pad))
    x = THREE.MathUtils.clamp(x, -6.15 + pad, 3.35 - pad)
    z = THREE.MathUtils.clamp(z, -7.25 + pad, 5.75 - pad)
  } else if (roomId === 'sodagreen-self-titled') {
    // 05 台北绿意青春排练室：避开四壁、苏打水冰柜与乐队器材排练区
    x = THREE.MathUtils.clamp(x, -5.65 + pad, 5.65 - pad)
    z = THREE.MathUtils.clamp(z, -5.85 + pad, 5.45 - pad)
    ;({ x, z } = pushOutBox(x, z, 3.65, 5.05, -5.8, -4.65, pad))
    ;({ x, z } = pushOutBox(x, z, -4.35, -1.35, -5.8, -4.55, pad))
    x = THREE.MathUtils.clamp(x, -5.65 + pad, 5.65 - pad)
    z = THREE.MathUtils.clamp(z, -5.85 + pad, 5.45 - pad)
  } else if (roomId === 'little-universe') {
    // 06 复古蒸汽朋克天文台：避开环绕书架 (R=6.85)、望远镜与星图长桌
    ;({ x, z } = pushOutBox(x, z, 2.25, 3.65, -3.85, -2.45, pad))
    ;({ x, z } = pushOutBox(x, z, -4.2, -2.3, -3.55, -2.15, pad))
    const maxR = 6.85 - pad
    const r = Math.hypot(x, z)
    if (r > maxR) {
      const s = maxR / r
      x *= s
      z *= s
    }
  } else if (roomId === 'incomparable-beauty') {
    // 07 莫奈睡莲玻璃花房：严防步入前方睡莲水景池 (Z < -2.45) 并避开右侧法式花茶凉亭
    x = THREE.MathUtils.clamp(x, -6.05 + pad, 6.05 - pad)
    z = THREE.MathUtils.clamp(z, -2.45 + pad, 5.45 - pad)
    ;({ x, z } = pushOutBox(x, z, 2.05, 5.05, -2.05, 0.95, pad))
    x = THREE.MathUtils.clamp(x, -6.05 + pad, 6.05 - pad)
    z = THREE.MathUtils.clamp(z, -2.45 + pad, 5.45 - pad)
  } else if (roomId === 'sing-with-me') {
    // 08 深胡桃木雨夜琴房豪华精装：避开左前立式钢琴、右墙黑胶柜与焦糖真皮沙发茶几
    x = THREE.MathUtils.clamp(x, -5.3 + pad, 4.95 - pad)
    z = THREE.MathUtils.clamp(z, -5.95 + pad, 5.45 - pad)
    ;({ x, z } = pushOutBox(x, z, -4.45, -2.65, -4.45, -2.85, pad))
    ;({ x, z } = pushOutBox(x, z, 2.0, 4.35, -3.45, -1.25, pad))
    x = THREE.MathUtils.clamp(x, -5.3 + pad, 4.95 - pad)
    z = THREE.MathUtils.clamp(z, -5.95 + pad, 5.45 - pad)
  } else if (roomId === 'once-in-a-lifetime') {
    // 09 东方戏台红绒时光剧场：避开红绒帷幕墙、后台化妆镜台、右侧描金叠箱与水单海报架
    x = THREE.MathUtils.clamp(x, -5.95 + pad, 5.95 - pad)
    z = THREE.MathUtils.clamp(z, -5.35 + pad, 5.35 - pad)
    ;({ x, z } = pushOutBox(x, z, -4.95, -2.95, -3.15, -1.25, pad))
    ;({ x, z } = pushOutBox(x, z, 3.05, 4.75, -3.45, -2.05, pad))
    ;({ x, z } = pushOutBox(x, z, 3.75, 4.95, -1.15, 0.05, pad))
    x = THREE.MathUtils.clamp(x, -5.95 + pad, 5.95 - pad)
    z = THREE.MathUtils.clamp(z, -5.35 + pad, 5.35 - pad)
  } else if (roomId === 'what-is-troubling-you') {
    // 10 雨后台北纯白拱顶艺术画廊：避开拱廊壁柱、窗边实木大提琴与东侧原木观赏长凳
    x = THREE.MathUtils.clamp(x, -5.85 + pad, 5.85 - pad)
    z = THREE.MathUtils.clamp(z, -7.05 + pad, 5.35 - pad)
    ;({ x, z } = pushOutBox(x, z, -4.65, -2.65, -5.15, -3.55, pad))
    ;({ x, z } = pushOutBox(x, z, 3.35, 4.15, -1.25, 0.55, pad))
    x = THREE.MathUtils.clamp(x, -5.85 + pad, 5.85 - pad)
    z = THREE.MathUtils.clamp(z, -7.05 + pad, 5.35 - pad)
  } else if (roomId === 'live-chronicles') {
    // 11 台北小巨蛋主舞台干地坪 (R=7.4m)：严防踏出主舞台边沿、撞上北侧交响乐池阶梯或舞台返听与乐器
    z = Math.max(z, -4.75 + pad)
    ;({ x, z } = pushOutBox(x, z, -3.05, -2.05, -3.35, -2.35, pad))
    ;({ x, z } = pushOutBox(x, z, 2.05, 3.05, -3.35, -2.35, pad))
    ;({ x, z } = pushOutBox(x, z, -4.95, -3.55, -3.75, -2.55, pad))
    ;({ x, z } = pushOutBox(x, z, 3.65, 4.75, -3.65, -2.55, pad))
    const maxR = 6.95 - pad
    const r = Math.hypot(x, z)
    if (r > maxR) {
      const s = maxR / r
      x *= s
      z *= s
    }
    z = Math.max(z, -4.75 + pad)
  } else if (roomId === 'pond-fables') {
    // 12 超现实波普魔幻池塘剧场：严锁中央玄武岩圆形干石坪 (R=4.45m) 内严防落水，并避开石坪上两座复古 CRT 电视塔
    ;({ x, z } = pushOutBox(x, z, -3.55, -2.35, -2.55, -1.35, pad))
    ;({ x, z } = pushOutBox(x, z, -1.95, -0.75, -4.05, -2.85, pad))
    const maxR = 4.30 - pad
    const r = Math.hypot(x, z)
    if (r > maxR) {
      const s = maxR / r
      x *= s
      z *= s
    }
  } else {
    const maxR = Math.max(3.5, walkRadius - PLAYER_RADIUS)
    const r = Math.hypot(x, z)
    if (r > maxR) {
      const s = maxR / r
      x *= s
      z *= s
    }
  }

  const hx = (isPond ? 0.94 : 0.86) + PLAYER_RADIUS
  const hz = (isPond ? 0.68 : 0.66) + PLAYER_RADIUS
  if (Math.abs(x) < hx && Math.abs(z) < hz) {
    const penX = hx - Math.abs(x)
    const penZ = hz - Math.abs(z)
    if (penX < penZ) x = x >= 0 ? hx : -hx
    else z = z >= 0 ? hz : -hz
  }
  return { x, z }
}

/** 独立主题展室的默认特写视角（复用展台居中原点，按屏幕与纯享模式避让右侧抽屉） */
export function roomExhibitView(
  aspect: number,
  mobile: boolean,
  pure: boolean,
  azimuth: number,
  pitch: number,
  isPond: boolean,
  baseAngleOverride?: number,
) {
  const defaultAngle = isPond ? 0 : mobile ? 0.16 : 0.36
  const baseAngle = baseAngleOverride !== undefined
    ? (mobile ? baseAngleOverride * 0.55 : baseAngleOverride)
    : defaultAngle
  const elevation = THREE.MathUtils.clamp(0.38 + pitch, -0.18, 1.12)
  const orbit = baseAngle + azimuth
  const distance = mobile ? 2.95 : 2.38
  const target = new THREE.Vector3(0, isPond ? 0.96 : 1.12, 0)
  const offset = new THREE.Vector3(
    Math.sin(orbit) * Math.cos(elevation),
    Math.sin(elevation),
    Math.cos(orbit) * Math.cos(elevation),
  )
  const eye = target.clone().addScaledVector(offset, distance)
  eye.y = Math.max(0.28, eye.y)
  const widthFactor = mobile || pure ? 1 : 0.56
  const zoom = mobile
    ? pure ? 0.86 : 0.72
    : Math.min(0.95, 0.74 * Math.min(1.25, aspect * widthFactor))
  return {
    eye,
    target,
    x: mobile || pure ? 0.5 : 0.3,
    y: mobile ? (pure ? 0.46 : 0.34) : 0.48,
    zoom,
  }
}
