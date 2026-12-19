import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import type { AlbumEntry } from '../types/exhibition'
import type { AudioTelemetry } from '../context/audioTelemetry'
import { albumView, itinerary, lobbyView, radius, station, step, verticalFov } from './galleryLayout'
import { GalleryArchitecture } from './GalleryArchitecture'
import { Atmosphere3D } from './Atmosphere3D'
import { AlbumPlinth3D } from './AlbumPlinth3D'

export interface FrameState {
  mode: 'lobby' | 'album' | 'atrium'
  index: number
  quiet: boolean
  pure: boolean
  reissue: boolean
  revision: number
  playingId?: string
  getAudioTelemetry(): AudioTelemetry
  enter(album: AlbumEntry): void
  activate(): void
  report(album: AlbumEntry, hovered: boolean): void
  fail(): void
}

const { damp, clamp } = THREE.MathUtils
const wrap = (index: number) => THREE.MathUtils.euclideanModulo(Math.round(index), itinerary.length)

export class MuseumEngine {
  private scene = new THREE.Scene()
  private camera = new THREE.PerspectiveCamera(verticalFov, 1, 0.04, 120)
  private renderer!: THREE.WebGLRenderer
  private environment?: THREE.WebGLRenderTarget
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
  private flight?: { from: THREE.Vector3, elapsed: number }
  private spotlight = new THREE.SpotLight(0xffefcf, 0, 6, 0.53, 0.8)

  start(canvas: HTMLCanvasElement, context: WebGL2RenderingContext, read: () => FrameState) {
    this.read = read
    const renderer = this.renderer = new THREE.WebGLRenderer({ canvas, context, antialias: true })
    renderer.toneMapping = THREE.ACESFilmicToneMapping
    renderer.toneMappingExposure = 1.05
    renderer.outputColorSpace = THREE.SRGBColorSpace
    const generator = new THREE.PMREMGenerator(renderer)
    const room = new RoomEnvironment()
    try {
      this.environment = generator.fromScene(room, 0.04)
      this.scene.environment = this.environment.texture
    } finally {
      room.dispose()
      generator.dispose()
    }
    this.architecture = new GalleryArchitecture(this.scene)
    this.atmosphere = new Atmosphere3D(this.scene, this.architecture)
    this.scene.add(this.spotlight, this.spotlight.target)
    for (const [i, album] of itinerary.entries()) {
      const plinth = new AlbumPlinth3D(album, renderer.capabilities.getMaxAnisotropy())
      const { position, yaw } = station(i)
      plinth.group.position.copy(position)
      plinth.group.rotation.y = yaw
      this.scene.add(plinth.group)
      this.plinths.push(plinth)
    }
    const { signal } = this.events
    const resize = () => {
      const width = canvas.clientWidth || 1
      const height = canvas.clientHeight || 1
      this.mobile = width < 768
      renderer.setPixelRatio(Math.min(devicePixelRatio, this.mobile ? 1.5 : 2))
      renderer.setSize(width, height, false)
      this.camera.aspect = width / height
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

  private pick(event: MouseEvent) {
    const rect = this.renderer.domElement.getBoundingClientRect()
    const point = new THREE.Vector2(2 * (event.clientX - rect.left) / rect.width - 1,
      1 - 2 * (event.clientY - rect.top) / rect.height)
    this.raycaster.setFromCamera(point, this.camera)
    const { index } = this.read()
    const groups = index >= 0 ? [this.plinths[index].group] : this.plinths.map(p => p.group)
    const hit = this.raycaster.intersectObjects(groups, true)[0]
    let node: THREE.Object3D | null = hit?.object
    while (node && !node.userData.albumId) {
      if (node.userData.turntable && index >= 0) return index
      node = node.parent
    }
    if (index >= 0) return -1
    return itinerary.findIndex(a => a.id === node?.userData.albumId)
  }

  private bindInput(canvas: HTMLCanvasElement) {
    const { signal } = this.events
    let drag: { id: number, x: number, y: number, moved: boolean, start: number } | undefined
    let wheel = 0
    let lastWheel = 0
    let deckTap = false
    canvas.addEventListener('wheel', event => {
      if (this.read().mode !== 'lobby' || event.ctrlKey) return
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
      if (drag && event.pointerType === 'touch' && this.read().mode === 'lobby') {
        drag = undefined
        this.read().enter(itinerary[this.focus >= 0 ? this.focus : wrap(this.orbit)])
        return
      }
      if (event.button !== 0 || drag || this.read().mode === 'atrium') return
      canvas.setPointerCapture(event.pointerId)
      drag = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: false, start: this.destination }
    }, { signal })
    canvas.addEventListener('pointermove', event => {
      const { mode } = this.read()
      if (!drag) {
        this.hover = mode === 'lobby' && event.pointerType === 'mouse' ? this.pick(event) : -1
        if (mode === 'album') canvas.style.cursor = this.pick(event) >= 0 ? 'pointer' : 'grab'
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
        this.yaw -= dx * 0.009
        this.pitch = clamp(this.pitch + dy * 0.006, -0.42, 1.04)
      } else if (mode === 'lobby') {
        if (event.pointerType === 'touch') this.destination -= dx / (canvas.clientWidth * 0.55)
        else this.yaw += dx * 0.004
        this.pitch = clamp(this.pitch + dy * 0.018, -3, 6)
      }
    }, { signal })
    canvas.addEventListener('pointerup', event => {
      if (drag?.id !== event.pointerId) return
      const gesture = drag
      drag = undefined
      deckTap = this.read().mode === 'album' && !gesture.moved && this.pick(event) >= 0
      if (this.read().mode !== 'lobby') return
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
        this.destination = Math.round(this.destination)
      }
    }, { signal })
    canvas.addEventListener('pointerleave', () => { this.hover = -1 }, { signal })
    canvas.addEventListener('click', event => {
      if (deckTap && event.detail === 1) this.read().activate()
      deckTap = false
    }, { signal })
    canvas.addEventListener('dblclick', event => {
      if (this.read().mode !== 'album' || this.pick(event) < 0) this.resetView()
    }, { signal })
  }

  private resetView() {
    this.azimuth = Math.atan2(Math.sin(this.azimuth), Math.cos(this.azimuth))
    this.yaw = this.pitch = 0
  }

  private move(state: FrameState, dt: number) {
    const { mode, index, quiet } = state
    const previous = this.previous
    const routeChanged = previous?.mode !== mode || previous.index !== index
    if (routeChanged && previous) this.flight = { from: this.camera.position.clone(), elapsed: 0 }
    if (routeChanged) {
      this.yaw = this.pitch = this.azimuth = this.elevation = 0
      this.hover = -1
      if (index >= 0) this.orbit = this.destination = index
    } else if (previous?.revision !== state.revision) this.resetView()
    const speed = quiet ? 80 : 6
    this.orbit = damp(this.orbit, this.destination, speed, dt)
    this.azimuth = damp(this.azimuth, this.yaw, quiet ? 80 : 14, dt)
    this.elevation = damp(this.elevation, this.pitch, quiet ? 80 : 14, dt)
    const angle = this.time * 0.052
    const view = mode === 'album'
      ? albumView(index, this.camera.aspect, this.mobile, state.pure, this.azimuth, 0.28 + this.elevation)
      : mode === 'lobby'
        ? lobbyView(this.orbit, this.mobile, this.azimuth, this.elevation)
        : { eye: new THREE.Vector3(10 * Math.sin(angle), 3.4, 10 * Math.cos(angle)),
            target: new THREE.Vector3(0, 3.8, 0), x: 0.5, y: 0.46, zoom: this.mobile ? 0.51 : 0.65 }
    view.eye.y += 0.022 * Math.sin(this.time * 0.85)
    const blend = previous ? 1 - Math.exp(-speed * dt) : 1
    const camera = this.camera
    if (this.flight && !quiet) {
      // 以当前实际机位起飞，快速连点时也能接续上一次转场。
      this.flight.elapsed += dt
      const progress = THREE.MathUtils.smoothstep(this.flight.elapsed, 0, 0.88)
      camera.position.lerpVectors(this.flight.from, view.eye, progress)
      camera.position.y += Math.sin(progress * Math.PI) * 0.85
      if (progress === 1) this.flight = undefined
    } else {
      this.flight = undefined
      if (mode === 'album') camera.position.copy(view.eye)
      else camera.position.lerp(view.eye, blend)
    }
    const rotation = new THREE.Matrix4().lookAt(view.eye, view.target, camera.up)
    camera.quaternion.slerp(new THREE.Quaternion().setFromRotationMatrix(rotation),
      mode === 'album' && !this.flight ? 1 : blend)
    this.center.lerp(new THREE.Vector2(view.x, view.y), blend)
    const zoom = 'zoom' in view && typeof view.zoom === 'number' ? view.zoom : 1
    camera.zoom = THREE.MathUtils.lerp(camera.zoom, zoom, blend)
    const { width, height } = this.renderer.domElement
    camera.setViewOffset(width, height, width * (0.5 - this.center.x), height * (0.5 - this.center.y), width, height)
    this.previous = state
    if (index >= 0) return index
    if (mode === 'atrium') return Math.max(this.focus, 0)
    // 视线与展台所在圆相交，拖动环视时也按实际视野切换季节。
    const eye = view.eye
    const direction = view.target.clone().sub(eye).setY(0).normalize()
    const projection = eye.dot(direction)
    const distance = Math.sqrt(projection ** 2 + radius ** 2 - eye.x ** 2 - eye.z ** 2) - projection
    const point = eye.addScaledVector(direction, distance)
    this.facing = wrap(Math.atan2(point.x, -point.z) / step)
    return this.hover >= 0 ? this.hover : this.facing
  }

  private draw = (now: number) => {
    const state = this.read()
    try {
      const dt = this.last ? Math.min((now - this.last) / 1000, 0.1) : 1 / 60
      this.last = now
      if (!state.quiet) this.time += dt
      const focus = this.move(state, dt)
      if (this.focus !== focus || this.reportedHover !== this.hover) {
        this.focus = focus
        this.reportedHover = this.hover
        const lamp = this.spotlight
        const { position, yaw } = station(focus)
        lamp.target.position.copy(position).setY(1)
        lamp.position.set(-0.38, 5, 0.42).applyAxisAngle(this.camera.up, yaw).add(position)
        lamp.color.set(itinerary[focus].coverArt.palette[2])
        lamp.intensity = 0
        this.renderer.domElement.style.cursor = this.hover >= 0 ? 'pointer' : 'grab'
        state.report(itinerary[focus], this.hover >= 0)
      }
      // 只为当前展品计算实时聚光，其余展台保留局部光束与受光面。
      const intensity = state.mode === 'atrium' ? 0 : this.hover >= 0 ? 12 : 5
      this.spotlight.intensity = damp(this.spotlight.intensity, intensity, 7, dt)
      const { energy, bass } = state.quiet ? { energy: 0, bass: 0 } : state.getAudioTelemetry()
      this.atmosphere.update(itinerary[focus], dt, this.time, energy, bass, state.quiet)
      this.plinths.forEach((plinth, i) => {
        const selected = i === state.index
        const nearPond = itinerary[i].id === 'pond-fables' && focus === i && state.mode === 'lobby'
        plinth.update(dt, this.time, selected, this.hover === i || nearPond, selected && state.reissue,
          selected && state.playingId === itinerary[i].id, energy, bass, state.quiet)
      })
      this.renderer.render(this.scene, this.camera)
      this.frame = requestAnimationFrame(this.draw)
    } catch (error) {
      console.error(error)
      state.fail()
    }
  }

  dispose() {
    this.events.abort()
    cancelAnimationFrame(this.frame)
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
