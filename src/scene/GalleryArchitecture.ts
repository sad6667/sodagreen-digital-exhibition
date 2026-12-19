import * as THREE from 'three'
import { Reflector } from 'three/examples/jsm/objects/Reflector.js'
import { pavementMap, stoneMap } from './proceduralMaps'

const radius = 18.2
const roof = 9.4
const tau = Math.PI * 2

const output = `
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
`

function skyDome(top: THREE.Color, horizon: THREE.Color, light: THREE.Color, sun: THREE.Vector3) {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      zenith: { value: top }, horizon: { value: horizon },
      lightTint: { value: light }, sun: { value: sun },
    },
    vertexShader: `
      varying vec3 vRay;
      void main() {
        vRay = position;
        gl_Position = projectionMatrix * viewMatrix * vec4(position + cameraPosition, 1.0);
      }
    `,
    fragmentShader: `
      varying vec3 vRay;
      uniform vec3 zenith, horizon, lightTint, sun;
      void main() {
        vec3 ray = normalize(vRay);
        vec3 sky = mix(horizon, zenith, smoothstep(-0.14, 0.43, ray.y));
        float halo = max(0.0, dot(ray, normalize(sun)));
        sky += lightTint * (0.46 * pow(halo, 8.0) + 1.3 * pow(halo, 130.0));
        gl_FragColor = vec4(sky, 1.0);
        ${output}
      }
    `,
  })
}

function lightShaft(tint: THREE.Color) {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.BackSide,
    blending: THREE.AdditiveBlending,
    uniforms: { tint: { value: tint } },
    vertexShader: `
      varying vec3 vNormal, vView;
      varying vec2 vUv;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vView = -mv.xyz;
        vNormal = normalMatrix * normal;
        vUv = uv;
        gl_Position = projectionMatrix * mv;
      }
    `,
    fragmentShader: `
      uniform vec3 tint;
      varying vec3 vNormal, vView;
      varying vec2 vUv;
      void main() {
        float fresnel = pow(1.0 - abs(dot(normalize(vNormal), normalize(vView))), 2.0);
        float streaks = 0.86 + 0.08 * sin(144.51326 * vUv.x) + 0.06 * cos(50.26548 * vUv.x);
        float fade = smoothstep(0.0, 0.22, vUv.y) * (0.065 + 0.24 * vUv.y * vUv.y);
        if (length(cameraPosition.xz) < 5.4) fade *= 0.12;
        gl_FragColor = vec4(tint, fade * (1.0 - fresnel) * streaks);
        ${output}
      }
    `,
  })
}

function ripples(tint: THREE.Color) {
  return new THREE.ShaderMaterial({
    uniforms: { tint: { value: tint }, phase: { value: 0 }, pulse: { value: 0 } },
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    vertexShader: `
      varying vec2 vPoint;
      void main() {
        vPoint = position.xy;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 tint;
      uniform float phase, pulse;
      varying vec2 vPoint;
      void main() {
        float r = length(vPoint);
        float wave = 0.5 + 0.5 * cos(8.0 * r - phase);
        float crest = pow(wave, 18.0) * smoothstep(0.0, 0.55, r) * (1.0 - smoothstep(3.5, 5.4, r));
        float edge = smoothstep(5.21, 5.4, r);
        gl_FragColor = vec4(tint, 0.35 * edge + (0.075 + 0.32 * pulse) * crest);
        ${output}
      }
    `,
  })
}

function poolReflection() {
  const reflector = new Reflector(new THREE.CircleGeometry(5.4, 160), {
    color: 0xaac5bf, textureWidth: 384, textureHeight: 384, multisample: 0, clipBias: 0.003,
    shader: {
      uniforms: { color: { value: null }, textureMatrix: { value: null }, tDiffuse: { value: null } },
      vertexShader: `
        uniform mat4 textureMatrix;
        varying vec4 projected;
        void main() {
          projected = textureMatrix * vec4(position, 1.0);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: `
        uniform sampler2D tDiffuse;
        uniform vec3 color;
        varying vec4 projected;
        void main() {
          gl_FragColor = vec4(texture2DProj(tDiffuse, projected).rgb * color, 0.76);
          ${output}
        }
      `,
    },
  })
  reflector.rotation.x = -Math.PI / 2
  reflector.position.y = 0.012
  reflector.renderOrder = -3
  const material = reflector.material as THREE.ShaderMaterial
  material.transparent = true

  // 默认包围球向上延伸 5.4 米，镜头背向水池时也可能入镜。按水平圆盘再裁剪一次。
  const reflect = reflector.onBeforeRender
  const frustum = new THREE.Frustum()
  const matrix = new THREE.Matrix4()
  reflector.onBeforeRender = function (...args) {
    const camera = args[2]
    matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)
    frustum.setFromProjectionMatrix(matrix)
    for (const plane of frustum.planes) {
      const extent = 5.4 * Math.hypot(plane.normal.x, plane.normal.z)
      if (plane.distanceToPoint(reflector.position) < -extent) return
    }
    reflect.apply(reflector, args)
  }
  return reflector
}

export class GalleryArchitecture {
  readonly zenith = new THREE.Color()
  readonly horizon = new THREE.Color()
  readonly lightTint = new THREE.Color()
  readonly sun = new THREE.Vector3()
  private readonly waves = ripples(this.lightTint)
  private readonly reflection = poolReflection()
  private readonly rings: THREE.Mesh[] = []
  private readonly batches: THREE.InstancedMesh[] = []

  constructor(scene: THREE.Scene) {
    const stone = stoneMap()
    stone.repeat.set(9, 9)
    const concrete = new THREE.MeshStandardMaterial({
      color: 0xded7c8, roughness: 0.93, roughnessMap: stone, side: THREE.DoubleSide,
      bumpMap: stone, bumpScale: 0.009,
    })
    const brass = new THREE.MeshStandardMaterial({ color: 0xd6ac70, metalness: 0.84, roughness: 0.32 })
    const luminous = new THREE.MeshBasicMaterial({ color: 0xffebbf, side: THREE.DoubleSide })
    const floor = new THREE.MeshStandardMaterial({
      map: pavementMap(radius, 13.5), color: 0xb8b3a9, metalness: 0.13,
      roughness: 0.52, roughnessMap: stone, bumpMap: stone, bumpScale: 0.005,
    })

    function place(geometry: THREE.BufferGeometry, material: THREE.Material, y: number) {
      const mesh = new THREE.Mesh(geometry, material)
      mesh.position.y = y
      scene.add(mesh)
      return mesh
    }
    function annulus(inner: number, outer: number, y: number, material: THREE.Material) {
      place(new THREE.RingGeometry(inner, outer, 192), material, y).rotation.x = -Math.PI / 2
    }
    place(new THREE.SphereGeometry(60, 48, 32), skyDome(this.zenith, this.horizon, this.lightTint, this.sun), 0)

    // 地坪从池边开始，中心留给深石池底、半透明镜面和水波。
    annulus(5.4, radius, 0, floor)
    annulus(5.4, 5.46, 0.003, brass)
    annulus(6.18, 6.21, 0.003, brass)
    annulus(11.97, 12, 0.003, brass)
    const bed = new THREE.MeshStandardMaterial({ color: 0x13282b, roughnessMap: stone })
    const water = new THREE.MeshStandardMaterial({
      color: 0x345557, metalness: 0.42, roughness: 0.09, transparent: true, opacity: 0.49,
      bumpMap: stone, bumpScale: 0.003,
    })
    place(new THREE.CircleGeometry(5.4, 160), bed, -0.04).rotation.x = -Math.PI / 2
    scene.add(this.reflection)
    const mirror = place(new THREE.CircleGeometry(5.4, 160), water, 0.015)
    mirror.rotation.x = -Math.PI / 2
    mirror.renderOrder = -2
    const surface = place(new THREE.CircleGeometry(5.4, 160), this.waves, 0.017)
    surface.rotation.x = -Math.PI / 2
    surface.renderOrder = -1

    // 立柱相对展台错开半个柱距，弧墙之间留出通高的天光缝隙。
    const columns = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.13, 0.16, roof, 16), concrete, 24)
    const bases = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.165, 0.165, 0.24, 16), brass, 24)
    const walls = new THREE.InstancedMesh(
      new THREE.CylinderGeometry(radius, radius, 6.3, 16, 1, true, -0.155, 0.31), concrete, 12,
    )
    const matrix = new THREE.Matrix4()
    for (let i = 0; i < 24; i++) {
      const angle = tau * (i + 0.5) / 24
      const x = Math.sin(angle) * 17.95
      const z = Math.cos(angle) * 17.95
      columns.setMatrixAt(i, matrix.makeTranslation(x, roof / 2, z))
      bases.setMatrixAt(i, matrix.makeTranslation(x, 0.12, z))
      if (i % 2 === 0) walls.setMatrixAt(i / 2, matrix.makeRotationY(tau * i / 24).setPosition(0, 3.15, 0))
    }
    this.batches.push(columns, bases, walls)
    scene.add(...this.batches)

    annulus(5, 18.5, roof, concrete)
    annulus(5.07, 5.14, roof - 0.008, luminous)
    annulus(5.17, 5.21, roof - 0.008, brass)
    annulus(16.25, 16.32, roof - 0.008, luminous)
    place(new THREE.CylinderGeometry(5, 5, 0.66, 160, 1, true), concrete, roof + 0.33)
    place(new THREE.CylinderGeometry(4.97, 5.39, roof, 80, 1, true), lightShaft(this.lightTint), roof / 2)

    const glass = new THREE.MeshStandardMaterial({
      color: 0xe1f3f7, roughness: 0.27, transparent: true, opacity: 0.64,
      emissive: 0xc8e8ff, emissiveIntensity: 0.42,
    })
    for (const [index, size] of [2.48, 2.93, 3.36].entries()) {
      const material = index === 1 ? glass : brass
      const hoop = place(new THREE.TorusGeometry(size, index === 1 ? 0.029 : 0.021, 8, 160), material, 4.3)
      const marker = new THREE.Mesh(new THREE.SphereGeometry(0.066, 12, 8), luminous)
      marker.position.x = size
      hoop.add(marker)
      this.rings.push(hoop)
    }
  }

  update(dt: number, time: number, energy: number, bass: number) {
    this.waves.uniforms.phase.value += dt * (0.55 + 3.8 * bass)
    this.waves.uniforms.pulse.value = bass
    for (const [i, ring] of this.rings.entries()) {
      const spin = i === 1 ? -0.12 : 0.08
      ring.rotation.set(1.22 + i * 0.3, time * spin + i * 2, time * 0.13 + i, 'YXZ')
      ring.scale.setScalar(1 + energy * 0.025)
    }
  }

  dispose() {
    // 镜池的渲染目标独立于场景树统一回收的材质与几何体。
    this.reflection.getRenderTarget().dispose()
    const material = this.reflection.material as THREE.ShaderMaterial
    material.uniforms.tDiffuse.value = null
    // 实例缓冲区独立于 geometry，由 InstancedMesh 自己释放。
    for (const batch of this.batches) batch.dispose()
  }
}
