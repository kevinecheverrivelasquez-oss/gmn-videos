import bpy, bmesh, math, json, random, sys
from mathutils import Vector

import os
WD = os.getcwd(); AS = os.environ.get('GMN_ASSETS', WD)
ARGS = sys.argv[1:]
T = json.load(open(WD + '/timing.json'))
FPS = T['fps']; N = T['frames']; ST = T['starts']; DU = T['durs']
R = random.Random(7)
def F(sec): return int(round(sec * FPS)) + 1  # frame numbers start at 1

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
D = bpy.data

# ---------------- helpers ----------------
_mats = {}
def mat(name, col, rough=0.55, emit=None, es=0.0, metal=0.0, spec=0.5):
    if name in _mats: return _mats[name]
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = es
    _mats[name] = m
    return m

def emis(name, col, s):
    if name in _mats: return _mats[name]
    m = D.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = s
    nt.links.new(e.outputs[0], o.inputs[0]); _mats[name] = m; return m

def link(o, parent=None):
    sc.collection.objects.link(o)
    if parent is not None: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = D.objects.new(name, None); o.location = loc; o.rotation_euler = rot
    return link(o, parent)

def mesh_obj(name, bm, m, loc, parent, rot=(0, 0, 0), bevel=0.0):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    if isinstance(m, list):
        for mm in m: me.materials.append(mm)
    elif m is not None: me.materials.append(m)
    o = D.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    link(o, parent)
    if bevel > 0:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = 1; md.limit_method = 'ANGLE'
    return o

def box(name, dims, loc, m, parent=None, rot=(0, 0, 0), bevel=0.0, origin=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * dims[0] - origin[0]; v.co.y = v.co.y * dims[1] - origin[1]; v.co.z = v.co.z * dims[2] - origin[2]
    return mesh_obj(name, bm, m, loc, parent, rot, bevel)

def cyl(name, r, h, loc, m, parent=None, rot=(0, 0, 0), seg=12, bevel=0.0, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    return mesh_obj(name, bm, m, loc, parent, rot, bevel)

def ico(name, r, loc, m, parent=None, sub=1, sc_=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts: v.co.x *= sc_[0]; v.co.y *= sc_[1]; v.co.z *= sc_[2]
    return mesh_obj(name, bm, m, loc, parent)

def torus(name, R_, r, loc, m, parent=None, rot=(0, 0, 0), seg=16, mseg=6, arc=1.0):
    bm = bmesh.new()
    verts = []
    for i in range(seg + (0 if arc >= 1 else 1)):
        a = 2 * math.pi * arc * i / seg
        ring = []
        for j in range(mseg):
            b = 2 * math.pi * j / mseg
            x = (R_ + r * math.cos(b)) * math.cos(a); y = (R_ + r * math.cos(b)) * math.sin(a); z = r * math.sin(b)
            ring.append(bm.verts.new((x, y, z)))
        verts.append(ring)
    nr = len(verts)
    for i in range(nr if arc >= 1 else nr - 1):
        a, b = verts[i], verts[(i + 1) % nr]
        for j in range(mseg):
            bm.faces.new((a[j], a[(j + 1) % mseg], b[(j + 1) % mseg], b[j]))
    return mesh_obj(name, bm, m, loc, parent, rot)

def key(o, path, frame, val, interp=None):
    setattr(o, path, val) if not isinstance(val, tuple) else setattr(o, path, val)
    o.keyframe_insert(path, frame=frame)

def set_interp(o, interp='BEZIER'):
    if o.animation_data and o.animation_data.action:
        for fc in fcurves(o):
            for k in fc.keyframe_points: k.interpolation = interp

def fcurves(o):
    act = o.animation_data.action
    try:
        return list(act.fcurves)
    except AttributeError:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out.extend(cb.fcurves)
        return out

def look_at(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ---------------- world ----------------
w = D.worlds.new('W'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld')
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[0].color = (0.035, 0.03, 0.09, 1)
ramp.color_ramp.elements[1].position = 0.8; ramp.color_ramp.elements[1].color = (0.004, 0.006, 0.03, 1)
nt.links.new(sep.outputs['Z'], ramp.inputs[0])
vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 260
nt.links.new(tc.outputs['Generated'], vor.inputs['Vector'])
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.06; mr.inputs[3].default_value = 3.0; mr.inputs[4].default_value = 0.0
nt.links.new(vor.outputs['Distance'], mr.inputs[0])
mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'
nt.links.new(mr.outputs[0], mt.inputs[0]);
gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.56
nt.links.new(sep.outputs['Z'], gt.inputs[0]); nt.links.new(gt.outputs[0], mt.inputs[1])
add = nt.nodes.new('ShaderNodeMixRGB'); add.blend_type = 'ADD'; add.inputs[0].default_value = 1
nt.links.new(ramp.outputs[0], add.inputs[1]); nt.links.new(mt.outputs[0], add.inputs[2])
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 1.0
nt.links.new(add.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])

# moon (media noche)
moon = ico('moon', 9, (40, 260, 95), emis('moonM', (0.85, 0.92, 1.0), 6), sub=2)

# ---------------- pitch ----------------
pm = D.materials.new('pitch'); pm.use_nodes = True
pn = pm.node_tree; pb = pn.nodes['Principled BSDF']; pb.inputs['Roughness'].default_value = 0.85
tco = pn.nodes.new('ShaderNodeTexCoord'); sx = pn.nodes.new('ShaderNodeSeparateXYZ'); pn.links.new(tco.outputs['Object'], sx.inputs[0])
m1 = pn.nodes.new('ShaderNodeMath'); m1.operation = 'DIVIDE'; m1.inputs[1].default_value = 7.0
pn.links.new(sx.outputs['X'], m1.inputs[0])
m2 = pn.nodes.new('ShaderNodeMath'); m2.operation = 'FLOOR'; pn.links.new(m1.outputs[0], m2.inputs[0])
m3 = pn.nodes.new('ShaderNodeMath'); m3.operation = 'MODULO'; m3.inputs[1].default_value = 2.0; pn.links.new(m2.outputs[0], m3.inputs[0])
m4 = pn.nodes.new('ShaderNodeMath'); m4.operation = 'ABSOLUTE'; pn.links.new(m3.outputs[0], m4.inputs[0])
mx = pn.nodes.new('ShaderNodeMixRGB'); mx.inputs[1].default_value = (0.035, 0.16, 0.045, 1); mx.inputs[2].default_value = (0.05, 0.22, 0.06, 1)
pn.links.new(m4.outputs[0], mx.inputs[0]); pn.links.new(mx.outputs[0], pb.inputs['Base Color'])
box('pitch', (126, 92, 0.2), (0, 0, -0.1), pm)
white = mat('line', (0.9, 0.9, 0.9), 0.7)
LW = 0.12
for (dims, loc) in [((105, LW, 0.02), (0, 34, 0)), ((105, LW, 0.02), (0, -34, 0)), ((LW, 68, 0.02), (52.5, 0, 0)), ((LW, 68, 0.02), (-52.5, 0, 0)), ((LW, 68, 0.02), (0, 0, 0))]:
    box('ln', dims, loc, white)
for s in (1, -1):
    box('pa', (LW, 40.3, 0.02), (s * (52.5 - 16.5), 0, 0), white)
    box('pa', (16.5, LW, 0.02), (s * (52.5 - 8.25), 20.15, 0), white); box('pa', (16.5, LW, 0.02), (s * (52.5 - 8.25), -20.15, 0), white)
    box('ga', (LW, 18.3, 0.02), (s * (52.5 - 5.5), 0, 0), white)
    box('ga', (5.5, LW, 0.02), (s * (52.5 - 2.75), 9.15, 0), white); box('ga', (5.5, LW, 0.02), (s * (52.5 - 2.75), -9.15, 0), white)
torus('circle', 9.15, 0.06, (0, 0, 0.0), white, seg=40, mseg=4)

# goals
def goal(xs):
    g = empty('goal', (xs * 52.5, 0, 0))
    pw = mat('post', (0.95, 0.95, 0.95), 0.3)
    for y in (-3.66, 3.66): cyl('post', 0.07, 2.44, (0, y, 1.22), pw, g, seg=8)
    cyl('bar', 0.07, 7.32, (0, 0, 2.44), pw, g, rot=(math.pi / 2, 0, 0), seg=8)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=12, y_segments=8, size=1)
    netm = mat('net', (0.9, 0.9, 0.95), 0.6)
    # net box made of 3 grids
    for (dims, loc, rot) in [((1.0, 3.66, 1.22), (xs * 1.0, 0, 1.22), (0, math.pi / 2, 0)), ((1.0, 1.0, 1.0), (xs * 0.5, 0, 2.44), (0, 0, 0))]:
        pass
    nb = bmesh.new()
    bmesh.ops.create_cube(nb, size=1.0)
    for v in nb.verts: v.co.x = v.co.x * 2.0 + xs * 1.0; v.co.y *= 7.32; v.co.z = v.co.z * 2.44 + 1.22
    # remove face facing the pitch
    for f in list(nb.faces):
        if f.normal.x * xs < -0.9: nb.faces.remove(f)
    bmesh.ops.subdivide_edges(nb, edges=nb.edges[:], cuts=10, use_grid_fill=True)
    net = mesh_obj('net', nb, netm, (0, 0, 0), g)
    wf = net.modifiers.new('wf', 'WIREFRAME'); wf.thickness = 0.02
    return g, net
goalR, netR = goal(1); goal(-1)

# ---------------- stands ----------------
crowd_cols = [(0.95, 0.78, 0.05), (0.95, 0.78, 0.05), (0.05, 0.15, 0.55), (0.7, 0.05, 0.08), (0.85, 0.85, 0.85), (0.12, 0.12, 0.15), (0.2, 0.5, 0.9), (0.55, 0.2, 0.9)]
concrete = mat('concrete', (0.08, 0.085, 0.1), 0.9)
cm = D.materials.new('crowd'); cm.use_nodes = True
cn = cm.node_tree; cb_ = cn.nodes['Principled BSDF']; cb_.inputs['Roughness'].default_value = 0.8
ca = cn.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'col'
cn.links.new(ca.outputs['Color'], cb_.inputs['Base Color'])
ga = cn.nodes.new('ShaderNodeAttribute'); ga.attribute_name = 'glow'
cn.links.new(ca.outputs['Color'], cb_.inputs['Emission Color'])
gm = cn.nodes.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.inputs[1].default_value = 14.0
cn.links.new(ga.outputs['Fac'], gm.inputs[0]); cn.links.new(gm.outputs[0], cb_.inputs['Emission Strength'])
FL = emis('flood', (1.0, 0.97, 0.9), 60)
LED_C = emis('ledC', (0.21, 0.88, 1.0), 9); LED_V = emis('ledV', (0.55, 0.24, 1.0), 9)

def stand(name, length, edge, outward, rows=16, roof=True):
    # build in local frame: x along length, -y toward pitch, +y outward
    root = empty(name, edge, rot=(0, 0, math.atan2(outward[1], outward[0]) - math.pi / 2))
    bm = bmesh.new(); col = bm.loops.layers.color.new('col'); glow = bm.faces.layers.float.new('glow')
    for k in range(rows):
        y0 = k * 0.85; z0 = 0.8 + k * 0.55
        box('tier', (length, 0.85, z0), (0, y0 + 0.425, z0 / 2), concrete, root)
        nseat = int(length / 0.55)
        for i in range(nseat):
            if R.random() < 0.06: continue
            x = -length / 2 + (i + 0.5) * 0.55 + R.uniform(-0.05, 0.05)
            h = R.uniform(0.45, 0.75); c = R.choice(crowd_cols); gl = 1.0 if R.random() < 0.025 else 0.0
            if gl: c = (1, 0.97, 0.9)
            ret = bmesh.ops.create_cube(bm, size=1.0)
            for v in ret['verts']:
                v.co.x = v.co.x * 0.42 + x; v.co.y = v.co.y * 0.36 + y0 + 0.45; v.co.z = v.co.z * h + z0 + h / 2
            fs = set(f for v in ret['verts'] for f in v.link_faces)
            cc = tuple(min(1, max(0, ch * R.uniform(0.8, 1.1))) for ch in c)
            for f in fs:
                f[glow] = gl
                for l in f.loops: l[col] = (*cc, 1)
    me = D.meshes.new(name + 'crowd'); bm.to_mesh(me); bm.free(); me.materials.append(cm)
    # convert face float to attribute already named 'glow'
    o = D.objects.new(name + 'crowd', me); link(o, root)
    top = 0.8 + rows * 0.55
    box('backwall', (length, 1.0, top + 4), (0, rows * 0.85 + 0.5, (top + 4) / 2), concrete, root)
    # roof
    if roof: box('roof', (length + 2, rows * 0.85 + 3, 0.6), (0, rows * 0.85 / 2 - 0.5, top + 4.3), mat('roofM', (0.05, 0.05, 0.07), 0.6), root)
    if roof: box('ledc', (length + 2, 0.12, 0.25), (0, -2.0, top + 3.95), LED_C, root)
    if roof: box('ledv', (length + 2, 0.12, 0.18), (0, -1.95, top + 3.6), LED_V, root)
    for i in range(int(length / 5) if roof else 0):
        box('rlamp', (1.1, 0.25, 0.55), (-length / 2 + 2.5 + i * 5, -1.6, top + 3.3), FL, root)
    # advertising board ring (brand cyan/violet)
    box('ad', (length, 0.15, 0.9), (0, -1.2, 0.45), emis('adM', (0.12, 0.05, 0.35), 2.5), root)
    box('adline', (length, 0.16, 0.08), (0, -1.21, 0.8), LED_C, root)
    return root

stand('sFar', 116, (0, 40, 0), (0, 1))
stand('sNear', 116, (0, -46, 0), (0, -1))
stand('sR', 84, (60, 0, 0), (1, 0), roof=False)
stand('sL', 84, (-60, 0, 0), (-1, 0))

# floodlights
towers = []
for (x, y) in [(66, 52), (-66, 52), (66, -56), (-66, -56)]:
    t = empty('tower', (x, y, 0))
    box('pole', (1.2, 1.2, 36), (0, 0, 18), concrete, t)
    hd = empty('head', (0, 0, 37), t)
    hd.rotation_euler = (0, 0, math.atan2(-y, -x) + math.pi / 2)
    hd.rotation_euler.x = math.radians(-25)
    box('panel', (9, 0.8, 5), (0, 0, 0), concrete, hd)
    for i in range(5):
        for j in range(3):
            box('lamp', (1.4, 0.2, 1.2), (-3.6 + i * 1.8, -0.45, -1.6 + j * 1.6), FL, hd)
    l = D.lights.new('fl', 'SPOT'); l.energy = 3.8e5; l.spot_size = math.radians(70); l.spot_blend = 0.6; l.shadow_soft_size = 3; l.color = (1, 0.96, 0.9)
    lo = D.objects.new('fl', l); link(lo); lo.location = (x * 0.97, y * 0.97, 36); look_at(lo, (x * 0.15, y * 0.15, 0))
    towers.append((x, y))
    # fake light beam
    bmb = bmesh.new(); bmesh.ops.create_cone(bmb, cap_ends=False, segments=16, radius1=0.3, radius2=26, depth=60)
    for v in bmb.verts: v.co.z -= 30
    bo = mesh_obj('beam', bmb, None, (x * 0.97, y * 0.97, 37), None)
    look_at(bo, (x * 0.1, y * 0.1, 0)); bo.rotation_euler.rotate_axis('X', math.pi)
    bmM = D.materials.new('beamM'); bmM.use_nodes = True; bn = bmM.node_tree; bn.nodes.clear()
    o_ = bn.nodes.new('ShaderNodeOutputMaterial'); ad = bn.nodes.new('ShaderNodeAddShader')
    tr = bn.nodes.new('ShaderNodeBsdfTransparent'); em = bn.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.75, 0.85, 1, 1)
    lw = bn.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.5
    inv = bn.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    bn.links.new(lw.outputs['Facing'], inv.inputs[1])
    pw_ = bn.nodes.new('ShaderNodeMath'); pw_.operation = 'POWER'; pw_.inputs[1].default_value = 3.0; bn.links.new(inv.outputs[0], pw_.inputs[0])
    mul = bn.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.35; bn.links.new(pw_.outputs[0], mul.inputs[0])
    lp = bn.nodes.new('ShaderNodeLightPath')
    mul2 = bn.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; bn.links.new(mul.outputs[0], mul2.inputs[0]); bn.links.new(lp.outputs['Is Camera Ray'], mul2.inputs[1])
    bn.links.new(mul2.outputs[0], em.inputs[1])
    bn.links.new(tr.outputs[0], ad.inputs[0]); bn.links.new(em.outputs[0], ad.inputs[1]); bn.links.new(ad.outputs[0], o_.inputs[0])
    bo.data.materials.append(bmM)
    bo.visible_shadow = False; bo.visible_diffuse = False; bo.visible_glossy = False

# general fill
sun = D.lights.new('moonlight', 'SUN'); sun.energy = 0.25; sun.color = (0.6, 0.7, 1.0)
so = D.objects.new('moonlight', sun); link(so); so.rotation_euler = (math.radians(50), 0, math.radians(200))

# jumbotrons (image sequence)
def seq_mat(name, folder, strength):
    m = D.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear()
    o = n.nodes.new('ShaderNodeOutputMaterial'); e = n.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = strength
    it = n.nodes.new('ShaderNodeTexImage')
    img = D.images.load(f'{WD}/scr/{folder}/0001.png'); img.source = 'SEQUENCE'
    it.image = img; it.image_user.frame_duration = N; it.image_user.frame_start = 1; it.image_user.frame_offset = 0
    it.image_user.use_auto_refresh = True
    n.links.new(it.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], o.inputs[0])
    return m
JM = seq_mat('jumboM', 'jumbo', 3.0)
def plane(name, w_, h_, loc, rot, m, parent=None):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts: v.co.x *= w_; v.co.y *= h_
    o = mesh_obj(name, bm, m, loc, parent, rot)
    # uv
    me = o.data; uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co.x / w_ + 0.5, co.y / h_ + 0.5)
    return o
# right end (behind goal), faces -X
j1 = empty('jumbo1', (67, 0, 16.5), rot=(math.pi / 2, 0, -math.pi / 2))
plane('jscreen', 16, 9, (0, 0, 0), (0, 0, 0), JM, j1)
box('jframe', (17, 9.8, 0.6), (0, 0, -0.35), concrete, j1)
box('jleg', (1, 14, 0.8), (-5, -10, -0.6), concrete, j1); box('jleg', (1, 14, 0.8), (5, -10, -0.6), concrete, j1)
# far side, faces -Y (behind hosts)
j2 = empty('jumbo2', (14, 60, 23), rot=(math.pi / 2, 0, 0))
plane('jscreen2', 16, 9, (0, 0, 0), (0, 0, 0), JM, j2)
box('jframe2', (17, 9.8, 0.6), (0, 0, -0.35), concrete, j2)

# ---------------- desk ----------------
desk = empty('desk', (0, -37.2, 0))
dk = mat('deskM', (0.015, 0.015, 0.025), 0.18, metal=0.2)
box('deskTop', (3.6, 1.1, 0.08), (0, 0, 1.08), dk, desk, bevel=0.02)
box('deskBody', (3.3, 0.9, 1.04), (0, 0.05, 0.52), dk, desk, bevel=0.03)
box('deskLed', (3.62, 0.04, 0.04), (0, -0.56, 1.03), LED_C, desk)
box('deskLed2', (3.3, 0.04, 0.03), (0, -0.41, 0.06), LED_V, desk)
LG = D.materials.new('logoM'); LG.use_nodes = True; ln = LG.node_tree; ln.nodes.clear()
lo_ = ln.nodes.new('ShaderNodeOutputMaterial'); mxs = ln.nodes.new('ShaderNodeMixShader'); tr2 = ln.nodes.new('ShaderNodeBsdfTransparent'); em2 = ln.nodes.new('ShaderNodeEmission')
it2 = ln.nodes.new('ShaderNodeTexImage'); it2.image = D.images.load(AS + '/escudo.png')
em2.inputs[1].default_value = 1.6
ln.links.new(it2.outputs['Color'], em2.inputs[0]); ln.links.new(it2.outputs['Alpha'], mxs.inputs[0])
ln.links.new(tr2.outputs[0], mxs.inputs[1]); ln.links.new(em2.outputs[0], mxs.inputs[2]); ln.links.new(mxs.outputs[0], lo_.inputs[0])
plane('deskLogo', 0.75, 0.73, (0, -0.41, 0.55), (math.pi / 2, 0, 0), LG, desk)
mic = mat('mic', (0.05, 0.05, 0.06), 0.4, metal=0.6)
for x in ():
    cyl('micb', 0.08, 0.02, (x, -0.25, 1.13), mic, desk)
    cyl('mics', 0.012, 0.3, (x, -0.25, 1.28), mic, desk, rot=(0.35, 0, 0))
    ico('mich', 0.045, (x, -0.31, 1.43), mic, desk)

# host lights
def area(name, loc, target, energy, col, size):
    l = D.lights.new(name, 'AREA'); l.energy = energy; l.color = col; l.size = size
    o = D.objects.new(name, l); link(o); o.location = loc; look_at(o, target); return o
area('key', (-2.5, -40.5, 3.0), (0, -36.5, 1.4), 900, (1.0, 0.9, 0.8), 2.0)
area('rimC', (3.0, -34.0, 3.2), (0, -36.5, 1.4), 1200, (0.2, 0.85, 1.0), 1.5)
area('rimV', (-3.2, -34.0, 3.0), (0, -36.5, 1.4), 1100, (0.6, 0.25, 1.0), 1.5)
area('fill', (2.5, -41, 1.5), (0, -36.5, 1.4), 250, (0.7, 0.8, 1.0), 2.5)

# ---------------- Luna (owl) ----------------
S_ = 3.2
luna = empty('luna', (-0.8, -36.5, 0.5)); luna.scale = (S_, S_, S_)
V1 = mat('owl', (0.16, 0.04, 0.62), 0.6); V2 = mat('owlBelly', (0.72, 0.62, 0.95), 0.75); V3 = mat('owlDark', (0.06, 0.015, 0.22), 0.7)
OR = mat('beak', (1.0, 0.55, 0.08), 0.5); WH = mat('eyeW', (0.95, 0.95, 0.95), 0.3); BK = mat('pupil', (0.01, 0.01, 0.015), 0.2)
IR = mat('iris', (0.05, 0.6, 0.8), 0.3, emit=(0.21, 0.88, 1.0), es=1.2)
lbody = empty('lbody', (0, 0, 0), luna)
box('body', (0.34, 0.28, 0.34), (0, 0, 0.17), V1, lbody, bevel=0.02)
box('belly', (0.22, 0.02, 0.24), (0, -0.14, 0.17), V2, lbody, bevel=0.005)
for i in range(3):
    box('chev', (0.05, 0.022, 0.02), (-0.05 + i * 0.05, -0.15, 0.2 - 0.0 * i), V3, lbody)
lhead = empty('lhead', (0, 0, 0.34), lbody)
box('head', (0.4, 0.32, 0.27), (0, 0, 0.135), V1, lhead, bevel=0.025)
box('face', (0.34, 0.02, 0.2), (0, -0.16, 0.12), V2, lhead, bevel=0.005)
for s in (-1, 1):
    tuft = box('tuft', (0.08, 0.08, 0.1), (s * 0.15, 0, 0.29), V3, lhead, rot=(0, s * 0.45, 0))
    eye = empty('leye', (s * 0.085, -0.172, 0.135), lhead)
    cyl('ew', 0.068, 0.02, (0, 0, 0), WH, eye, rot=(math.pi / 2, 0, 0), seg=10)
    cyl('ei', 0.042, 0.02, (0, -0.006, 0), IR, eye, rot=(math.pi / 2, 0, 0), seg=10)
    cyl('ep', 0.022, 0.02, (0, -0.012, 0), BK, eye, rot=(math.pi / 2, 0, 0), seg=8)
    box('eh', (0.014, 0.01, 0.014), (0.012, -0.024, 0.014), WH, eye)
    # blink lids
    lid = box('lid', (0.15, 0.03, 0.15), (0, -0.01, 0.0), V3, eye)
    lid.scale = (1, 1, 0.0); lid.hide_render = False
    eye['lid'] = lid.name
    brow = box('brow', (0.1, 0.02, 0.02), (s * 0.09, -0.18, 0.225), V3, lhead, rot=(0, s * 0.18, 0))
beakU = box('beakU', (0.06, 0.06, 0.05), (0, -0.19, 0.075), OR, lhead, rot=(0.2, 0, math.pi / 4))
mouthL = empty('mouthL', (0, -0.172, 0.05), lhead)
box('mouthIn', (0.08, 0.01, 0.06), (0, 0, -0.03), mat('mouthD', (0.2, 0.02, 0.04), 0.6), mouthL)
beakL = box('beakL', (0.05, 0.04, 0.025), (0, -0.02, -0.06), OR, mouthL)
mouthL.scale = (1, 1, 0.05)
wings = {}
for s in (-1, 1):
    wp = empty('wing', (s * 0.175, 0, 0.3), lbody)
    box('wingM', (0.05, 0.22, 0.28), (s * 0.02, 0.01, -0.13), V3, wp, bevel=0.01)
    wings[s] = wp
for s in (-1, 1): box('foot', (0.08, 0.08, 0.03), (s * 0.08, -0.1, 0.015), OR, lbody)

# ---------------- Tinto (cup) ----------------
TS = 3.4
tinto = empty('tinto', (0.95, -36.5, 0.98)); tinto.scale = (TS, TS, TS)
tb = empty('tbody', (0, 0, 0), tinto)
ENA = mat('enamel', (0.88, 0.9, 0.93), 0.22); RIM = mat('rim', (0.03, 0.1, 0.45), 0.3)
cyl('cup', 0.15, 0.27, (0, 0, 0.135), ENA, tb, seg=14)
torus('rimTop', 0.15, 0.013, (0, 0, 0.27), RIM, tb, seg=14, mseg=6)
torus('rimBot', 0.15, 0.01, (0, 0, 0.004), RIM, tb, seg=14, mseg=6)
torus('handle', 0.07, 0.016, (0.175, 0, 0.14), ENA, tb, rot=(math.pi / 2, 0, 0), seg=12, mseg=6)
cyl('coffee', 0.138, 0.01, (0, 0, 0.255), mat('coffee', (0.05, 0.02, 0.008), 0.08), tb, seg=14)
for (x, z, r) in [(-0.12, 0.05, 0.01)]:
    ang = math.asin(max(-1, min(1, x / 0.15)))
    cyl('chip', r, 0.006, (x, -math.cos(ang) * 0.15, z), BK, tb, rot=(math.pi / 2, 0, -ang), seg=6)
tface = empty('tface', (0, -0.152, 0.16), tb)
for s in (-1, 1):
    e = empty('teye', (s * 0.05, 0, 0.03), tface)
    box('te', (0.034, 0.02, 0.055), (0, 0, 0), BK, e, bevel=0.006)
    box('teh', (0.01, 0.01, 0.012), (0.006, -0.012, 0.012), WH, e)
    cyl('cheek', 0.018, 0.004, (s * 0.085, -0.002, -0.02), mat('cheek', (1.0, 0.35, 0.45), 0.6), tface, rot=(math.pi / 2, 0, 0), seg=8)
tbrows = []
# ---------------- gorritos navideños ----------------
HRED = mat('hatRed', (0.42, 0.0, 0.012), 0.7); HWH = mat('hatWhite', (0.95, 0.95, 0.95), 0.9)
def santa_hat(name, parent, loc, rad, tilt):
    h = empty(name, loc, parent, rot=tilt)
    cyl(name + 'brim', rad * 1.08, rad * 0.32, (0, 0, 0), HWH, h, seg=16, bevel=rad * 0.08)
    cyl(name + 'c1', rad, rad * 0.95, (0, 0, rad * 0.6), HRED, h, seg=14, r2=rad * 0.55)
    k = empty(name + 'k', (0, 0, rad * 1.05), h, rot=(0, 0.75, 0))
    cyl(name + 'c2', rad * 0.55, rad * 0.9, (0, 0, rad * 0.4), HRED, k, seg=12, r2=rad * 0.08)
    ico(name + 'pom', rad * 0.26, (0, 0, rad * 0.88), HWH, k, sub=1)
    return h
santa_hat('hatL', lhead, (0.01, 0.01, 0.3), 0.15, (0.08, -0.22, 0))
santa_hat('hatT', tb, (-0.015, 0, 0.278), 0.145, (0.0, -0.2, 0))
for s in (-1, 1):
    b = empty('tbrow', (s * 0.05, -0.004, 0.08), tface)
    box('tb', (0.045, 0.012, 0.011), (0, 0, 0), RIM, b, rot=(0, s * 0.15, 0))
    tbrows.append(b)
mouthT = empty('mouthT', (0, -0.004, -0.03), tface)
box('tm', (0.06, 0.012, 0.03), (0, 0, -0.015), mat('mouthD2', (0.25, 0.03, 0.05), 0.6), mouthT)
box('tongue', (0.03, 0.013, 0.01), (0, -0.001, -0.025), mat('tongue', (0.9, 0.3, 0.35), 0.6), mouthT)
mouthT.scale = (1, 1, 0.2)
arms = {}
for s in (-1, 1):
    ap = empty('tarm', (s * 0.15, 0, 0.13), tb)
    cyl('armS', 0.016, 0.1, (s * 0.04, 0, -0.03), ENA, ap, rot=(0, s * 1.1, 0), seg=6)
    ico('hand', 0.026, (s * 0.085, 0, -0.06), RIM, ap)
    arms[s] = ap
STM = D.materials.new('steam'); STM.use_nodes = True; sn = STM.node_tree
sn.nodes.clear(); so_ = sn.nodes.new('ShaderNodeOutputMaterial'); sad = sn.nodes.new('ShaderNodeMixShader'); sad.inputs[0].default_value = 0.22
str_ = sn.nodes.new('ShaderNodeBsdfTransparent'); sem = sn.nodes.new('ShaderNodeEmission'); sem.inputs[1].default_value = 0.6
sn.links.new(str_.outputs[0], sad.inputs[1]); sn.links.new(sem.outputs[0], sad.inputs[2]); sn.links.new(sad.outputs[0], so_.inputs[0])
steams = []
for i in range(3):
    st_ = ico('steam', 0.016, (-0.05 + i * 0.05, 0, 0.3), STM, tb, sub=1, sc_=(1, 1, 2.2))
    steams.append(st_)

# ---------------- Lucho ----------------
SK = mat('skin', (0.36, 0.2, 0.12), 0.6); HA = mat('hair', (0.02, 0.015, 0.012), 0.8)
JER = mat('jersey', (0.98, 0.78, 0.02), 0.55); NAV = mat('navy', (0.02, 0.06, 0.3), 0.6)
RED = mat('sock', (0.75, 0.04, 0.06), 0.6); BOOT = mat('boot', (0.05, 0.05, 0.05), 0.4)
lucho = empty('lucho', (0, 0, 0.12))
lb = empty('lbody2', (0, 0, 0), lucho)
hips = empty('hips', (0, 0, 0.92), lb)
legs = {}
for s in (-1, 1):
    lp_ = empty('leg', (s * 0.12, 0, 0), hips)
    box('thigh', (0.17, 0.2, 0.42), (0, 0, -0.21), SK, lp_)
    box('short', (0.2, 0.23, 0.3), (0, 0, -0.13), NAV, lp_)
    box('sock', (0.172, 0.202, 0.36), (0, 0, -0.66), RED, lp_)
    box('boot', (0.19, 0.3, 0.1), (0, -0.05, -0.87), BOOT, lp_)
    legs[s] = lp_
torso = empty('torso', (0, 0, 0.92), lb)
box('chest', (0.52, 0.28, 0.6), (0, 0, 0.3), JER, torso, bevel=0.02)
box('collar', (0.2, 0.02, 0.05), (0, -0.14, 0.58), NAV, torso)
box('stripe', (0.53, 0.29, 0.04), (0, 0, 0.0), NAV, torso)
txt = D.curves.new('num', 'FONT'); txt.body = '7'; txt.size = 0.32; txt.align_x = 'CENTER'; txt.extrude = 0.005
try: txt.font = D.fonts.load(AS + '/Anton-Regular.ttf')
except Exception: pass
num = D.objects.new('num', txt); link(num, torso); num.location = (0, 0.145, 0.2); num.rotation_euler = (math.pi / 2, 0, math.pi)
num.data.materials.append(NAV)
armsL = {}
for s in (-1, 1):
    ap = empty('arm', (s * 0.31, 0, 0.55), torso)
    box('sleeve', (0.14, 0.16, 0.22), (0, 0, -0.1), JER, ap)
    box('forearm', (0.11, 0.12, 0.42), (0, 0, -0.38), SK, ap)
    armsL[s] = ap
neck = empty('neck', (0, 0, 0.6), torso)
box('neckM', (0.12, 0.12, 0.08), (0, 0, 0.03), SK, neck)
headL = empty('headL', (0, 0, 0.06), neck)
box('headM', (0.34, 0.31, 0.36), (0, 0, 0.18), SK, headL, bevel=0.02)
for s in (-1, 1):
    box('eye', (0.04, 0.02, 0.06), (s * 0.075, -0.157, 0.2), BK, headL)
    box('brow', (0.08, 0.02, 0.02), (s * 0.075, -0.157, 0.26), HA, headL)
    box('ear', (0.03, 0.06, 0.08), (s * 0.18, 0, 0.18), SK, headL)
box('nose', (0.05, 0.04, 0.06), (0, -0.165, 0.14), SK, headL)
box('smile', (0.11, 0.02, 0.025), (0, -0.157, 0.07), mat('mouthL', (0.15, 0.03, 0.03), 0.6), headL)
for i in range(34):
    a = R.uniform(0, 2 * math.pi); hgt = R.uniform(0.25, 0.42)
    if hgt < 0.3 and math.sin(a) < 0: hgt = 0.33
    rr = 0.16 if hgt < 0.36 else R.uniform(0.0, 0.14)
    if hgt >= 0.36: x, y = R.uniform(-0.15, 0.15), R.uniform(-0.13, 0.14)
    else: x, y = rr * math.cos(a), rr * math.sin(a) * 0.95
    if y < -0.12 and hgt < 0.36: y = -0.12; hgt = max(hgt, 0.34)
    c_ = box('curl', (0.1, 0.1, 0.1), (x, y, hgt), HA, headL, rot=(R.uniform(0, 1), R.uniform(0, 1), R.uniform(0, 1)))
ball = ico('ball', 0.11, (0, -0.35, 0.11), [mat('ballW', (0.95, 0.95, 0.95), 0.35), mat('ballB', (0.02, 0.02, 0.03), 0.35)], None, sub=1)
for p in ball.data.polygons:
    p.material_index = 1 if R.random() < 0.3 else 0
