import { describe, expect, it } from 'vitest'
import { itinerary, station } from '../scene/galleryLayout'
import {
  PLAYER_RADIUS,
  WATER_INNER_LIMIT,
  findWalkFocus,
  fromPondLocal,
  initialWalkPose,
  isInPondChamber,
  pondHalfWidth,
  poseFacingStation,
  resolveWalkPosition,
  toPondLocal,
} from '../scene/museumWalk'

const pondIndex = itinerary.findIndex(album => album.id === 'pond-fables')

describe('第一人称漫步物理边界与穿门暗廊', () => {
  it('初始站位位于主廊干地面且不在水院或暗廊内', () => {
    const pose = initialWalkPose()
    const r = Math.hypot(pose.x, pose.z)
    expect(r).toBeGreaterThanOrEqual(WATER_INNER_LIMIT)
    expect(r).toBeLessThan(15)
    expect(isInPondChamber(pose.x, pose.z)).toBe(false)
  })

  it('向中央镜面水院行走时被柔和空气墙拦在池边外侧', () => {
    const start = { x: 0, z: -8 }
    const next = resolveWalkPosition(start.x, start.z, 0, -2)
    expect(Math.hypot(next.x, next.z)).toBeGreaterThanOrEqual(WATER_INNER_LIMIT - 1e-4)
  })

  it('外墙与四季微庭边界拦住玩家不越界', () => {
    // 秋厅（60°）外边界为 14.8 - PLAYER_RADIUS
    const rad = Math.PI / 3
    const prev = { x: Math.sin(rad) * 10, z: -Math.cos(rad) * 10 }
    const next = resolveWalkPosition(prev.x, prev.z, Math.sin(rad) * 20, -Math.cos(rad) * 20)
    expect(Math.hypot(next.x, next.z)).toBeLessThanOrEqual(14.8 - PLAYER_RADIUS + 1e-4)
  })

  it('撞向任意展台时会被推出碰撞盒之外', () => {
    for (let i = 0; i < itinerary.length; i++) {
      const { position } = station(i)
      const approach = position.clone().setLength(10.5)
      const next = resolveWalkPosition(approach.x, approach.z, position.x, position.z)
      const dist = Math.hypot(next.x - position.x, next.z - position.z)
      expect(dist).toBeGreaterThanOrEqual(0.36 + PLAYER_RADIUS - 0.02)
    }
  })

  it('可穿过 330°《池堂怪谈》厚门洞踏入暗廊并受弧壁与远端约束', () => {
    const outside = fromPondLocal(0, 8.6)
    const doorway = resolveWalkPosition(outside.x, outside.z, ...Object.values(fromPondLocal(0, 10.0)) as [number, number])
    const inside = resolveWalkPosition(doorway.x, doorway.z, ...Object.values(fromPondLocal(0, 11.4)) as [number, number])
    expect(isInPondChamber(inside.x, inside.z)).toBe(true)

    // 在暗廊内向侧壁和远端白光缝走动，不得穿出弧墙或终点
    const deep = resolveWalkPosition(inside.x, inside.z, ...Object.values(fromPondLocal(5.5, 22)) as [number, number])
    const localDeep = toPondLocal(deep.x, deep.z)
    expect(localDeep.py).toBeLessThanOrEqual(19.6 - PLAYER_RADIUS + 1e-4)
    expect(Math.abs(localDeep.px)).toBeLessThanOrEqual(pondHalfWidth(localDeep.py) - PLAYER_RADIUS + 1e-4)
  })

  it('未对准门洞直接撞向暗廊前墙外侧会被拦在门外', () => {
    const outsideSide = fromPondLocal(2.5, 8.5)
    const blocked = resolveWalkPosition(outsideSide.x, outsideSide.z, ...Object.values(fromPondLocal(2.5, 11.5)) as [number, number])
    expect(isInPondChamber(blocked.x, blocked.z)).toBe(false)
  })

  it('全部 12 个展台的面向站位合法且感知焦点正确', () => {
    for (let i = 0; i < itinerary.length; i++) {
      const pose = poseFacingStation(i)
      const lx = -Math.sin(pose.yaw)
      const lz = -Math.cos(pose.yaw)
      expect(findWalkFocus(pose.x, pose.z, lx, lz)).toBe(i)
      if (i === pondIndex) expect(isInPondChamber(pose.x, pose.z)).toBe(true)
    }
  })
})
