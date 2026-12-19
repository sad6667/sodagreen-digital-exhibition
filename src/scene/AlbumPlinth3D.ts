import * as THREE from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import type { AlbumEntry } from '../types/exhibition'
import { stoneMap, vinylMaps } from './proceduralMaps'
import { albumCover, contactMap, plaqueMap, silverPrint, wallMap } from './vinylMaps'

const { damp, lerp, smoothstep } = THREE.MathUtils
const halfPi = Math.PI / 2

function mesh<M extends THREE.Material | THREE.Material[]>(parent: THREE.Object3D, geometry: THREE.BufferGeometry,
  material: M, x = 0, y = 0, z = 0) {
  const object = new THREE.Mesh(geometry, material)
  object.position.set(x, y, z)
  parent.add(object)
  return object
}

function cylinder(parent: THREE.Object3D, material: THREE.Material,
  radius: number, height: number, x: number, y: number, z: number) {
  return mesh(parent, new THREE.CylinderGeometry(radius, radius, height, radius > 0.3 ? 96 : 24),
    material, x, y, z)
}

function metal(color: string, roughness = 0.29) {
  return new THREE.MeshStandardMaterial({ color, metalness: 0.83, roughness })
}

function sleeveMaterial(map: THREE.Texture) {
  // 印刷画面按原始 sRGB 呈现，避免 ACES 再次压缩封面和盘心的白色文字。
  return new THREE.MeshBasicMaterial({ map, toneMapped: false })
}

function soundRing(color: string, pond: boolean) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: {
      tint: { value: new THREE.Color(color) },
      strength: { value: 0.5 },
      phase: { value: 0 },
      pond: { value: pond },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
      }`,
    fragmentShader: `
      varying vec2 vUv;
      uniform vec3 tint;
      uniform float strength, phase;
      uniform bool pond;
      void main() {
        float r = length(vUv * 2. - 1.);
        float d = abs(r - .73);
        float glow = exp(-d * 31.) * .42 + exp(-d * 390.);
        if (pond) {
          float ripple = .5 + .5 * cos(87. * r - phase * 2.2);
          glow += pow(ripple, 10.) * smoothstep(.37, .7, r) * (1. - smoothstep(.7, 1., r));
        }
        gl_FragColor = vec4(tint, strength * glow);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  })
}

// 光束、灯口与受光面共用同一亮度包络，避免十二束局部光全都参与每个 PBR 像素的计算。
function beamMaterial(color: string) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { tint: { value: new THREE.Color(color) }, power: { value: 0.1 } },
    vertexShader: `
      varying float light;
      void main() {
        vec4 p = modelViewMatrix * vec4(position, 1.);
        float facing = max(dot(normalize(normalMatrix * normal), normalize(-p.xyz)), 0.);
        light = pow(facing, 1.5) * smoothstep(0., .62, uv.y) * (.25 + uv.y * uv.y);
        gl_Position = projectionMatrix * p;
      }`,
    fragmentShader: `
      varying float light;
      uniform vec3 tint;
      uniform float power;
      void main() {
        gl_FragColor = vec4(tint, power * light);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  })
}

function spotlight(parent: THREE.Group, beam: THREE.ShaderMaterial, lamp: THREE.Material,
  housing: THREE.Material, x: number, z: number, tilt: number) {
  const fixture = new THREE.Group()
  fixture.position.set(x, 5.16, z)
  fixture.rotation.z = tilt
  parent.add(fixture)
  cylinder(fixture, housing, 0.135, 0.34, 0, 0, 0)
  cylinder(fixture, lamp, 0.115, 0.012, 0, -0.173, 0)
  const volume = mesh(fixture, new THREE.CylinderGeometry(0.11, 1.48, 4.8, 36, 1, true),
    beam, 0, -2.58, 0)
  volume.raycast = () => {}
}

function galleryWall(parent: THREE.Group, album: AlbumEntry, beam: THREE.ShaderMaterial,
  lamp: THREE.Material, housing: THREE.Material) {
  const wall = new THREE.PlaneGeometry(4.4, 5.2, 32, 1)
  const pos = wall.attributes.position
  for (let i = 0; i < pos.count; i++) pos.setZ(i, pos.getX(i) ** 2 * 0.056)
  wall.computeVertexNormals()
  const map = wallMap(album)
  const surface = new THREE.MeshStandardMaterial({
    map, emissiveMap: map, emissive: 0xffffff, roughness: 0.82, emissiveIntensity: 0.35,
  })
  mesh(parent, wall, surface, 0, 2.6, -3.8)
  mesh(parent, new THREE.BoxGeometry(2.78, 0.066, 0.082), housing, 0, 5.36, 0.42)
  spotlight(parent, beam, lamp, housing, -0.38, 0.42, 0.085)
  if (album.id === 'live-chronicles') {
    for (const side of [-1, 1]) spotlight(parent, beam, lamp, housing, side * 1.24, -2.8, -side * 0.34)
  }
  return surface
}

let sharedStone: THREE.CanvasTexture | undefined
function stoneTexture() {
  if (!sharedStone) {
    const texture = stoneMap()
    texture.addEventListener('dispose', () => {
      if (sharedStone === texture) sharedStone = undefined
    })
    sharedStone = texture
  }
  return sharedStone
}

function consoleBase(parent: THREE.Group, album: AlbumEntry, trim: THREE.Material,
  brass: THREE.Material, housing: THREE.Material) {
  const dark = album.hall === 'special'
  const stone = new THREE.MeshStandardMaterial({
    color: dark ? '#233c41' : '#cbbda9', map: stoneTexture(), roughnessMap: stoneTexture(), roughness: 0.88,
  })
  const lip = new RoundedBoxGeometry(3.06, 0.25, 1.54, 3, 0.045)
  mesh(parent, lip, stone, 0, 0.725)
  mesh(parent, new RoundedBoxGeometry(3.01, 0.029, 1.49, 2, 0.012), brass, 0, 0.598)
  mesh(parent, new RoundedBoxGeometry(2.87, 0.022, 1.36, 1, 0.01), trim, 0, 0.574)
  mesh(parent, new RoundedBoxGeometry(2.08, 0.51, 0.95, 2, 0.06), stone, 0, 0.315)
  mesh(parent, new RoundedBoxGeometry(1.95, 0.08, 0.82, 1, 0.02), housing, 0, 0.04)
  const plate = plaqueMap(album)
  mesh(parent, new THREE.PlaneGeometry(1.11, 0.185), new THREE.MeshStandardMaterial({
    map: plate, color: '#b8a58d', metalness: 0.28, roughness: 0.69, envMapIntensity: 0.25,
    emissiveMap: plate, emissive: 0xffffff, emissiveIntensity: 0.1,
  }), 0, 0.727, 0.772)

  const shade = new THREE.MeshBasicMaterial({
    map: contactMap(), transparent: true, opacity: 0.52, depthWrite: false,
  })
  function shadow(width: number, depth: number, x: number, y: number, z: number) {
    const plane = mesh(parent, new THREE.PlaneGeometry(width, depth), shade, x, y, z)
    plane.rotation.x = -halfPi
    plane.raycast = () => {}
    return plane
  }
  shadow(3.65, 1.9, 0, 0.012, 0)
  shadow(1.64, 1.32, 0.61, 0.852, 0.06)
  const stand = new THREE.Group()
  parent.add(stand)
  stand.add(shadow(1.56, 0.52, 0, 0.853, 0))
  mesh(stand, new RoundedBoxGeometry(0.46, 0.17, 0.12, 2, 0.012), housing, 0, 0.935)
  mesh(stand, new RoundedBoxGeometry(0.49, 0.018, 0.145, 2, 0.008), brass, 0, 1.022)
  return stand
}

function turntable(parent: THREE.Group, steel: THREE.Material, brass: THREE.Material,
  housing: THREE.Material) {
  const deck = new THREE.Group()
  parent.add(deck)
  const support = cylinder(parent, housing, 0.068, 1, 0.6, 1, 0.08)
  cylinder(deck, steel, 0.61, 0.084, 0, 0, 0)
  cylinder(deck, brass, 0.604, 0.014, 0, 0.047, 0)
  cylinder(deck, housing, 0.586, 0.01, 0, 0.059, 0)
  cylinder(deck, steel, 0.019, 0.08, 0, 0.096, 0)
  mesh(deck, new RoundedBoxGeometry(0.45, 0.064, 0.28, 2, 0.024), housing, 0.566, 0, -0.277)
  cylinder(deck, brass, 0.091, 0.11, 0.685, 0.085, -0.277)
  cylinder(deck, steel, 0.067, 0.05, 0.685, 0.157, -0.277)
  const arm = new THREE.Group()
  deck.add(arm)
  arm.position.set(0.685, 0.18, -0.277)
  cylinder(arm, steel, 0.017, 0.72, 0, 0, 0.21).rotation.x = halfPi
  cylinder(arm, housing, 0.055, 0.112, 0, 0, -0.126).rotation.x = halfPi
  cylinder(arm, brass, 0.056, 0.009, 0, 0, -0.153).rotation.x = halfPi
  mesh(arm, new RoundedBoxGeometry(0.076, 0.052, 0.115, 1, 0.008),
    new THREE.MeshStandardMaterial({ color: '#d62c21', roughness: 0.35 }), 0, -0.023, 0.574)
  cylinder(arm, brass, 0.006, 0.047, 0, -0.0725, 0.592)
  return { deck, arm, support }
}

function disc(parent: THREE.Group, silver: boolean, anisotropy: number) {
  const holder = new THREE.Group()
  const disc = new THREE.Group()
  parent.add(holder)
  holder.add(disc)
  const maps = vinylMaps()
  for (const map of Object.values(maps)) map.anisotropy = anisotropy
  const radius = silver ? 0.45 : 0.56
  const finish = new THREE.MeshPhysicalMaterial({
    ...maps, color: silver ? '#dfebf3' : '#11121a', metalness: silver ? 0.88 : 0.34,
    roughness: silver ? 0.42 : 0.59, anisotropy: 0.81, normalScale: new THREE.Vector2(0.65, 0.65),
    envMapIntensity: silver ? 2.3 : 1.65,
  })
  cylinder(disc, finish, radius, 0.02, 0, 0, 0)
  if (silver) {
    cylinder(disc, metal('#44545e'), 0.088, 0.025, 0, 0, 0)
    cylinder(disc, metal('#dbd4c7'), 0.044, 0.027, 0, 0, 0)
    mesh(disc, new THREE.CircleGeometry(radius, 48),
      new THREE.MeshBasicMaterial({ map: silverPrint(), alphaTest: 0.25 }), 0, 0.011).rotation.x = -halfPi
  }
  return { holder, disc }
}

// 临界阻尼的解析步进。动画中途换馆或反向翻盒时保留当前速度。
class Spring {
  value = 0
  private velocity = 0
  step(target: number, dt: number, frequency: number) {
    const delta = this.value - target
    const velocity = this.velocity + frequency * delta
    const decay = Math.exp(-frequency * dt)
    this.value = target + (delta + velocity * dt) * decay
    this.velocity = (this.velocity - frequency * velocity * dt) * decay
    return this.value
  }
}

export class AlbumPlinth3D {
  readonly group = new THREE.Group()
  private readonly sleeve = new THREE.Group()
  private readonly jacket = new THREE.Group()
  private readonly original: THREE.MeshBasicMaterial
  private readonly reverse: THREE.MeshBasicMaterial
  private readonly stand: THREE.Group
  private readonly label: THREE.Mesh
  private readonly vinyl: ReturnType<typeof disc>
  private readonly bonus?: ReturnType<typeof disc>
  private readonly player: ReturnType<typeof turntable>
  private readonly ring: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>
  private readonly wall: THREE.MeshStandardMaterial
  private readonly beam: THREE.ShaderMaterial
  private readonly trim: THREE.MeshStandardMaterial
  private readonly lamp: THREE.MeshBasicMaterial
  private readonly pond: boolean
  private readonly open = new Spring()
  private readonly preview = new Spring()
  private readonly edition = new Spring()
  private readonly cue = new Spring()
  private speed = 0

  constructor(album: AlbumEntry, anisotropy: number) {
    this.group.userData.albumId = album.id
    this.pond = album.id === 'pond-fables'
    const accent = this.pond ? '#6affe4' : album.coverArt.palette[2]
    const housing = metal('#403e3b', 0.48)
    const brass = metal('#d1a363')
    this.trim = new THREE.MeshStandardMaterial({ color: accent, emissive: album.coverArt.palette[2] })
    this.lamp = new THREE.MeshBasicMaterial({ color: accent })
    this.beam = beamMaterial(accent)
    this.wall = galleryWall(this.group, album, this.beam, this.lamp, housing)
    this.stand = consoleBase(this.group, album, this.trim, brass, housing)
    this.ring = mesh(this.group, new THREE.RingGeometry(0.78, 2.32, 96),
      soundRing(accent, this.pond), 0, 0.018)
    this.ring.rotation.x = -halfPi
    this.ring.raycast = () => {}

    this.group.add(this.sleeve)
    this.sleeve.add(this.jacket)
    const paper = new THREE.MeshStandardMaterial({ color: album.coverArt.palette[0], roughness: 0.95 })
    this.original = sleeveMaterial(albumCover(album, false, anisotropy))
    this.reverse = sleeveMaterial(albumCover(album, true, anisotropy))
    // 将封套的四侧合为一组，两面直接印刷在盒体上，远景不会和纸面争夺深度。
    const cover = new THREE.BoxGeometry(1.18, 1.18, 0.048)
    cover.clearGroups()
    cover.addGroup(0, 24, 0)
    cover.addGroup(24, 6, 1)
    cover.addGroup(30, 6, 2)
    mesh(this.jacket, cover, [paper, this.original, this.reverse])

    this.player = turntable(this.group, metal('#c0c5c6'), brass, housing)
    this.vinyl = disc(this.group, false, anisotropy)
    this.player.deck.userData.turntable = true
    this.vinyl.holder.userData.turntable = true
    this.label = mesh(this.vinyl.disc, new THREE.CircleGeometry(0.18, 64), this.original, 0, 0.011)
    this.label.rotation.x = -halfPi
    cylinder(this.vinyl.disc, brass, 0.036, 0.004, 0, 0.013, 0)
    if (album.reissue) this.bonus = disc(this.sleeve, true, anisotropy)
    this.update(0, 0, false, false, false, false, 0, 0, false)
  }

  update(dt: number, time: number, focused: boolean, hovered: boolean, reissue: boolean,
    playing: boolean, energy: number, bass: number, quiet: boolean): void {
    // 退场先抬针，避免快速切馆时唱针穿过正在离盘的唱片。
    const cue = this.cue.step(focused && playing && this.open.value > 0.985 ? 1 : 0, dt, quiet ? 24 : 9)
    const open = this.open.step(focused || cue > 0.04 ? 1 : 0, dt, quiet ? 26 : 5)
    const hover = this.preview.step(hovered && !focused ? 1 : 0, dt, 11)
    const flip = this.edition.step(focused && reissue && this.bonus ? 1 : 0, dt, quiet ? 26 : 7)
      * smoothstep(open, 0.49, 0.88)
    this.animateSleeve(open, hover, flip, dt, quiet)
    this.animatePlayer(open, hover, cue, dt, focused && playing)
    const attention = Math.max(open, hover)
    const pulse = quiet ? 0 : 0.035 * Math.sin(1.3 * time) + energy * 0.29 + bass * 0.16
    const strength = (this.pond ? 0.09 : 0.42) + attention * (this.pond ? 1.1 : 0.44)
    this.ring.scale.setScalar(1 + pulse * 0.09)
    this.ring.material.uniforms.strength.value = strength * (1 + pulse)
    if (!quiet) this.ring.material.uniforms.phase.value += dt
    this.trim.emissiveIntensity = strength * (1.3 + pulse)
    this.wall.emissiveIntensity = 0.14 + strength * 0.41
    this.beam.uniforms.power.value = 0.045 + strength * 0.2
    this.lamp.color.copy(this.beam.uniforms.tint.value).multiplyScalar(1.3 + strength * 3)
    this.original.color.setScalar(0.82 + attention * 0.18)
    this.reverse.color.copy(this.original.color)
  }

  private animateSleeve(open: number, hover: number, flip: number, dt: number, quiet: boolean) {
    const slide = smoothstep(open, 0, 0.45)
    const lean = smoothstep(open, 0.46, 0.93)
    const lift = Math.sin(Math.PI * flip)
    this.sleeve.position.set(-0.28 - 0.37 * slide, 1.62 + 0.075 * hover + 0.12 * lift,
      0.22 - 0.3 * lean)
    this.sleeve.rotation.x = -0.025 - hover * 0.07 - lean * 0.17
    this.stand.position.set(this.sleeve.position.x - 0.06, 0, 0.235 - 0.202 * lean)
    this.jacket.rotation.y = Math.PI * flip
    this.label.material = flip >= 0.5 ? this.reverse : this.original
    if (this.bonus) {
      const { holder, disc } = this.bonus
      holder.visible = flip > 0.002
      // 银碟在独立夹层内朝前，给翻动中的封套长边留出深度。
      holder.position.set(-0.45 * flip, 0.23 * flip, -0.05 - lift * 0.6)
      holder.rotation.x = halfPi
      if (!quiet && holder.visible) disc.rotation.y -= dt * 0.57
    }
  }

  private animatePlayer(open: number, hover: number, cue: number, dt: number, playing: boolean) {
    const { deck, arm, support } = this.player
    const { holder, disc } = this.vinyl
    const slide = smoothstep(open, 0, 0.45)
    const tilt = smoothstep(open, 0.45, 0.8)
    const land = smoothstep(open, 0.77, 0.985)
    deck.position.set(0.6, 0.95 + 0.27 * tilt, 0.08)
    deck.rotation.x = 0.52 * tilt
    support.scale.y = deck.position.y - 0.85
    support.position.y = 0.85 + support.scale.y / 2
    holder.position.set(
      lerp(-0.25 + 0.18 * hover, 0.6, slide),
      lerp(1.62 + 0.075 * hover + 0.2 * slide, deck.position.y + 0.074 * Math.cos(deck.rotation.x), land),
      lerp(0.156, deck.position.z + 0.074 * Math.sin(deck.rotation.x), land),
    )
    holder.rotation.x = lerp(halfPi - 0.025 - hover * 0.07, deck.rotation.x, tilt)
    // 臂杆先横向旋入，最后垂直落针。针尖最终高度 0.084，正好接触盘面。
    arm.rotation.order = 'YXZ'
    arm.rotation.y = -0.63 * smoothstep(cue, 0, 0.76)
    arm.rotation.x = -0.145 * (1 - smoothstep(cue, 0.76, 1))
    this.speed = damp(this.speed, playing && land > 0.99 ? Math.PI * 10 / 9 : 0, playing ? 6 : 2.4, dt)
    disc.rotation.y -= this.speed * dt
  }

  dispose(): void {
    // 所有资源都挂在场景树上，由 MuseumEngine 统一释放（含共享纹理）。
  }
}
