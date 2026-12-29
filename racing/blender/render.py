"""Studio pictures of the Falke GT.
usage: python render.py <res> <samples> <width> <out_prefix> [views...]
views: front3q rear3q side front rear top
"""
import bpy, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car

res = int(sys.argv[1]); samples = int(sys.argv[2]); width = int(sys.argv[3]); prefix = sys.argv[4]
views = sys.argv[5:] or ['front3q']

body, wheel, cal = car.build(res)
for (y, x, steer) in [(car.SF, car.TRACK_F, 0.0), (car.SR, car.TRACK_R, 0.0)]:
    for sx in (1, -1):
        for src in (wheel, cal):
            o = src.copy(); o.data = src.data
            bpy.context.collection.objects.link(o)
            o.location = (sx * x, y, car.WR); o.scale = (sx, 1, 1)
wheel.hide_render = True; cal.hide_render = True

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.resolution_x = width
sc.render.resolution_y = int(width * 9 / 16)
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

# world: soft grey studio
world = bpy.data.worlds.new('w'); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.05, 0.055, 0.06, 1)
bg.inputs['Strength'].default_value = 1.0

# floor + curved wall (cyclorama)
import bmesh
bm = bmesh.new()
prof = []
for i in range(30):
    t = i / 29
    if t < 0.6:
        prof.append((-14 + 22 * t / 0.6, 0.0))
    else:
        a = (t - 0.6) / 0.4 * math.pi / 2
        prof.append((8 + 4 * math.sin(a), 4 - 4 * math.cos(a)))
prof.append((12, 10))
rows = []
for x in (-16, 16):
    rows.append([bm.verts.new((x, -p[0], p[1])) for p in prof])
for i in range(len(prof) - 1):
    bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
me = bpy.data.meshes.new('cyc'); bm.to_mesh(me); bm.free()
cyc = bpy.data.objects.new('cyc', me); sc.collection.objects.link(cyc)
for p in me.polygons:
    p.use_smooth = True
fm = bpy.data.materials.new('floor'); fm.use_nodes = True
b = fm.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.09, 0.095, 0.1, 1)
b.inputs['Roughness'].default_value = 0.35
me.materials.append(fm)


def area(name, loc, rot, size, power, sx=None, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA')
    l.energy = power; l.color = color
    if sx:
        l.shape = 'RECTANGLE'; l.size = sx; l.size_y = size
    else:
        l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o

def aim(o, target=(0, 0, 0.6)):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

top = area('top', (0, 0, 6.5), (0, 0, 0), 7.5, 1500, sx=1.6)
top2 = area('top2', (0, 2.5, 6.0), (0.5, 0, 0), 7.5, 700, sx=1.0)
k1 = area('key', (-6, 5, 3.0), (0, 0, 0), 1.2, 1600, sx=7.0); aim(k1)
k2 = area('rim', (6, -5, 2.6), (0, 0, 0), 1.0, 1300, sx=7.0, color=(0.85, 0.9, 1.0)); aim(k2)
k3 = area('fill', (7, 4, 1.2), (0, 0, 0), 2.0, 500, sx=3.0); aim(k3)

cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d)
sc.collection.objects.link(cam); sc.camera = cam
VIEWS = {
    'front3q': ((5.2, 6.4, 1.55), (0.05, 0.25, 0.62), 50),
    'rear3q': ((-5.0, -6.6, 1.9), (0.0, -0.2, 0.62), 50),
    'side': ((9.5, 0.0, 0.8), (0, 0.0, 0.62), 50),
    'front': ((0.0, 9.0, 0.9), (0, 0, 0.6), 50),
    'rear': ((0.0, -9.0, 1.1), (0, 0, 0.6), 50),
    'top': ((0.01, 0.0, 11.0), (0, 0, 0), 50),
    'low': ((3.2, 5.0, 0.45), (0.2, 0.6, 0.6), 35),
}
for v in views:
    loc, tgt, lens = VIEWS[v]
    cam.location = loc; cam_d.lens = lens; aim(cam, tgt)
    sc.render.filepath = f'{prefix}_{v}.png'
    bpy.ops.render.render(write_still=True)
    print('WROTE', sc.render.filepath)
