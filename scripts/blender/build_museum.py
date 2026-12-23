"""从仓库根运行 D:\\blender.exe --background --factory-startup --python scripts/blender/build_museum.py"""
from math import pi
from pathlib import Path
from time import perf_counter
import sys
import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = HERE/'cache'
sys.path.insert(0, str(HERE))
import arch_atrium
import arch_pond
import arch_seasons
import nature_trees
import plinth_hero
import lighting
import finishes
from surfaces import Atlas, polar
from bake_and_export import bake, export_glb, verify

ALBUMS = ('spring-daylight', 'summer-fever', 'autumn-story', 'winter-endless',
          'sodagreen-self-titled', 'little-universe', 'incomparable-beauty',
          'sing-with-me', 'once-in-a-lifetime', 'what-is-troubling-you',
          'live-chronicles', 'pond-fables')


def exhibit(base, index):
    # 复用同一份网格，仅封套材质绑定在对象上。验模贴图不会被打进展台 GLB。
    root = bpy.data.objects.new('Exhibit_%02d' % index, None)
    bpy.context.collection.objects.link(root)
    root.location = polar(index*30, 13.5, 0)
    root.rotation_euler.z = -index*pi/6
    copies = {base: root}
    for part in base.children_recursive:
        child = part.copy()
        child.hide_render = False
        bpy.context.collection.objects.link(child)
        copies[part] = child
    for part, child in copies.items():
        if part == base:
            continue
        child.parent = copies[part.parent]
        if part.name.endswith('SleeveFront'):
            mat = part.active_material.copy()
            child.material_slots[0].link = 'OBJECT'
            child.material_slots[0].material = mat
            tree = mat.node_tree
            tex = tree.nodes.new('ShaderNodeTexImage')
            tex.image = bpy.data.images.load(str(ROOT/'public/covers'/(ALBUMS[index]+'.jpg')))
            tree.links.new(tex.outputs['Color'], tree.nodes.get('Principled BSDF').inputs['Base Color'])


def displays(m, destination):
    for pond, name in ((False, 'plinth_standard'), (True, 'plinth_pond')):
        base = plinth_hero.build(pond, m)
        if destination:
            export_glb([base, *base.children_recursive], destination/(name+'.glb'))
        for obj in (base, *base.children_recursive):
            obj.name = name+'_'+obj.name
            obj.hide_render = True
        for obj in base.children_recursive:
            for slot in obj.material_slots:
                mat = slot.material
                if mat not in m.values() and not mat.name.startswith(name+'_'):
                    mat.name = name+'_'+mat.name
        for i in ([11] if pond else range(11)):
            exhibit(base, i)


def run():
    start = perf_counter()
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    preview = '--preview' in args
    destination = None if preview else ROOT/'public/models'
    output = CACHE/'preview' if preview else ROOT/'docs/blender-renders'
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    lighting.device(scene)
    lighting.illuminate(scene)
    m = finishes.palette()
    atlases = {key: Atlas(key, 1024 if key == 'pond' else 2048)
               for key in ('pond', 'court', 'roof', 'east', 'gardens')}
    museum, mirror = arch_atrium.build(m, atlases)
    arch_seasons.build(m, atlases, museum)
    arch_pond.build(m, atlases['pond'], museum)
    for garden in nature_trees.build():
        garden.parent = museum
    architecture = [o for o in scene.objects if o.type in {'MESH', 'EMPTY'} and o != mirror]
    displays(m, destination)
    if destination:
        for atlas in atlases.values():
            atlas.pack()
        # 拼缝与窗框由独立网格表现。避免把毫米级覆面投影重复烤进整排光图。
        details = [bpy.data.objects[name] for name in ('FloorJoints', 'WallJoints', 'SpringSills')]
        try:
            for obj in details:
                obj.visible_shadow = False
            for atlas in atlases.values():
                bake(scene, atlas, destination)
        finally:
            for obj in details:
                obj.visible_shadow = True
        export_glb(architecture, destination/'museum_architecture.glb')
        verify(destination)
    lighting.render(scene, output, preview, [int(s) for s in args if s.isdigit()])
    print('TOTAL', round(perf_counter()-start, 2), 's', flush=True)


if __name__ == '__main__':
    run()
