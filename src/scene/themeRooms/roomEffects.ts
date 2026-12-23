import * as THREE from 'three'
import type { CinematicWeatherId, RoomParticleKind, ThemeRoomSpec } from './roomSpecs'

type SpriteKey = RoomParticleKind | 'petal-hq' | 'maple-hq' | 'ginkgo-hq' | 'bamboo-hq' | 'snow-hq' | 'mote-hq'

const spriteCache = new Map<SpriteKey, THREE.CanvasTexture>()

export function isSharedRoomSprite(texture: THREE.Texture): boolean {
  for (const cached of spriteCache.values()) {
    if (cached === texture) return true
  }
  return false
}

function getSprite(key: SpriteKey): THREE.CanvasTexture {
  const existing = spriteCache.get(key)
  if (existing) return existing
  const size = 128
  const canvas = document.createElement('canvas')
  canvas.width = size
  canvas.height = size
  const ctx = canvas.getContext('2d')!
  ctx.clearRect(0, 0, size, size)
  ctx.translate(size / 2, size / 2)

  if (key === 'petal-hq') {
    // 物理写实樱花瓣：微凹尖缺口 + 粉白过渡 + 细腻放射花脉
    const grad = ctx.createRadialGradient(0, 12, 4, 0, -4, 52)
    grad.addColorStop(0, 'rgba(255,235,240,0.98)')
    grad.addColorStop(0.55, 'rgba(255,212,224,0.94)')
    grad.addColorStop(1, 'rgba(255,248,249,0.88)')
    ctx.fillStyle = grad
    ctx.beginPath()
    ctx.moveTo(0, -42)
    ctx.bezierCurveTo(10, -52, 34, -34, 30, 2)
    ctx.bezierCurveTo(26, 28, 10, 44, 0, 48)
    ctx.bezierCurveTo(-10, 44, -26, 28, -30, 2)
    ctx.bezierCurveTo(-34, -34, -10, -52, 0, -42)
    ctx.closePath()
    ctx.fill()
    ctx.strokeStyle = 'rgba(255,255,255,0.28)'
    ctx.lineWidth = 1.4
    for (const dx of [-10, 0, 10]) {
      ctx.beginPath()
      ctx.moveTo(0, 40)
      ctx.quadraticCurveTo(dx * 0.7, 4, dx, -30)
      ctx.stroke()
    }
  } else if (key === 'maple-hq') {
    // 精细五裂掌状红枫叶：叶缘锯齿轮廓 + 中心到尖端自然色阶 + 主脉
    const grad = ctx.createRadialGradient(0, 10, 4, 0, 0, 56)
    grad.addColorStop(0, 'rgba(255,246,230,1)')
    grad.addColorStop(0.45, 'rgba(235,212,194,0.96)')
    grad.addColorStop(1, 'rgba(182,155,142,0.92)')
    ctx.fillStyle = grad
    ctx.beginPath()
    const pts: [number, number][] = [
      [0, -56], [8, -28], [20, -34], [14, -16],
      [46, -24], [26, -4], [54, 8], [22, 16],
      [32, 36], [10, 24], [4, 42], [2, 56],
      [-2, 56], [-4, 42], [-10, 24], [-32, 36],
      [-22, 16], [-54, 8], [-26, -4], [-46, -24],
      [-14, -16], [-20, -34], [-8, -28],
    ]
    ctx.moveTo(pts[0][0], pts[0][1])
    for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1])
    ctx.closePath()
    ctx.fill()
    ctx.strokeStyle = 'rgba(120,70,50,0.34)'
    ctx.lineWidth = 1.5
    const veins: [number, number][] = [[0, -48], [38, -16], [42, 6], [-38, -16], [-42, 6]]
    for (const [vx, vy] of veins) {
      ctx.beginPath()
      ctx.moveTo(0, 24)
      ctx.lineTo(vx, vy)
      ctx.stroke()
    }
  } else if (key === 'ginkgo-hq') {
    // 真实自然北京宽扇银杏叶：斜展平缓波浪扇缘（无心形深 V 沟）+ 明确拉长纤细叶柄 + 细腻放射脉络
    const grad = ctx.createRadialGradient(0, 22, 4, 0, -14, 58)
    grad.addColorStop(0, 'rgba(208,154,34,0.98)')
    grad.addColorStop(0.55, 'rgba(246,210,84,0.98)')
    grad.addColorStop(1, 'rgba(255,238,148,0.94)')
    ctx.fillStyle = grad
    ctx.beginPath()
    ctx.moveTo(0, 18)
    ctx.lineTo(-54, -18)
    ctx.bezierCurveTo(-48, -36, -24, -46, -4, -44)
    ctx.lineTo(0, -40)
    ctx.lineTo(4, -44)
    ctx.bezierCurveTo(24, -46, 48, -36, 54, -18)
    ctx.closePath()
    ctx.fill()
    // 明确拉长纤细银杏叶柄（彻底区分于心形轮廓）
    ctx.strokeStyle = 'rgba(148,104,22,0.92)'
    ctx.lineWidth = 3.0
    ctx.lineCap = 'round'
    ctx.beginPath()
    ctx.moveTo(0, 16)
    ctx.quadraticCurveTo(3, 38, 1, 58)
    ctx.stroke()
    ctx.strokeStyle = 'rgba(172,122,28,0.34)'
    ctx.lineWidth = 1.15
    for (const dx of [-42, -28, -15, -5, 5, 15, 28, 42]) {
      ctx.beginPath()
      ctx.moveTo(0, 14)
      ctx.lineTo(dx, -38 + Math.abs(dx) * 0.24)
      ctx.stroke()
    }
  } else if (key === 'bamboo-hq') {
    // 细长披针形翡翠竹叶 + 中央高光叶脉
    const grad = ctx.createLinearGradient(0, -56, 0, 56)
    grad.addColorStop(0, 'rgba(220,248,220,0.94)')
    grad.addColorStop(0.5, 'rgba(255,255,255,0.98)')
    grad.addColorStop(1, 'rgba(180,224,185,0.9)')
    ctx.fillStyle = grad
    ctx.beginPath()
    ctx.moveTo(0, -56)
    ctx.quadraticCurveTo(17, -6, 0, 56)
    ctx.quadraticCurveTo(-17, -6, 0, -56)
    ctx.closePath()
    ctx.fill()
    ctx.strokeStyle = 'rgba(255,255,255,0.45)'
    ctx.lineWidth = 1.2
    ctx.beginPath()
    ctx.moveTo(0, -50)
    ctx.lineTo(0, 50)
    ctx.stroke()
  } else if (key === 'snow-hq') {
    // 电影柔焦散景雪花（实心柔和内核 + 自然光学羽化，避免硬塑料球）
    const grad = ctx.createRadialGradient(0, 0, 1, 0, 0, 52)
    grad.addColorStop(0, 'rgba(255,255,255,0.98)')
    grad.addColorStop(0.32, 'rgba(246,251,255,0.78)')
    grad.addColorStop(0.66, 'rgba(230,242,255,0.22)')
    grad.addColorStop(1, 'rgba(220,238,255,0)')
    ctx.fillStyle = grad
    ctx.beginPath()
    ctx.arc(0, 0, 52, 0, Math.PI * 2)
    ctx.fill()
  } else if (key === 'mote-hq') {
    // 天窗空气浮尘微粒（微弱柔和光学散景圆）
    const grad = ctx.createRadialGradient(0, 0, 0, 0, 0, 50)
    grad.addColorStop(0, 'rgba(255,255,255,0.92)')
    grad.addColorStop(0.35, 'rgba(255,252,244,0.42)')
    grad.addColorStop(0.75, 'rgba(255,250,240,0.08)')
    grad.addColorStop(1, 'rgba(255,250,240,0)')
    ctx.fillStyle = grad
    ctx.beginPath()
    ctx.arc(0, 0, 50, 0, Math.PI * 2)
    ctx.fill()
  } else if (key === 'cherry') {
    ctx.fillStyle = '#ffffff'
    ctx.beginPath()
    ctx.moveTo(0, -44)
    ctx.bezierCurveTo(30, -34, 34, 16, 0, 44)
    ctx.bezierCurveTo(-34, 16, -30, -34, 0, -44)
    ctx.fill()
    ctx.globalCompositeOperation = 'destination-out'
    ctx.beginPath()
    ctx.arc(0, -44, 10, 0, Math.PI * 2)
    ctx.fill()
  } else if (key === 'maple') {
    ctx.fillStyle = '#ffffff'
    ctx.beginPath()
    const pts: [number, number][] = [
      [0, -52], [11, -22], [38, -32], [24, -6], [50, 8],
      [20, 18], [26, 40], [4, 28], [0, 50], [-4, 28],
      [-26, 40], [-20, 18], [-50, 8], [-24, -6], [-38, -32], [-11, -22],
    ]
    ctx.moveTo(pts[0][0], pts[0][1])
    for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1])
    ctx.closePath()
    ctx.fill()
  } else if (key === 'snow') {
    const grad = ctx.createRadialGradient(0, 0, 2, 0, 0, 52)
    grad.addColorStop(0, 'rgba(255,255,255,1)')
    grad.addColorStop(0.45, 'rgba(255,255,255,0.85)')
    grad.addColorStop(1, 'rgba(255,255,255,0)')
    ctx.fillStyle = grad
    ctx.beginPath()
    ctx.arc(0, 0, 52, 0, Math.PI * 2)
    ctx.fill()
  } else if (key === 'fish') {
    ctx.fillStyle = '#ffffff'
    ctx.beginPath()
    ctx.moveTo(46, 0)
    ctx.quadraticCurveTo(10, -22, -24, 0)
    ctx.lineTo(-46, -16)
    ctx.lineTo(-36, 0)
    ctx.lineTo(-46, 16)
    ctx.lineTo(-24, 0)
    ctx.quadraticCurveTo(10, 22, 46, 0)
    ctx.fill()
  } else if (key === 'rain') {
    const grad = ctx.createLinearGradient(0, -58, 0, 58)
    grad.addColorStop(0, 'rgba(255,255,255,0)')
    grad.addColorStop(0.5, 'rgba(255,255,255,1)')
    grad.addColorStop(1, 'rgba(255,255,255,0)')
    ctx.fillStyle = grad
    ctx.fillRect(-8, -58, 16, 116)
  } else {
    const grad = ctx.createRadialGradient(0, 0, 0, 0, 0, 56)
    grad.addColorStop(0, 'rgba(255,255,255,1)')
    grad.addColorStop(0.28, 'rgba(255,255,255,0.85)')
    grad.addColorStop(0.62, 'rgba(255,255,255,0.22)')
    grad.addColorStop(1, 'rgba(255,255,255,0)')
    ctx.fillStyle = grad
    ctx.beginPath()
    ctx.arc(0, 0, 56, 0, Math.PI * 2)
    ctx.fill()
  }

  const texture = new THREE.CanvasTexture(canvas)
  texture.colorSpace = THREE.SRGBColorSpace
  texture.needsUpdate = true
  spriteCache.set(key, texture)
  return texture
}

/** 独立主题世界的渐变苍穹 + 星光 Shader */
export function createRoomSky(spec: ThemeRoomSpec): THREE.Mesh {
  const material = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      uTop: { value: new THREE.Color(spec.skyTop) },
      uHorizon: { value: new THREE.Color(spec.skyHorizon) },
      uBottom: { value: new THREE.Color(spec.skyBottom) },
      uSun: { value: new THREE.Vector3(...spec.sunPos).normalize() },
      uSunColor: { value: new THREE.Color(spec.sunColor) },
      uStars: { value: spec.starField ? 1 : 0 },
      uTime: { value: 0 },
    },
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      varying vec3 vDir;
      uniform vec3 uTop, uHorizon, uBottom, uSun, uSunColor;
      uniform float uStars, uTime;
      float hash(vec3 p) {
        p = fract(p * 0.3183099 + 0.1);
        p *= 17.0;
        return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
      }
      void main() {
        vec3 d = normalize(vDir);
        vec3 col = d.y >= 0.0
          ? mix(uHorizon, uTop, pow(clamp(d.y, 0.0, 1.0), 0.58))
          : mix(uHorizon, uBottom, pow(clamp(-d.y, 0.0, 1.0), 0.5));
        float halo = max(0.0, dot(d, uSun));
        col += uSunColor * (0.24 * pow(halo, 6.0) + 0.62 * pow(halo, 72.0));
        if (uStars > 0.5 && d.y > 0.04) {
          vec3 cell = floor(d * 190.0);
          float h = hash(cell);
          if (h > 0.992) {
            float twinkle = 0.55 + 0.45 * sin(uTime * (2.0 + h * 4.0) + h * 60.0);
            col += vec3(0.88, 0.96, 1.0) * twinkle * smoothstep(0.04, 0.28, d.y) * 0.9;
          }
        }
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  })
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(54, 40, 24), material)
  mesh.name = 'ThemeRoomSky'
  mesh.raycast = () => {}
  return mesh
}

/** 构造带自然弯曲弧度的 3×3 细分 3D 叶瓣几何体，用于落樱/红枫/竹叶真实 3D 翻滚 */
function createCurvedLeafGeometry(cupAmount: number, twistAmount: number): THREE.PlaneGeometry {
  const geo = new THREE.PlaneGeometry(1, 1, 3, 3)
  const pos = geo.attributes.position as THREE.BufferAttribute
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i)
    const y = pos.getY(i)
    const z = cupAmount * (x * x * 1.4 + y * y * 0.65) + twistAmount * x * y
    pos.setZ(i, z)
  }
  geo.computeVertexNormals()
  return geo
}

interface LeafLayerConfig {
  count: number
  sprite: SpriteKey
  sizeMin: number
  sizeMax: number
  colorA: number
  colorB: number
  opacity: number
  fallSpeed: number
  driftX: number
  driftZ: number
  swayAmp: number
  cup: number
  twist: number
  heightMin: number
  heightMax: number
  place: () => [number, number]
}

function buildCurvedLeafLayer(cfg: LeafLayerConfig, mobile: boolean) {
  const count = Math.max(12, Math.round(cfg.count * (mobile ? 0.55 : 1)))
  const seeds = new Float32Array(count * 4)
  for (let i = 0; i < count; i++) {
    const [x, z] = cfg.place()
    seeds[i * 4] = x
    seeds[i * 4 + 1] = z
    seeds[i * 4 + 2] = Math.random()
    seeds[i * 4 + 3] = Math.random()
  }
  const base = createCurvedLeafGeometry(cfg.cup, cfg.twist)
  const geometry = new THREE.InstancedBufferGeometry()
  geometry.setIndex(base.index)
  geometry.setAttribute('position', base.attributes.position)
  geometry.setAttribute('normal', base.attributes.normal)
  geometry.setAttribute('uv', base.attributes.uv)
  geometry.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seeds, 4))
  geometry.instanceCount = count

  const uniforms = {
    uMap: { value: getSprite(cfg.sprite) },
    uTime: { value: 0 },
    uEnergy: { value: 0 },
    uSpeed: { value: cfg.fallSpeed },
    uSizeRange: { value: new THREE.Vector2(cfg.sizeMin, cfg.sizeMax) },
    uHeightRange: { value: new THREE.Vector2(cfg.heightMin, cfg.heightMax) },
    uDrift: { value: new THREE.Vector2(cfg.driftX, cfg.driftZ) },
    uSway: { value: cfg.swayAmp },
    uColorA: { value: new THREE.Color(cfg.colorA) },
    uColorB: { value: new THREE.Color(cfg.colorB) },
    uOpacity: { value: cfg.opacity },
  }

  const material = new THREE.ShaderMaterial({
    uniforms,
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    vertexShader: `
      attribute vec4 aSeed;
      uniform float uTime, uSpeed, uSway, uEnergy;
      uniform vec2 uSizeRange, uHeightRange, uDrift;
      varying vec2 vUv;
      varying float vVar, vAlpha, vShade;
      mat3 rotX(float a) { float c = cos(a), s = sin(a); return mat3(1.,0.,0., 0.,c,-s, 0.,s,c); }
      mat3 rotY(float a) { float c = cos(a), s = sin(a); return mat3(c,0.,s, 0.,1.,0., -s,0.,c); }
      mat3 rotZ(float a) { float c = cos(a), s = sin(a); return mat3(c,-s,0., s,c,0., 0.,0.,1.); }
      void main() {
        vUv = uv;
        vVar = aSeed.w;
        float t = uTime * (0.76 + 0.48 * aSeed.w);
        float cycle = fract(aSeed.z + t * uSpeed);
        float phase = aSeed.z * 6.2831853 + t * (1.2 + 0.55 * aSeed.w);
        float sz = mix(uSizeRange.x, uSizeRange.y, aSeed.w);

        vec3 center = vec3(
          aSeed.x + sin(phase * 0.85) * uSway + (cycle - 0.5) * uDrift.x,
          mix(uHeightRange.y, uHeightRange.x, cycle),
          aSeed.y + cos(phase * 0.72) * uSway * 0.85 + (cycle - 0.5) * uDrift.y
        );

        // 真实 3D 叶片空气阻力翻滚：绕三轴错相摆动
        mat3 rot = rotY(phase * 1.05 + aSeed.w * 4.0)
                 * rotX(sin(phase * 1.45) * 0.95 + 0.55)
                 * rotZ(cos(phase * 1.15) * 0.85);
        vec3 localPos = rot * (position * sz);
        vec3 worldNormal = normalize(rot * normal);
        vShade = 0.74 + 0.26 * abs(dot(worldNormal, normalize(vec3(0.45, 0.85, -0.35))));

        vec4 mv = modelViewMatrix * vec4(center + localPos, 1.0);
        float life = smoothstep(0.0, 0.12, cycle) * (1.0 - smoothstep(0.84, 1.0, cycle));
        float distFade = smoothstep(1.35, 2.5, -mv.z) * (1.0 - smoothstep(13.0, 22.0, -mv.z));
        vAlpha = life * distFade * (1.0 + uEnergy * 0.15);
        gl_Position = projectionMatrix * mv;
      }
    `,
    fragmentShader: `
      uniform sampler2D uMap;
      uniform vec3 uColorA, uColorB;
      uniform float uOpacity;
      varying vec2 vUv;
      varying float vVar, vAlpha, vShade;
      void main() {
        vec4 tex = texture2D(uMap, vUv);
        if (tex.a < 0.04) discard;
        vec3 col = mix(uColorA, uColorB, vVar) * tex.rgb * vShade;
        gl_FragColor = vec4(col, tex.a * vAlpha * uOpacity);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  })

  const mesh = new THREE.Mesh(geometry, material)
  mesh.frustumCulled = false
  mesh.renderOrder = 3
  mesh.raycast = () => {}
  return { mesh, uniforms }
}

interface AirLayerConfig {
  count: number
  sprite: SpriteKey
  mode: 'mote' | 'snow' | 'rain'
  sizeMin: number
  sizeMax: number
  colorA: number
  colorB: number
  opacity: number
  speed: number
  heightMin: number
  heightMax: number
  additive: boolean
  place: () => [number, number]
}

function buildAirParticleLayer(cfg: AirLayerConfig, mobile: boolean) {
  const count = Math.max(24, Math.round(cfg.count * (mobile ? 0.52 : 1)))
  const seeds = new Float32Array(count * 4)
  for (let i = 0; i < count; i++) {
    const [x, z] = cfg.place()
    seeds[i * 4] = x
    seeds[i * 4 + 1] = z
    seeds[i * 4 + 2] = Math.random()
    seeds[i * 4 + 3] = Math.random()
  }
  const quad = new THREE.PlaneGeometry(1, 1)
  const geometry = new THREE.InstancedBufferGeometry()
  geometry.setIndex(quad.index)
  geometry.setAttribute('position', quad.attributes.position)
  geometry.setAttribute('uv', quad.attributes.uv)
  geometry.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seeds, 4))
  geometry.instanceCount = count

  const uniforms = {
    uMap: { value: getSprite(cfg.sprite) },
    uTime: { value: 0 },
    uEnergy: { value: 0 },
    uSpeed: { value: cfg.speed },
    uSizeRange: { value: new THREE.Vector2(cfg.sizeMin, cfg.sizeMax) },
    uHeightRange: { value: new THREE.Vector2(cfg.heightMin, cfg.heightMax) },
    uColorA: { value: new THREE.Color(cfg.colorA) },
    uColorB: { value: new THREE.Color(cfg.colorB) },
    uOpacity: { value: cfg.opacity },
    uAirMode: { value: cfg.mode === 'rain' ? 2 : cfg.mode === 'snow' ? 1 : 0 },
  }

  const material = new THREE.ShaderMaterial({
    uniforms,
    transparent: true,
    depthWrite: false,
    blending: cfg.additive ? THREE.AdditiveBlending : THREE.NormalBlending,
    vertexShader: `
      attribute vec4 aSeed;
      uniform float uTime, uSpeed, uAirMode, uEnergy;
      uniform vec2 uSizeRange, uHeightRange;
      varying vec2 vUv;
      varying float vVar, vAlpha;
      void main() {
        vUv = uv;
        vVar = aSeed.w;
        // 分层景深速度与尺寸：大雪片/大微尘略慢更柔焦，小雪晶更清脆
        float depthTier = aSeed.w;
        float t = uTime * (0.68 + 0.62 * depthTier);
        float ang = aSeed.z * 6.2831853 + t * (uAirMode > 0.5 ? 0.9 : 0.48);
        float sz = mix(uSizeRange.x, uSizeRange.y, pow(depthTier, 1.35));
        vec3 p;
        float life;
        vec2 billScale = vec2(sz);
        if (uAirMode > 1.5) {
          // 窗外夜雨丝：匀速微斜下落，保持细长纤锐水丝比例
          float cycle = fract(aSeed.z + t * uSpeed);
          float y = mix(uHeightRange.y, uHeightRange.x, cycle);
          p = vec3(
            aSeed.x - (y - uHeightRange.x) * 0.08,
            y,
            aSeed.y
          );
          life = smoothstep(0.0, 0.14, cycle) * (1.0 - smoothstep(0.88, 1.0, cycle));
          billScale = vec2(sz * 0.12, sz);
        } else if (uAirMode > 0.5) {
          float cycle = fract(aSeed.z + t * uSpeed * (0.72 + 0.55 * depthTier));
          p = vec3(
            aSeed.x + sin(ang * 0.7) * (0.35 + 0.35 * depthTier) + (cycle - 0.5) * 0.75,
            mix(uHeightRange.y, uHeightRange.x, cycle),
            aSeed.y + cos(ang * 0.52) * (0.32 + 0.28 * depthTier)
          );
          life = smoothstep(0.0, 0.1, cycle) * (1.0 - smoothstep(0.86, 1.0, cycle));
        } else {
          // 空气浮尘：极缓上升微旋 + 天窗光带呼吸闪烁
          float cycle = fract(aSeed.z + t * uSpeed);
          p = vec3(
            aSeed.x + sin(ang) * 0.32,
            mix(uHeightRange.x, uHeightRange.y, cycle) + sin(ang * 0.8) * 0.18,
            aSeed.y + cos(ang * 0.85) * 0.32
          );
          float shimmer = 0.42 + 0.58 * sin(ang * 1.9 + aSeed.w * 12.0);
          life = smoothstep(0.0, 0.18, cycle) * (1.0 - smoothstep(0.82, 1.0, cycle)) * shimmer;
        }
        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        mv.xy += position.xy * billScale;
        float nearFade = smoothstep(0.9, 2.0, -mv.z);
        float farFade = 1.0 - smoothstep(13.5, 23.0, -mv.z);
        vAlpha = life * nearFade * farFade * (1.0 + uEnergy * 0.22);
        gl_Position = projectionMatrix * mv;
      }
    `,
    fragmentShader: `
      uniform sampler2D uMap;
      uniform vec3 uColorA, uColorB;
      uniform float uOpacity;
      varying vec2 vUv;
      varying float vVar, vAlpha;
      void main() {
        vec4 tex = texture2D(uMap, vUv);
        if (tex.a < 0.02) discard;
        vec3 col = mix(uColorA, uColorB, vVar) * tex.rgb;
        gl_FragColor = vec4(col, tex.a * vAlpha * uOpacity);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  })

  const mesh = new THREE.Mesh(geometry, material)
  mesh.frustumCulled = false
  mesh.renderOrder = 3
  mesh.raycast = () => {}
  return { mesh, uniforms }
}

function sampleDisk(rMin: number, rMax: number, cx = 0, cz = 0): [number, number] {
  const theta = Math.random() * Math.PI * 2
  const r = Math.sqrt(rMin * rMin + Math.random() * (rMax * rMax - rMin * rMin))
  return [cx + Math.cos(theta) * r, cz + Math.sin(theta) * r]
}

function createCinematicWeather(kind: CinematicWeatherId, mobile: boolean) {
  const group = new THREE.Group()
  group.name = `CinematicWeather_${kind}`
  const layers: { uniforms: { uTime: { value: number }; uEnergy: { value: number } } }[] = []

  if (kind === 'spring-blossom') {
    // 01 春·日光：台东复古月台花棚落樱（严控月台棚下 y<=3.82 与北端樱树外庭，彻底防穿屋顶）+ 温暖台东晨尘
    const petals = buildCurvedLeafLayer({
      count: 260,
      sprite: 'petal-hq',
      sizeMin: 0.042,
      sizeMax: 0.072,
      colorA: 0xffb9cb,
      colorB: 0xfff6f4,
      opacity: 0.88,
      fallSpeed: 0.064,
      driftX: -1.1,
      driftZ: 0.75,
      swayAmp: 0.48,
      cup: 0.24,
      twist: 0.14,
      heightMin: 0.16,
      heightMax: 3.78,
      place: () => Math.random() < 0.62
        ? [1.8 + Math.random() * 3.4, -7.6 + Math.random() * 12.6]
        : [-5.4 + Math.random() * 10.2, -8.4 + Math.random() * 13.4],
    }, mobile)
    const gardenPetals = buildCurvedLeafLayer({
      count: 110,
      sprite: 'petal-hq',
      sizeMin: 0.046,
      sizeMax: 0.076,
      colorA: 0xffc2d2,
      colorB: 0xfff8f5,
      opacity: 0.9,
      fallSpeed: 0.06,
      driftX: -0.9,
      driftZ: 0.65,
      swayAmp: 0.55,
      cup: 0.24,
      twist: 0.15,
      heightMin: 0.1,
      heightMax: 5.6,
      place: () => [-6.5 + Math.random() * 12.5, -13.5 + Math.random() * 5.2],
    }, mobile)
    const motes = buildAirParticleLayer({
      count: 220,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.014,
      sizeMax: 0.032,
      colorA: 0xffe9b5,
      colorB: 0xfffaf0,
      opacity: 0.44,
      speed: 0.018,
      heightMin: 0.4,
      heightMax: 3.75,
      additive: true,
      place: () => [-5.6 + Math.random() * 10.2, -7.8 + Math.random() * 12.6],
    }, mobile)
    group.add(petals.mesh, gardenPetals.mesh, motes.mesh)
    layers.push(petals, gardenPetals, motes)
  } else if (kind === 'summer-louver') {
    // 02 夏/狂热：伦敦红砖工业摇滚厂房暮阳斜射金尘 + 舞台暖琥珀空气微尘（提升可见度并聚焦左窗夕阳光束带，严控室内零穿墙）
    const sunMotes = buildAirParticleLayer({
      count: 420,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.024,
      sizeMax: 0.052,
      colorA: 0xffcf88,
      colorB: 0xfff5dc,
      opacity: 0.62,
      speed: 0.02,
      heightMin: 0.45,
      heightMax: 5.2,
      additive: true,
      place: () => Math.random() < 0.55
        ? [-5.8 + Math.random() * 6.8, -6.2 + Math.random() * 10.6]
        : [-5.8 + Math.random() * 11.2, -7.0 + Math.random() * 12.2],
    }, mobile)
    const stageEmbers = buildAirParticleLayer({
      count: 180,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.026,
      sizeMax: 0.058,
      colorA: 0xf79b4e,
      colorB: 0xffe2ad,
      opacity: 0.52,
      speed: 0.025,
      heightMin: 0.65,
      heightMax: 4.8,
      additive: true,
      place: () => [-4.2 + Math.random() * 8.4, -6.5 + Math.random() * 9.5],
    }, mobile)
    group.add(sunMotes.mesh, stageEmbers.mesh)
    layers.push(sunMotes, stageEmbers)
  } else if (kind === 'autumn-maple') {
    // 03 秋：故事：北京深秋四合院中庭老银杏飘落双裂扇形金叶 + 檐下斜吹银杏叶与秋阳暖尘（避免穿透室内实屋顶）
    const courtGinkgo = buildCurvedLeafLayer({
      count: 200,
      sprite: 'ginkgo-hq',
      sizeMin: 0.056,
      sizeMax: 0.088,
      colorA: 0xdca01e,
      colorB: 0xfae068,
      opacity: 0.94,
      fallSpeed: 0.068,
      driftX: 1.25,
      driftZ: 1.15,
      swayAmp: 0.62,
      cup: 0.22,
      twist: 0.18,
      heightMin: -0.24,
      heightMax: 6.1,
      place: () => Math.random() < 0.65
        ? sampleDisk(0.4, 4.6, -2.15, -9.55)
        : [-5.4 + Math.random() * 10.8, -13.6 + Math.random() * 8.2],
    }, mobile)
    const eaveGinkgo = buildCurvedLeafLayer({
      count: 64,
      sprite: 'ginkgo-hq',
      sizeMin: 0.052,
      sizeMax: 0.078,
      colorA: 0xe6ad2c,
      colorB: 0xffe478,
      opacity: 0.9,
      fallSpeed: 0.062,
      driftX: 0.95,
      driftZ: 1.2,
      swayAmp: 0.45,
      cup: 0.2,
      twist: 0.16,
      heightMin: 0.08,
      heightMax: 3.15,
      place: () => [-5.0 + Math.random() * 10.0, -4.6 + Math.random() * 5.8],
    }, mobile)
    const motes = buildAirParticleLayer({
      count: 150,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.011,
      sizeMax: 0.024,
      colorA: 0xffe2a8,
      colorB: 0xfff8e6,
      opacity: 0.32,
      speed: 0.016,
      heightMin: 0.35,
      heightMax: 4.4,
      additive: true,
      place: () => [-5.4 + Math.random() * 10.8, -11.5 + Math.random() * 14.5],
    }, mobile)
    group.add(courtGinkgo.mesh, eaveGinkgo.mesh, motes.mesh)
    layers.push(courtGinkgo, eaveGinkgo, motes)
  } else if (kind === 'winter-hall') {
    // 04 冬 未了：柏林高拱冬雪大窗外双侧漫天飞雪 + 大厅内暖金吊灯微尘与冰蓝窗光微粒（严控空间边界零穿墙）
    const windowSnow = buildAirParticleLayer({
      count: 520,
      sprite: 'snow-hq',
      mode: 'snow',
      sizeMin: 0.022,
      sizeMax: 0.056,
      colorA: 0xd9eeff,
      colorB: 0xffffff,
      opacity: 0.88,
      speed: 0.088,
      heightMin: 0.4,
      heightMax: 9.2,
      additive: false,
      place: () => [
        Math.random() < 0.55 ? (7.85 + Math.random() * 3.8) : (-11.65 + Math.random() * 3.8),
        -7.2 + Math.random() * 13.6,
      ],
    }, mobile)
    const hallMotes = buildAirParticleLayer({
      count: 260,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.014,
      sizeMax: 0.034,
      colorA: 0xffdf9e,
      colorB: 0xd4ebff,
      opacity: 0.42,
      speed: 0.015,
      heightMin: 0.55,
      heightMax: 8.6,
      additive: true,
      place: () => [-5.6 + Math.random() * 11.2, -8.4 + Math.random() * 13.8],
    }, mobile)
    group.add(windowSnow.mesh, hallMotes.mesh)
    layers.push(windowSnow, hallMotes)
  } else if (kind === 'coast-breeze') {
    // 05 苏打绿同名：台北排练室午后老木百叶窗斜射暖金空气微尘 + 窗外微风绿叶
    const sunMotes = buildAirParticleLayer({
      count: 260,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.014,
      sizeMax: 0.032,
      colorA: 0xffe8b5,
      colorB: 0xfff8e6,
      opacity: 0.44,
      speed: 0.018,
      heightMin: 0.45,
      heightMax: 4.5,
      additive: true,
      place: () => [-5.4 + Math.random() * 10.6, -5.6 + Math.random() * 10.8],
    }, mobile)
    const extLeaves = buildCurvedLeafLayer({
      count: 48,
      sprite: 'bamboo-hq',
      sizeMin: 0.056,
      sizeMax: 0.088,
      colorA: 0x5c9c6e,
      colorB: 0x8cc296,
      opacity: 0.84,
      fallSpeed: 0.062,
      driftX: 0.8,
      driftZ: 0.9,
      swayAmp: 0.48,
      cup: 0.18,
      twist: 0.2,
      heightMin: 0.25,
      heightMax: 4.8,
      place: () => [-10.5 + Math.random() * 3.8, -5.0 + Math.random() * 9.0],
    }, mobile)
    group.add(sunMotes.mesh, extLeaves.mesh)
    layers.push(sunMotes, extLeaves)
  } else if (kind === 'cosmos-stardust') {
    // 06 小宇宙：复古天文台香槟金与星蓝悬浮星尘（严控 R < 6.8m 零穿书架）
    const beamDust = buildAirParticleLayer({
      count: 260,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.012,
      sizeMax: 0.028,
      colorA: 0xffe2a8,
      colorB: 0xd4ebff,
      opacity: 0.48,
      speed: 0.014,
      heightMin: 0.4,
      heightMax: 7.2,
      additive: true,
      place: () => sampleDisk(0.25, 5.2, 0, -0.3),
    }, mobile)
    const rimDust = buildAirParticleLayer({
      count: 140,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.01,
      sizeMax: 0.022,
      colorA: 0xffd594,
      colorB: 0xfff5e0,
      opacity: 0.34,
      speed: 0.012,
      heightMin: 0.35,
      heightMax: 4.5,
      additive: true,
      place: () => sampleDisk(3.0, 6.4, 0, 0),
    }, mobile)
    group.add(beamDust.mesh, rimDust.mesh)
    layers.push(beamDust, rimDust)
  } else if (kind === 'beauty-forest') {
    // 07 无与伦比的美丽：莫奈睡莲玻璃花房暖光微尘 + 轻盈飘落的粉白花瓣
    const forestMotes = buildAirParticleLayer({
      count: 220,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.012,
      sizeMax: 0.026,
      colorA: 0xfff2cf,
      colorB: 0xffe6ef,
      opacity: 0.40,
      speed: 0.016,
      heightMin: 0.35,
      heightMax: 5.8,
      additive: true,
      place: () => [-5.6 + Math.random() * 11.2, -7.2 + Math.random() * 12.0],
    }, mobile)
    const petals = buildCurvedLeafLayer({
      count: 110,
      sprite: 'petal-hq',
      sizeMin: 0.044,
      sizeMax: 0.074,
      colorA: 0xffbed0,
      colorB: 0xfff6f2,
      opacity: 0.88,
      fallSpeed: 0.056,
      driftX: -0.7,
      driftZ: 0.85,
      swayAmp: 0.48,
      cup: 0.22,
      twist: 0.16,
      heightMin: 0.15,
      heightMax: 5.4,
      place: () => [-5.6 + Math.random() * 11.2, -7.6 + Math.random() * 12.2],
    }, mobile)
    group.add(forestMotes.mesh, petals.mesh)
    layers.push(forestMotes, petals)
  } else if (kind === 'salon-rain') {
    // 08 陪我歌唱：严格分内外双层——清晰纤锐窗外冷蓝夜雨丝（绝不进室内），室内 2700K 暖金浮尘
    const outerRain = buildAirParticleLayer({
      count: 760,
      sprite: 'rain',
      mode: 'rain',
      sizeMin: 0.38,
      sizeMax: 0.68,
      colorA: 0xaad4ff,
      colorB: 0xf0f8ff,
      opacity: 0.85,
      speed: 0.94,
      heightMin: 0.05,
      heightMax: 5.65,
      additive: true,
      place: () => [-6.6 + Math.random() * 13.2, -12.6 + Math.random() * 5.95],
    }, mobile)
    const warmMotes = buildAirParticleLayer({
      count: 180,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.012,
      sizeMax: 0.026,
      colorA: 0xffd594,
      colorB: 0xfff2d6,
      opacity: 0.36,
      speed: 0.014,
      heightMin: 0.45,
      heightMax: 4.9,
      additive: true,
      place: () => [-4.8 + Math.random() * 9.6, -5.4 + Math.random() * 10.6],
    }, mobile)
    group.add(outerRain.mesh, warmMotes.mesh)
    layers.push(outerRain, warmMotes)
  } else if (kind === 'opera-embers') {
    // 09 十年一刻：复古红绒剧场暖金空气微尘 + 缓升的暖橘金舞台光屑
    const stageDust = buildAirParticleLayer({
      count: 240,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.014,
      sizeMax: 0.028,
      colorA: 0xffd584,
      colorB: 0xffecc2,
      opacity: 0.42,
      speed: 0.015,
      heightMin: 0.4,
      heightMax: 5.4,
      additive: true,
      place: () => [-5.6 + Math.random() * 11.2, -5.8 + Math.random() * 10.8],
    }, mobile)
    const goldEmbers = buildAirParticleLayer({
      count: 110,
      sprite: 'sparks',
      mode: 'mote',
      sizeMin: 0.018,
      sizeMax: 0.036,
      colorA: 0xffb84d,
      colorB: 0xff7b42,
      opacity: 0.52,
      speed: 0.038,
      heightMin: 0.25,
      heightMax: 5.2,
      additive: true,
      place: () => [-4.8 + Math.random() * 9.6, -5.6 + Math.random() * 9.2],
    }, mobile)
    group.add(stageDust.mesh, goldEmbers.mesh)
    layers.push(stageDust, goldEmbers)
  } else if (kind === 'gallery-breeze') {
    // 10 你在烦恼什么：纯白画廊温润天光微尘 + 严格限定北窗外 (z < -8.0) 的雨后晶莹细雨丝
    const galleryMotes = buildAirParticleLayer({
      count: 200,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.012,
      sizeMax: 0.026,
      colorA: 0xfff8e6,
      colorB: 0xdff2fa,
      opacity: 0.36,
      speed: 0.014,
      heightMin: 0.5,
      heightMax: 5.8,
      additive: true,
      place: () => [-5.4 + Math.random() * 10.8, -6.8 + Math.random() * 11.6],
    }, mobile)
    const afterRain = buildAirParticleLayer({
      count: 340,
      sprite: 'rain',
      mode: 'rain',
      sizeMin: 0.34,
      sizeMax: 0.58,
      colorA: 0xd4f0ff,
      colorB: 0xffffff,
      opacity: 0.48,
      speed: 0.78,
      heightMin: 0.1,
      heightMax: 5.8,
      additive: true,
      place: () => [-7.5 + Math.random() * 15.0, -16.5 + Math.random() * 8.2],
    }, mobile)
    group.add(galleryMotes.mesh, afterRain.mesh)
    layers.push(galleryMotes, afterRain)
  } else if (kind === 'arena-ocean') {
    // 11 现场纪实：小巨蛋高空舞台青绿空气微尘 + 外圈环形摇曳呼吸的青绿星海浮光
    const stageHaze = buildAirParticleLayer({
      count: 260,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.016,
      sizeMax: 0.032,
      colorA: 0x6ee7b7,
      colorB: 0xd1fae5,
      opacity: 0.44,
      speed: 0.022,
      heightMin: 0.4,
      heightMax: 8.2,
      additive: true,
      place: () => sampleDisk(1.2, 7.6),
    }, mobile)
    const oceanGlow = buildAirParticleLayer({
      count: 280,
      sprite: 'crowd',
      mode: 'mote',
      sizeMin: 0.038,
      sizeMax: 0.072,
      colorA: 0x10b981,
      colorB: 0x6ee7b7,
      opacity: 0.62,
      speed: 0.018,
      heightMin: 1.0,
      heightMax: 7.4,
      additive: true,
      place: () => sampleDisk(8.6, 15.6),
    }, mobile)
    group.add(stageHaze.mesh, oceanGlow.mesh)
    layers.push(stageHaze, oceanGlow)
  } else if (kind === 'pond-fables') {
    // 12 池堂怪谈：墨池上方缓升漂浮的青绿荧光孢子 + 暖橘超现实波普微光点
    const tealSpores = buildAirParticleLayer({
      count: 240,
      sprite: 'mote-hq',
      mode: 'mote',
      sizeMin: 0.016,
      sizeMax: 0.034,
      colorA: 0x5eead4,
      colorB: 0x99f6e4,
      opacity: 0.56,
      speed: 0.026,
      heightMin: 0.12,
      heightMax: 5.8,
      additive: true,
      place: () => sampleDisk(1.4, 11.2),
    }, mobile)
    const orangePop = buildAirParticleLayer({
      count: 110,
      sprite: 'pond',
      mode: 'mote',
      sizeMin: 0.018,
      sizeMax: 0.036,
      colorA: 0xff8a4c,
      colorB: 0xffc078,
      opacity: 0.54,
      speed: 0.032,
      heightMin: 0.18,
      heightMax: 4.8,
      additive: true,
      place: () => sampleDisk(2.2, 10.6),
    }, mobile)
    group.add(tealSpores.mesh, orangePop.mesh)
    layers.push(tealSpores, orangePop)
  }

  let clock = 0
  return {
    mesh: group as THREE.Object3D,
    update(dt: number, energy: number, quiet: boolean) {
      if (!quiet) clock += dt * (1 + energy * 0.28)
      const pulse = quiet ? 0 : energy
      for (const layer of layers) {
        layer.uniforms.uTime.value = clock
        layer.uniforms.uEnergy.value = pulse
      }
    },
  }
}

/** 独立展室天气粒子系统：已接入 Blender 精模的展室走电影级物理粒子，其余 8 室保留既有程序化粒子 */
export function createRoomParticles(spec: ThemeRoomSpec, mobile: boolean) {
  if (spec.cinematicWeather) {
    return createCinematicWeather(spec.cinematicWeather, mobile)
  }

  const count = Math.round(spec.particleCount * (mobile ? 0.55 : 1))
  const seeds = new Float32Array(count * 4)
  for (let i = 0; i < count; i++) {
    const idx = i * 4
    if (spec.particleKind === 'crowd') {
      const theta = Math.random() * Math.PI * 2
      const tier = Math.random()
      const r = 11.8 + tier * 12.5
      seeds[idx] = Math.sin(theta) * r
      seeds[idx + 1] = -Math.cos(theta) * r
      seeds[idx + 2] = 0.9 + tier * 9.4 + (Math.random() - 0.5) * 0.35
      seeds[idx + 3] = Math.random()
    } else {
      const theta = Math.random() * Math.PI * 2
      const r = Math.sqrt(Math.random()) * 15.2
      seeds[idx] = Math.sin(theta) * r
      seeds[idx + 1] = -Math.cos(theta) * r
      seeds[idx + 2] = Math.random()
      seeds[idx + 3] = Math.random()
    }
  }

  const quad = new THREE.PlaneGeometry(1, 1)
  const geometry = new THREE.InstancedBufferGeometry()
  geometry.setIndex(quad.index)
  geometry.setAttribute('position', quad.attributes.position)
  geometry.setAttribute('uv', quad.attributes.uv)
  geometry.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seeds, 4))
  geometry.instanceCount = count

  const modeIndex: Record<RoomParticleKind, number> = {
    cherry: 0,
    maple: 1,
    snow: 2,
    embers: 3,
    sparks: 3,
    rain: 4,
    fish: 5,
    stardust: 6,
    firefly: 7,
    warmdust: 7,
    pond: 7,
    crowd: 8,
  }

  const additive = ['embers', 'sparks', 'stardust', 'firefly', 'warmdust', 'pond', 'crowd'].includes(spec.particleKind)
  const uniforms = {
    uMap: { value: getSprite(spec.particleKind) },
    uTime: { value: 0 },
    uSpeed: { value: spec.particleSpeed },
    uSize: { value: spec.particleSize },
    uOpacity: { value: spec.particleOpacity },
    uColorA: { value: new THREE.Color(spec.particleColorA) },
    uColorB: { value: new THREE.Color(spec.particleColorB) },
    uMode: { value: modeIndex[spec.particleKind] },
    uEnergy: { value: 0 },
  }

  const material = new THREE.ShaderMaterial({
    uniforms,
    transparent: true,
    depthWrite: false,
    blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending,
    vertexShader: `
      attribute vec4 aSeed;
      uniform float uTime, uSpeed, uSize, uMode, uEnergy;
      varying vec2 vUv;
      varying float vVar, vAlpha;
      void main() {
        vUv = uv;
        vVar = aSeed.w;
        float t = uTime * (0.72 + 0.58 * aSeed.w);
        float cycle = fract(aSeed.z + t * uSpeed);
        float ang = aSeed.z * 6.2831853 + t * 1.35;
        float sz = uSize * (0.55 + aSeed.w * 0.9);
        vec3 p = vec3(aSeed.x, 0.2 + (1.0 - cycle) * 10.5, aSeed.y);
        vAlpha = smoothstep(0.0, 0.1, cycle) * (1.0 - smoothstep(0.84, 1.0, cycle));

        if (uMode < 1.5) {
          float drift = uMode < 0.5 ? 2.4 : 3.2;
          p.x += sin(ang * 0.85) * 1.15 + (cycle - 0.5) * drift;
          p.z += cos(ang * 0.72) * 1.05;
        } else if (uMode < 2.5) {
          p.x += sin(ang * 0.65) * 0.95 + (cycle - 0.5) * 1.8;
          p.z += cos(ang * 0.45) * 0.85;
        } else if (uMode < 3.5) {
          p.y = 0.15 + cycle * 10.2;
          p.x += sin(ang * 1.4) * 0.65;
          p.z += cos(ang * 1.1) * 0.65;
          vAlpha *= 0.65 + 0.35 * sin(ang * 3.5);
        } else if (uMode < 4.5) {
          p.y = (1.0 - cycle) * 11.5;
          p.x -= p.y * 0.15;
          vAlpha = smoothstep(0.0, 0.12, cycle);
        } else if (uMode < 5.5) {
          float r = max(2.2, length(aSeed.xy));
          float theta = atan(aSeed.y, aSeed.x) + t * 0.22;
          p.x = cos(theta) * r;
          p.z = sin(theta) * r;
          p.y = 1.2 + aSeed.z * 5.8 + sin(ang) * 0.45;
          vAlpha = 0.55 + 0.45 * sin(ang * 1.2);
        } else if (uMode < 6.5) {
          float r = max(2.0, length(aSeed.xy));
          float theta = atan(aSeed.y, aSeed.x) + t * 0.08;
          p.x = cos(theta) * r;
          p.z = sin(theta) * r;
          p.y = 0.5 + aSeed.z * 11.0;
          vAlpha = 0.48 + 0.52 * sin(ang * 2.1);
        } else if (uMode < 7.5) {
          p.y = 0.45 + aSeed.z * 7.2 + sin(ang * 0.7) * 0.6;
          p.x += sin(ang * 0.55) * 0.9;
          p.z += cos(ang * 0.48) * 0.9;
          vAlpha = 0.42 + 0.58 * sin(ang * 1.8);
        } else {
          p.y = aSeed.z + sin(uTime * 2.8 + aSeed.w * 20.0) * (0.08 + uEnergy * 0.18);
          p.x = aSeed.x + cos(uTime * 2.2 + aSeed.w * 15.0) * 0.06;
          p.z = aSeed.y;
          vAlpha = 0.55 + 0.45 * sin(uTime * 3.0 + aSeed.w * 40.0);
        }

        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        vec2 corner = position.xy * sz;
        if (uMode < 1.5) {
          corner.x *= 0.26 + 0.74 * abs(cos(ang * 1.5));
          corner = mat2(cos(ang), sin(ang), -sin(ang), cos(ang)) * corner;
        } else if (uMode > 3.5 && uMode < 4.5) {
          corner.x *= 0.09;
        }
        mv.xy += corner;
        vAlpha *= smoothstep(0.4, 1.6, -mv.z) * (1.0 - smoothstep(18.0, 34.0, -mv.z));
        gl_Position = projectionMatrix * mv;
      }
    `,
    fragmentShader: `
      uniform sampler2D uMap;
      uniform vec3 uColorA, uColorB;
      uniform float uOpacity, uEnergy;
      varying vec2 vUv;
      varying float vVar, vAlpha;
      void main() {
        float mask = texture2D(uMap, vUv).a;
        if (mask < 0.02) discard;
        vec3 col = mix(uColorA, uColorB, vVar);
        gl_FragColor = vec4(col, mask * vAlpha * uOpacity * (1.0 + uEnergy * 0.35));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  })

  const mesh = new THREE.Mesh(geometry, material)
  mesh.frustumCulled = false
  mesh.renderOrder = 3
  mesh.raycast = () => {}

  let clock = 0
  return {
    mesh: mesh as THREE.Object3D,
    update(dt: number, energy: number, quiet: boolean) {
      if (!quiet) clock += dt * (1 + energy * 0.65)
      uniforms.uTime.value = clock
      uniforms.uEnergy.value = quiet ? 0 : energy
    },
  }
}
