import { readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { albums } from '../data/albums'
import {
  BLENDER_ROOM_IDS,
  THEME_ROOM_SPECS,
  getThemeRoomSpec,
  hasBlenderRoom,
  resolveRoomWalk,
  roomExhibitView,
} from '../scene/themeRooms/roomSpecs'
import { buildThemeRoom } from '../scene/themeRooms/buildThemeRoom'
import { PortalTransitionController, shortestSwitchSign } from '../scene/portalTransition'

describe('十二座独立主题世界展室', () => {
  it('覆盖全部 12 张专辑且每座展室拥有独一无二的建筑结构 ID', () => {
    const specs = albums.map(album => THEME_ROOM_SPECS[album.id])
    expect(specs.every(Boolean)).toBe(true)
    const archIds = new Set(specs.map(s => s.architecture))
    expect(archIds.size).toBe(12)
    for (const spec of specs) {
      expect(spec.particleCount).toBeGreaterThanOrEqual(1800)
      expect(spec.walkRadius).toBeGreaterThanOrEqual(8.5)
      expect(spec.subtitle.trim().length).toBeGreaterThan(2)
    }
  })

  it('12 套独立 3D 主题建筑生成器均可无错构建并包含有效网格', () => {
    for (const album of albums) {
      const spec = getThemeRoomSpec(album.id)
      const built = buildThemeRoom(spec)
      expect(built.group.children.length).toBeGreaterThanOrEqual(3)
      expect(() => built.update(1.5, 0.4, 0.5, false)).not.toThrow()
    }
  })

  it('独立展室内第一人称漫步被约束在圆室半径内且绕开中央黑胶展台', () => {
    const outer = resolveRoomWalk(20, 0, 9.2, false)
    expect(Math.hypot(outer.x, outer.z)).toBeLessThanOrEqual(9.2 - 0.44 + 1e-4)

    const center = resolveRoomWalk(0.05, 0.05, 9.2, false)
    expect(Math.hypot(center.x, center.z)).toBeGreaterThanOrEqual(0.66 + 0.44 - 0.02)
  })

  it('独立展室特写视角在桌面与移动端均位于合法高度与前方空间', () => {
    for (const mobile of [false, true]) {
      const view = roomExhibitView(mobile ? 375 / 812 : 1440 / 900, mobile, false, 0, 0, false)
      expect(view.eye.y).toBeGreaterThan(0.5)
      expect(view.eye.distanceTo(view.target)).toBeGreaterThan(1.8)
    }
  })

  it('全馆 12 座 Blender 精模展室资产（GLB + 2K Lightmap）完整且单室不超过 10 MB', () => {
    expect(BLENDER_ROOM_IDS).toEqual([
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
    ])
    for (const id of BLENDER_ROOM_IDS) {
      expect(hasBlenderRoom(id)).toBe(true)
      const glbPath = join('public/rooms', `${id}.glb`)
      const lmPath = join('public/rooms/lightmaps', `${id}.webp`)
      const glb = readFileSync(glbPath)
      expect(glb.toString('latin1', 0, 4)).toBe('glTF')
      expect(glb.readUInt32LE(4)).toBe(2)
      expect(glb.readUInt32LE(8)).toBe(glb.length)
      const bin = 20 + glb.readUInt32LE(12)
      const gltf = JSON.parse(glb.toString('utf8', 20, bin))
      expect(gltf.meshes.length).toBeGreaterThan(0)
      const bakedNodes = gltf.nodes.filter((n: { extras?: { lightMap?: string; lightMapScale?: number } }) =>
        n.extras?.lightMap === `lightmaps/${id}.webp` && (n.extras?.lightMapScale ?? 0) > 0)
      expect(bakedNodes.length).toBeGreaterThan(0)

      const webp = readFileSync(lmPath)
      expect(webp.toString('latin1', 0, 4)).toBe('RIFF')
      expect(webp.toString('latin1', 8, 12)).toBe('WEBP')
      expect(statSync(glbPath).size + statSync(lmPath).size).toBeLessThanOrEqual(10_000_000)
    }
  })

  it('四季 Blender 展室的精准建筑漫步碰撞严格避开水池、枯山水与矩形厅外墙', () => {
    // 01 春：台东复古慢车月台干地坪，限制在铁轨内侧并避开西侧长椅与吉他皮箱
    const springTrack = resolveRoomWalk(6.5, -10.0, 9.2, false, 'spring-daylight')
    expect(springTrack.x).toBeLessThanOrEqual(3.35 - 0.44 + 1e-4)
    expect(springTrack.z).toBeGreaterThanOrEqual(-7.25 + 0.44 - 1e-4)
    const springGuitar = resolveRoomWalk(-4.15, -2.25, 9.2, false, 'spring-daylight')
    expect(
      springGuitar.x <= -4.85 - 0.44 + 1e-4 || springGuitar.x >= -3.45 + 0.44 - 1e-4
      || springGuitar.z <= -2.85 - 0.44 + 1e-4 || springGuitar.z >= -1.65 + 0.44 - 1e-4,
    ).toBe(true)

    // 02 夏：伦敦红砖工业摇滚厂房限制在音箱墙内并绕开架子鼓组
    const summerWall = resolveRoomWalk(8.0, -9.0, 9.4, false, 'summer-fever')
    expect(summerWall.x).toBeLessThanOrEqual(5.15 - 0.44 + 1e-4)
    expect(summerWall.z).toBeGreaterThanOrEqual(-6.15 + 0.44 - 1e-4)
    const summerDrums = resolveRoomWalk(-3.0, -3.5, 9.4, false, 'summer-fever')
    expect(
      summerDrums.x <= -4.2 - 0.44 + 1e-4 || summerDrums.x >= -1.9 + 0.44 - 1e-4
      || summerDrums.z <= -4.7 - 0.44 + 1e-4 || summerDrums.z >= -2.4 + 0.44 - 1e-4,
    ).toBe(true)

    // 03 秋：北京四合院敞厅锁在前檐青砖地坪内（防浮空步入下沉中庭），并避开左侧书案与右侧屏风
    const autumnEave = resolveRoomWalk(0, -6.0, 9.0, false, 'autumn-story')
    expect(autumnEave.z).toBeGreaterThanOrEqual(-3.55 + 0.44 - 1e-4)
    const autumnScreen = resolveRoomWalk(2.2, -1.45, 9.0, false, 'autumn-story')
    expect(
      autumnScreen.x <= 1.15 - 0.44 + 1e-4 || autumnScreen.x >= 3.25 + 0.44 - 1e-4
      || autumnScreen.z <= -2.15 - 0.44 + 1e-4 || autumnScreen.z >= -0.75 + 0.44 - 1e-4,
    ).toBe(true)

    // 04 冬：柏林鎏金管风琴交响大厅主厅干地坪，避开双层包厢立柱列与前方三阶交响舞台
    const winterWall = resolveRoomWalk(9.0, -15.0, 9.4, false, 'winter-endless')
    expect(winterWall.x).toBeLessThanOrEqual(5.75 - 0.44 + 1e-4)
    expect(winterWall.z).toBeGreaterThanOrEqual(-4.15 + 0.44 - 1e-4)
    const winterLeft = resolveRoomWalk(-8.0, 8.0, 9.4, false, 'winter-endless')
    expect(winterLeft.x).toBeGreaterThanOrEqual(-5.75 + 0.44 - 1e-4)
    expect(winterLeft.z).toBeLessThanOrEqual(5.85 - 0.44 + 1e-4)

    // 05 同名：台北绿意青春排练室限制在砖墙内并绕开苏打冰柜与器材区
    const campusWall = resolveRoomWalk(7.5, -7.5, 9.0, false, 'sodagreen-self-titled')
    expect(campusWall.x).toBeLessThanOrEqual(5.65 - 0.44 + 1e-4)
    expect(campusWall.z).toBeGreaterThanOrEqual(-5.85 + 0.44 - 1e-4)

    // 06 小宇宙：复古蒸汽朋克天文台限制在 R=6.85m 环绕书架内并避开望远镜与星图长桌
    const cosmosShelf = resolveRoomWalk(0, -8.5, 9.2, false, 'little-universe')
    expect(Math.hypot(cosmosShelf.x, cosmosShelf.z)).toBeLessThanOrEqual(6.85 - 0.44 + 1e-4)

    // 07 无与伦比的美丽：莫奈睡莲玻璃花房严防步入前方睡莲水景池并避开右侧花茶凉亭
    const beautyPool = resolveRoomWalk(0, -5.0, 9.0, false, 'incomparable-beauty')
    expect(beautyPool.z).toBeGreaterThanOrEqual(-2.45 + 0.44 - 1e-4)
    const beautyWall = resolveRoomWalk(8.5, 6.0, 9.0, false, 'incomparable-beauty')
    expect(beautyWall.x).toBeLessThanOrEqual(6.05 - 0.44 + 1e-4)

    // 08 陪我歌唱：深胡桃木雨夜琴房避开立式钢琴、黑胶柜与焦糖沙发
    const salonWin = resolveRoomWalk(7.0, -8.5, 8.8, false, 'sing-with-me')
    expect(salonWin.x).toBeLessThanOrEqual(4.95 - 0.44 + 1e-4)
    expect(salonWin.z).toBeGreaterThanOrEqual(-5.95 + 0.44 - 1e-4)

    // 09 十年一刻：东方戏台红绒时光剧场避开帷幕墙与左前化妆镜台
    const operaWall = resolveRoomWalk(8.0, -8.0, 9.2, false, 'once-in-a-lifetime')
    expect(operaWall.x).toBeLessThanOrEqual(5.95 - 0.44 + 1e-4)
    expect(operaWall.z).toBeGreaterThanOrEqual(-5.35 + 0.44 - 1e-4)
    const operaVanity = resolveRoomWalk(-3.95, -2.25, 9.2, false, 'once-in-a-lifetime')
    expect(
      operaVanity.x <= -4.95 - 0.44 + 1e-4 || operaVanity.x >= -2.95 + 0.44 - 1e-4
      || operaVanity.z <= -3.15 - 0.44 + 1e-4 || operaVanity.z >= -1.25 + 0.44 - 1e-4,
    ).toBe(true)

    // 10 你在烦恼什么：纯白拱顶艺术画廊避开北拱窗与窗边大提琴
    const galleryWall = resolveRoomWalk(-8.0, -9.0, 9.0, false, 'what-is-troubling-you')
    expect(galleryWall.x).toBeGreaterThanOrEqual(-5.85 + 0.44 - 1e-4)
    expect(galleryWall.z).toBeGreaterThanOrEqual(-7.05 + 0.44 - 1e-4)

    // 11 现场纪实：小巨蛋圆形主舞台严防越界并避开北侧三阶交响乐池
    const arenaEdge = resolveRoomWalk(10.0, 0.0, 9.6, false, 'live-chronicles')
    expect(Math.hypot(arenaEdge.x, arenaEdge.z)).toBeLessThanOrEqual(6.95 - 0.44 + 1e-4)
    const arenaPit = resolveRoomWalk(0.0, -7.0, 9.6, false, 'live-chronicles')
    expect(arenaPit.z).toBeGreaterThanOrEqual(-4.75 + 0.44 - 1e-4)

    // 12 池堂怪谈：严格锁在中央玄武岩圆形干石坪 (R=4.30m) 内严防落水，且 walkSpawn 位于干石坪内
    const pondOuter = resolveRoomWalk(8.0, 0.0, 9.4, true, 'pond-fables')
    expect(Math.hypot(pondOuter.x, pondOuter.z)).toBeLessThanOrEqual(4.30 - 0.44 + 1e-4)
    const pondSpawn = getThemeRoomSpec('pond-fables').walkSpawn!
    expect(Math.hypot(pondSpawn.x, pondSpawn.z)).toBeLessThanOrEqual(4.30 - 0.44 + 1e-4)

    for (const id of BLENDER_ROOM_IDS) {
      expect(getThemeRoomSpec(id).customPlinth).toBe(true)
    }
  })

  it('三段式 3D 穿梭状态机按三向节拍完成 depart → cruise → arrive → idle，并支持弱网巡航与静谧降级', () => {
    const ctrl = new PortalTransitionController()
    ctrl.start('enter', 'spring-daylight', 1, false)
    let sawDepart = false
    let sawCruise = false
    let sawArrive = false
    let sawEarlyUiRelease = false
    let swapCount = 0
    let maxFov = 0

    // 模拟 1.6s 内 60fps 步进（目标已就绪）
    for (let i = 0; i < 110; i++) {
      const res = ctrl.step(1 / 60, false)
      if (res.phase === 'depart') sawDepart = true
      if (res.phase === 'cruise') sawCruise = true
      if (res.phase === 'arrive') {
        sawArrive = true
        if (!res.uiHidden) sawEarlyUiRelease = true
      }
      if (res.swapNow) swapCount++
      maxFov = Math.max(maxFov, res.fovBoost)
      if (!res.active) break
    }
    expect(sawDepart && sawCruise && sawArrive && sawEarlyUiRelease).toBe(true)
    expect(swapCount).toBe(1)
    expect(maxFov).toBeGreaterThan(20)
    expect(ctrl.isActive).toBe(false)

    // 弱网巡航：加载未就绪时保持在 cruise 且拉起 waiting 提示，加载完成后再进入 arrive
    ctrl.start('switch', 'winter-endless', -1, false)
    let waitingSeen = false
    for (let i = 0; i < 60; i++) {
      const res = ctrl.step(0.02, true)
      if (res.telemetry.waiting) waitingSeen = true
    }
    expect(ctrl.currentPhase).toBe('cruise')
    expect(waitingSeen).toBe(true)
    const afterLoad = ctrl.step(0.02, false)
    expect(afterLoad.phase).toBe('arrive')

    // 静谧模式：0 FOV 推拉、0 光流速度线，0.25s 内自然结束
    ctrl.start('exit', undefined, 1, true)
    for (let i = 0; i < 20; i++) {
      const res = ctrl.step(0.02, false)
      expect(res.fovBoost).toBe(0)
      expect(res.telemetry.warp).toBe(0)
      expect(res.telemetry.quietFade || !res.active).toBe(true)
    }
    expect(ctrl.isActive).toBe(false)

    // 环形展厅最短切换方向
    expect(shortestSwitchSign(0, 1, 12)).toBe(1)
    expect(shortestSwitchSign(0, 11, 12)).toBe(-1)
    expect(shortestSwitchSign(11, 0, 12)).toBe(1)
  })
})
