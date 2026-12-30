# Draws the LudoGrade icon, a game controller as a toolbox: blender -b --factory-startup -P LudoGrade.py -- C:\full\path\out.png 1024 128
# Optional environment variables: GRID=.03 (faster draft), ROT=0,-3,-20 (turn), CAM=6.5 (camera height)
import bpy, sys, os
from math import sin, cos, pi, sqrt, radians, exp
from mathutils import Vector
out, size, samples = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
sc = bpy.context.scene

def lin(h):
    return [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))] + [1]
def mat(name, col, rough=.45, coat=0, sss=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = .5 if coat else .28; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.3, .15, .05)
    return m
def mesh(name, v, f, m, solid=0, sub=2, offset=0, bevel=0):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o); me.materials.append(m)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(); bpy.ops.object.mode_set(mode='OBJECT')
    o.select_set(False)
    if solid: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = solid; s.offset = offset
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 4; b.limit_method = 'ANGLE'; b.angle_limit = radians(50)
    if sub: s = o.modifiers.new('u', 'SUBSURF'); s.levels = s.render_levels = sub
    for p in me.polygons: p.use_smooth = True
    return o
def tube(name, pts, r, m, radii=None):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = True; c.resolution_u = 16
    s = c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u = True; s.order_u = 4
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = radii[i] if radii else 1
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); c.materials.append(m); return o
def group(name, objs, loc, rot, scale=1):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = [radians(a) for a in rot]; e.scale = (scale,)*3
    for o in objs: o.parent = e
    return e
BODY = mat('body', '8343b4', .47); PLUM = mat('plum', '523a63', .45); GOLD = mat('gold', 'ffae0a', .38); NAVY = mat('navy', '2b3146', .45); SEAM = mat('seam', '10121c', .6); STEEL = mat('steel', 'b9b2b0', .46); STEEL.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .7
def sheen(m, col, shine, rough):    # dark satin of the OpusGrade handle: a broad soft sheen on top, no pale rim
    n, l = m.node_tree.nodes, m.node_tree.links; a = n.new('ShaderNodeAddShader'); d = n.new('ShaderNodeBsdfDiffuse'); g = n.new('ShaderNodeBsdfAnisotropic')
    d.inputs['Color'].default_value = lin(col); g.inputs['Color'].default_value = lin(shine); g.inputs['Roughness'].default_value = rough
    l.new(d.outputs[0], a.inputs[0]); l.new(g.outputs[0], a.inputs[1]); geo, sep, ramp, mix, low = [n.new('ShaderNode' + k) for k in ('NewGeometry', 'SeparateXYZ', 'MapRange', 'MixShader', 'BsdfDiffuse')]
    ramp.inputs[1].default_value, ramp.inputs[2].default_value = -.75, .05; low.inputs['Color'].default_value = lin('34373f')     # undersides fade to near black
    l.new(geo.outputs['Normal'], sep.inputs[0]); l.new(sep.outputs['Z'], ramp.inputs[0]); l.new(ramp.outputs[0], mix.inputs[0])
    l.new(low.outputs[0], mix.inputs[1]); l.new(a.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], n['Material Output'].inputs['Surface'])
sheen(NAVY, '151d2f', '4b4e57', .46)     # same values, light and undersides in LudoGrade.py and VitaGrade.py, matched to OpusGrade
def shade(m, dark, col, light):     # lighter on top edges, darker on lower edges, so buttons read as raised
    n, l = m.node_tree.nodes, m.node_tree.links; g, s, c = [n.new('ShaderNode' + k) for k in ('NewGeometry', 'SeparateXYZ', 'ValToRGB')]; a = n.new('ShaderNodeMapRange')
    a.inputs[1].default_value, a.inputs[2].default_value = -.8, .8; e = c.color_ramp.elements; e[0].position, e[1].position = .08, .88
    e[0].color, e[1].color = lin(dark), lin(light); mid = e.new(.50); mid.color = lin(col)
    l.new(g.outputs['Normal'], s.inputs[0]); l.new(s.outputs['Z'], a.inputs[0]); l.new(a.outputs[0], c.inputs[0]); l.new(c.outputs[0], n['Principled BSDF'].inputs['Base Color'])
shade(GOLD, 'c46400', 'ffa805', 'ffd45a'); shade(PLUM, '2a1b38', '513863', '8a6ca0')

# Game controller case: a soft distance field, cut into lid and body, turned into meshes
import os
import numpy as np, openvdb
H = float(os.environ.get('GRID', '.015')); lo = np.array([-2.1, -1.4, -2.1]); n = tuple(int(s/H) for s in (4.2, 2.8, 4.0))
X, Y, Z = np.meshgrid(*[lo[i] + H*np.arange(n[i]) for i in range(3)], indexing='ij')
def join(a, b, k): h = np.clip(.5 + .5*(b - a)/k, 0, 1); return b*(1 - h) + a*h - k*h*(1 - h)
def both(a, b, k): return -join(-a, -b, k)
def outline(half):          # smooth closed shape through these points and their mirror image, distance to its edge
    P = np.array(half + [(-x, z) for x, z in half[::-1] if x > 0]); N = len(P); k = np.linspace(0, 1, 24, endpoint=False)[:, None]; S = []
    for i in range(N):
        a, b, c, e = P[i-1], P[i], P[(i+1) % N], P[(i+2) % N]
        S.append(.5*(2*b + (c - a)*k + (2*a - 5*b + 4*c - e)*k**2 + (3*b - a - 3*c + e)*k**3))
    S = np.concatenate(S); T = np.roll(S, -1, 0); x, z = X[:, 0, :], Z[:, 0, :]; best = np.full(x.shape, 1e9); inside = np.zeros(x.shape, bool)
    for (ax, az), (bx, bz) in zip(S, T):
        q = np.clip(((x - ax)*(bx - ax) + (z - az)*(bz - az))/((bx - ax)**2 + (bz - az)**2 + 1e-12), 0, 1)
        np.minimum(best, (x - ax - q*(bx - ax))**2 + (z - az - q*(bz - az))**2, out=best)
        if az != bz: inside ^= ((az > z) != (bz > z)) & (x < (bx - ax)*(z - az)/(bz - az) + ax)
    return (np.sqrt(best)*np.where(inside, -1, 1))[:, None, :]
def solid(d, half, r):      # gives the flat shape a thickness with round edges
    a, b = d + r, np.abs(Y) - half + r
    return np.sqrt(np.maximum(a, 0)**2 + np.maximum(b, 0)**2) + np.minimum(np.maximum(a, b), 0) - r
def box(c, h, r):
    q = [np.abs(v - c[i]) - h[i] + r for i, v in enumerate((X, Y, Z))]
    return np.sqrt(sum(np.maximum(v, 0)**2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
def skin(name, d, m):
    g = openvdb.FloatGrid(1.0); g.copyFromArray(d.astype(np.float32)); v, q = g.convertToQuads(0.0)
    o = mesh(name, [tuple(p) for p in (v*H + lo).tolist()], [tuple(f) for f in q.tolist()], m, sub=0)
    s = o.modifiers.new('sm', 'SMOOTH'); s.factor = .5; s.iterations = int(.0048/H**2); return o
def latch(y, z):            # the buckle of OpusGrade and LudoGrade: a bracket around a flap, with a dark gap between them
    h = .008; c = np.array([-.42, -.32, -.62]); m = (105, 80, 145)
    x, d, v = np.meshgrid(*[c[i] + h*np.arange(m[i]) for i in range(3)], indexing='ij')
    def flat(cz, hx, hz, r): p, q = np.abs(x) - hx + r, np.abs(v - cz) - hz + r; return np.sqrt(np.maximum(p, 0)**2 + np.maximum(q, 0)**2) + np.minimum(np.maximum(p, q), 0) - r
    def plate(name, e, out, r, mt):     # flat shape e, standing out from the heart, with a small round edge r
        p, q = e + r, np.maximum(-d - out, d - .28) + r
        f = np.sqrt(np.maximum(p, 0)**2 + np.maximum(q, 0)**2) + np.minimum(np.maximum(p, q), 0) - r
        g = openvdb.FloatGrid(1.0); g.copyFromArray(f.astype(np.float32)); w, k = g.convertToQuads(0.0)
        o = mesh(name, [tuple(s) for s in ((w*h + c)*np.array([.88, 1, .88]) + np.array([0, y, z])).tolist()], [tuple(s) for s in k.tolist()], mt, sub=0)
        s = o.modifiers.new('sm', 'SMOOTH'); s.factor = .5; s.iterations = 6; return o
    slot = flat(-.19, .258, .36, .10)
    return [plate('bracket', np.maximum(flat(.15, .345, .20, .11), -slot), .15, .045, STEEL), plate('flap', flat(-.19, .228, .33, .09), .19, .05, STEEL),
        plate('gap', flat(.13, .28, .14, .08), .06, .02, SEAM)]
def handle(x, z, top, foot):
    p = [skin('foot', box((s*x, 0, z), foot, .10), NAVY) for s in (-1, 1)]
    k = top - z; c = .52*x
    return p + [tube('handle', [(-x, 0, z), (-x, 0, z + .35*k), (-x, 0, z + .8*k), (-c, 0, top), (0, 0, top), (c, 0, top), (x, 0, z + .8*k), (x, 0, z + .35*k), (x, 0, z)], .23, NAVY)]
def split(d, cut, gap):     # lid, body and the dark band between them
    return [skin('lid', both(d, cut + gap - Z, .07), BODY), skin('body', both(d, Z - cut + gap, .07), BODY), skin('seam', both(d + .05, np.abs(Z - cut) - .3, .02), SEAM)]
shape = outline([(0, .77), (.50, .77), (.98, .75), (1.36, .60), (1.62, .25), (1.79, -.14), (1.93, -.66), (2.00, -1.12), (1.90, -1.50), (1.62, -1.74), (1.30, -1.72), (1.02, -1.48), (.80, -1.20), (.55, -1.02), (.25, -.985), (0, -.985)])
case = solid(shape, .66, .52); FRONT, CUT = -.66, .21
def flat2(x, z, hx, hz, r): p, q = np.abs(X - x) - hx + r, np.abs(Z - z) - hz + r; return np.sqrt(np.maximum(p, 0)**2 + np.maximum(q, 0)**2) + np.minimum(np.maximum(p, q), 0) - r
def button(name, d, m, r=.075): # flat shape d that stands out from the front, with a slightly domed face
    s = np.clip(-d/.18, 0, 1); p, q = d + r, np.maximum(FRONT - .15 - .022*s*(2 - s) - Y, Y - FRONT - .15) + r
    return skin(name, np.sqrt(np.maximum(p, 0)**2 + np.maximum(q, 0)**2) + np.minimum(np.maximum(p, q), 0) - r, m)
cross = np.minimum(flat2(-.84, -.39, .48, .19, .09), flat2(-.84, -.39, .19, .46, .09))
dots = [np.sqrt((X - x)**2 + (Z - z)**2) - .235 for x, z in ((1.10, -.16), (.66, -.48))]
sunk = np.minimum(cross, np.minimum(*dots)) - .03      # a narrow groove around the buttons, for the dark line
body = np.maximum(case, -np.maximum(sunk, np.abs(Y - FRONT) - .07))
# Bumpers: buttons that rise out of the top in a groove, like the front buttons. They are also the bases of the handle
k = radians(9); mx, mz = .92, .745; tilt = (np.abs(X) - mx)*cos(k) - (Z - mz)*sin(k); up = (np.abs(X) - mx)*sin(k) + (Z - mz)*cos(k)     # along the shoulder, and straight out of it
def round2(p, q, r): p, q = p + r, q + r; return np.sqrt(np.maximum(p, 0)**2 + np.maximum(q, 0)**2) + np.minimum(np.maximum(p, q), 0) - r
top = round2(np.abs(tilt) - .41, np.abs(Y + .03) - .37, .17); dome = np.clip(-top/.2, 0, 1)
pads = round2(np.maximum(up - .115 - .02*dome*(2 - dome), -up - .30), top, .085)
body = both(body, -both(top - .05, -up - .17, .04), .07)      # groove with a soft edge
parts = split(body, CUT, .042) + latch(FRONT, CUT)
parts.append(button('cross', cross, PLUM))
for d in dots: parts.append(button('button', d, GOLD))
x, z, high = .86, .80, 1.48
parts.append(tube('handle', [(-x, 0, z), (-x, 0, z + .35*(high - z)), (-x, 0, z + .8*(high - z)), (-.52*x, 0, high), (0, 0, high), (.52*x, 0, high), (x, 0, z + .8*(high - z)), (x, 0, z + .35*(high - z)), (x, 0, z)], .25, NAVY))
for s in (-1, 1): parts.append(skin('bumper', np.maximum(pads, .1 - s*X), NAVY))
group('case', parts, (0, 0, 0), [float(v) for v in os.environ.get('ROT', '0,-3,-20').split(',')])

# Camera and light
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
tgt = Vector((0, 0, -.02)); cam.location = tgt + Vector((0, -20, float(os.environ.get('CAM', '6.5')))); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.sensor_width = 36; cam.data.lens = 36 * 20.1 / 4.95
def light(loc, e, s, col=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector((0, 0, -.2)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light((-5, -7, 7), 1000, 5, (1, .97, .92)); light((5, -5, .5), 260, 6); light((3, 5, 5), 300, 3); light((-5, 3, 1), 120, 3)
# The handle has its own main light, higher up, so the sheen sits where OpusGrade has it. No other light reaches it
rest = bpy.data.collections.new('rest')
for o in bpy.data.objects:
    if o.type in ('MESH', 'CURVE') and o.data.materials[0] != NAVY: rest.objects.link(o)
for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: o.light_linking.receiver_collection = rest
navy = bpy.data.collections.new('navy')
for o in bpy.data.objects:
    if o.type in ('MESH', 'CURVE') and o.data.materials[0] == NAVY: navy.objects.link(o)
light((-4.6, -4.4, 8.9), 1000, 5, (1, .97, .92)); bpy.context.view_layer.update()
[o for o in bpy.data.objects if o.type == 'LIGHT' and not o.light_linking.receiver_collection][0].light_linking.receiver_collection = navy
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(samples); sc.cycles.use_denoising = True
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception as e: print('CPU render:', e)
sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = sc.render.resolution_y = int(size); sc.render.image_settings.color_mode = 'RGBA'
# Fit the object to the frame
from bpy_extras.object_utils import world_to_camera_view as view
sc.render.resolution_percentage = 100; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []
for o in parts:
    ev = o.evaluated_get(dg); me = ev.to_mesh(); P += [view(sc, cam, ev.matrix_world @ v.co) for v in me.vertices]; ev.to_mesh_clear()
x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P); z = .96 / max(x1 - x0, y1 - y0)
cam.data.lens *= z; cam.data.shift_x = ((x0 + x1)/2 - .5) * z; cam.data.shift_y = ((y0 + y1)/2 - .5) * z
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
