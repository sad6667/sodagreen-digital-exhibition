import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import type { AlbumEntry } from '../types/exhibition'
import type { AudioTelemetry } from '../context/audioTelemetry'
import { itinerary, lobbyView, radius, station, step, verticalFov } from './galleryLayout'
import { flightPath } from './museumCamera'
import {
  EYE_HEIGHT,
  findWalkFocus,
  initialWalkPose,
  isInPondChamber,
  poseFacingStation,
  resolveWalkPosition,
  showcaseCameraView,
} from './museumWalk'
import { GalleryArchitecture } from './GalleryArchitecture'
import { Atmosphere3D } from './Atmosphere3D'
import { AlbumPlinth3D } from './AlbumPlinth3D'
import { loadMuseum } from './loadMuseum'
type MuseumAssets = Awaited<ReturnType<typeof loadMuseum>>
import { ThemeRoomManager } from './ThemeRoomManager'
import { getThemeRoomSpec, resolveRoomWalk, roomExhibitView } from './themeRooms/roomSpecs'
import {
  PortalTransitionController,
  shortestSwitchSign,
  type PortalTelemetry,
} from './portalTransition'

export type StageMode = 'walk' | 'orbit' | 'overview' | 'album' | 'showcase'

export interface FrameState {
  mode: StageMode
  index: number
  quiet: boolean
  pure: boolean
  reissue: boolean
  revision: number
  playingId?: string
  joystick: { x: number; y: number }
  getAudioTelemetry(): AudioTelemetry
  enter(album: AlbumEntry): void
  activate(): void
  report(album: AlbumEntry, hovered: boolean): void
  reportPond(inPond: boolean): void
  reportRoomLoading(loading: boolean): void
  reportPortal(active: boolean, uiHidden: boolean): void
  portalTelemetry: PortalTelemetry
  onWalked(): void
  fail(): void
}

const { damp, clamp } = THREE.MathUtils
const wrap = (index: number) => THREE.MathUtils.euclideanModulo(Math.round(index), itinerary.length)
const FLOOR_PLANE = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0)

function isTypingTarget(target: EventTarget | null) {
  if (!(target instanceof HTMLElement)) return false
  const tag = target.tagName
  return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || target.isContentEditable
}

function createWalkMarker() {
  const group = new THREE.Group()
  const outer = new THREE.Mesh(
    new THREE.RingGeometry(0.24, 0.28, 48),
    new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }),
  )
  const inner = new THREE.Mesh(
    new THREE.CircleGeometry(0.06, 32),
    new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }),
  )
  outer.rotation.x = -Math.PI / 2
  inner.rotation.x = -Math.PI / 2
  group.add(outer, inner)
  group.position.y = 0.016
  group.visible = false
  group.raycast = () => {}
  return { group, outer, inner }
}

export class MuseumEngine {
  private scene = new THREE.Scene()
  private themeRooms = new ThemeRoomManager()
  private camera = new THREE.PerspectiveCamera(verticalFov, 1, 0.04, 120)
  private renderer!: THREE.WebGLRenderer
  private environment?: THREE.WebGLRenderTarget
  private assets?: MuseumAssets
  private architecture!: GalleryArchitecture
  private atmosphere!: Atmosphere3D
  private plinths: AlbumPlinth3D[] = []
  private raycaster = new THREE.Raycaster()
  private events = new AbortController()
  private read!: () => FrameState
  private frame = 0
  private last = 0
  private time = 0
  private mobile = false
  private previous?: FrameState

  // 主廊轨道与展台特写环绕状态
  private orbit = 0
  private destination = 0
  private yaw = 0
  private pitch = 0
  private azimuth = 0
  private elevation = 0
  private center = new THREE.Vector2(0.5, 0.5)
  private focus = -1
  private facing = 0
  private hover = -1
  private reportedHover = -1
  private reportedPond = false
  private reportedRoomLoading = false
  private reportedPortalActive = false
  private reportedPortalUiHidden = false
  private portal = new PortalTransitionController()
  private renderedMode?: StageMode
  private renderedIndex = -1
  private targetMode?: StageMode
  private targetIndex = -1
  private activeFov = verticalFov
  private departEye = new THREE.Vector3()
  private departQuat = new THREE.Quaternion()
  private departTarget = new THREE.Vector3()
  private departForward = new THREE.Vector3()
  private departRight = new THREE.Vector3()
  private flight?: { path: THREE.CurvePath<THREE.Vector3>; elapsed: number }
  private onRendered?: () => void
  private spotlight = new THREE.SpotLight(0xffefcf, 0, 9, 0.44, 0.8)

  // 主廊第一人称自由漫步状态
  private walkPose = initialWalkPose()
  private walkYawTarget = this.walkPose.yaw
  private walkPitchTarget = this.walkPose.pitch
  private walkVel = new THREE.Vector2(0, 0)
  private walkGoal?: THREE.Vector2
  private walkStepPhase = 0
  private walkVisitedAlbum = -1

  // 独立主题展室内的第一人称漫步状态（点击「漫步展室」时启用）
  private roomWalkPose = { x: 0, z: 3.9, yaw: 0, pitch: -0.02 }
  private roomYawTarget = 0
  private roomPitchTarget = -0.02
  private roomWalkVel = new THREE.Vector2(0, 0)
  private roomWalkGoal?: THREE.Vector2
  private roomStepPhase = 0

  private keys = new Set<string>()
  private marker = createWalkMarker()

  async start(canvas: HTMLCanvasElement, context: WebGL2RenderingContext, read: () => FrameState,
    progress: (percent: number) => void) {
    this.read = read
    const { signal } = this.events
    const renderer = this.renderer = new THREE.WebGLRenderer({ canvas, context, antialias: true })
    renderer.debug.onShaderError = (gl, program) => {
      throw new Error('展馆着色器链接失败 ' + gl.getProgramInfoLog(program))
    }
    renderer.toneMapping = THREE.ACESFilmicToneMapping
    renderer.toneMappingExposure = 0.87
    renderer.outputColorSpace = THREE.SRGBColorSpace
    const assets = await loadMuseum(renderer.capabilities.getMaxAnisotropy(), progress, signal)
    if (signal.aborted) return
    this.assets = assets
    const generator = new THREE.PMREMGenerator(renderer)
    const room = new RoomEnvironment()
    try {
      this.environment = generator.fromScene(room, 0.04)
      this.scene.environment = this.environment.texture
      this.themeRooms.setEnvironment(this.environment.texture)
    } finally {
      room.dispose()
      generator.dispose()
    }
    this.architecture = new GalleryArchitecture(this.scene, assets.architecture, assets.lightMaps)
    this.atmosphere = new Atmosphere3D(this.scene, this.architecture)
    renderer.shadowMap.enabled = true
    this.spotlight.castShadow = true
    this.spotlight.shadow.mapSize.setScalar(canvas.clientWidth < 768 ? 512 : 1024)
    this.spotlight.shadow.normalBias = 0.003
    this.spotlight.shadow.radius = 3
    assets.architecture.getObjectByName('RadialPaving')?.traverse(node => { node.receiveShadow = true })
    this.scene.add(this.spotlight, this.spotlight.target, this.marker.group)
    for (const [i, album] of itinerary.entries()) {
      const anchor = assets.architecture.getObjectByName('Station_' + String(i).padStart(2, '0'))
      if (!anchor) throw new Error('缺少展台定位节点 ' + i)
      const { position, yaw } = station(i)
      anchor.position.copy(position)
      anchor.rotation.set(0, yaw, 0)
      const isPond = album.id === 'pond-fables'
      const template = isPond ? assets.pond : assets.standard
      const plinth = new AlbumPlinth3D(album, template, ...assets.covers[i])
      plinth.group.traverse(node => {
        if (node instanceof THREE.Mesh && !node.material.transparent) {
          node.castShadow = true
          node.receiveShadow = true
        }
      })
      anchor.add(plinth.group)
      this.plinths.push(plinth)
    }
    progress(97)
    this.onRendered = () => progress(100)
    const resize = () => {
      const width = canvas.clientWidth || 1
      const height = canvas.clientHeight || 1
      this.mobile = width < 768
      this.architecture.resize(this.mobile)
      this.themeRooms.resize(this.mobile)
      renderer.setPixelRatio(Math.min(devicePixelRatio, this.mobile ? 1.5 : 2))
      renderer.setSize(width, height, false)
      this.camera.aspect = width / height
      this.camera.updateProjectionMatrix()
    }
    resize()
    const observer = new ResizeObserver(resize)
    observer.observe(canvas)
    signal.addEventListener('abort', () => observer.disconnect(), { once: true })
    window.addEventListener('resize', resize, { signal })
    this.bindInput(canvas)
    const visibility = () => {
      cancelAnimationFrame(this.frame)
      this.last = 0
      if (!document.hidden) this.frame = requestAnimationFrame(this.draw)
    }
    document.addEventListener('visibilitychange', visibility, { signal })
    visibility()
  }

  private pick(event: MouseEvent | PointerEvent) {
    const rect = this.renderer.domElement.getBoundingClientRect()
    const point = new THREE.Vector2(
      2 * (event.clientX - rect.left) / rect.width - 1,
      1 - 2 * (event.clientY - rect.top) / rect.height,
    )
    this.raycaster.setFromCamera(point, this.camera)
    const { mode, index } = this.read()
    const groups = mode === 'album'
      ? (this.themeRooms.activePlinth ? [this.themeRooms.activePlinth.group] : [])
      : this.plinths.map(p => p.group)
    const hit = this.raycaster.intersectObjects(groups, true).find(({ object }) => {
      for (let part: THREE.Object3D | null = object; part; part = part.parent)
        if (!part.visible) return false
      return true
    })
    let node: THREE.Object3D | null = hit?.object ?? null
    while (node && !node.userData.albumId) {
      if (node.userData.turntable && index >= 0) return index
      node = node.parent
    }
    if (index >= 0) return -1
    return itinerary.findIndex(a => a.id === node?.userData.albumId)
  }

  private pickFloor(event: PointerEvent, inRoom: boolean): THREE.Vector2 | undefined {
    const rect = this.renderer.domElement.getBoundingClientRect()
    const point = new THREE.Vector2(
      2 * (event.clientX - rect.left) / rect.width - 1,
      1 - 2 * (event.clientY - rect.top) / rect.height,
    )
    this.raycaster.setFromCamera(point, this.camera)
    const hit = new THREE.Vector3()
    if (!this.raycaster.ray.intersectPlane(FLOOR_PLANE, hit)) return undefined
    if (inRoom) {
      const spec = this.themeRooms.activeSpec
      const dist = Math.hypot(hit.x - this.roomWalkPose.x, hit.z - this.roomWalkPose.z)
      if (!spec || dist < 0.35 || dist > 20) return undefined
      const resolved = resolveRoomWalk(hit.x, hit.z, spec.walkRadius, spec.id === 'pond-fables', spec.id)
      if (Math.hypot(resolved.x - this.roomWalkPose.x, resolved.z - this.roomWalkPose.z) < 0.25) return undefined
      return new THREE.Vector2(resolved.x, resolved.z)
    }
    const dist = Math.hypot(hit.x - this.walkPose.x, hit.z - this.walkPose.z)
    if (dist < 0.35 || dist > 26) return undefined
    const resolved = resolveWalkPosition(this.walkPose.x, this.walkPose.z, hit.x, hit.z)
    if (Math.hypot(resolved.x - this.walkPose.x, resolved.z - this.walkPose.z) < 0.25) return undefined
    return new THREE.Vector2(resolved.x, resolved.z)
  }

  private bindInput(canvas: HTMLCanvasElement) {
    const { signal } = this.events
    let drag: { id: number; x: number; y: number; moved: boolean; start: number } | undefined
    let wheel = 0
    let lastWheel = 0
    let deckTap = false

    window.addEventListener('keydown', event => {
      if (isTypingTarget(event.target)) return
      const code = event.code
      const state = this.read()
      const walking = state.mode === 'walk' || (state.mode === 'album' && state.pure)
      if (['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ShiftLeft', 'ShiftRight'].includes(code)) {
        if (walking) {
          this.keys.add(code)
          if (state.mode === 'album') this.roomWalkGoal = undefined
          else this.walkGoal = undefined
          state.onWalked()
          if (code.startsWith('Arrow')) event.preventDefault()
        }
      } else if (code === 'KeyE' && !event.repeat && state.mode === 'walk' && this.focus >= 0) {
        state.enter(itinerary[this.focus])
      }
    }, { signal })

    window.addEventListener('keyup', event => {
      this.keys.delete(event.code)
    }, { signal })

    window.addEventListener('blur', () => {
      this.keys.clear()
    }, { signal })

    canvas.addEventListener('wheel', event => {
      const state = this.read()
      if (event.ctrlKey) return
      if (state.mode === 'walk') {
        event.preventDefault()
        const stepDist = clamp(-event.deltaY * (event.deltaMode ? 0.045 : 0.0022), -1.4, 1.4)
        const fx = -Math.sin(this.walkPose.yaw)
        const fz = -Math.cos(this.walkPose.yaw)
        const next = resolveWalkPosition(
          this.walkPose.x, this.walkPose.z,
          this.walkPose.x + fx * stepDist, this.walkPose.z + fz * stepDist,
        )
        this.walkPose.x = next.x
        this.walkPose.z = next.z
        this.walkGoal = undefined
        state.onWalked()
        return
      }
      if (state.mode === 'album' && state.pure && this.themeRooms.activeSpec) {
        event.preventDefault()
        const spec = this.themeRooms.activeSpec
        const stepDist = clamp(-event.deltaY * (event.deltaMode ? 0.045 : 0.0022), -1.4, 1.4)
        const fx = -Math.sin(this.roomWalkPose.yaw)
        const fz = -Math.cos(this.roomWalkPose.yaw)
        const next = resolveRoomWalk(
          this.roomWalkPose.x + fx * stepDist,
          this.roomWalkPose.z + fz * stepDist,
          spec.walkRadius,
          spec.id === 'pond-fables',
          spec.id,
        )
        this.roomWalkPose.x = next.x
        this.roomWalkPose.z = next.z
        this.roomWalkGoal = undefined
        return
      }
      if (state.mode !== 'orbit') return
      event.preventDefault()
      const delta = Math.abs(event.deltaY) > Math.abs(event.deltaX) ? event.deltaY : event.deltaX
      if (event.timeStamp - lastWheel > 200 || wheel * delta < 0) wheel = 0
      lastWheel = event.timeStamp
      wheel += delta * (event.deltaMode ? 32 : 1)
      if (Math.abs(wheel) >= 65) {
        if (this.yaw !== 0) {
          this.orbit = this.destination = this.facing
          this.azimuth = 0
        }
        this.destination = Math.round(this.destination) + Math.sign(wheel)
        this.hover = -1
        this.yaw = this.pitch = wheel = 0
      }
    }, { signal, passive: false })

    canvas.addEventListener('pointerdown', event => {
      deckTap = false
      const { mode } = this.read()
      if (drag && event.pointerType === 'touch' && mode === 'orbit') {
        drag = undefined
        this.read().enter(itinerary[this.focus >= 0 ? this.focus : wrap(this.orbit)])
        return
      }
      if (event.button !== 0 || drag || mode === 'overview' || mode === 'showcase') return
      canvas.setPointerCapture(event.pointerId)
      drag = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: false, start: this.destination }
    }, { signal })

    canvas.addEventListener('pointermove', event => {
      const { mode, pure } = this.read()
      if (!drag) {
        this.hover = (mode === 'walk' || mode === 'orbit') && event.pointerType === 'mouse' ? this.pick(event) : -1
        if (mode === 'album') canvas.style.cursor = this.pick(event) >= 0 ? 'pointer' : 'grab'
        else if (mode === 'walk' || mode === 'orbit') canvas.style.cursor = this.hover >= 0 ? 'pointer' : 'grab'
        return
      }
      if (drag.id !== event.pointerId) return
      const dx = event.clientX - drag.x
      const dy = event.clientY - drag.y
      if (!drag.moved && Math.hypot(dx, dy) < 5) return
      drag.moved = true
      drag.x = event.clientX
      drag.y = event.clientY
      this.hover = -1
      if (mode === 'album') {
        if (pure) {
          const sens = event.pointerType === 'touch' ? 0.0052 : 0.0036
          this.roomYawTarget += dx * sens
          this.roomPitchTarget = clamp(this.roomPitchTarget + dy * sens * 0.82, -0.68, 0.82)
        } else {
          this.yaw -= dx * 0.009
          this.pitch = clamp(this.pitch + dy * 0.006, -0.42, 0.72)
        }
      } else if (mode === 'walk') {
        const sens = event.pointerType === 'touch' ? 0.0052 : 0.0036
        this.walkYawTarget += dx * sens
        this.walkPitchTarget = clamp(this.walkPitchTarget + dy * sens * 0.82, -0.68, 0.78)
        this.read().onWalked()
      } else if (mode === 'orbit') {
        if (event.pointerType === 'touch') this.destination -= dx / (canvas.clientWidth * 0.55)
        else this.yaw += dx * 0.004
        this.pitch = clamp(this.pitch + dy * 0.018, -3, 6)
      }
    }, { signal })

    canvas.addEventListener('pointerup', event => {
      if (drag?.id !== event.pointerId) return
      const gesture = drag
      drag = undefined
      const { mode, pure } = this.read()
      deckTap = mode === 'album' && !gesture.moved && this.pick(event) >= 0
      if (mode === 'album' && pure && !gesture.moved && !deckTap) {
        const goal = this.pickFloor(event, true)
        if (goal) this.roomWalkGoal = goal
        return
      }
      if (mode === 'walk') {
        if (!gesture.moved) {
          const hitIndex = this.pick(event)
          if (hitIndex >= 0) {
            this.walkGoal = undefined
            this.read().enter(itinerary[hitIndex])
          } else {
            const goal = this.pickFloor(event, false)
            if (goal) {
              this.walkGoal = goal
              this.read().onWalked()
            }
          }
        }
        return
      }
      if (mode !== 'orbit') return
      if (gesture.moved) {
        const delta = this.destination - gesture.start
        if (event.pointerType === 'touch' && Math.abs(delta) > 0.19 && Math.abs(delta) < 0.5)
          this.destination = gesture.start + Math.sign(delta)
        this.destination = Math.round(this.destination)
      } else {
        const index = this.pick(event)
        if (index >= 0) this.read().enter(itinerary[index])
      }
    }, { signal })

    canvas.addEventListener('lostpointercapture', event => {
      if (drag?.id === event.pointerId) {
        drag = undefined
        if (this.read().mode === 'orbit') this.destination = Math.round(this.destination)
      }
    }, { signal })

    canvas.addEventListener('pointerleave', () => { this.hover = -1 }, { signal })
    canvas.addEventListener('click', event => {
      if (deckTap && event.detail === 1) this.read().activate()
      deckTap = false
    }, { signal })
    canvas.addEventListener('dblclick', event => {
      if (this.read().mode === 'album' && !this.read().pure && this.pick(event) < 0) this.resetView()
    }, { signal })
  }

  private applyRoomWalkSpawn(albumId?: string) {
    const spawn = albumId ? getThemeRoomSpec(albumId).walkSpawn : undefined
    const x = spawn?.x ?? 0
    const z = spawn?.z ?? 3.9
    const yaw = spawn?.yaw ?? 0
    const pitch = spawn?.pitch ?? -0.02
    this.roomWalkPose = { x, z, yaw, pitch }
    this.roomYawTarget = yaw
    this.roomPitchTarget = pitch
    this.roomWalkGoal = undefined
  }

  private resetView() {
    this.azimuth = Math.atan2(Math.sin(this.azimuth), Math.cos(this.azimuth))
    this.yaw = this.pitch = 0
    this.applyRoomWalkSpawn(this.themeRooms.activeSpec?.id)
  }

  private stepFreeWalk(
    pose: { x: number; z: number; yaw: number; pitch: number },
    yawTarget: number,
    pitchTarget: number,
    vel: THREE.Vector2,
    goal: THREE.Vector2 | undefined,
    stepPhase: number,
    state: FrameState,
    dt: number,
    constrain: (px: number, pz: number, nx: number, nz: number) => { x: number; z: number },
  ) {
    const smooth = state.quiet ? 60 : 12
    pose.yaw = damp(pose.yaw, yawTarget, smooth, dt)
    pose.pitch = damp(pose.pitch, pitchTarget, smooth, dt)

    const fx = -Math.sin(pose.yaw)
    const fz = -Math.cos(pose.yaw)
    const rx = Math.cos(pose.yaw)
    const rz = -Math.sin(pose.yaw)

    let forward = (this.keys.has('KeyW') || this.keys.has('ArrowUp') ? 1 : 0)
      - (this.keys.has('KeyS') || this.keys.has('ArrowDown') ? 1 : 0)
    let strafe = (this.keys.has('KeyD') || this.keys.has('ArrowRight') ? 1 : 0)
      - (this.keys.has('KeyA') || this.keys.has('ArrowLeft') ? 1 : 0)

    let nextGoal = goal
    if (Math.hypot(state.joystick.x, state.joystick.y) > 0.05) {
      forward += state.joystick.y
      strafe += state.joystick.x
      nextGoal = undefined
    }

    const sprint = this.keys.has('ShiftLeft') || this.keys.has('ShiftRight')
    const maxSpeed = sprint ? 5.1 : 3.35
    let targetVx = 0
    let targetVz = 0

    const manualLen = Math.hypot(forward, strafe)
    if (manualLen > 0.01) {
      const scale = Math.min(1, manualLen) / manualLen
      targetVx = (fx * forward + rx * strafe) * scale * maxSpeed
      targetVz = (fz * forward + rz * strafe) * scale * maxSpeed
    } else if (nextGoal) {
      const dx = nextGoal.x - pose.x
      const dz = nextGoal.y - pose.z
      const dist = Math.hypot(dx, dz)
      if (dist < 0.22) {
        nextGoal = undefined
      } else {
        const autoSpeed = clamp(dist * 2.2, 1.1, 3.6)
        targetVx = (dx / dist) * autoSpeed
        targetVz = (dz / dist) * autoSpeed
      }
    }

    const accel = manualLen > 0.01 || nextGoal ? 9 : 11
    vel.x = damp(vel.x, targetVx, state.quiet ? 60 : accel, dt)
    vel.y = damp(vel.y, targetVz, state.quiet ? 60 : accel, dt)

    let nextPhase = stepPhase
    const moveDist = Math.hypot(vel.x, vel.y) * dt
    if (moveDist > 0.0002) {
      const prevX = pose.x
      const prevZ = pose.z
      const resolved = constrain(prevX, prevZ, prevX + vel.x * dt, prevZ + vel.y * dt)
      const actualMove = Math.hypot(resolved.x - prevX, resolved.z - prevZ)
      pose.x = resolved.x
      pose.z = resolved.z
      if (nextGoal && actualMove < moveDist * 0.18) nextGoal = undefined
      if (!state.quiet) nextPhase += actualMove * 3.1
    }

    const bob = state.quiet ? 0 : Math.sin(nextPhase) * Math.min(1, Math.hypot(vel.x, vel.y) / 3) * 0.022
    const eye = new THREE.Vector3(pose.x, EYE_HEIGHT + bob, pose.z)
    const cosP = Math.cos(pose.pitch)
    const lookDir = new THREE.Vector3(
      -Math.sin(pose.yaw) * cosP,
      Math.sin(pose.pitch),
      -Math.cos(pose.yaw) * cosP,
    )
    return { eye, target: eye.clone().add(lookDir), lookDir, nextGoal, nextPhase }
  }

  private move(state: FrameState, dt: number) {
    const { mode, index, quiet, pure } = state
    const previous = this.previous
    const routeChanged = previous?.mode !== mode || previous.index !== index
    const pureChanged = mode === 'album' && previous?.mode === 'album' && previous.pure !== pure

    if (routeChanged) {
      this.yaw = this.pitch = this.azimuth = this.elevation = 0
      this.hover = -1
      this.walkGoal = undefined
      this.roomWalkGoal = undefined
      this.keys.clear()
      this.flight = undefined
      if (index >= 0) {
        this.orbit = this.destination = index
        this.walkVisitedAlbum = index
        this.applyRoomWalkSpawn(itinerary[index]?.id)
      } else if (mode === 'walk' && previous) {
        if (previous.mode === 'album' && previous.index >= 0) {
          const st = station(previous.index).position
          const dist = Math.hypot(this.walkPose.x - st.x, this.walkPose.z - st.z)
          if (dist > 6.5 || this.walkVisitedAlbum === previous.index) {
            const pose = poseFacingStation(previous.index)
            this.walkPose = pose
            this.walkYawTarget = pose.yaw
            this.walkPitchTarget = pose.pitch
          }
        } else if (previous.mode === 'orbit' || previous.mode === 'overview') {
          const targetStation = this.focus >= 0 ? this.focus : wrap(this.orbit)
          const pose = poseFacingStation(targetStation)
          this.walkPose = pose
          this.walkYawTarget = pose.yaw
          this.walkPitchTarget = pose.pitch
        }
      } else if (mode === 'orbit' && previous?.mode === 'walk' && this.focus >= 0) {
        this.orbit = this.destination = this.focus
      }
    } else if (pureChanged) {
      this.keys.clear()
      this.roomWalkGoal = undefined
      if (pure) {
        this.applyRoomWalkSpawn(itinerary[index]?.id)
      }
    } else if (previous?.revision !== state.revision) {
      this.resetView()
    }

    const speed = quiet ? 80 : 6
    this.orbit = damp(this.orbit, this.destination, speed, dt)
    if (!this.flight) {
      this.azimuth = damp(this.azimuth, this.yaw, quiet ? 80 : 14, dt)
      this.elevation = damp(this.elevation, this.pitch, quiet ? 80 : 14, dt)
    }

    let eye: THREE.Vector3
    let target: THREE.Vector3
    let viewX = 0.5
    let viewY = 0.5
    let zoom = 0.81
    let walkLookDir: THREE.Vector3 | undefined
    const snapCamera = routeChanged && (mode === 'album' || previous?.mode === 'album')

    if (mode === 'album') {
      this.marker.group.visible = false
      const isPond = itinerary[index]?.id === 'pond-fables'
      if (pure && this.themeRooms.activeSpec) {
        const spec = this.themeRooms.activeSpec
        const walked = this.stepFreeWalk(
          this.roomWalkPose,
          this.roomYawTarget,
          this.roomPitchTarget,
          this.roomWalkVel,
          this.roomWalkGoal,
          this.roomStepPhase,
          state,
          dt,
          (_px, _pz, nx, nz) => resolveRoomWalk(nx, nz, spec.walkRadius, isPond, spec.id),
        )
        this.roomWalkGoal = walked.nextGoal
        this.roomStepPhase = walked.nextPhase
        eye = walked.eye
        target = walked.target
        viewX = 0.5
        viewY = 0.5
        zoom = this.mobile ? 0.72 : 0.84
        const rm = this.themeRooms.walkMarker
        if (rm) {
          rm.visible = !!this.roomWalkGoal
          if (this.roomWalkGoal) rm.position.set(this.roomWalkGoal.x, 0.018, this.roomWalkGoal.y)
        }
      } else {
        if (this.themeRooms.walkMarker) this.themeRooms.walkMarker.visible = false
        const spec = itinerary[index] ? getThemeRoomSpec(itinerary[index].id) : undefined
        const view = roomExhibitView(
          this.camera.aspect,
          this.mobile,
          false,
          this.azimuth,
          this.elevation,
          isPond,
          spec?.exhibitAngle,
        )
        eye = view.eye
        target = view.target
        viewX = view.x
        viewY = view.y
        zoom = view.zoom
        eye.y += 0.018 * Math.sin(this.time * 0.85)
      }
    } else if (mode === 'walk') {
      const walked = this.stepFreeWalk(
        this.walkPose,
        this.walkYawTarget,
        this.walkPitchTarget,
        this.walkVel,
        this.walkGoal,
        this.walkStepPhase,
        state,
        dt,
        resolveWalkPosition,
      )
      this.walkGoal = walked.nextGoal
      this.walkStepPhase = walked.nextPhase
      eye = walked.eye
      target = walked.target
      walkLookDir = walked.lookDir
      viewX = 0.5
      viewY = 0.5
      zoom = this.mobile ? 0.72 : 0.86

      const showMarker = !!this.walkGoal && !this.flight
      this.marker.group.visible = showMarker
      if (showMarker && this.walkGoal) {
        this.marker.group.position.set(this.walkGoal.x, 0.016, this.walkGoal.y)
        this.marker.outer.scale.setScalar(1 + 0.14 * Math.sin(this.time * 4.5))
        ;(this.marker.outer.material as THREE.MeshBasicMaterial).opacity = 0.62
        ;(this.marker.inner.material as THREE.MeshBasicMaterial).opacity = 0.78
      }
    } else {
      this.marker.group.visible = false
      const angle = this.time * 0.052
      if (mode === 'orbit') {
        const view = lobbyView(this.orbit - this.azimuth / step, this.mobile, 0, this.elevation)
        view.eye.setY(0).setLength(this.mobile ? -1.8 : -4.6).setY(2.65)
        eye = view.eye
        target = view.target
        viewX = view.x
        viewY = this.mobile ? 0.5 : 0.53
      } else if (mode === 'showcase') {
        const view = showcaseCameraView(this.mobile, this.time)
        eye = view.eye
        target = view.target
        viewX = view.x
        viewY = view.y
        zoom = view.zoom
      } else {
        eye = new THREE.Vector3(8.6 * Math.sin(angle), 3.4, 8.6 * Math.cos(angle))
        target = new THREE.Vector3(0, 3.8, 0)
        viewX = 0.5
        viewY = 0.46
        zoom = this.mobile ? 0.51 : 0.65
      }
      eye.y += 0.022 * Math.sin(this.time * 0.85)
    }

    const blend = previous && !snapCamera ? 1 - Math.exp(-speed * dt) : 1
    const camera = this.camera
    if (routeChanged && previous && !snapCamera) {
      this.flight = { path: flightPath(camera.position, eye, -1), elapsed: 0 }
    }
    if (this.flight) {
      this.flight.elapsed += dt
      const progress = THREE.MathUtils.smoothstep(this.flight.elapsed, 0, quiet ? 0.2 : 0.85)
      this.flight.path.getPoint(progress, camera.position)
      if (progress === 1) this.flight = undefined
    } else {
      if (snapCamera || mode === 'walk' || (mode === 'album' && pure)) camera.position.copy(eye)
      else camera.position.lerp(eye, blend)
    }

    const rotation = new THREE.Matrix4().lookAt(
      snapCamera || mode === 'walk' || (mode === 'album' && pure) ? camera.position : eye,
      target,
      camera.up,
    )
    const targetQuat = new THREE.Quaternion().setFromRotationMatrix(rotation)
    if (snapCamera || ((mode === 'walk' || (mode === 'album' && pure)) && !this.flight)) {
      camera.quaternion.copy(targetQuat)
    } else {
      camera.quaternion.slerp(targetQuat, blend)
    }

    this.center.lerp(new THREE.Vector2(viewX, viewY), blend)
    camera.zoom = THREE.MathUtils.lerp(camera.zoom, zoom, blend)
    const { width, height } = this.renderer.domElement
    camera.setViewOffset(width, height, width * (0.5 - this.center.x), height * (0.5 - this.center.y), width, height)
    this.previous = state

    const inPondNow = mode === 'walk'
      ? isInPondChamber(this.walkPose.x, this.walkPose.z)
      : mode === 'album' && itinerary[index]?.id === 'pond-fables'
    if (inPondNow !== this.reportedPond) {
      this.reportedPond = inPondNow
      state.reportPond(inPondNow)
    }

    if (index >= 0) return index
    if (mode === 'overview' || mode === 'showcase') return Math.max(this.focus, 0)
    if (mode === 'walk' && walkLookDir) {
      const nearest = findWalkFocus(this.walkPose.x, this.walkPose.z, walkLookDir.x, walkLookDir.z)
      this.facing = nearest
      return this.hover >= 0 ? this.hover : nearest
    }

    const direction = target.clone().sub(eye).setY(0).normalize()
    const projection = eye.dot(direction)
    const distance = Math.sqrt(Math.max(0, projection ** 2 + radius ** 2 - eye.x ** 2 - eye.z ** 2)) - projection
    const point = eye.clone().addScaledVector(direction, distance)
    this.facing = wrap(Math.atan2(point.x, -point.z) / step)
    return this.hover >= 0 ? this.hover : this.facing
  }

  private setCameraFov(nextFov: number) {
    if (Math.abs(nextFov - this.activeFov) < 0.01) return
    this.activeFov = nextFov
    this.camera.fov = nextFov
    this.camera.updateProjectionMatrix()
  }

  private syncPortalRoute(state: FrameState) {
    if (this.renderedMode === undefined) {
      this.renderedMode = state.mode
      this.renderedIndex = state.index
      this.targetMode = state.mode
      this.targetIndex = state.index
      return
    }
    if (state.mode === this.targetMode && state.index === this.targetIndex) return

    this.targetMode = state.mode
    this.targetIndex = state.index

    const wasAlbum = this.renderedMode === 'album' && this.renderedIndex >= 0
    const isAlbum = state.mode === 'album' && state.index >= 0

    // 主廊内部模式切换（walk/orbit/overview/showcase）不触发穿梭；若正从主廊准备进室却立刻折返主廊，取消穿梭并释放预加载
    if (!wasAlbum && !isAlbum) {
      if (this.portal.isActive) {
        this.portal.cancel()
        this.themeRooms.release()
      }
      this.renderedMode = state.mode
      this.renderedIndex = state.index
      return
    }

    // 正在穿梭中途又折返到当前仍在渲染的同一展室：直接平滑退回取消穿梭
    if (wasAlbum && isAlbum && this.renderedIndex === state.index) {
      this.portal.cancel()
      return
    }

    this.departEye.copy(this.camera.position)
    this.departQuat.copy(this.camera.quaternion)
    this.camera.getWorldDirection(this.departForward).normalize()
    this.departRight.crossVectors(this.departForward, this.camera.up).normalize()

    if (!wasAlbum && isAlbum) {
      const album = itinerary[state.index]
      this.departTarget.copy(station(state.index).position).setY(1.08)
      // 推镜离场期即同步后台预加载新展室，隐藏 .glb + 2K Lightmap 解码延迟
      if (this.assets) {
        const template = album.id === 'pond-fables' ? this.assets.pond : this.assets.standard
        const [front, back] = this.assets.covers[state.index]
        this.themeRooms.ensureRoom(
          album,
          template,
          front,
          back,
          this.mobile,
          this.renderer.capabilities.getMaxAnisotropy(),
        )
      }
      this.portal.start('enter', album.id, 1, state.quiet)
    } else if (wasAlbum && !isAlbum) {
      this.portal.start('exit', undefined, 1, state.quiet)
    } else {
      const album = itinerary[state.index]
      const sign = shortestSwitchSign(this.renderedIndex, state.index, itinerary.length)
      this.portal.start('switch', album.id, sign, state.quiet)
    }
  }

  private draw = (now: number) => {
    const state = this.read()
    try {
      const dt = this.last ? Math.min((now - this.last) / 1000, 0.1) : 1 / 60
      this.last = now
      if (!state.quiet) this.time += dt
      const { energy, bass } = state.quiet ? { energy: 0, bass: 0 } : state.getAudioTelemetry()

      this.syncPortalRoute(state)
      const portalFrame = this.portal.step(dt, this.themeRooms.isLoading)
      Object.assign(state.portalTelemetry, portalFrame.telemetry)

      if (portalFrame.active !== this.reportedPortalActive || portalFrame.uiHidden !== this.reportedPortalUiHidden) {
        this.reportedPortalActive = portalFrame.active
        this.reportedPortalUiHidden = portalFrame.uiHidden
        state.reportPortal(portalFrame.active, portalFrame.uiHidden)
      }

      // 峰值遮蔽瞬间执行空间置换（相邻切室此时卸旧载新；退回主廊此时释放展室显存）
      if (portalFrame.swapNow) {
        if (this.targetMode === 'album' && this.targetIndex >= 0 && this.assets) {
          const album = itinerary[this.targetIndex]
          const template = album.id === 'pond-fables' ? this.assets.pond : this.assets.standard
          const [front, back] = this.assets.covers[this.targetIndex]
          this.themeRooms.ensureRoom(
            album,
            template,
            front,
            back,
            this.mobile,
            this.renderer.capabilities.getMaxAnisotropy(),
          )
        } else {
          this.themeRooms.release()
        }
      }

      if (portalFrame.phase === 'arrive' || portalFrame.phase === 'idle') {
        this.renderedMode = this.targetMode ?? state.mode
        this.renderedIndex = this.targetIndex
      }

      const inDepartOrCruise = portalFrame.phase === 'depart' || portalFrame.phase === 'cruise'

      if (inDepartOrCruise) {
        // 离场加速推镜/抽离/侧掠：保持渲染旧场景，不修改 logical 姿态
        const push = portalFrame.cameraPush
        if (portalFrame.direction === 'enter') {
          const toStation = this.departTarget.clone().sub(this.departEye)
          const dist = toStation.length()
          const travel = Math.min(3.6, Math.max(0.4, dist - 0.55))
          if (dist > 0.001) toStation.divideScalar(dist)
          this.camera.position.copy(this.departEye).addScaledVector(toStation, travel * push)
          const lookMat = new THREE.Matrix4().lookAt(this.camera.position, this.departTarget, this.camera.up)
          const aimQuat = new THREE.Quaternion().setFromRotationMatrix(lookMat)
          this.camera.quaternion.copy(this.departQuat).slerp(aimQuat, Math.min(1, push * 1.45))
        } else if (portalFrame.direction === 'exit') {
          this.camera.position
            .copy(this.departEye)
            .addScaledVector(this.departForward, -2.5 * push)
          this.camera.position.y += 0.34 * push
          this.camera.quaternion.copy(this.departQuat)
        } else {
          this.camera.position
            .copy(this.departEye)
            .addScaledVector(this.departRight, portalFrame.sideSign * 2.8 * push)
            .addScaledVector(this.departForward, 0.9 * push)
          this.camera.quaternion.copy(this.departQuat)
        }
        this.setCameraFov(verticalFov + portalFrame.fovBoost)

        if (this.renderedMode === 'album' && this.renderedIndex >= 0) {
          const renderedAlbum = itinerary[this.renderedIndex]
          this.themeRooms.update(
            dt,
            this.time,
            state.reissue,
            state.playingId === renderedAlbum.id,
            energy,
            bass,
            state.quiet,
          )
          this.renderer.render(this.themeRooms.scene, this.camera)
        } else {
          const focusIdx = Math.max(this.focus, 0)
          this.atmosphere.update(itinerary[focusIdx], dt, this.time, energy, bass, state.quiet)
          this.plinths.forEach((plinth, i) => {
            plinth.update(dt, this.time, false, i === this.hover, false, false, energy, bass, state.quiet)
          })
          this.renderer.render(this.scene, this.camera)
        }
      } else if (state.mode === 'album' && state.index >= 0 && this.assets) {
        const album = itinerary[state.index]
        const template = album.id === 'pond-fables' ? this.assets.pond : this.assets.standard
        const [front, back] = this.assets.covers[state.index]
        this.themeRooms.ensureRoom(
          album,
          template,
          front,
          back,
          this.mobile,
          this.renderer.capabilities.getMaxAnisotropy(),
        )
        const roomLoading = this.themeRooms.isLoading
        if (roomLoading !== this.reportedRoomLoading) {
          this.reportedRoomLoading = roomLoading
          state.reportRoomLoading(roomLoading)
        }
        this.move(state, dt)
        const restorePos = portalFrame.phase === 'arrive' && portalFrame.cameraPull > 0
          ? this.camera.position.clone()
          : undefined
        if (restorePos) {
          const pull = portalFrame.cameraPull
          const fwd = new THREE.Vector3()
          this.camera.getWorldDirection(fwd).normalize()
          const right = new THREE.Vector3().crossVectors(fwd, this.camera.up).normalize()
          if (portalFrame.direction === 'switch') {
            this.camera.position
              .addScaledVector(right, -portalFrame.sideSign * 2.3 * pull)
              .addScaledVector(fwd, -1.1 * pull)
          } else {
            this.camera.position.addScaledVector(fwd, -2.1 * pull)
            this.camera.position.y += 0.16 * pull
          }
          this.setCameraFov(verticalFov + portalFrame.fovBoost)
        } else {
          this.setCameraFov(verticalFov)
        }
        this.themeRooms.update(
          dt,
          this.time,
          state.reissue,
          state.playingId === album.id,
          energy,
          bass,
          state.quiet,
        )
        try {
          this.renderer.render(this.themeRooms.scene, this.camera)
        } finally {
          if (restorePos) this.camera.position.copy(restorePos)
        }
      } else {
        this.themeRooms.release()
        if (this.reportedRoomLoading) {
          this.reportedRoomLoading = false
          state.reportRoomLoading(false)
        }
        const focus = this.move(state, dt)
        const restorePos = portalFrame.phase === 'arrive' && portalFrame.cameraPull > 0
          ? this.camera.position.clone()
          : undefined
        if (restorePos) {
          const pull = portalFrame.cameraPull
          const fwd = new THREE.Vector3()
          this.camera.getWorldDirection(fwd).normalize()
          this.camera.position.addScaledVector(fwd, 2.0 * pull)
          this.setCameraFov(verticalFov + portalFrame.fovBoost)
        } else {
          this.setCameraFov(verticalFov)
        }
        if (this.focus !== focus || this.reportedHover !== this.hover) {
          this.focus = focus
          this.reportedHover = this.hover
          const lamp = this.spotlight
          const { position, yaw } = station(focus)
          lamp.target.position.copy(position).setY(1)
          lamp.position.set(-1.55, 4.6, 1.55).applyAxisAngle(this.camera.up, yaw).add(position)
          lamp.color.set(0xfff0d5)
          lamp.intensity = 0
          this.renderer.domElement.style.cursor = this.hover >= 0 ? 'pointer' : 'grab'
          state.report(itinerary[focus], this.hover >= 0)
        }
        const intensity = state.mode === 'overview' || state.mode === 'showcase' ? 0 : this.hover >= 0 ? 32 : 22
        this.spotlight.intensity = damp(this.spotlight.intensity, intensity, 7, dt)
        this.atmosphere.update(itinerary[focus], dt, this.time, energy, bass, state.quiet)
        this.plinths.forEach((plinth, i) => {
          const isHover = i === this.hover
          plinth.update(dt, this.time, false, isHover, false, false, energy, bass, state.quiet)
        })
        try {
          this.renderer.render(this.scene, this.camera)
        } finally {
          if (restorePos) this.camera.position.copy(restorePos)
        }
      }

      this.onRendered?.()
      this.onRendered = undefined
      this.frame = requestAnimationFrame(this.draw)
    } catch (error) {
      console.error(error)
      state.fail()
    }
  }

  dispose() {
    this.events.abort()
    cancelAnimationFrame(this.frame)
    this.themeRooms.dispose()
    this.plinths.forEach(plinth => plinth.dispose())
    this.atmosphere?.dispose()
    this.architecture?.dispose()
    this.spotlight.dispose()
    const resources = new Set<THREE.BufferGeometry | THREE.Material | THREE.Texture>()
    this.scene.traverse(node => {
      if (!(node instanceof THREE.Mesh || node instanceof THREE.Points || node instanceof THREE.Line || node instanceof THREE.Sprite)) return
      resources.add(node.geometry)
      for (const material of [node.material].flat()) {
        resources.add(material)
        for (const value of Object.values(material)) if (value instanceof THREE.Texture) resources.add(value)
        if (material instanceof THREE.ShaderMaterial) {
          for (const uniform of Object.values(material.uniforms))
            if (uniform.value instanceof THREE.Texture) resources.add(uniform.value)
        }
      }
    })
    resources.forEach(resource => resource.dispose())
    this.environment?.dispose()
    this.renderer?.dispose()
  }
}
