import * as THREE from 'three'

export type PortalDirection = 'enter' | 'exit' | 'switch'
export type PortalPhase = 'idle' | 'depart' | 'cruise' | 'arrive'

export interface PortalTelemetry {
  active: boolean
  phase: PortalPhase
  direction: PortalDirection
  sideSign: number
  warp: number
  veil: number
  titleAlpha: number
  titleScale: number
  titleBlur: number
  waiting: boolean
  quietFade: boolean
  targetAlbumId?: string
}

export interface PortalStepResult {
  active: boolean
  uiHidden: boolean
  phase: PortalPhase
  direction: PortalDirection
  sideSign: number
  swapNow: boolean
  cameraPush: number
  cameraPull: number
  fovBoost: number
  telemetry: PortalTelemetry
}

interface TimingPreset {
  depart: number
  minCruise: number
  arrive: number
  fovDepart: number
  fovArrive: number
}

const TIMINGS: Record<PortalDirection, TimingPreset> = {
  // 主廊 → 展室：总长 ~1.35s 慢节奏沉浸推镜穿越
  enter: { depart: 0.48, minCruise: 0.14, arrive: 0.73, fovDepart: 26, fovArrive: 22 },
  // 展室 → 主廊：总长 ~0.95s 轻快抽离回廊
  exit: { depart: 0.34, minCruise: 0.10, arrive: 0.51, fovDepart: 14, fovArrive: 12 },
  // 展室 ↔ 展室：总长 ~0.95s 横向流光侧掠
  switch: { depart: 0.34, minCruise: 0.12, arrive: 0.49, fovDepart: 18, fovArrive: 15 },
}

const QUIET_DURATION = 0.25
const MAX_CRUISE_WAIT = 12.0

const { clamp, lerp, smoothstep } = THREE.MathUtils

export function createIdlePortalTelemetry(): PortalTelemetry {
  return {
    active: false,
    phase: 'idle',
    direction: 'enter',
    sideSign: 1,
    warp: 0,
    veil: 0,
    titleAlpha: 0,
    titleScale: 1,
    titleBlur: 0,
    waiting: false,
    quietFade: false,
    targetAlbumId: undefined,
  }
}

/** 计算环形 12 展室之间的最短切换方向（+1 顺向下一展厅，-1 逆向上一展厅） */
export function shortestSwitchSign(fromIndex: number, toIndex: number, total: number): number {
  if (total <= 1 || fromIndex === toIndex) return 1
  const forward = ((toIndex - fromIndex) % total + total) % total
  return forward <= total / 2 ? 1 : -1
}

/**
 * 三段式 3D 空间穿梭状态机（depart 推镜离场 → cruise 峰值置换/弱网巡航 → arrive 宽视野回正落定）。
 * 纯状态与曲线计算，不依赖 DOM 或 WebGL，可直接做单元测试。
 */
export class PortalTransitionController {
  private phase: PortalPhase = 'idle'
  private direction: PortalDirection = 'enter'
  private sideSign = 1
  private targetAlbumId?: string
  private elapsed = 0
  private quietMode = false
  private swapped = false

  get isActive(): boolean {
    return this.phase !== 'idle'
  }

  get currentPhase(): PortalPhase {
    return this.phase
  }

  start(direction: PortalDirection, targetAlbumId: string | undefined, sideSign: number, quiet: boolean) {
    this.direction = direction
    this.targetAlbumId = targetAlbumId
    this.sideSign = sideSign >= 0 ? 1 : -1
    this.quietMode = quiet
    this.elapsed = 0
    this.swapped = false
    this.phase = quiet ? 'arrive' : 'depart'
  }

  cancel() {
    this.phase = 'idle'
    this.elapsed = 0
    this.swapped = false
    this.quietMode = false
    this.targetAlbumId = undefined
  }

  step(dt: number, targetLoading: boolean): PortalStepResult {
    const safeDt = Math.max(0, Math.min(dt, 0.1))

    if (this.phase === 'idle') {
      return {
        active: false,
        uiHidden: false,
        phase: 'idle',
        direction: this.direction,
        sideSign: this.sideSign,
        swapNow: false,
        cameraPush: 0,
        cameraPull: 0,
        fovBoost: 0,
        telemetry: createIdlePortalTelemetry(),
      }
    }

    // 静谧模式：跳过 3D 推镜与 FOV 变动，瞬切场景后走 0.25s 极轻柔和淡出
    if (this.quietMode) {
      const swapNow = !this.swapped
      this.swapped = true
      if (targetLoading && this.elapsed < MAX_CRUISE_WAIT) {
        this.elapsed += safeDt
        return {
          active: true,
          uiHidden: false,
          phase: 'cruise',
          direction: this.direction,
          sideSign: this.sideSign,
          swapNow,
          cameraPush: 0,
          cameraPull: 0,
          fovBoost: 0,
          telemetry: {
            active: true,
            phase: 'cruise',
            direction: this.direction,
            sideSign: this.sideSign,
            warp: 0,
            veil: 0.72,
            titleAlpha: 0.9,
            titleScale: 1,
            titleBlur: 0,
            waiting: this.elapsed > 0.3,
            quietFade: true,
            targetAlbumId: this.targetAlbumId,
          },
        }
      }
      this.elapsed += safeDt
      const u = clamp(this.elapsed / QUIET_DURATION, 0, 1)
      if (u >= 1) {
        this.phase = 'idle'
        return this.step(0, false)
      }
      const veil = (1 - smoothstep(u, 0, 1)) * 0.72
      return {
        active: true,
        uiHidden: false,
        phase: 'arrive',
        direction: this.direction,
        sideSign: this.sideSign,
        swapNow,
        cameraPush: 0,
        cameraPull: 0,
        fovBoost: 0,
        telemetry: {
          active: true,
          phase: 'arrive',
          direction: this.direction,
          sideSign: this.sideSign,
          warp: 0,
          veil,
          titleAlpha: 1 - smoothstep(u, 0, 0.85),
          titleScale: 1,
          titleBlur: 0,
          waiting: false,
          quietFade: true,
          targetAlbumId: this.targetAlbumId,
        },
      }
    }

    const timing = TIMINGS[this.direction]
    let swapNow = false
    this.elapsed += safeDt

    if (this.phase === 'depart') {
      if (this.elapsed >= timing.depart) {
        this.elapsed = Math.max(0, this.elapsed - timing.depart)
        this.phase = 'cruise'
        swapNow = !this.swapped
        this.swapped = true
      } else {
        const u = clamp(this.elapsed / timing.depart, 0, 1)
        const push = u * u * u
        const fovBoost = timing.fovDepart * (u * u)
        const warp = smoothstep(u, 0.05, 0.92)
        const veil = smoothstep(u, 0.56, 1.0)
        const titleAlpha = smoothstep(u, 0.30, 0.92)
        const titleScale = lerp(0.91, 0.99, u)
        const titleBlur = lerp(7, 0.4, smoothstep(u, 0.30, 0.95))
        return {
          active: true,
          uiHidden: true,
          phase: 'depart',
          direction: this.direction,
          sideSign: this.sideSign,
          swapNow: false,
          cameraPush: push,
          cameraPull: 0,
          fovBoost,
          telemetry: {
            active: true,
            phase: 'depart',
            direction: this.direction,
            sideSign: this.sideSign,
            warp,
            veil,
            titleAlpha,
            titleScale,
            titleBlur,
            waiting: false,
            quietFade: false,
            targetAlbumId: this.targetAlbumId,
          },
        }
      }
    }

    if (this.phase === 'cruise') {
      const ready = !targetLoading || this.elapsed >= MAX_CRUISE_WAIT
      if (this.elapsed >= timing.minCruise && ready) {
        this.elapsed = 0
        this.phase = 'arrive'
      } else {
        const waiting = targetLoading && this.elapsed > timing.minCruise + 0.18
        return {
          active: true,
          uiHidden: true,
          phase: 'cruise',
          direction: this.direction,
          sideSign: this.sideSign,
          swapNow,
          cameraPush: 1,
          cameraPull: 0,
          fovBoost: timing.fovDepart,
          telemetry: {
            active: true,
            phase: 'cruise',
            direction: this.direction,
            sideSign: this.sideSign,
            warp: 1,
            veil: 1,
            titleAlpha: 1,
            titleScale: 1 + Math.min(this.elapsed, 0.5) * 0.025,
            titleBlur: 0,
            waiting,
            quietFade: false,
            targetAlbumId: this.targetAlbumId,
          },
        }
      }
    }

    // arrive 阶段：新世界由宽视野四次方减速回正落定
    const u = clamp(this.elapsed / timing.arrive, 0, 1)
    if (u >= 1) {
      this.phase = 'idle'
      return {
        active: false,
        uiHidden: false,
        phase: 'idle',
        direction: this.direction,
        sideSign: this.sideSign,
        swapNow: false,
        cameraPush: 0,
        cameraPull: 0,
        fovBoost: 0,
        telemetry: createIdlePortalTelemetry(),
      }
    }
    const ease = 1 - Math.pow(1 - u, 4)
    const pull = 1 - ease
    const fovBoost = timing.fovArrive * pull
    const veil = 1 - smoothstep(u, 0.0, 0.44)
    const warp = 1 - smoothstep(u, 0.08, 0.86)
    const titleAlpha = 1 - smoothstep(u, 0.06, 0.52)
    const titleScale = lerp(1.01, 1.07, u)
    const titleBlur = lerp(0, 5, smoothstep(u, 0.14, 0.56))
    const uiHidden = u < 0.44

    return {
      active: true,
      uiHidden,
      phase: 'arrive',
      direction: this.direction,
      sideSign: this.sideSign,
      swapNow,
      cameraPush: 0,
      cameraPull: pull,
      fovBoost,
      telemetry: {
        active: true,
        phase: 'arrive',
        direction: this.direction,
        sideSign: this.sideSign,
        warp,
        veil,
        titleAlpha,
        titleScale,
        titleBlur,
        waiting: false,
        quietFade: false,
        targetAlbumId: this.targetAlbumId,
      },
    }
  }
}
