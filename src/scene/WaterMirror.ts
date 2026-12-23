import * as THREE from 'three'
import { Reflector } from 'three/examples/jsm/objects/Reflector.js'

const shader = {
  name: 'GalleryWater',
  uniforms: {
    textureMatrix: { value: null }, tDiffuse: { value: null }, color: { value: null },
    ink: { value: 0 }, phase: { value: 0 }, pulse: { value: 0 },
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
      float r = length(point);
      float wave = r * 8.4 - phase;
      float weight = smoothstep(0.35, 0.85, r) * (1.0 - smoothstep(2.2, mix(6.2, 3.9, ink), r));
      vec2 grain = texture2D(normalMap, point / 3.5 + vec2(0.0014, 0.003) * phase).xy - 0.5;
      vec2 ripple = point / max(r, 0.01) * sin(wave) * weight;
      vec2 uv = projected.xy / projected.w + 0.009 * grain + ripple * (0.0006 + pulse * 0.003);
      vec3 mirror = texture2D(tDiffuse, uv).rgb;
      float grazing = pow(1.0 - clamp(normalize(toEye).y, 0.0, 1.0), 3.0);
      float crest = pow(0.5 + 0.5 * cos(wave), 9.0) * weight;
      vec3 surface = mirror * color * mix(0.93, 0.68, ink);
      surface += mix(color, vec3(0.07, 0.86, 0.71), ink) * crest * (0.003 + 0.067 * pulse);
      // 俯视时能透见水院石板，掠射角逐渐以倒影为主。
      gl_FragColor = vec4(surface, mix(0.33 + 0.6 * grazing, 0.93 + 0.06 * grazing, ink));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
}

function mirror(geometry: THREE.BufferGeometry, normal: THREE.Texture, ink: boolean) {
  const mesh = new Reflector(geometry, {
    shader, color: ink ? 0xc5dad9 : 0xffffff, multisample: 4, clipBias: 0.001,
  })
  mesh.name = ink ? 'PondReflection' : 'CourtReflection'
  mesh.rotation.x = -Math.PI / 2
  mesh.renderOrder = -1
  const material = mesh.material as THREE.ShaderMaterial
  material.transparent = true
  material.uniforms.ink.value = ink ? 1 : 0
  material.uniforms.normalMap.value = normal
  return mesh
}

export class WaterMirror {
  private readonly court: Reflector
  private readonly pond: Reflector

  constructor(model: THREE.Group) {
    const level = model.getObjectByName('WaterLevel')
    const water = model.getObjectByName('PondWater')
    const island = model.getObjectByName('Station_11')
    if (!level || !island || !(water instanceof THREE.Mesh) || !water.material.normalMap) {
      throw new Error('缺少水位、黑水池法线或孤岛定位节点')
    }

    const radius = level.userData.radius
    const normal = water.material.normalMap
    this.court = mirror(new THREE.CircleGeometry(radius, 480), normal, false)
    level.add(this.court)

    // 原始水池为弧形，随 PondFables 父组旋转。将水面变换至以孤岛为原点的 XY 平面，
    // 使 Reflector 的局部 +Z 与水面法线重合，同时保持 GLB 门槛、弧壁的真实边界。
    const center = water.worldToLocal(island.getWorldPosition(new THREE.Vector3()))
    const outline = water.geometry.clone()
    outline.computeBoundingBox()
    center.y = outline.boundingBox.min.y
    outline.translate(-center.x, -center.y, -center.z).rotateX(Math.PI / 2)
    this.pond = mirror(outline, normal, true)
    this.pond.position.copy(center)
    water.visible = false
    water.parent!.add(this.pond)

    this.limitReflection(this.court, this.pond, radius)
    this.limitReflection(this.pond, this.court)
  }

  private limitReflection(mesh: Reflector, other: Reflector, radius?: number) {
    const reflect = mesh.onBeforeRender
    const frustum = new THREE.Frustum()
    const matrix = new THREE.Matrix4()
    mesh.geometry.computeBoundingBox()
    mesh.onBeforeRender = function (...args) {
      // 平面包围球易误判，尤其是背向水院的近景。以局部水平圆盘或池面矩形再裁一次。
      const camera = args[2]
      matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).multiply(mesh.matrixWorld)
      frustum.setFromProjectionMatrix(matrix)
      if (radius !== undefined) {
        for (const { normal, constant } of frustum.planes) {
          if (constant < -radius * Math.hypot(normal.x, normal.y)) return
        }
      } else if (!frustum.intersectsBox(mesh.geometry.boundingBox!)) return

      // Reflector 自身只隐藏当前水面。同步隐藏另一块水镜，避免彼此递归渲染。
      const visible = other.visible
      other.visible = false
      try {
        reflect.apply(mesh, args)
      } finally {
        other.visible = visible
      }
    }
  }

  resize(mobile: boolean) {
    const courtSize = mobile ? 256 : 512
    const pondSize = mobile ? 256 : 768
    const samples = mobile ? 0 : 4
    const courtTarget = this.court.getRenderTarget()
    const pondTarget = this.pond.getRenderTarget()
    courtTarget.samples = samples
    pondTarget.samples = samples
    courtTarget.setSize(courtSize, courtSize)
    pondTarget.setSize(pondSize, pondSize)
  }

  update(tint: THREE.Color, dt: number, energy: number, bass: number) {
    const court = (this.court.material as THREE.ShaderMaterial).uniforms
    const pond = (this.pond.material as THREE.ShaderMaterial).uniforms
    court.color.value.copy(tint)
    pond.color.value.setHex(0xc5dad9).lerp(tint, 0.22)
    if (dt <= 0) return
    court.phase.value += dt * (0.58 + 3.6 * bass)
    court.pulse.value = THREE.MathUtils.damp(court.pulse.value, 0.8 * bass + 0.2 * energy, 9, dt)
    pond.phase.value = court.phase.value
    pond.pulse.value = court.pulse.value
  }

  dispose() {
    for (const mesh of [this.court, this.pond]) {
      const material = mesh.material as THREE.ShaderMaterial
      material.uniforms.tDiffuse.value = null
      mesh.getRenderTarget().dispose()
    }
  }
}
