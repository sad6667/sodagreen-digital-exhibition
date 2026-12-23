import * as THREE from 'three'
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { coverImageUrl } from '../components/exhibition/CoverArt'
import { itinerary } from './galleryLayout'

export async function loadMuseum(anisotropy: number, progress: (percent: number) => void, signal: AbortSignal) {
  const manager = new THREE.LoadingManager()
  const draco = new DRACOLoader(manager).setDecoderPath('/draco/')
  const models = new GLTFLoader(manager).setDRACOLoader(draco)
  const textures = new THREE.TextureLoader(manager)
  let completed = 0
  const coverCount = itinerary.reduce((count, album) => count + (album.reissue ? 2 : 1), 0)

  function advance(weight: number) {
    completed += weight
    if (!signal.aborted) progress(Math.round(completed))
  }

  async function model(name: string, weight: number) {
    const { scene } = await models.loadAsync('/models/' + name + '.glb')
    advance(weight)
    return scene
  }

  async function texture(url: string, channel: number, weight: number) {
    const map = await textures.loadAsync(url)
    map.flipY = false
    map.channel = channel
    map.colorSpace = THREE.SRGBColorSpace
    if (channel === 0) map.anisotropy = anisotropy
    advance(weight)
    return map
  }

  async function building() {
    const architecture = await model('museum_architecture', 38)
    const paths = new Set<string>()
    architecture.traverse(node => {
      if (node.userData.lightMap) paths.add(node.userData.lightMap)
    })
    const lightMaps = new Map<string, THREE.Texture>()
    await Promise.all(Array.from(paths, async path => {
      lightMaps.set(path, await texture('/models/' + path, 1, 18 / paths.size))
    }))
    return { architecture, lightMaps }
  }

  async function load() {
    const [hall, standard, pond, covers] = await Promise.all([
      building(), model('plinth_standard', 9), model('plinth_pond', 9),
      Promise.all(itinerary.map(album => Promise.all([
        texture(coverImageUrl(album), 0, 20 / coverCount),
        album.reissue ? texture(coverImageUrl(album, true), 0, 20 / coverCount) : undefined,
      ]))),
    ])
    return { ...hall, standard, pond, covers }
  }

  // GLTFLoader 遇到内嵌纹理解码错误可能继续返回场景。此时也要切回完整的二维展馆。
  const failure = new Promise<never>((_, reject) => {
    manager.onError = url => reject(new Error('展馆资源载入失败 ' + url))
    signal.addEventListener('abort', () => reject(signal.reason), { once: true })
  })
  let timer: number | undefined
  const timeout = new Promise<never>((_, reject) => {
    timer = window.setTimeout(() => reject(new Error('展馆资源载入超时')), 60000)
  })
  try {
    return await Promise.race([load(), failure, timeout])
  } catch (error) {
    manager.abort()
    throw error
  } finally {
    window.clearTimeout(timer)
    draco.dispose()
  }
}
