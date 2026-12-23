import * as THREE from 'three'
import type { ThemeRoomSpec } from './roomSpecs'

export interface BuiltThemeArchitecture {
  group: THREE.Group
  update(time: number, energy: number, bass: number, quiet: boolean): void
}

function makeStandard(color: number, roughness: number, metalness = 0, emissive = 0, emissiveIntensity = 0) {
  return new THREE.MeshStandardMaterial({
    color,
    roughness,
    metalness,
    emissive,
    emissiveIntensity,
  })
}

/** 12 张专辑绝无重复的独立 3D 主题建筑与自然空间生成器 */
export function buildThemeRoom(spec: ThemeRoomSpec): BuiltThemeArchitecture {
  const group = new THREE.Group()
  group.name = `ThemeRoom_${spec.architecture}`
  const animators: ((time: number, energy: number, bass: number) => void)[] = []

  // 基础圆形展室地坪
  const floorGeo = new THREE.CircleGeometry(spec.architecture === 'endless-pond' ? 38 : 18.5, 72)
  const floorMat = makeStandard(spec.floorColor, spec.floorRoughness, spec.floorMetalness)
  const floor = new THREE.Mesh(floorGeo, floorMat)
  floor.rotation.x = -Math.PI / 2
  floor.receiveShadow = true
  group.add(floor)

  // 中央精致圆形基座过渡垫环
  const padMat = makeStandard(spec.accentGlow, 0.35, 0.55, spec.accentGlow, 0.22)
  const padRing = new THREE.Mesh(new THREE.RingGeometry(1.18, 1.24, 64), padMat)
  padRing.rotation.x = -Math.PI / 2
  padRing.position.y = 0.006
  group.add(padRing)

  switch (spec.architecture) {
    case 'spring-pavilion': {
      // 01 春·日光：台东原木素白春亭 + 4 株环绕樱花树冠 + 浅碧浅水池环
      const woodMat = makeStandard(0xc7a074, 0.68, 0.04)
      const plasterMat = makeStandard(0xf6f1e6, 0.78)
      const waterMat = makeStandard(0x9bd7d1, 0.1, 0.25)
      const waterBand = new THREE.Mesh(new THREE.RingGeometry(10.2, 15.2, 72), waterMat)
      waterBand.rotation.x = -Math.PI / 2
      waterBand.position.y = 0.008
      group.add(waterBand)

      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * Math.PI * 2
        const col = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.16, 6.2, 16), woodMat)
        col.position.set(Math.sin(a) * 9.9, 3.1, -Math.cos(a) * 9.9)
        group.add(col)
      }
      const roofRing = new THREE.Mesh(new THREE.TorusGeometry(9.9, 0.22, 14, 64), plasterMat)
      roofRing.rotation.x = Math.PI / 2
      roofRing.position.y = 6.25
      group.add(roofRing)

      // 4 株向外环探入的樱花树干与错落花簇
      const barkMat = makeStandard(0x4b352a, 0.9)
      const blossomA = makeStandard(0xffb7c9, 0.7, 0, 0xff9eb8, 0.18)
      const blossomB = makeStandard(0xffe7ee, 0.72, 0, 0xffd1de, 0.14)
      for (let t = 0; t < 4; t++) {
        const a = t * (Math.PI / 2) + 0.45
        const tree = new THREE.Group()
        tree.position.set(Math.sin(a) * 11.4, 0, -Math.cos(a) * 11.4)
        tree.rotation.y = -a
        const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.32, 4.4, 12), barkMat)
        trunk.position.set(0, 2.1, 0.4)
        trunk.rotation.x = 0.28
        tree.add(trunk)
        const clusters = [
          [0, 4.3, 1.5, 1.55], [-1.3, 3.9, 1.1, 1.2], [1.4, 4.1, 1.2, 1.3],
          [0.3, 4.8, 2.6, 1.15], [-0.9, 4.5, 2.2, 0.95], [1.1, 3.5, 2.0, 0.9],
        ]
        clusters.forEach(([x, y, z, r], idx) => {
          const puff = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), idx % 2 === 0 ? blossomA : blossomB)
          puff.position.set(x, y, z)
          puff.scale.set(1.3, 0.62, 1.15)
          tree.add(puff)
        })
        group.add(tree)
      }
      break
    }

    case 'summer-theater': {
      // 02 夏 / 狂热：伦敦深炭工业光栅剧场 + 巨型炽热光环 + 工业钢柱
      const steelMat = makeStandard(0x231d1c, 0.45, 0.72)
      const emberMat = makeStandard(0xff6b2b, 0.3, 0.2, 0xff4d12, 1.8)
      for (let i = 0; i < 36; i++) {
        const a = (i / 36) * Math.PI * 2
        const fin = new THREE.Mesh(new THREE.BoxGeometry(0.24, 9.2, 0.85), steelMat)
        fin.position.set(Math.sin(a) * 10.6, 4.6, -Math.cos(a) * 10.6)
        fin.rotation.y = -a + 0.32
        group.add(fin)
      }
      const glowHalo1 = new THREE.Mesh(new THREE.TorusGeometry(6.8, 0.08, 12, 72), emberMat)
      glowHalo1.rotation.x = Math.PI / 2
      glowHalo1.position.y = 7.4
      const glowHalo2 = new THREE.Mesh(new THREE.TorusGeometry(9.6, 0.1, 12, 72), emberMat)
      glowHalo2.rotation.x = Math.PI / 2
      glowHalo2.position.y = 8.8
      group.add(glowHalo1, glowHalo2)
      animators.push((time, energy, bass) => {
        emberMat.emissiveIntensity = 1.3 + energy * 1.4 + bass * 1.2 + 0.2 * Math.sin(time * 3)
      })
      break
    }

    case 'autumn-courtyard': {
      // 03 秋：故事：北京朱砂夯土折屏红墙 + 月洞门 + 枯山水白沙环 + 3 株红枫
      const redWallMat = makeStandard(0x9a422b, 0.82)
      const sandMat = makeStandard(0xe6dccb, 0.92)
      const stoneMat = makeStandard(0x4b4744, 0.88)
      const sandRing = new THREE.Mesh(new THREE.RingGeometry(6.8, 10.2, 64), sandMat)
      sandRing.rotation.x = -Math.PI / 2
      sandRing.position.y = 0.01
      group.add(sandRing)

      // 环形分段红墙折屏
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2 + 0.25
        const wall = new THREE.Mesh(new THREE.BoxGeometry(5.8, 5.4, 0.45), redWallMat)
        wall.position.set(Math.sin(a) * 10.6, 2.7, -Math.cos(a) * 10.6)
        wall.rotation.y = -a
        group.add(wall)
      }
      // 枯山水卧石
      for (let i = 0; i < 5; i++) {
        const a = i * 1.25 + 0.7
        const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(0.75 + (i % 2) * 0.3, 1), stoneMat)
        rock.position.set(Math.sin(a) * 8.4, 0.35, -Math.cos(a) * 8.4)
        rock.scale.set(1.5, 0.55, 1.1)
        group.add(rock)
      }
      // 3 株红枫枝冠
      const trunkMat = makeStandard(0x3f2d24, 0.9)
      const mapleA = makeStandard(0xd64522, 0.72, 0, 0xb83314, 0.16)
      const mapleB = makeStandard(0xf28b26, 0.72, 0, 0xd96e14, 0.15)
      for (let i = 0; i < 3; i++) {
        const a = i * ((Math.PI * 2) / 3) - 0.35
        const tree = new THREE.Group()
        tree.position.set(Math.sin(a) * 9.5, 0, -Math.cos(a) * 9.5)
        tree.rotation.y = -a
        const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.22, 4.8, 10), trunkMat)
        trunk.position.set(0, 2.4, 0.3)
        trunk.rotation.x = 0.2
        tree.add(trunk)
        for (let k = 0; k < 5; k++) {
          const leaf = new THREE.Mesh(new THREE.IcosahedronGeometry(1.15 - k * 0.1, 1), k % 2 === 0 ? mapleA : mapleB)
          leaf.position.set((k - 2) * 0.75, 4.1 + (k % 2) * 0.55, 1.1 + (k % 3) * 0.45)
          leaf.scale.set(1.45, 0.42, 1.1)
          tree.add(leaf)
        }
        group.add(tree)
      }
      break
    }

    case 'winter-cathedral': {
      // 04 冬 未了：柏林高耸冷灰 12 连拱券交响柱廊 + 穹顶肋拱
      const stoneMat = makeStandard(0x526070, 0.62, 0.12)
      const iceMat = makeStandard(0xa9d2f5, 0.14, 0.35, 0x5d96cc, 0.28)
      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * Math.PI * 2
        const pillar = new THREE.Mesh(new THREE.BoxGeometry(0.68, 9.6, 0.9), stoneMat)
        pillar.position.set(Math.sin(a) * 10.6, 4.8, -Math.cos(a) * 10.6)
        pillar.rotation.y = -a
        group.add(pillar)
        // 半圆拱券横梁
        const arch = new THREE.Mesh(new THREE.TorusGeometry(2.55, 0.26, 10, 24, Math.PI), stoneMat)
        const midA = a + Math.PI / 12
        arch.position.set(Math.sin(midA) * 10.4, 7.6, -Math.cos(midA) * 10.4)
        arch.rotation.y = -midA
        group.add(arch)
        // 交响穹顶肋拱
        const rib = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.32, 10.4), stoneMat)
        rib.position.set(Math.sin(a) * 5.2, 10.4, -Math.cos(a) * 5.2)
        rib.rotation.y = -a
        group.add(rib)
      }
      const oculus = new THREE.Mesh(new THREE.TorusGeometry(3.2, 0.12, 12, 64), iceMat)
      oculus.rotation.x = Math.PI / 2
      oculus.position.y = 10.4
      group.add(oculus)
      break
    }

    case 'coast-pier': {
      // 05 苏打绿 同名：飞鱼浅滩 + 白色海风拱门与轻盈白帆雕塑
      const sailMat = makeStandard(0xf8fbfc, 0.45, 0.05)
      const seaMat = makeStandard(0x4eb3c4, 0.08, 0.35)
      const sea = new THREE.Mesh(new THREE.RingGeometry(9.6, 32, 72), seaMat)
      sea.rotation.x = -Math.PI / 2
      sea.position.y = 0.005
      group.add(sea)

      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2 + 0.3
        const sail = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 2.2, 7.6, 16, 1, true, 0, Math.PI * 0.65), sailMat)
        sail.material.side = THREE.DoubleSide
        sail.position.set(Math.sin(a) * 10.6, 3.8, -Math.cos(a) * 10.6)
        sail.rotation.y = -a + 0.6
        group.add(sail)
      }
      break
    }

    case 'star-observatory': {
      // 06 小宇宙：悬浮黑镜观测台 + 三层缓慢旋转的发光黄铜星轨环与行星光球
      const brassGlow = makeStandard(0xd6b57c, 0.25, 0.85, 0x6ee7b7, 0.45)
      const planetMat = makeStandard(0xa7f3d0, 0.22, 0.3, 0x34d399, 0.85)
      const rings: THREE.Mesh[] = []
      const radii = [7.4, 9.6, 12.2]
      radii.forEach((r, idx) => {
        const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.055, 14, 96), brassGlow)
        ring.position.y = 3.6 + idx * 0.6
        ring.rotation.set(0.35 + idx * 0.42, idx * 0.7, 0.25 * idx)
        group.add(ring)
        rings.push(ring)
      })
      const planets = new THREE.Group()
      for (let i = 0; i < 14; i++) {
        const a = (i / 14) * Math.PI * 2
        const r = 6.5 + (i % 3) * 2.5
        const orb = new THREE.Mesh(new THREE.SphereGeometry(0.14 + (i % 3) * 0.09, 16, 16), planetMat)
        orb.position.set(Math.sin(a) * r, 2.4 + (i % 4) * 1.4, -Math.cos(a) * r)
        planets.add(orb)
      }
      group.add(planets)
      animators.push((time, energy) => {
        rings[0].rotation.y = time * 0.14
        rings[1].rotation.x = 0.77 + time * 0.11
        rings[2].rotation.z = time * 0.09
        planets.rotation.y = -time * (0.08 + energy * 0.05)
      })
      break
    }

    case 'firefly-forest': {
      // 07 无与伦比的美丽：梦幻环形森境巨木柱 + 半空发光水晶花环吊灯
      const treeMat = makeStandard(0x16322b, 0.85)
      const crystalMat = makeStandard(0xd9f99d, 0.18, 0.2, 0x86efac, 1.3)
      for (let i = 0; i < 18; i++) {
        const a = (i / 18) * Math.PI * 2
        const r = 10.2 + (i % 3) * 1.4
        const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.36, 11.5, 12), treeMat)
        trunk.position.set(Math.sin(a) * r, 5.75, -Math.cos(a) * r)
        group.add(trunk)
      }
      const chandelier = new THREE.Group()
      chandelier.position.y = 5.4
      const crown = new THREE.Mesh(new THREE.TorusGeometry(4.4, 0.045, 10, 64), crystalMat)
      crown.rotation.x = Math.PI / 2
      chandelier.add(crown)
      for (let i = 0; i < 16; i++) {
        const a = (i / 16) * Math.PI * 2
        const drop = new THREE.Mesh(new THREE.OctahedronGeometry(0.16, 0), crystalMat)
        drop.position.set(Math.sin(a) * 4.4, -0.45 - (i % 3) * 0.28, -Math.cos(a) * 4.4)
        chandelier.add(drop)
      }
      group.add(chandelier)
      animators.push((time) => {
        chandelier.rotation.y = time * 0.1
      })
      break
    }

    case 'rain-salon': {
      // 08 陪我歌唱：深胡桃木声学格栅 + 雨夜玻璃幕框 + 14 盏暖琥珀玻璃吊灯
      const walnutMat = makeStandard(0x3a261c, 0.56, 0.08)
      const bulbMat = makeStandard(0xffdf9e, 0.2, 0.1, 0xffb85c, 2.2)
      const cordMat = makeStandard(0x1f1916, 0.8)
      for (let i = 0; i < 24; i++) {
        const a = (i / 24) * Math.PI * 2
        const slat = new THREE.Mesh(new THREE.BoxGeometry(0.16, 8.6, 0.36), walnutMat)
        slat.position.set(Math.sin(a) * 10.2, 4.3, -Math.cos(a) * 10.2)
        slat.rotation.y = -a
        group.add(slat)
      }
      for (let i = 0; i < 14; i++) {
        const a = (i / 14) * Math.PI * 2 + 0.2
        const r = 4.6 + (i % 3) * 1.9
        const y = 3.8 + (i % 4) * 0.9
        const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 10 - y, 6), cordMat)
        cord.position.set(Math.sin(a) * r, y + (10 - y) / 2, -Math.cos(a) * r)
        const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 16), bulbMat)
        bulb.position.set(Math.sin(a) * r, y, -Math.cos(a) * r)
        group.add(cord, bulb)
      }
      break
    }

    case 'opera-stage': {
      // 09 十年一刻：东方暗红鎏金戏台立柱 + 半透明金色时光胶片弧幕
      const crimsonMat = makeStandard(0x6d2222, 0.52, 0.14)
      const goldMat = makeStandard(0xd6a656, 0.26, 0.82, 0xc98b34, 0.45)
      const filmMat = new THREE.MeshBasicMaterial({
        color: 0xffd280,
        transparent: true,
        opacity: 0.16,
        side: THREE.DoubleSide,
        depthWrite: false,
      })
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2 + Math.PI / 8
        const col = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.28, 8.8, 16), crimsonMat)
        col.position.set(Math.sin(a) * 10.4, 4.4, -Math.cos(a) * 10.4)
        const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.3, 0.26, 16), goldMat)
        cap.position.set(Math.sin(a) * 10.4, 8.6, -Math.cos(a) * 10.4)
        group.add(col, cap)
      }
      const filmArc = new THREE.Mesh(new THREE.CylinderGeometry(8.6, 8.6, 2.2, 64, 1, true), filmMat)
      filmArc.position.y = 4.6
      group.add(filmArc)
      animators.push((time) => {
        filmArc.rotation.y = time * 0.06
      })
      break
    }

    case 'glass-conservatory': {
      // 10 你在烦恼什么：深青灰钢构天台玻璃温室穹顶
      const ironMat = makeStandard(0x3b4d56, 0.45, 0.62)
      const glassMat = new THREE.MeshPhysicalMaterial({
        color: 0xdff2f8,
        roughness: 0.12,
        metalness: 0.08,
        transparent: true,
        opacity: 0.14,
        side: THREE.DoubleSide,
        depthWrite: false,
      })
      const dome = new THREE.Mesh(new THREE.SphereGeometry(11.4, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.52), glassMat)
      dome.position.y = 0
      group.add(dome)
      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * Math.PI * 2
        const rib = new THREE.Mesh(new THREE.TorusGeometry(11.35, 0.075, 8, 40, Math.PI), ironMat)
        rib.rotation.y = a
        group.add(rib)
      }
      for (const h of [3.2, 6.4, 9.0]) {
        const r = Math.sqrt(Math.max(1, 11.35 * 11.35 - h * h))
        const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.06, 8, 64), ironMat)
        ring.rotation.x = Math.PI / 2
        ring.position.y = h
        group.add(ring)
      }
      break
    }

    case 'arena-ocean': {
      // 11 现场纪实：万人小巨蛋暗夜阶梯看台 + 环形舞台桁架
      const tierMat = makeStandard(0x0c171b, 0.85, 0.12)
      const trussMat = makeStandard(0x28373d, 0.42, 0.82)
      const neonMat = makeStandard(0x34d399, 0.2, 0.2, 0x10b981, 1.9)
      for (let i = 0; i < 4; i++) {
        const r = 11.6 + i * 3.1
        const tier = new THREE.Mesh(new THREE.CylinderGeometry(r + 2.6, r, 1.8, 48, 1, true), tierMat)
        tier.material.side = THREE.DoubleSide
        tier.position.y = 0.9 + i * 2.1
        group.add(tier)
      }
      const truss = new THREE.Mesh(new THREE.TorusGeometry(8.2, 0.18, 10, 64), trussMat)
      truss.rotation.x = Math.PI / 2
      truss.position.y = 9.4
      const neonRing = new THREE.Mesh(new THREE.TorusGeometry(8.2, 0.055, 8, 64), neonMat)
      neonRing.rotation.x = Math.PI / 2
      neonRing.position.y = 9.15
      group.add(truss, neonRing)
      animators.push((time, energy, bass) => {
        neonMat.emissiveIntensity = 1.35 + energy * 1.3 + bass * 1.4 + 0.18 * Math.sin(time * 2.6)
      })
      break
    }

    case 'endless-pond': {
      // 12 池堂怪谈：无尽黑水镜 + 12 根深黑玄武岩方柱 + 贴水暖琥珀光环 + 远方一道冷白竖光缝
      const basaltMat = makeStandard(0x121617, 0.55, 0.22)
      const amberMat = makeStandard(0xffa04d, 0.25, 0.1, 0xff7b29, 2.4)
      const slitMat = new THREE.MeshBasicMaterial({ color: 0xe6fbff })
      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * Math.PI * 2 + Math.PI / 12
        const pillar = new THREE.Mesh(new THREE.BoxGeometry(0.56, 10.5, 0.56), basaltMat)
        pillar.position.set(Math.sin(a) * 11.2, 5.25, -Math.cos(a) * 11.2)
        pillar.rotation.y = -a
        group.add(pillar)
      }
      const amberRing = new THREE.Mesh(new THREE.TorusGeometry(10.8, 0.045, 8, 84), amberMat)
      amberRing.rotation.x = Math.PI / 2
      amberRing.position.y = 0.08
      group.add(amberRing)

      // 远端破暗冷白竖光缝（标志性《池堂怪谈》视觉锚点）
      const slit = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 9.6), slitMat)
      slit.position.set(0, 4.8, -16.8)
      group.add(slit)
      break
    }
  }

  return {
    group,
    update(time: number, energy: number, bass: number, quiet: boolean) {
      if (quiet) return
      for (const fn of animators) fn(time, energy, bass)
    },
  }
}
