import * as THREE from 'three'
import { WaterMirror } from './WaterMirror'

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
        // 取光栅后方虚拟远景圆柱的交点，竹影与地平线随视点产生视差。
        vec3 sky = mix(horizon, zenith, smoothstep(0.01, 0.78, ray.y));
        vec2 dir = ray.xz / max(0.0001, length(ray.xz));
        float k = dot(cameraPosition.xz, dir);
        float d = sqrt(max(0.0, k*k + 729.0 - dot(cameraPosition.xz, cameraPosition.xz))) - k;
        vec2 garden = cameraPosition.xz + dir * d;
        float y = cameraPosition.y + d * ray.y / max(0.0001, length(ray.xz));
        float grove = smoothstep(0.91, 0.98, dot(garden / 27.0, vec2(0.5, -0.8660254)));
        float leaves = 0.47 * sin(garden.x * 1.9) + 0.18 * cos(garden.x * 6.7);
        float haze = 1.0 - smoothstep(0.4, 5.8, y + leaves);
        sky *= mix(vec3(1.0), vec3(0.29, 0.49, 0.31), grove * haze);
        sky *= 1.48;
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
        float fresnel = pow(max(0.0, 1.0 - abs(dot(normalize(vNormal), normalize(vView)))), 2.0);
        float streaks = 0.86 + 0.08 * sin(144.51326 * vUv.x) + 0.06 * cos(50.26548 * vUv.x);
        float fade = smoothstep(0.0, 0.22, vUv.y) * (0.027 + 0.083 * vUv.y * vUv.y);
        fade *= mix(0.16, 1.0, smoothstep(5.8, 7.4, length(cameraPosition.xz)));
        gl_FragColor = vec4(tint, fade * (1.0 - fresnel) * streaks);
        ${output}
      }
    `,
  })
}

function bindLighting(model: THREE.Group, lightMaps: Map<string, THREE.Texture>) {
  const baked: { material: THREE.MeshStandardMaterial, scale: number }[] = []
  model.traverse(node => {
    const { lightMap: path, lightMapScale: scale } = node.userData
    if (!path) return
    const texture = lightMaps.get(path)
    if (!texture || !Number.isFinite(scale) || scale <= 0) throw new Error(`无效光照图或倍率 ${path}`)

    // glTF 多材质节点由 GLTFLoader 拆为 Group 和多个 Mesh，extras 留在 Group。
    node.traverse(child => {
      if (!(child instanceof THREE.Mesh)) return
      if (!child.geometry.hasAttribute('uv1')) throw new Error(`缺少烘焙 UV ${node.name}`)
      const bind = (source: THREE.Material) => {
        if (!(source instanceof THREE.MeshStandardMaterial)) throw new Error(`光照材质异常 ${node.name}`)
        const material = source.clone()
        material.lightMap = texture
        material.lightMapIntensity = scale
        // Cycles 已烤入直射与间接光。只压低重复的动态漫射，保留凹凸、镜面与季节色温。
        if (node.name !== 'BlackPassage') material.onBeforeCompile = shader => {
          shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_maps>', `
            reflectedLight.directDiffuse *= 0.32;
            irradiance *= 0.32;
            #include <lights_fragment_maps>
            iblIrradiance *= 0.32;
          `)
        }
        // 接光斜面与天光井的亮度分布已在同一张 UV1 图内，复用它保留灯槽两端衰减。
        if (node.name === 'BlackPassage') {
          if (material.name === 'Honed sill') {
            material.emissiveMap = texture
            material.emissive.setRGB(3.5, 1.5, 0.56)
          } else if (material.name === 'concrete') {
            material.emissive.setRGB(1.5, 1.8, 2.1)
          }
        }
        baked.push({ material, scale })
        return material
      }
      child.material = Array.isArray(child.material) ? child.material.map(bind) : bind(child.material)
    })
  })
  // 门外补板没有第二套 UV，单独收暗，避免与烘焙过的环形铺地形成亮楔。
  model.getObjectByName('PassageReturns')?.traverse(node => {
    if (!(node instanceof THREE.Mesh) || node.material.name !== 'Honed limestone') return
    node.material = node.material.clone()
    node.material.color.multiplyScalar(0.49)
  })
  return baked
}

// 春冬沿用 GLB 水面轮廓、涂层与细波法线。以透明混合露出池底，
// 避免透射材质为主相机和每台反射相机额外重绘一次全场。
function softenGlass(model: THREE.Group) {
  model.traverse(node => {
    if (!(node instanceof THREE.Mesh)) return
    for (const material of [node.material].flat()) {
      if (!(material instanceof THREE.MeshPhysicalMaterial)) continue
      if (material.name === 'Clerestory') {
        material.opacity = 0.17
      } else if (material.name === 'Spring channel') {
        material.opacity = 0.43
        material.envMapIntensity = 1.35
      } else if (material.name === 'Obsidian water') {
        material.opacity = 0.74
        material.color.setRGB(0.047, 0.064, 0.072)
        material.envMapIntensity = 1.48
      } else continue
      material.transmission = 0
      material.transparent = true
      material.depthWrite = false
      material.forceSinglePass = true
    }
  })
}

export class GalleryArchitecture {
  readonly zenith = new THREE.Color()
  readonly horizon = new THREE.Color()
  readonly lightTint = new THREE.Color()
  readonly waterTint = new THREE.Color()
  readonly sun = new THREE.Vector3()
  private readonly water: WaterMirror
  private readonly baked: ReturnType<typeof bindLighting>

  constructor(scene: THREE.Scene, model: THREE.Group, lightMaps: Map<string, THREE.Texture>) {
    scene.add(model)
    this.baked = bindLighting(model, lightMaps)
    softenGlass(model)
    this.water = new WaterMirror(model)
    const sky = new THREE.Mesh(new THREE.SphereGeometry(60, 48, 24),
      skyDome(this.zenith, this.horizon, this.lightTint, this.sun))
    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(6.59, 6.18, 5.8, 96, 1, true),
      lightShaft(this.lightTint))
    shaft.position.y = 2.9
    scene.add(sky, shaft)
  }

  resize(mobile: boolean) {
    this.water.resize(mobile)
  }

  update(dt: number, energy: number, bass: number, light: number) {
    for (const { material, scale } of this.baked) material.lightMapIntensity = scale * light
    this.water.update(this.waterTint, dt, energy, bass)
  }

  dispose() {
    this.water.dispose()
  }
}
