import * as THREE from 'three'
import type { AlbumEntry } from '../types/exhibition'

const { clamp, damp, degToRad, lerp, smoothstep } = THREE.MathUtils
const rpm = 100 / 3
// plinth_hero.py 中的 TIP 转成 Y-up 后为 (-.016, -.027, .315)。
const needlePitch = Math.asin((1.125 - 1.0865 - 0.0013) / Math.hypot(0.315, 0.027))
  - Math.atan2(0.027, 0.315)

function part(group: THREE.Object3D, name: string) {
  const node = group.getObjectByName(name)
  if (!node) throw new Error(`展台缺少节点 ${name}`)
  return node
}

function artwork(group: THREE.Group, name: string, map: THREE.Texture) {
  const face = part(group, name)
  if (!(face instanceof THREE.Mesh)) throw new Error(`展台贴图节点异常 ${name}`)
  // GLB 已按各面的阅读方向展开 UV，保留封面原始 sRGB 印刷色。
  face.material = new THREE.MeshBasicMaterial({ name, map, toneMapped: false })
  return face.material as THREE.MeshBasicMaterial
}

// 拉丝法线呈径向对称，增加一组随银碟转动的 II 刻印。所有复刻展台共用材质。
const silverFinishes = new WeakMap<THREE.Material, THREE.MeshStandardMaterial>()
const feltMats = new WeakMap<THREE.Material, THREE.MeshStandardMaterial>()

function warmFeltMat(material: THREE.MeshStandardMaterial) {
  const existing = feltMats.get(material)
  if (existing) return existing
  const felt = material.clone()
  felt.color.setHex(0x6e685f)
  felt.roughness = 0.88
  felt.metalness = 0
  feltMats.set(material, felt)
  return felt
}

function silverFinish(material: THREE.MeshStandardMaterial) {
  const existing = silverFinishes.get(material)
  if (existing) return existing
  const finish = material.clone()
  const size = 256
  const pixels = new Uint8Array(size * size * 4).fill(255)
  for (const x of [121, 132]) {
    for (let y = 16; y < 38; y++) {
      for (let i = x; i < x + 3; i++) {
        const offset = (size * y + i) * 4
        pixels.fill(32, offset, offset + 3)
      }
    }
  }
  finish.map = new THREE.DataTexture(pixels, size, size)
  finish.map.generateMipmaps = true
  finish.map.minFilter = THREE.LinearMipmapLinearFilter
  finish.map.magFilter = THREE.LinearFilter
  finish.map.needsUpdate = true
  silverFinishes.set(material, finish)
  return finish
}

// 模型踢脚灯朝下，在地坪或暗廊水面补一层贴合柜底轮廓的柔光。
function floorGlow(pond: boolean) {
  const material = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: {
      tint: { value: new THREE.Color(pond ? 0x17453f : 0xffbc72) },
      extent: { value: pond ? new THREE.Vector2(0.8, 0.46) : new THREE.Vector2(0.59, 0.33) },
      opacity: { value: 0 },
    },
    vertexShader: `
      varying vec2 vFloor;
      void main() {
        vFloor = position.xy;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
      }`,
    fragmentShader: `
      varying vec2 vFloor;
      uniform vec3 tint;
      uniform vec2 extent;
      uniform float opacity;
      void main() {
        float d = length(max(abs(vFloor) - extent, vec2(0.)));
        gl_FragColor = vec4(tint, opacity * exp(-d * 18.));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  })
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.72), material)
  glow.position.y = pond ? -0.002 : 0.003
  glow.rotation.x = -Math.PI / 2
  glow.raycast = () => {}
  return glow
}

function advance(progress: number, forward: boolean, step: number) {
  return clamp(progress + (forward ? step : -step), 0, 1)
}

export class AlbumPlinth3D {
  readonly group: THREE.Group
  private readonly sleeve: THREE.Object3D
  private readonly rest: THREE.Vector3
  private readonly lean: number
  private readonly vinyl: THREE.Object3D
  private readonly platter: THREE.Object3D
  private readonly arm: THREE.Object3D
  private readonly silver: THREE.Object3D
  private readonly label: THREE.MeshBasicMaterial
  private readonly glow: ReturnType<typeof floorGlow>
  private readonly customCabinet: boolean
  private preview = 0
  private transfer = 0
  private edition = 0
  private cue = 0
  private started = false
  private speed = 0
  private spin = 0

  constructor(album: AlbumEntry, template: THREE.Group, private readonly front: THREE.Texture,
    private readonly back?: THREE.Texture, customCabinet = false) {
    this.customCabinet = customCabinet
    this.group = template.clone(true)
    this.group.userData.albumId = album.id
    if (customCabinet) {
      // v7.0 定制展台室自带完整实体柜体与案面，仅保留上方黑胶唱机与封套动态模组
      for (const name of ['TravertineCabinet', 'BasaltIsland', 'IslandRecess', 'BrassLInlay', 'BrassKickplate', 'KickplateLight']) {
        const node = this.group.getObjectByName(name)
        if (node) node.visible = false
      }
    }
    // 两款展台的高度差已包含在 DeckAssembly，所有机械运动都在该局部空间完成。
    const deck = part(this.group, 'DeckAssembly')
    this.sleeve = part(deck, 'SleevePivot')
    this.rest = this.sleeve.position.clone()
    this.lean = this.sleeve.rotation.x
    this.vinyl = part(deck, 'VinylDisc')
    this.platter = part(deck, 'TurntablePlatter')
    this.arm = part(deck, 'TonearmPivot')
    this.silver = part(this.sleeve, 'BonusSilverDisc')
    for (const node of [this.platter, this.arm, this.vinyl, part(deck, 'WalnutDeck'), part(deck, 'DeckHardware')]) {
      node.userData.turntable = true
    }
    // 待机态空转盘垫调浅为暖灰毡垫，拉开与黑胶碟的明度层次。
    this.platter.traverse(node => {
      if (!(node instanceof THREE.Mesh)) return
      const updateMat = (mat: THREE.Material) =>
        mat instanceof THREE.MeshStandardMaterial && mat.name === 'CharcoalMat' ? warmFeltMat(mat) : mat
      node.material = Array.isArray(node.material) ? node.material.map(updateMat) : updateMat(node.material)
    })
    artwork(this.group, 'SleeveFront', front)
    this.label = artwork(this.group, 'VinylLabel', front)
    if (album.reissue && back) {
      artwork(this.group, 'SleeveBack', back)
      if (this.silver instanceof THREE.Mesh) this.silver.material = silverFinish(this.silver.material)
    }
    this.glow = floorGlow(album.id === 'pond-fables')
    this.glow.visible = !customCabinet
    this.group.add(this.glow)
    this.update(0, 0, false, false, false, false, 0, 0, false)
  }

  update(dt: number, time: number, focused: boolean, hovered: boolean, reissue: boolean,
    playing: boolean, energy: number, bass: number, quiet: boolean): void {
    const step = dt * (quiet ? 2.5 : 1)
    this.preview = damp(this.preview, hovered && !focused ? 1 : 0, 10, step)
    const reverse = !!this.back && focused && reissue
    this.started = focused && (this.started || playing)
    // 暂停保留盘位。退厅或中途反向时，先收银碟、复位封套并抬臂，才允许主碟离盘。
    const play = focused && playing && this.transfer === 1
    this.cue = advance(this.cue, play, step / 0.72)
    this.edition = advance(this.edition, reverse && this.transfer >= 0.84, step / 1.06)
    const load = this.started || reverse || this.cue > 0 || this.edition > 0
    this.transfer = advance(this.transfer, load, step / 1.32)
    this.moveSleeve(dt)
    this.moveRecord(dt, play)
    this.moveArm()

    const pulse = quiet ? 0 : 0.04 * Math.sin(1.3 * time) + 0.18 * energy + 0.12 * bass
    this.glow.material.uniforms.opacity.value = this.customCabinet
      ? 0
      : 0.13 + Math.max(this.preview, focused ? 0.65 : 0) * (0.45 + pulse)
  }

  private moveSleeve(dt: number) {
    // 按支架倾角提起封套，越过黄铜托爪后才翻面。反向时银碟先退入后袋。
    const flip = smoothstep(this.edition, 0.13, 0.76)
    this.label.map = flip >= 0.5 && this.back ? this.back : this.front
    const lift = 0.12 * (smoothstep(this.edition, 0, 0.16) - smoothstep(this.edition, 0.74, 0.92))
    this.sleeve.position.copy(this.rest)
    this.sleeve.rotation.set(this.lean, Math.PI * flip, 0, 'XYZ')
    this.sleeve.translateY(lift + 0.028 * this.preview)

    const slide = smoothstep(this.edition, 0.76, 1)
    this.silver.visible = slide > 0
    this.silver.position.x = -0.335 * slide
    if (this.silver.visible) this.silver.rotateY(-dt * 0.88)
  }

  private moveRecord(dt: number, play: boolean) {
    const { transfer, platter, rest, vinyl } = this
    // 先沿前袋右侧开口完全抽出，再移向观众、放平、跨过唱臂，最后对准定位轴垂直降落。
    const extract = smoothstep(transfer, 0, 0.26)
    const clear = smoothstep(transfer, 0.26, 0.45)
    const cross = smoothstep(transfer, 0.43, 0.84)
    const tilt = smoothstep(transfer, 0.4, 0.73)
    const align = smoothstep(transfer, 0.67, 0.85)
    const land = smoothstep(transfer, 0.85, 1)
    const reach = lerp(0.115 + 0.105 * this.preview, 0.55, extract)
    const pocket = this.sleeve.position
    vinyl.position.set(
      lerp(rest.x + reach, platter.position.x, cross),
      lerp(lerp(pocket.y - 0.0024 * Math.sin(this.lean), rest.y + 0.09, clear), platter.position.y + 0.0015, land),
      lerp(lerp(pocket.z + 0.0024 * Math.cos(this.lean), 0.18, clear), platter.position.z, align),
    )
    this.speed = damp(this.speed, play ? rpm * Math.PI / 30 : 0, play ? 7 : 3.4, dt)
    this.spin = (this.spin - this.speed * dt) % (2 * Math.PI)
    vinyl.rotation.set((Math.PI / 2 + this.lean) * (1 - tilt), this.spin, 0, 'XYZ')
    platter.rotation.y = this.spin
  }

  private moveArm() {
    const lift = smoothstep(this.cue, 0, 0.22)
    const swing = smoothstep(this.cue, 0.22, 0.75)
    const lower = smoothstep(this.cue, 0.75, 1)
    this.arm.rotation.set(lerp(-0.08 * lift, needlePitch, lower), degToRad(7 - 36 * swing), 0, 'YXZ')
  }

  dispose(): void {
    // 克隆节点共享模板几何和静态材质，由 MuseumEngine 遍历场景去重释放。
  }
}
