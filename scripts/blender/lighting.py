"""同一套天光、庭院反射补光与局部展陈灯，全部机位共用。"""
from math import radians
from time import perf_counter
import bpy
from mathutils import Vector
from surfaces import local, polar
import plinth_hero

VIEWS = [
    ('01_atrium_check', 92, (0, -15.1, 2.22), (0, 0, 3.27), 26.8),
    ('02_spring_summer_check', 15, (-.67, 6.57, 2.39), (-.25, 16.2, 2.31), 18.7),
    ('03_autumn_check', 60, (5.35, 9.15, 2.83), (.77, 16.3, 2.28), 24.6),
    ('04_winter_check', 90, (-4.98, 10.19, 1.75), (-.71, 16.03, 2.23), 22),
    ('05_pond_fables_check', 330, (-1.3, 4.91, 1.85), (.25, 13.5, 1.98), 21.6),
    ('06_plinth_closeup_check', 180, (2.52, 9.56, 3.31), (.046, 13.5, .817), 50),
]


def device(scene):
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for mode in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = mode
            prefs.refresh_devices()
            enabled = [dev for dev in prefs.devices if dev.type == mode]
            if enabled:
                for dev in prefs.devices:
                    dev.use = dev.type == mode
                scene.cycles.device = 'GPU'
                print('CYCLES GPU', mode, [d.name for d in enabled], flush=True)
                break
        except (TypeError, RuntimeError) as exc:
            print(mode, exc, flush=True)
    else:
        scene.cycles.device = 'CPU'
        print('CYCLES CPU', flush=True)
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.denoising_use_gpu = scene.cycles.device == 'GPU'
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 5
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.sample_clamp_indirect = 5
    scene.cycles.seed = 774
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -.72


def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z', 'Y').to_euler()


def light(name, pos, target, power, size, color=(1., .96, .914), kind='AREA'):
    lamp = bpy.data.lights.new(name, kind)
    obj = bpy.data.objects.new(name, lamp)
    bpy.context.collection.objects.link(obj)
    obj.location = pos
    aim(obj, target)
    lamp.energy = power
    lamp.color = color
    if kind == 'AREA':
        lamp.shape = 'DISK'
        lamp.size = size
    elif kind == 'SPOT':
        lamp.spot_size = radians(size)
        lamp.spot_blend = .73
        lamp.shadow_soft_size = .06
    else:
        lamp.angle = radians(size)
    return lamp


def illuminate(scene):
    world = bpy.data.worlds.new('Cloud canopy')
    scene.world = world
    world.use_nodes = True
    sky = world.node_tree.nodes.get('Background')
    sky.inputs[0].default_value = (.77, .87, 1, 1)
    rays = world.node_tree.nodes.new('ShaderNodeLightPath')
    strength = world.node_tree.nodes.new('ShaderNodeMath')
    strength.operation = 'MULTIPLY_ADD'
    strength.inputs[1].default_value = 3.9
    strength.inputs[2].default_value = .74
    world.node_tree.links.new(rays.outputs['Is Camera Ray'], strength.inputs[0])
    world.node_tree.links.new(strength.outputs[0], sky.inputs[1])
    light('Sun', (1.6, 9.4, 12.65), (0, 0, 0), 12.2, 1.2, (1., .939, .864), 'SUN')
    light('Oculus daylight', (0, 0, 8.9), (0, 0, 0), 310, 11.8, (.80, .9, 1.))
    # 天井高侧入射，斜掠深筒内侧。矩形出光面位于开口上方。
    shaft = light('Recess daylight', local(92, .45, .6, 11.3), local(92, 3.4, 5.5, 7.),
                  412, 5.64, (1., .956, .87))
    shaft.shape = 'RECTANGLE'
    shaft.size_y = 5.8
    shaft.spread = radians(9)
    bpy.data.objects['Recess daylight'].rotation_euler.rotate_axis('Z', radians(-34))
    bpy.data.objects['Recess daylight'].visible_glossy = False
    for t in range(0, 330, 30):
        light('Vault bounce', polar(t, 8.9, 4.82), polar(t, 15.8, 1.35), 65, 5.6)
        light('Display wash', polar(t-3, 13.1, 5.66), polar(t, 13.5, .85), 54, 1.6)
        if 105 <= t < 285:
            for offset in (-10, 0, 10):
                light('Perimeter cove', polar(t+offset, 17.22, 5.44), polar(t+offset, 17.6, 4.8),
                      20, 2.8, (1., .708, .455))
    for t in (294, 300, 306):
        light('Track', polar(t, 13.6, 5.51), polar(t, 13.5, 1.), 145, 32, kind='SPOT')
    for t in (0, 30):
        light('Garden light', polar(t, 19.1, 5.35), polar(t, 14.1, 0.), 260, 4.4, (.90, .955, 1.))
    light('Maple', local(60, 2, 16.32, 7.71), local(60, .6, 16., 0.), 380, 1.6)
    for t in (79, 86, 93, 100):
        light('Arcade skylight', polar(t, 15.44, 7.54), polar(t, 16.95, 2.2),
              162, 1.95, (.788, .888, 1.))
    light('Pin spot', local(330, 0, 13.5, 5.52), local(330, 0, 13.5, .9),
          1670, 39, (1., .81, .61), 'SPOT')
    light('Above water', local(330, -1.7, 11.45, 3.5), local(330, 0, 13.5, .9),
          222, 1.95, (1., .81, .63))
    light('Spring raking light', (1.05, 21.05, 7.3), (-1.6, 16., .5), 1610, .21)
    beam = light('Through bamboo', local(30, -2.2, 30., 12.68),
                 local(30, .56, 13.2, 0.), 46000, 34, (1., .94, .84), 'SPOT')
    beam.spot_blend = .34
    beam.shadow_soft_size = .14
    light('Bamboo bounce', local(30, -3.4, 19.54, 5.27), local(30, 1., 21.2, 1.3),
          640, 3.45, (.96, 1., .88))
    light('Autumn shaft', local(60, 2.72, 16.95, 7.95), local(60, .28, 16.18, 0.), 515, .42)
    light('Maple shadow', local(60, .52, 13.38, 4.02), local(60, 2.55, 17.9, 1.89),
          475, .17, (1., .932, .819))
    light('Side daylight', local(180, -2.63, 13.71, 3.48), local(180, .02, 13.5, .93), 396, 1.68)
    slit = light('Far slit', local(330, -1.51, 20.46, 3.21), local(330, -1.51, 21.05, 3.21),
                 26, 1.12, (.69, .847, 1.))
    slit.shape = 'RECTANGLE'
    slit.size_y = 2.03
    light('Canopy grazing', (.9, 13.2, 4.89), (-2.3, 17.4, 1.22), 445, .135, (1., .94, .872))
    light('Granite bounce', local(90, -2.72, 15.27, 5.4), local(90, -.55, 16.2, .05), 268, 1.25, (.78, .86, 1.))
    box = light('Softbox', local(180, -1.44, 15.94, 2.51), local(180, -.2, 13.5, 1.09),
                9., .115, (1., .97, .91))
    box.shape = 'RECTANGLE'
    box.size_y = .64
    light('Pool bounce', local(330, .77, 12.82, 2.14), local(330, .13, 13.45, .56),
          18, .82, (1., .804, .64))
    bpy.data.objects['Far slit'].visible_glossy = False
    for side in (-1, 1):
        name = 'Passage skylight %d' % side
        light(name, local(330, .36*side, 15., 4.13), local(330, 3.7*side, 16.7, 1.65),
              105, 3., (.81, .91, 1.))
        bpy.data.objects[name].visible_glossy = False
    for obj in scene.objects:
        if obj.type == 'LIGHT' and obj.name.startswith(('Arcade sky', 'Granite', 'Oculus', 'Vault')):
            obj.visible_glossy = False


def render(scene, out, preview=False, views=None):
    camera = bpy.data.cameras.new('Review')
    obj = bpy.data.objects.new('Camera', camera)
    bpy.context.collection.objects.link(obj)
    scene.camera = obj
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 75 if preview else 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 96
    scene.cycles.samples = 16 if preview else 80
    scene.cycles.use_adaptive_sampling = False
    scene.render.use_persistent_data = True
    for index, (name, angle, pos, target, lens) in enumerate(VIEWS, start=1):
        if views and index not in views:
            continue
        start = perf_counter()
        if index == 6:
            plinth_hero.playback(bpy.data.objects['Exhibit_06'])
            bpy.context.view_layer.update()
        obj.location = local(angle, *pos)
        aim(obj, local(angle, *target))
        camera.lens = lens
        camera.dof.use_dof = index == 6
        camera.dof.focus_distance = (Vector(local(angle, .01, 13.5, 1.09))-obj.location).length
        camera.dof.aperture_fstop = 12.
        scene.render.filepath = str(out / (name+'.jpg'))
        bpy.ops.render.render(write_still=True)
        print('VIEW', name, scene.cycles.samples, 'samples', round(perf_counter()-start, 2), 's', flush=True)
