import * as THREE from 'three'
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { Reflector } from 'three/examples/jsm/objects/Reflector.js'
import type { AlbumEntry } from '../types/exhibition'
import { AlbumPlinth3D } from './AlbumPlinth3D'
import { getThemeRoomSpec, hasBlenderRoom, type ThemeRoomSpec } from './themeRooms/roomSpecs'
import { buildThemeRoom, type BuiltThemeArchitecture } from './themeRooms/buildThemeRoom'
import {
  createRoomParticles,
  createRoomSky,
  isSharedRoomSprite,
} from './themeRooms/roomEffects'

const ROOM_WATER_SHADER = {
  name: 'ThemeRoomWater',
  uniforms: {
    textureMatrix: { value: null },
    tDiffuse: { value: null },
    color: { value: null },
    ink: { value: 0 },
    phase: { value: 0 },
    pulse: { value: 0 },
    normalMap: { value: null },
  },
  vertexShader: `
    uniform mat4 textureMatrix;
    varying vec4 projected;
    varying vec2 point;
    varying vec3 toEye;
    void main() {
      projected = textureMatrix * vec4(position, 1.0);
      point = position.xy;
      vec4 world = modelMatrix * vec4(position, 1.0);
      toEye = cameraPosition - world.xyz;
      gl_Position = projectionMatrix * viewMatrix * world;
    }
  `,
  fragmentShader: `
    uniform sampler2D tDiffuse, normalMap;
    uniform vec3 color;
    uniform float ink, phase, pulse;
    varying vec4 projected;
    varying vec2 point;
    varying vec3 toEye;
    void main() {
      vec2 driftA = point / 3.4 + vec2(0.004, 0.007) * phase;
      vec2 driftB = point / 2.2 - vec2(0.005, 0.003) * phase;
      vec2 ripple = (texture2D(normalMap, driftA).xy + texture2D(normalMap, driftB).xy - 1.0)
        * mix(0.0055, 0.0032, ink) * (1.0 + pulse * 0.45);
      vec2 uv = projected.xy / projected.w + ripple;
      vec3 mirror = texture2D(tDiffuse, uv).rgb;
      float grazing = pow(1.0 - clamp(normalize(toEye).y, 0.0, 1.0), 2.4);
      vec3 surface = mirror * color * mix(0.95, 0.80, ink);
      float alpha = mix(0.42 + 0.52 * grazing, 0.90 + 0.08 * grazing, ink);
      gl_FragColor = vec4(surface, alpha);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
}

interface RoomMirror {
  mesh: Reflector
  ink: boolean
}

function createRoomMirror(waterMesh: THREE.Mesh, ink: boolean, mobile: boolean): RoomMirror | undefined {
  const srcMat = Array.isArray(waterMesh.material) ? waterMesh.material[0] : waterMesh.material
  if (!(srcMat instanceof THREE.MeshStandardMaterial) || !srcMat.normalMap) return undefined
  const normal = srcMat.normalMap
  normal.wrapS = normal.wrapT = THREE.RepeatWrapping

  const outline = waterMesh.geometry.clone()
  outline.computeBoundingBox()
  const box = outline.boundingBox!
  const center = new THREE.Vector3(
    (box.min.x + box.max.x) / 2,
    (box.min.y + box.max.y) / 2,
    (box.min.z + box.max.z) / 2,
  )
  outline.translate(-center.x, -center.y, -center.z).rotateX(Math.PI / 2)
  outline.computeBoundingBox()

  const size = mobile ? 256 : 512
  const mesh = new Reflector(outline, {
    shader: ROOM_WATER_SHADER,
    color: ink ? 0xc2d6e8 : 0xf0f6f4,
    textureWidth: size,
    textureHeight: size,
    multisample: mobile ? 0 : 4,
    clipBias: 0.001,
  })
  mesh.name = `${waterMesh.name}_Mirror`
  mesh.position.copy(center)
  mesh.rotation.x = -Math.PI / 2
  mesh.renderOrder = -1
  mesh.raycast = () => {}

  const mat = mesh.material as THREE.ShaderMaterial
  mat.transparent = true
  mat.uniforms.ink.value = ink ? 1 : 0
  mat.uniforms.normalMap.value = normal

  // 视锥裁剪：背对水池时跳过离屏反射绘制
  const reflect = mesh.onBeforeRender
  const frustum = new THREE.Frustum()
  const matrix = new THREE.Matrix4()
  mesh.onBeforeRender = function (...args) {
    const camera = args[2]
    matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).multiply(mesh.matrixWorld)
    frustum.setFromProjectionMatrix(matrix)
    if (!frustum.intersectsBox(mesh.geometry.boundingBox!)) return
    reflect.apply(mesh, args)
  }

  waterMesh.visible = false
  waterMesh.parent?.add(mesh)
  return { mesh, ink }
}

function bindRoomMaterials(
  model: THREE.Group,
  lightMaps: Map<string, THREE.Texture>,
  bakedFactor: number,
  anisotropy: number,
  mobile: boolean,
) {
  const replaced = new Set<THREE.Material>()
  const mirrors: RoomMirror[] = []
  const waterCandidates: { mesh: THREE.Mesh; ink: boolean }[] = []

  // 1. 绑定 Cycles Lightmap 并压低重复动态漫射（克隆材质以免影响同材质未烘焙节点）
  model.traverse(node => {
    const { lightMap: path, lightMapScale: scale } = node.userData
    if (!path) return
    const texture = lightMaps.get(path)
    if (!texture || !Number.isFinite(scale) || scale <= 0) {
      throw new Error(`无效展室光照图或倍率 ${path}`)
    }
    node.traverse(child => {
      if (!(child instanceof THREE.Mesh)) return
      if (!child.geometry.hasAttribute('uv1')) throw new Error(`展室缺少烘焙 UV ${node.name}`)
      child.receiveShadow = true
      const bind = (source: THREE.Material) => {
        if (!(source instanceof THREE.MeshStandardMaterial)) return source
        replaced.add(source)
        const material = source.clone()
        material.lightMap = texture
        material.lightMapIntensity = scale * bakedFactor
        material.onBeforeCompile = shader => {
          shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_maps>', `
            reflectedLight.directDiffuse *= 0.25;
            irradiance *= 0.25;
            #include <lights_fragment_maps>
            iblIrradiance *= 0.25;
          `)
        }
        return material
      }
      child.material = Array.isArray(child.material) ? child.material.map(bind) : bind(child.material)
    })
  })

  // 2. 玻璃/水面去双倍透射、叶片双面防镂空、贴图各向异性与水镜收集
  model.traverse(node => {
    if (!(node instanceof THREE.Mesh)) return
    for (const mat of [node.material].flat()) {
      if (mat instanceof THREE.MeshStandardMaterial) {
        if (mat.map) mat.map.anisotropy = Math.min(anisotropy, 8)
        if (mat.normalMap) mat.normalMap.anisotropy = Math.min(anisotropy, 8)
        if (mat.name.startsWith('Leaves_')) {
          mat.side = THREE.DoubleSide
          mat.alphaTest = 0.45
        } else if (mat.name === 'V7_ArenaVolumetricCone') {
          mat.transparent = true
          mat.depthWrite = false
          mat.blending = THREE.AdditiveBlending
          mat.side = THREE.DoubleSide
        }
      }
      if (mat instanceof THREE.MeshPhysicalMaterial) {
        if (mat.name === 'Clerestory' || mat.name === 'SalonLowEGlass') {
          mat.transmission = 0
          mat.transparent = true
          mat.opacity = mat.name === 'SalonLowEGlass' ? 0.14 : 0.16
          mat.depthWrite = false
          mat.forceSinglePass = true
        } else if (mat.name.startsWith('Room') && (mat.name.endsWith('Water') || mat.name.endsWith('Mirror'))) {
          mat.transmission = 0
          mat.transparent = true
          mat.depthWrite = false
          mat.forceSinglePass = true
          const ink = mat.name.endsWith('Mirror') || mat.name === 'RoomRainWater' || mat.name === 'RoomPondWater'
          waterCandidates.push({ mesh: node, ink })
        }
      }
    }
  })

  for (const { mesh, ink } of waterCandidates) {
    const mirror = createRoomMirror(mesh, ink, mobile)
    if (mirror) mirrors.push(mirror)
  }

  // 3. 若被克隆替换掉的原始材质已不被场景内任何节点引用，立即安全释放
  const stillReferenced = new Set<THREE.Material>()
  model.traverse(node => {
    if (node instanceof THREE.Mesh) {
      for (const mat of [node.material].flat()) stillReferenced.add(mat)
    }
  })
  for (const mat of replaced) {
    if (!stillReferenced.has(mat)) mat.dispose()
  }

  return mirrors
}

function disposeObjectTree(
  root: THREE.Object3D,
  sharedTextures: Set<THREE.Texture>,
  skipSubtree?: THREE.Object3D,
) {
  const geometries = new Set<THREE.BufferGeometry>()
  const materials = new Set<THREE.Material>()
  const textures = new Set<THREE.Texture>()

  root.traverse(node => {
    if (skipSubtree && (node === skipSubtree || isDescendantOf(node, skipSubtree))) return
    if (node instanceof Reflector) {
      const mat = node.material as THREE.ShaderMaterial
      if (mat.uniforms?.tDiffuse) mat.uniforms.tDiffuse.value = null
      node.getRenderTarget().dispose()
    }
    if (node instanceof THREE.Mesh || node instanceof THREE.Points || node instanceof THREE.Line) {
      geometries.add(node.geometry)
      for (const m of [node.material].flat()) {
        materials.add(m)
        for (const value of Object.values(m)) {
          if (value instanceof THREE.Texture) textures.add(value)
        }
        if (m instanceof THREE.ShaderMaterial) {
          for (const uniform of Object.values(m.uniforms)) {
            if (uniform.value instanceof THREE.Texture) textures.add(uniform.value)
          }
        }
      }
    }
    if (node instanceof THREE.Light) node.dispose()
  })

  geometries.forEach(g => g.dispose())
  materials.forEach(m => m.dispose())
  textures.forEach(t => {
    if (!sharedTextures.has(t) && !isSharedRoomSprite(t)) t.dispose()
  })
}

export class ThemeRoomManager {
  readonly scene = new THREE.Scene()
  private currentId?: string
  private currentSpec?: ThemeRoomSpec
  private roomRoot?: THREE.Group
  private architecture?: BuiltThemeArchitecture
  private mirrors: RoomMirror[] = []
  private particles?: ReturnType<typeof createRoomParticles>
  private sky?: THREE.Mesh
  private plinth?: AlbumPlinth3D
  private marker?: THREE.Group
  private sharedTextures = new Set<THREE.Texture>()
  private draco?: DRACOLoader
  private gltfLoader?: GLTFLoader
  private textureLoader = new THREE.TextureLoader()
  private loadToken = 0
  private loading = false
  private disposed = false
  private mobile = false
  private waterPhase = 0
  private waterPulse = 0

  constructor(environment?: THREE.Texture) {
    if (environment) {
      this.scene.environment = environment
      this.sharedTextures.add(environment)
    }
  }

  setEnvironment(texture?: THREE.Texture) {
    this.scene.environment = texture ?? null
    if (texture) this.sharedTextures.add(texture)
  }

  get activePlinth() {
    return this.plinth
  }

  get activeSpec() {
    return this.currentSpec
  }

  get walkMarker() {
    return this.marker
  }

  get isLoading() {
    return this.loading
  }

  private getGltfLoader(): GLTFLoader {
    if (!this.gltfLoader) {
      this.draco = new DRACOLoader().setDecoderPath('/draco/')
      this.gltfLoader = new GLTFLoader().setDRACOLoader(this.draco)
    }
    return this.gltfLoader
  }

  resize(mobile: boolean) {
    this.mobile = mobile
    const size = mobile ? 256 : 512
    const samples = mobile ? 0 : 4
    for (const { mesh } of this.mirrors) {
      const target = mesh.getRenderTarget()
      target.samples = samples
      target.setSize(size, size)
    }
  }

  ensureRoom(
    album: AlbumEntry,
    template: THREE.Group,
    front: THREE.Texture,
    back: THREE.Texture | undefined,
    mobile: boolean,
    anisotropy = 4,
  ) {
    this.mobile = mobile
    if (this.currentId === album.id && this.roomRoot) return
    this.clearCurrent()
    this.currentId = album.id
    const spec = getThemeRoomSpec(album.id)
    this.currentSpec = spec
    this.sharedTextures.add(front)
    if (back) this.sharedTextures.add(back)

    const isBlender = hasBlenderRoom(album.id)
    this.scene.fog = new THREE.FogExp2(spec.fogColor, spec.fogDensity)
    this.scene.environmentIntensity = isBlender
      ? (spec.id === 'little-universe' ? 0.46 : spec.darkGlass ? 0.36 : 0.44)
      : (spec.darkGlass ? 0.42 : 0.62)

    const root = new THREE.Group()
    root.name = `PortalWorld_${album.id}`

    // 1. 苍穹与灯光（Blender 精模室中实时光专照展台/树木/景石/非烘焙构件，烘焙面已抑制双受光）
    const sky = createRoomSky(spec)
    const dir = new THREE.DirectionalLight(spec.sunColor, spec.sunIntensity)
    dir.position.set(...spec.sunPos)
    const hemi = new THREE.HemisphereLight(spec.ambientSky, spec.ambientGround, spec.ambientIntensity)
    const spotColor = spec.id === 'winter-endless'
      ? 0xf2f7ff
      : spec.id === 'sing-with-me'
        ? 0xffe2b0
        : spec.id === 'little-universe'
          ? 0xf6f4ee
          : 0xfff4de
    const spot = new THREE.SpotLight(
      spotColor,
      isBlender ? (spec.darkGlass ? 28 : 22) : (spec.darkGlass ? 38 : 26),
      12,
      0.5,
      0.8,
    )
    spot.position.set(-1.7, 5.1, 2.2)
    spot.target.position.set(0, 1.0, 0)
    spot.castShadow = true
    spot.shadow.mapSize.setScalar(mobile ? 512 : 1024)
    spot.shadow.normalBias = 0.004
    spot.shadow.radius = 3
    root.add(sky, dir, hemi, spot, spot.target)

    // 2. 天气粒子（四季走电影级物理天气粒子，未建完 8 室沿用既有粒子）
    const particles = createRoomParticles(spec, mobile)
    root.add(particles.mesh)

    // 3. 中央高定黑胶展台（复用 GLB 精模与完整动画状态机；v7.0 定制展台室隐藏旧洞石柜身避免露底）
    const plinth = new AlbumPlinth3D(album, template, front, back, !!spec.customPlinth)
    plinth.group.traverse(node => {
      if (node instanceof THREE.Mesh && !node.material.transparent) {
        node.castShadow = true
        node.receiveShadow = true
      }
    })
    root.add(plinth.group)

    // 4. 展室内漫步落点指示
    const marker = new THREE.Group()
    const outer = new THREE.Mesh(
      new THREE.RingGeometry(0.24, 0.28, 48),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.65, depthWrite: false, side: THREE.DoubleSide }),
    )
    const inner = new THREE.Mesh(
      new THREE.CircleGeometry(0.06, 32),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.8, depthWrite: false, side: THREE.DoubleSide }),
    )
    outer.rotation.x = -Math.PI / 2
    inner.rotation.x = -Math.PI / 2
    marker.add(outer, inner)
    marker.position.y = 0.018
    marker.visible = false
    marker.raycast = () => {}
    root.add(marker)

    this.scene.add(root)
    this.roomRoot = root
    this.particles = particles
    this.sky = sky
    this.plinth = plinth
    this.marker = marker

    // 5. 挂载建筑：已过 Gate A 的展室按需懒加载 Blender GLB + 2K Lightmap，其余暂回退程序化建筑
    if (isBlender) {
      // 定制实体展台室在建筑 GLB 未挂载前暂隐唱机模组，保证展台与房间同一帧现身，杜绝冷启动/弱网瞬时悬空
      if (spec.customPlinth) plinth.group.visible = false
      const token = ++this.loadToken
      this.loading = true
      void this.loadBlenderRoom(album.id, spec, root, token, anisotropy)
    } else {
      const architecture = buildThemeRoom(spec)
      root.add(architecture.group)
      this.architecture = architecture
      this.loading = false
    }
  }

  private async loadBlenderRoom(
    albumId: string,
    spec: ThemeRoomSpec,
    root: THREE.Group,
    token: number,
    anisotropy: number,
  ) {
    let loadedScene: THREE.Group | undefined
    const lightMaps = new Map<string, THREE.Texture>()
    try {
      const gltf = await this.getGltfLoader().loadAsync(`/rooms/${albumId}.glb`)
      loadedScene = gltf.scene
      if (this.disposed || token !== this.loadToken || this.roomRoot !== root) {
        disposeObjectTree(loadedScene, this.sharedTextures)
        return
      }

      const paths = new Set<string>()
      loadedScene.traverse(node => {
        if (typeof node.userData.lightMap === 'string') paths.add(node.userData.lightMap)
      })
      await Promise.all(Array.from(paths, async path => {
        const tex = await this.textureLoader.loadAsync(`/rooms/${path}`)
        tex.flipY = false
        tex.channel = 1
        tex.colorSpace = THREE.SRGBColorSpace
        lightMaps.set(path, tex)
      }))

      if (this.disposed || token !== this.loadToken || this.roomRoot !== root) {
        disposeObjectTree(loadedScene, this.sharedTextures)
        lightMaps.forEach(t => t.dispose())
        return
      }

      const mirrors = bindRoomMaterials(
        loadedScene,
        lightMaps,
        spec.bakedLightFactor ?? 0.86,
        anisotropy,
        this.mobile,
      )
      root.add(loadedScene)
      if (this.plinth) this.plinth.group.visible = true
      if (typeof document !== 'undefined') document.documentElement.dataset.roomReady = albumId
      this.mirrors = mirrors
    } catch (error) {
      if (loadedScene) disposeObjectTree(loadedScene, this.sharedTextures)
      lightMaps.forEach(t => t.dispose())
      if (this.disposed || token !== this.loadToken || this.roomRoot !== root) return
      console.warn(`独立展室 ${albumId} 精模载入失败，已回退兼容建筑`, error)
      const fallback = buildThemeRoom(spec)
      root.add(fallback.group)
      if (this.plinth) this.plinth.group.visible = true
      if (typeof document !== 'undefined') document.documentElement.dataset.roomReady = albumId
      this.architecture = fallback
    } finally {
      if (!this.disposed && token === this.loadToken) {
        this.loading = false
      }
    }
  }

  update(
    dt: number,
    time: number,
    reissue: boolean,
    playing: boolean,
    energy: number,
    bass: number,
    quiet: boolean,
  ) {
    if (!this.roomRoot) return
    if (this.sky) {
      const mat = this.sky.material as THREE.ShaderMaterial
      mat.uniforms.uTime.value = quiet ? 0 : time
    }
    this.architecture?.update(time, energy, bass, quiet)
    this.particles?.update(dt, energy, quiet)
    this.plinth?.update(dt, time, true, false, reissue, playing, energy, bass, quiet)

    if (this.mirrors.length > 0 && !quiet && dt > 0) {
      this.waterPhase += dt * (0.45 + 1.8 * bass)
      this.waterPulse = THREE.MathUtils.damp(this.waterPulse, 0.75 * bass + 0.25 * energy, 8, dt)
      for (const { mesh } of this.mirrors) {
        const uniforms = (mesh.material as THREE.ShaderMaterial).uniforms
        uniforms.phase.value = this.waterPhase
        uniforms.pulse.value = this.waterPulse
      }
    }
  }

  /** 返回时光主廊时主动释放当前独立展室全部 GPU 显存，避免双场景同时驻留 */
  release() {
    if (!this.roomRoot && !this.loading) return
    this.clearCurrent()
  }

  private clearCurrent() {
    this.loadToken++
    this.loading = false
    if (typeof document !== 'undefined') delete document.documentElement.dataset.roomReady
    if (!this.roomRoot) return
    this.scene.remove(this.roomRoot)
    disposeObjectTree(this.roomRoot, this.sharedTextures, this.plinth?.group)
    this.roomRoot = undefined
    this.architecture = undefined
    this.mirrors = []
    this.particles = undefined
    this.sky = undefined
    this.plinth = undefined
    this.marker = undefined
    this.currentId = undefined
    this.currentSpec = undefined
    this.waterPhase = 0
    this.waterPulse = 0
  }

  dispose() {
    this.disposed = true
    this.clearCurrent()
    this.draco?.dispose()
    this.draco = undefined
    this.gltfLoader = undefined
    this.sharedTextures.clear()
  }
}

function isDescendantOf(node: THREE.Object3D, ancestor: THREE.Object3D): boolean {
  for (let p = node.parent; p; p = p.parent) {
    if (p === ancestor) return true
  }
  return false
}
