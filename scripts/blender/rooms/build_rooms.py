"""无头构建并 Cycles OptiX 烘焙 v6.0 独立主题展室，导出按需懒加载 GLB 与审模渲染图。

运行示例（Windows PowerShell）：
  & "D:\\blender.exe" --background --factory-startup --python scripts/blender/rooms/build_rooms.py -- --batch 1
  & "D:\\blender.exe" --background --factory-startup --python scripts/blender/rooms/build_rooms.py -- --room spring-daylight --preview
"""
from pathlib import Path
from time import perf_counter
import sys
import bpy
from mathutils import Vector

ROOMS_DIR = Path(__file__).resolve().parent
BLENDER_DIR = ROOMS_DIR.parent
ROOT = BLENDER_DIR.parent.parent
sys.path.insert(0, str(BLENDER_DIR))
sys.path.insert(0, str(ROOMS_DIR))

import finishes
import lighting
import plinth_hero
import bake_and_export as bae
from surfaces import Atlas
from seasons_rooms import BATCH_1
from early_rooms import BATCH_2
from v7_showcase import V7_PILOT
from v7_seasons import V7_SEASONS
from v7_early import V7_EARLY
from v7_classic import V7_CLASSIC

BATCHES = {
    '1': BATCH_1,
    '2': BATCH_2,
    'all': BATCH_1 + BATCH_2,
    'v7_pilot': V7_PILOT,
    'v7_seasons': V7_SEASONS,
    'v7_early': V7_EARLY,
    'v7_classic': V7_CLASSIC,
}


def mount_review_plinth(m, album_id, custom_cabinet=False):
    """在原点 (0, 0, 0) 放置真实英雄黑胶展台与对应高清专辑封面，仅用于 Cycles 审模构图，不导出进房间 GLB。"""
    pond = album_id == 'pond-fables'
    base = plinth_hero.build(pond, m)
    base.location = (0.0, 0.0, 0.0)
    if custom_cabinet:
        # 与前端 AlbumPlinth3D(customCabinet=true) 100% 同步：隐藏旧洞石/玄武岩柜身，仅保留唱机与封套模组
        hidden_names = {'TravertineCabinet', 'BasaltIsland', 'IslandRecess', 'BrassLInlay', 'BrassKickplate', 'KickplateLight'}
        for obj in base.children_recursive:
            if obj.name in hidden_names:
                obj.hide_render = True
                obj.hide_viewport = True
    cover_path = ROOT / 'public' / 'covers' / f'{album_id}.jpg'
    if cover_path.exists():
        img = bpy.data.images.load(str(cover_path), check_existing=True)
        for obj in base.children_recursive:
            if obj.name.endswith('SleeveFront') and obj.active_material:
                mat = obj.active_material.copy()
                obj.material_slots[0].link = 'OBJECT'
                obj.material_slots[0].material = mat
                tree = mat.node_tree
                tex = tree.nodes.new('ShaderNodeTexImage')
                tex.image = img
                tree.links.new(tex.outputs['Color'], tree.nodes.get('Principled BSDF').inputs['Base Color'])
    return base


def render_review_shot(scene, cam_pos, cam_target, lens, out_path, preview=False, shift_y=0.0, render_samples=96):
    camera = bpy.data.cameras.new('RoomReviewCam')
    cam_obj = bpy.data.objects.new('RoomReviewCamObj', camera)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    cam_obj.location = Vector(cam_pos)
    lighting.aim(cam_obj, cam_target)
    camera.lens = lens
    camera.shift_y = shift_y
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 75 if preview else 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 96
    scene.cycles.samples = 28 if preview else render_samples
    scene.cycles.use_adaptive_sampling = False
    scene.render.filepath = str(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)


def bake_room_atlas(scene, atlas, destination, samples=128):
    """独立展室高采样 Lightmap 烘焙（支持自动断开高频枯山水微观法线以根除摩尔纹锯齿）。"""
    import numpy as np
    t0 = perf_counter()
    # 烘焙前临时断开标记了 bake_flat_normal 的材质微观法线（如枯山水 4.5mm 细沙纹），烘完还原供实时渲染使用
    muted_links = []
    for mat in bpy.data.materials:
        if mat.get('bake_flat_normal') and mat.node_tree:
            bsdf = mat.node_tree.nodes.get('Principled BSDF')
            if bsdf and bsdf.inputs['Normal'].is_linked:
                for link in list(bsdf.inputs['Normal'].links):
                    muted_links.append((mat.node_tree, link.from_socket, link.to_socket))
                    mat.node_tree.links.remove(link)
    try:
        bae.select(atlas.objects)
        scene.world.light_settings.distance = 0.65
        diffuse = bae.bake_pass(scene, atlas, 'DIFFUSE', samples)
        ao = bae.bake_pass(scene, atlas, 'AO', 48)
        values = diffuse * (0.76 + 0.24 * ao)
        # 对非矩形多边形（如圆盘 planar_fan）矩形盒内未命中死角先做金字塔外推填充，根除 Mipmap 与 OIDN 黑边
        valid_texels = values.max(axis=2) > 1e-5
        sample_mask = atlas.mask & valid_texels
        peak = values.max(axis=2)
        scale = max(1.0, float(np.percentile(peak[sample_mask if sample_mask.any() else atlas.mask], 99.7)) / 0.63)
        for obj in atlas.objects:
            obj['lightMapScale'] = scale
        values /= scale
        over = np.maximum(peak / scale - 0.65, 0)
        values *= ((0.65 + 0.19 * over / (0.19 + over)) / (0.65 + over))[:, :, None]
        # 有效纹素保留极低暗部底光（0.022），彻底根除暗室墙脚与吊顶在 WebGL Mipmap 下渗纯黑脏边
        values[valid_texels] = np.maximum(values[valid_texels], 0.022)
        bae.fill_gutters(values, valid_texels)
        out = destination / 'lightmaps' / (atlas.name + '.webp')
        out.parent.mkdir(parents=True, exist_ok=True)
        bae.denoise_map(values, out, atlas)
        bae.check_webp(out, atlas.mask)
        print(f'BAKE {atlas.name} {out.stat().st_size} bytes {perf_counter()-t0:.2f}s scale={scale:.4f} spp={samples}', flush=True)
    finally:
        for tree, src, dst in muted_links:
            tree.links.new(src, dst)


def build_one(shot_name, album_id, builder, destination, render_dir, preview=False):
    t0 = perf_counter()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    lighting.device(scene)
    m = finishes.palette()
    atlas = Atlas(album_id, 2048)

    room_root, shadowless_objects, cam_spec = builder(scene, m, atlas)
    cam_pos, cam_target, lens, exposure, bake_samples = cam_spec[:5]
    shift_y = cam_spec[5] if len(cam_spec) > 5 else 0.0
    render_samples = cam_spec[6] if len(cam_spec) > 6 else 96
    extra_shots = cam_spec[7] if len(cam_spec) > 7 else ()
    scene.view_settings.exposure = exposure
    room_objects = [room_root, *room_root.children_recursive]

    # 1. 烘焙房间建筑 2K Cycles OptiX Lightmap（不含展台，确保展室纯粹独立）
    # 仅对纯贴面暗缝/对拉孔与透明玻璃临时关阴影；标记 hide_in_bake 的薄地毯/落叶彻底隐藏避免 AO 黑框与黑芝麻鬼影！
    if not preview:
        atlas.pack()
        hidden_in_bake = []
        try:
            for obj in shadowless_objects:
                obj.visible_shadow = False
                if obj.get('hide_in_bake'):
                    hidden_in_bake.append(obj)
                    obj.hide_render = True
            bake_room_atlas(scene, atlas, destination, samples=bake_samples)
        finally:
            for obj in shadowless_objects:
                obj.visible_shadow = True
            for obj in hidden_in_bake:
                obj.hide_render = False
        glb_path = destination / f'{album_id}.glb'
        bae.export_glb(room_objects, glb_path)
        lm_path = destination / 'lightmaps' / f'{album_id}.webp'
        total_mb = (glb_path.stat().st_size + lm_path.stat().st_size) / (1024 * 1024)
        print(f'ROOM_EXPORT {album_id}: glb={glb_path.stat().st_size}B lm={lm_path.stat().st_size}B total={total_mb:.2f}MB', flush=True)

    # 2. 临时放置真实英雄黑胶展台，渲染 1280×720 Cycles 实景审模图（透明玻璃与贴面缝与烘焙保持一致）
    mount_review_plinth(m, album_id, custom_cabinet=bool(room_root.get('custom_plinth')))
    for obj in shadowless_objects:
        if obj.get('always_shadowless'):
            obj.visible_shadow = False
    bpy.context.view_layer.update()
    shot_path = render_dir / f'{shot_name}.jpg'
    render_review_shot(scene, cam_pos, cam_target, lens, shot_path, preview=preview, shift_y=shift_y, render_samples=render_samples)
    for ex_name, ex_pos, ex_target, ex_lens in extra_shots:
        ex_path = render_dir / f'{ex_name}.jpg'
        render_review_shot(scene, ex_pos, ex_target, ex_lens, ex_path, preview=preview, shift_y=0.0, render_samples=max(64, render_samples // 2))
    print(f'ROOM_DONE {album_id} -> {shot_path.name} in {perf_counter() - t0:.2f}s', flush=True)


def run():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    preview = '--preview' in args
    only_rooms = set(args[args.index('--room') + 1].split(',')) if '--room' in args else None
    batch_key = args[args.index('--batch') + 1] if '--batch' in args else ('all' if only_rooms else '1')
    targets = BATCHES.get(batch_key)
    if targets is None:
        raise ValueError(f'未知 batch 参数: {batch_key}，可选 {list(BATCHES)}')
    destination = ROOT / 'public' / 'rooms'
    render_dir = ROOT / 'docs' / 'blender-renders' / 'rooms'
    if '--out-dir' in args:
        custom_dir = Path(args[args.index('--out-dir') + 1])
        if not custom_dir.is_absolute():
            custom_dir = ROOT / custom_dir
        destination = custom_dir
        render_dir = custom_dir
    destination.mkdir(parents=True, exist_ok=True)
    render_dir.mkdir(parents=True, exist_ok=True)

    for shot_name, album_id, builder in targets:
        if only_rooms and album_id not in only_rooms:
            continue
        build_one(shot_name, album_id, builder, destination, render_dir, preview=preview)


if __name__ == '__main__':
    run()
