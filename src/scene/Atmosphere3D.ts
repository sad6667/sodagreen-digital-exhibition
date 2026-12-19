import * as THREE from 'three'
import type { AlbumEntry, ParticlePreset } from '../types/exhibition'
import type { GalleryArchitecture } from './GalleryArchitecture'
import { particleMap, type SpriteKind } from './proceduralMaps'

const lighting = {
  pollen: {
    sky: 0x81c7ba, horizon: 0xd2dfbf, fog: 0xe2e6d2, haze: 0.023,
    light: 0xffe3ac, sun: [-5, 8, 6], direct: 1.45, ambient: 0.91, environment: 0.49,
  },
  heat: {
    sky: 0x181126, horizon: 0x61291d, fog: 0x482023, haze: 0.037,
    light: 0xff7533, sun: [-8, 6, -4], direct: 1.45, ambient: 0.55, environment: 0.21,
  },
  leaves: {
    sky: 0xcf8760, horizon: 0xffdc94, fog: 0xe3a26e, haze: 0.033,
    light: 0xffae57, sun: [-9, 4, -6], direct: 2.4, ambient: 0.98, environment: 0.49,
  },
  snow: {
    sky: 0x11244f, horizon: 0x6595c9, fog: 0x5078a4, haze: 0.045,
    light: 0xa4d2ff, sun: [4, 7, -6], direct: 1.16, ambient: 0.94, environment: 0.36,
  },
  firefly: {
    sky: 0x152933, horizon: 0x496969, fog: 0x29464c, haze: 0.036,
    light: 0xffdea3, sun: [5, 8, 2], direct: 1.08, ambient: 0.85, environment: 0.32,
  },
  rain: {
    sky: 0x536778, horizon: 0xacc4c7, fog: 0x91aeb6, haze: 0.044,
    light: 0xd1efff, sun: [-2, 7, 3], direct: 1.15, ambient: 1.05, environment: 0.48,
  },
  pond: {
    sky: 0x081b23, horizon: 0x29706a, fog: 0x114948, haze: 0.046,
    light: 0x59ddc8, sun: [6, 5, 6], direct: 1, ambient: 0.8, environment: 0.26,
  },
  morning: {
    sky: 0x7aa9a2, horizon: 0xd8edc6, fog: 0xb5cdb8, haze: 0.032,
    light: 0xffedbf, sun: [6, 7, -2], direct: 1.72, ambient: 1.05, environment: 0.54,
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
    vec3 p = vec3(seed.x, 0.4 + (1.0 - cycle) * 9.1, seed.y);
    vOpacity = smoothstep(0.0, 0.08, cycle) * (1.0 - smoothstep(0.86, 1.0, cycle));
    #if defined(SPLASH)
      p.y = length(p.xz) < 5.4 ? 0.021 : 0.008;
      p.xz += vec2(position.x, -position.y) * (0.04 + cycle * 0.68);
      vOpacity = 1.0 - smoothstep(0.0, 0.28, cycle);
    #elif defined(RAIN)
      p.y = 9.5 * (1.0 - cycle);
      p.x -= p.y * 0.17;
      p += position.y * size * vec3(-0.17, 1.0, 0.0);
      vOpacity = smoothstep(0.0, 0.12, cycle);
    #elif defined(HEAT)
      p.y = 0.4 + cycle * 9.1;
      p.x += 0.35 * sin(angle);
      vOpacity *= 0.76 + 0.24 * cos(angle * 3.0);
    #elif defined(FIREFLY)
      p.y = 4.95 + 4.15 * sin(seed.z * 6.2831853 + 0.17 * t);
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
  const drops = seeds(2600)
  return [
    layer('pollen', seeds(1250), 0.026, 0.067, 0.85, 0xffbb43, 0xfff9bb),
    layer('petal', seeds(240), 0.045, 0.16, 0.91, 0xffb7a1, 0xfff7d9),
    layer('heat', seeds(1360), 0.105, 0.105, 0.86, 0xf53f0c, 0xffb545),
    layer('leaves', seeds(415), 0.086, 0.23, 0.97, 0x8d2f16, 0xff9426),
    layer('snow', seeds(2050), 0.066, 0.086, 0.86, 0xbbdfff, 0xffffff),
    layer('rain', drops, 0.91, 0.43, 0.34, 0x8cbccd, 0xeeffff),
    layer('splash', drops, 0.91, 0, 0.37, 0x9bc1ce, 0xebffff),
    layer('firefly', seeds(960), 0, 0.124, 0.93, 0xa9ff93, 0xffd67c),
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
  private started = false
  private elapsed = 0

  constructor(private readonly scene: THREE.Scene, private readonly architecture: GalleryArchitecture) {
    scene.fog = this.fog
    scene.add(this.key, this.fill)
    for (const { mesh } of this.particles) scene.add(mesh)
  }

  update(album: AlbumEntry, dt: number, time: number, energy: number, bass: number, quiet: boolean) {
    const { architecture, key, fill, scene, fog, target } = this
    const colors = climate(album)
    const blend = this.started && !quiet ? 1 - Math.exp(-3.65 * dt) : 1
    const pulse = quiet ? 0 : energy
    architecture.zenith.lerp(target.setHex(colors.sky), blend)
    architecture.horizon.lerp(target.setHex(colors.horizon), blend)
    architecture.lightTint.lerp(target.setHex(colors.light), blend)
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
    architecture.update(quiet ? 0 : dt, time, pulse, quiet ? 0 : bass)
    this.started = true
  }

  dispose() {
    if (this.scene.fog === this.fog) this.scene.fog = null
    this.key.dispose()
    this.fill.dispose()
  }
}
