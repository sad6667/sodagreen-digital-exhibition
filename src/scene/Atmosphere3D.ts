import * as THREE from 'three'
import type { AlbumEntry, ParticlePreset } from '../types/exhibition'
import type { GalleryArchitecture } from './GalleryArchitecture'
import { particleMap, type SpriteKind } from './proceduralMaps'

const lighting = {
  pollen: {
    sky: 0xabcddd, horizon: 0xfff4d9, fog: 0xf4efdb, haze: 0.009,
    light: 0xffeed6, sun: [2, 12, -9], direct: 0.98, ambient: 0.62, environment: 0.38,
    water: 0xcce5df, baked: 0.97,
  },
  heat: {
    sky: 0x8ac2dd, horizon: 0xecf5ce, fog: 0xd9e8d2, haze: 0.008,
    light: 0xfff4da, sun: [5, 13, -7], direct: 1.13, ambient: 0.66, environment: 0.4,
    water: 0xbbe4dd, baked: 1.03,
  },
  leaves: {
    sky: 0xc1cdd6, horizon: 0xffe7c4, fog: 0xeac8a5, haze: 0.011,
    light: 0xffcf93, sun: [6, 9, -5], direct: 1.06, ambient: 0.59, environment: 0.37,
    water: 0xecd9bb, baked: 0.92,
  },
  snow: {
    sky: 0x91b3cc, horizon: 0xe9f4ff, fog: 0xc6d9e9, haze: 0.013,
    light: 0xc4deff, sun: [3, 10, -8], direct: 0.96, ambient: 0.63, environment: 0.39,
    water: 0xc3dfef, baked: 0.9,
  },
  firefly: {
    sky: 0x496371, horizon: 0xb9c9cc, fog: 0x7c9693, haze: 0.013,
    light: 0xffe3bc, sun: [5, 9, -3], direct: 0.77, ambient: 0.49, environment: 0.32,
    water: 0x9bc9c4, baked: 0.8,
  },
  rain: {
    sky: 0x899eab, horizon: 0xcad9dc, fog: 0xadbec4, haze: 0.014,
    light: 0xd5ecff, sun: [2, 10, -5], direct: 0.84, ambient: 0.59, environment: 0.34,
    water: 0xb7d2da, baked: 0.85,
  },
  pond: {
    sky: 0x193642, horizon: 0x809f9d, fog: 0x23413f, haze: 0.013,
    light: 0xa8e9df, sun: [3, 10, -5], direct: 0.57, ambient: 0.33, environment: 0.22,
    water: 0x87bdb9, baked: 0.74,
  },
  morning: {
    sky: 0xa9c1cf, horizon: 0xfaedd7, fog: 0xe9e5d9, haze: 0.009,
    light: 0xfff0d8, sun: [2, 12, -9], direct: 0.94, ambient: 0.62, environment: 0.38,
    water: 0xcfe1de, baked: 0.95,
  },
}

function climate(album: AlbumEntry) {
  if (album.id === 'pond-fables') return lighting.pond
  if (album.theme.particle === 'firefly' && !album.theme.isDark) return lighting.morning
  return lighting[album.theme.particle]
}

// 实例数据只上传一次。共享落点与相位后，雨丝触地的同一帧开始扩散水圈。
function seeds(count: number) {
  const points = new Float32Array(count * 4)
  for (let i = 0; i < points.length; i += 4) {
    points[i] = Math.random() * 40 - 20
    points[i + 1] = Math.random() * 40 - 20
    points[i + 2] = Math.random()
    points[i + 3] = Math.random()
  }
  return new THREE.InstancedBufferAttribute(points, 4)
}

const particleVertex = `
  attribute vec4 seed;
  uniform float clockTime, speed, diameter;
  varying vec2 vUv;
  varying float vOpacity, vVariation;
  void main() {
    vUv = uv;
    vVariation = seed.w;
    float t = clockTime * (0.72 + 0.56 * seed.w);
    float cycle = fract(seed.z + t * speed);
    float angle = seed.z * 6.2831853 + t;
    float size = diameter * (0.42 + seed.w * 0.87);
    vec3 p = vec3(seed.x, 0.12 + (1.0 - cycle) * 5.65, seed.y);
    vOpacity = smoothstep(0.0, 0.08, cycle) * (1.0 - smoothstep(0.86, 1.0, cycle));
    #if defined(SPLASH)
      float along = dot(p.xz, vec2(-0.5, -0.8660254));
      float across = dot(p.xz, vec2(0.8660254, -0.5));
      p.y = length(p.xz) < 6.2 ? -0.037 : 0.005;
      if (along > 9.4 && along < 19.6 && abs(across) < 3.89) p.y = -0.002;
      p.xz += vec2(position.x, -position.y) * (0.04 + cycle * 0.68);
      vOpacity = 1.0 - smoothstep(0.0, 0.28, cycle);
    #elif defined(RAIN)
      p.y = 5.8 * (1.0 - cycle);
      p.x -= p.y * 0.17;
      p += position.y * size * vec3(-0.17, 1.0, 0.0);
      vOpacity = smoothstep(0.0, 0.12, cycle);
    #elif defined(HEAT)
      p.y = 0.18 + cycle * 5.5;
      p.x += 0.35 * sin(angle);
      vOpacity *= 0.76 + 0.24 * cos(angle * 3.0);
    #elif defined(FIREFLY)
      p.y = 2.95 + 2.35 * sin(seed.z * 6.2831853 + 0.17 * t);
      p.xz += vec2(sin(angle * 0.5), cos(angle * 0.34)) * 1.2;
      vOpacity = 0.52 + 0.48 * cos(1.7 * angle);
    #elif defined(LEAVES) || defined(PETAL)
      p.xz += vec2(2.6 * cycle + 0.68 * cos(angle), 0.7 * sin(angle * 0.84));
    #else
      p.xz += vec2(sin(angle * 0.63), cos(angle * 0.31)) * 0.66;
    #endif
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    #if defined(RAIN)
      mv.x += position.x * 0.071;
    #elif !defined(SPLASH)
      vec2 corner = position.xy * size;
      #if defined(LEAVES) || defined(PETAL)
        corner.x *= 0.18 + 0.82 * abs(cos(angle * 1.33));
        corner = mat2(cos(angle), sin(angle), -sin(angle), cos(angle)) * corner;
      #endif
      mv.xy += corner;
    #endif
    vOpacity *= smoothstep(0.35, 1.8, -mv.z) * (1.0 - smoothstep(14.0, 32.0, -mv.z));
    gl_Position = projectionMatrix * mv;
  }
`

const particleFragment = `
  uniform sampler2D stamp;
  uniform vec3 colorA, colorB;
  uniform float opacity;
  varying vec2 vUv;
  varying float vOpacity, vVariation;
  void main() {
    #ifdef SPLASH
      float alpha = 1.0 - smoothstep(0.0, 0.065, abs(length(vUv - 0.5) - 0.42));
    #else
      float alpha = texture2D(stamp, vUv).a;
    #endif
    gl_FragColor = vec4(mix(colorA, colorB, vVariation), alpha * vOpacity * opacity);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`

function layer(kind: SpriteKind | 'splash', points: THREE.InstancedBufferAttribute,
  speed: number, diameter: number, alpha: number, colorA: number, colorB: number) {
  const quad = new THREE.PlaneGeometry()
  const geometry = new THREE.InstancedBufferGeometry()
  geometry.setIndex(quad.index)
  geometry.setAttribute('position', quad.attributes.position)
  geometry.setAttribute('uv', quad.attributes.uv)
  geometry.setAttribute('seed', points)
  geometry.instanceCount = points.count
  const uniforms = {
    stamp: { value: kind === 'splash' ? null : particleMap(kind) },
    clockTime: { value: 0 }, opacity: { value: 0 },
    speed: { value: speed }, diameter: { value: diameter },
    colorA: { value: new THREE.Color(colorA) }, colorB: { value: new THREE.Color(colorB) },
  }
  const material = new THREE.ShaderMaterial({
    defines: { [kind.toUpperCase()]: 1 }, uniforms,
    transparent: true, depthWrite: false,
    blending: kind === 'heat' || kind === 'firefly' ? THREE.AdditiveBlending : THREE.NormalBlending,
    vertexShader: particleVertex,
    fragmentShader: particleFragment,
  })
  const mesh = new THREE.Mesh(geometry, material)
  mesh.frustumCulled = false
  mesh.visible = false
  mesh.renderOrder = 2
  const preset: ParticlePreset = kind === 'petal' ? 'pollen' : kind === 'splash' ? 'rain' : kind
  return { mesh, preset, alpha, uniforms, weight: 0 }
}

function weather() {
  const drops = seeds(1650)
  return [
    layer('pollen', seeds(920), 0.028, 0.052, 0.78, 0xffbb43, 0xfff9bb),
    layer('petal', seeds(460), 0.048, 0.145, 0.92, 0xffa6b8, 0xfff4f0),
    layer('heat', seeds(920), 0.115, 0.095, 0.82, 0xf53f0c, 0xffc857),
    layer('leaves', seeds(480), 0.09, 0.195, 0.95, 0xa82e12, 0xff9d29),
    layer('snow', seeds(1850), 0.072, 0.082, 0.88, 0xcbe8ff, 0xffffff),
    layer('rain', drops, 0.92, 0.48, 0.46, 0x8cbccd, 0xeeffff),
    layer('splash', drops, 0.92, 0, 0.44, 0x9bc1ce, 0xebffff),
    layer('firefly', seeds(840), 0, 0.115, 0.94, 0xa9ff93, 0xffd67c),
  ]
}

export class Atmosphere3D {
  private readonly fog = new THREE.FogExp2(lighting.pollen.fog, lighting.pollen.haze)
  private readonly key = new THREE.DirectionalLight()
  private readonly fill = new THREE.HemisphereLight()
  private readonly particles = weather()
  private readonly aim = new THREE.Vector3()
  private readonly target = new THREE.Color()
  private readonly white = new THREE.Color(0xffffff)
  private baked = 1
  private started = false
  private elapsed = 0

  constructor(private readonly scene: THREE.Scene, private readonly architecture: GalleryArchitecture) {
    scene.fog = this.fog
    scene.add(this.key, this.fill)
    for (const { mesh } of this.particles) scene.add(mesh)
  }

  update(album: AlbumEntry, dt: number, _time: number, energy: number, bass: number, quiet: boolean) {
    const { architecture, key, fill, scene, fog, target } = this
    const colors = climate(album)
    const blend = this.started && !quiet ? 1 - Math.exp(-3.65 * dt) : 1
    const pulse = quiet ? 0 : energy
    architecture.zenith.lerp(target.setHex(colors.sky), blend)
    architecture.horizon.lerp(target.setHex(colors.horizon), blend)
    architecture.lightTint.lerp(target.setHex(colors.light), blend)
    architecture.waterTint.lerp(target.setHex(colors.water), blend)
    this.baked = THREE.MathUtils.lerp(this.baked, colors.baked, blend)
    architecture.sun.lerp(this.aim.fromArray(colors.sun), blend)
    key.position.copy(architecture.sun)
    key.color.copy(architecture.lightTint)
    key.intensity = THREE.MathUtils.lerp(key.intensity, colors.direct, blend)
    fill.color.lerp(target.setHex(colors.horizon).lerp(this.white, 0.46), blend)
    fill.groundColor.lerp(target.setHex(colors.fog).multiplyScalar(0.56), blend)
    fill.intensity = THREE.MathUtils.lerp(fill.intensity, colors.ambient, blend)
    scene.environmentIntensity = THREE.MathUtils.lerp(scene.environmentIntensity, colors.environment, blend)
    fog.color.lerp(target.setHex(colors.fog), blend)
    fog.density = THREE.MathUtils.lerp(fog.density, colors.haze, blend)

    if (!quiet) this.elapsed += dt * (1 + pulse * 0.23)
    for (const item of this.particles) {
      item.weight = THREE.MathUtils.lerp(item.weight, item.preset === album.theme.particle ? 1 : 0, blend)
      item.mesh.visible = item.weight > 0.003
      item.uniforms.clockTime.value = this.elapsed
      item.uniforms.opacity.value = item.weight * item.alpha * (1 + pulse * 0.18)
    }
    architecture.update(quiet ? 0 : dt, pulse, bass, this.baked)
    this.started = true
  }

  dispose() {
    if (this.scene.fog === this.fog) this.scene.fog = null
    this.key.dispose()
    this.fill.dispose()
  }
}
