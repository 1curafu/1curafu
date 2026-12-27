"""blender -b --factory-startup -P render.py -- OUTPUT_FOLDER [frame ...]     White line on black; make.py turns it into ink.
Seen from the front the line is the signature. Every point is pushed along its own camera ray, so only that view lines up."""
import bpy, math, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from line import points, dots, WIDTH
FPS, TURN, HOLD = 30, 8.0, 2.8                                         # the still frame is held by make.py
N, DIST = round(FPS * TURN), 31.0
args = sys.argv[sys.argv.index('--') + 1:]; OUT = os.path.abspath(args[0]); only = [int(v) for v in args[1:]]

x, y, r = points(4200); u = np.linspace(0, 1, len(x)); m = np.clip((WIDTH / 2 - .4 - np.abs(x)) / 3.5, 0, 1); m = m * m * (3 - 2 * m)
z = (3.2 * np.sin(2 * np.pi * (2.6 * u + .13)) + 1.1 * np.sin(2 * np.pi * (5.7 * u + .4))) * m     # depth, calm at both ends
k = (DIST - z) / DIST; X, Y, R = x * k, y * k, r * k

S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
c = bpy.data.curves.new('ink', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 4; c.use_fill_caps = True
sp = c.splines.new('POLY'); sp.points.add(len(X) - 1)
sp.points.foreach_set('co', np.c_[X, -z, Y, np.ones_like(X)].ravel().astype('f')); sp.points.foreach_set('radius', np.maximum(R, .004).astype('f'))
o = bpy.data.objects.new('ink', c); S.collection.objects.link(o)
mat = bpy.data.materials.new('ink'); mat.use_nodes = True; t = mat.node_tree; t.nodes.clear()
em, out, cam_n, rng, mul, sub = (t.nodes.new('ShaderNode' + n) for n in ('Emission', 'OutputMaterial', 'CameraData', 'MapRange', 'Math', 'Math'))
rng.inputs['From Min'].default_value = DIST - 2.5; rng.inputs['From Max'].default_value = DIST + 10
mul.operation = 'MULTIPLY'; sub.operation = 'SUBTRACT'; sub.inputs[0].default_value = 1
t.links.new(cam_n.outputs['View Distance'], rng.inputs['Value']); t.links.new(rng.outputs['Result'], mul.inputs[0]); t.links.new(mul.outputs[0], sub.inputs[1])
t.links.new(sub.outputs[0], em.inputs['Strength']); t.links.new(em.outputs[0], out.inputs['Surface']); c.materials.append(mat)
for a, b, q in dots():                                                  # the dots of the i float at the depth of the line next to them
    d = z[np.abs(x - a).argmin()]; e = (DIST - d) / DIST
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=q * e, location=(a * e, -d, b * e)); bpy.context.object.data.materials.append(mat); bpy.context.object.parent = o
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); S.collection.objects.link(cam); S.camera = cam
cam.location = (0, -DIST, 0); cam.rotation_euler = (math.pi / 2, 0, 0); cd.sensor_width = 36; cd.lens = 36 * DIST / WIDTH
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
for n in w.node_tree.nodes:
    if n.type == 'BACKGROUND': n.inputs[0].default_value = (0, 0, 0, 1)
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: S.render.engine = e; break
    except TypeError: pass
S.eevee.taa_render_samples = 32; S.view_settings.view_transform = 'Raw'; S.render.resolution_x, S.render.resolution_y = 1600, 360
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'BW'
os.makedirs(OUT, exist_ok=True)
for f in only or range(N):
    p = os.path.join(OUT, '%04d.png' % f)
    if os.path.exists(p): continue
    q = f / N; q = q * q * (3 - 2 * q); a = 2 * math.pi * q                # one full turn, soft start and stop
    o.rotation_euler = (0, 0, a); mul.inputs[1].default_value = .72 * math.sin(a / 2) ** 2 ** .5
    S.render.filepath = p[:-4] + '_part.png'; bpy.ops.render.render(write_still=True); os.replace(S.render.filepath, p)
