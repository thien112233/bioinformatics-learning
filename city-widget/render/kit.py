"""Model kit for the miniature cities: materials, buildings, trees, people, light and camera.

World: a slab of 10 x 10. x runs to the lower right of the picture, y to the lower left, z up.
"""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix, noise

SLAB = 0.8                       # thickness of the base
CANVAS_W, CANVAS_H, TOP = 19.0, 16.2, 4.5   # picture size in units of the isometric grid
UNIT = math.sqrt(2 / 3)          # world length of 1 such unit
NIGHT = False
rnd = random.Random(7)
_faces = {}                      # material key -> list of polygons
_mats = {}
_protos = {}


def V(x, y, z=0.0):
    return Vector((x, -y, z))


def reset(night):
    global NIGHT, rnd
    bpy.ops.wm.read_factory_settings(use_empty=True)
    NIGHT = night
    rnd = random.Random(7)
    _faces.clear(); _mats.clear(); _protos.clear()


# ---------------------------------------------------------------- materials
def rgb(hexa):
    h = hexa.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c] + [1]


def scale(c, k):
    return [min(1, v * k) for v in c[:3]] + [1]


def mat(key):
    """key is 'kind#RRGGBB', for example 'brick#B4573C'."""
    if key in _mats:
        return _mats[key]
    kind, color = key.split('#')[0], rgb('#' + key.split('#')[1])
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 0.8
    geo = N.new('ShaderNodeTexCoord')
    uv, obj = geo.outputs['UV'], geo.outputs['Object']

    def node(t, src=None, **kw):
        n = N.new('ShaderNode' + t)
        if src is not None and 'Vector' in n.inputs:
            L.new(src, n.inputs['Vector'])
        for k, v in kw.items():
            n.inputs[k.replace('_', ' ')].default_value = v
        return n

    def mix(fac, a, b, mode='MIX'):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
        ins = [i for i in n.inputs if i.type == 'RGBA']
        f = n.inputs[0]
        L.new(fac, f) if hasattr(fac, 'links') else setattr(f, 'default_value', fac)
        for s, v in zip(ins, (a, b)):
            L.new(v, s) if hasattr(v, 'links') else setattr(s, 'default_value', v)
        return next(o for o in n.outputs if o.type == 'RGBA')

    def ramp(src, lo, hi):
        n = N.new('ShaderNodeMapRange'); L.new(src, n.inputs[0])
        n.inputs[1].default_value, n.inputs[2].default_value = lo, hi
        return n.outputs[0]

    bev = N.new('ShaderNodeBevel'); bev.samples = 3; bev.inputs['Radius'].default_value = 0.018

    def bump(height, strength, dist=0.02, chain=None):
        b = N.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = dist
        L.new(height, b.inputs['Height'])
        L.new(chain or bev.outputs[0], b.inputs['Normal'])
        L.new(b.outputs[0], bsdf.inputs['Normal'])
        return b.outputs[0]

    big = node('TexNoise', obj, Scale=1.7, Detail=4)
    fine = node('TexNoise', obj, Scale=38, Detail=3)
    tone = ramp(big.outputs[0], 0.3, 0.7)
    base = mix(tone, scale(color, 0.86), scale(color, 1.1))
    L.new(base, bsdf.inputs['Base Color'])

    if kind in ('brick', 'stone', 'tile', 'pave', 'plank'):
        b = N.new('ShaderNodeTexBrick')
        L.new(uv, b.inputs['Vector'])
        w, h, mortar, off, var, dark = {
            'brick': (0.16, 0.065, 0.007, 0.5, 0.28, 1.35), 'stone': (0.24, 0.12, 0.009, 0.5, 0.2, 0.6),
            'tile': (0.13, 0.105, 0.010, 0.5, 0.34, 0.35), 'pave': (0.3, 0.3, 0.012, 0.0, 0.12, 0.7),
            'plank': (0.9, 0.09, 0.008, 0.4, 0.25, 0.4)}[kind]
        b.offset = off
        b.inputs['Scale'].default_value = 1
        b.inputs['Brick Width'].default_value = w
        b.inputs['Row Height'].default_value = h
        b.inputs['Mortar Size'].default_value = mortar
        b.inputs['Mortar Smooth'].default_value = 0.3
        b.inputs['Bias'].default_value = 0
        b.inputs['Color1'].default_value = scale(color, 1 - var)
        b.inputs['Color2'].default_value = scale(color, 1 + var)
        b.inputs['Mortar'].default_value = scale(color, dark)
        L.new(mix(0.3, b.outputs['Color'], base), bsdf.inputs['Base Color'])
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
        L.new(b.outputs['Fac'], inv.inputs[1])
        first = bump(inv.outputs[0], 0.7 if kind == 'tile' else 0.45, 0.03)
        if kind == 'tile':     # each row of tiles lifts at its lower edge
            sep = node('SeparateXYZ', uv)
            fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'
            dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = h
            L.new(sep.outputs[1], dv.inputs[0]); L.new(dv.outputs[0], fr.inputs[0])
            i2 = N.new('ShaderNodeMath'); i2.operation = 'SUBTRACT'; i2.inputs[0].default_value = 1
            L.new(fr.outputs[0], i2.inputs[1])
            bump(i2.outputs[0], 0.8, 0.045, first)
        else:
            bump(fine.outputs[0], 0.15, 0.02, first)
    elif kind == 'cobble':
        v1 = node('TexVoronoi', obj, Scale=4.6); v1.feature = 'DISTANCE_TO_EDGE'
        v2 = node('TexVoronoi', obj, Scale=4.6)
        edge = ramp(v1.outputs[0], 0.0, 0.07)
        sep = N.new('ShaderNodeSeparateColor'); L.new(v2.outputs['Color'], sep.inputs[0])
        stone = mix(sep.outputs[0], scale(color, 0.8), scale(color, 1.14))
        L.new(mix(edge, scale(color, 0.45), stone), bsdf.inputs['Base Color'])
        bump(fine.outputs[0], 0.2, 0.02, bump(edge, 0.6, 0.04))
    elif kind == 'grass':
        n2 = node('TexNoise', obj, Scale=9, Detail=6)
        L.new(mix(ramp(n2.outputs[0], 0.35, 0.65), scale(color, 0.62), scale(color, 1.25)), bsdf.inputs['Base Color'])
        bump(n2.outputs[0], 0.9, 0.09)
        bsdf.inputs['Roughness'].default_value = 1
    elif kind == 'road':
        L.new(mix(ramp(fine.outputs[0], 0.35, 0.65), scale(color, 0.85), scale(color, 1.12)), bsdf.inputs['Base Color'])
        bump(fine.outputs[0], 0.25, 0.015)
    elif kind == 'soil':
        z = node('SeparateXYZ', obj)
        n2 = node('TexNoise', obj, Scale=5, Detail=8)
        L.new(mix(ramp(n2.outputs[0], 0.35, 0.68), scale(color, 0.62), scale(color, 1.3)), bsdf.inputs['Base Color'])
        bump(n2.outputs[0], 0.8, 0.09)
    elif kind == 'water':
        n2 = node('TexNoise', obj, Scale=5.5, Detail=4)
        L.new(mix(ramp(n2.outputs[0], 0.35, 0.7), scale(color, 0.72), scale(color, 1.3)), bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = 0.13
        bump(n2.outputs[0], 0.35, 0.05)
    elif kind == 'leaf':
        info = N.new('ShaderNodeObjectInfo')
        n2 = node('TexNoise', obj, Scale=7, Detail=5)
        a = mix(ramp(n2.outputs[0], 0.35, 0.65), scale(color, 0.66), scale(color, 1.22))
        hsv = N.new('ShaderNodeHueSaturation'); L.new(a, hsv.inputs['Color'])
        mr = N.new('ShaderNodeMapRange'); L.new(info.outputs['Random'], mr.inputs[0]); mr.inputs[3].default_value = 0.475; mr.inputs[4].default_value = 0.525
        L.new(mr.outputs[0], hsv.inputs['Hue'])
        mv = N.new('ShaderNodeMapRange'); L.new(info.outputs['Random'], mv.inputs[0]); mv.inputs[3].default_value = 1.2; mv.inputs[4].default_value = 0.8
        L.new(mv.outputs[0], hsv.inputs['Value'])
        L.new(hsv.outputs[0], bsdf.inputs['Base Color'])
        bump(n2.outputs[0], 0.8, 0.08)
        bsdf.inputs['Roughness'].default_value = 0.95
    elif kind == 'glass':
        L.new(base, bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = 0.12
        bsdf.inputs['Metallic'].default_value = 0.25
    elif kind == 'lit':        # a window with somebody at home: glass by day, a warm lamp by night
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = 0.12
        bsdf.inputs['Metallic'].default_value = 0.25
        if NIGHT:
            for l in list(bsdf.inputs['Base Color'].links): L.remove(l)
            bsdf.inputs['Emission Color'].default_value = rgb('#FFC46B')
            bsdf.inputs['Emission Strength'].default_value = 2.6
    elif kind == 'lamp':
        bsdf.inputs['Emission Color'].default_value = rgb('#FFD48A')
        bsdf.inputs['Emission Strength'].default_value = 9 if NIGHT else 0.25
    elif kind == 'metal':
        bsdf.inputs['Metallic'].default_value = 0.6
        bsdf.inputs['Roughness'].default_value = 0.35
        L.new(bev.outputs[0], bsdf.inputs['Normal'])
    elif kind == 'gloss':
        bsdf.inputs['Roughness'].default_value = 0.28
        L.new(bev.outputs[0], bsdf.inputs['Normal'])
    else:                      # plain: painted card
        bump(fine.outputs[0], 0.14, 0.02)
    _mats[key] = m
    return m


# ---------------------------------------------------------------- polygons
def face(m, *pts):
    """A flat polygon. pts are (x, y, z)."""
    _faces.setdefault(m, []).append([V(*p) for p in pts])


def _uv(poly):
    n = Vector((0, 0, 0))
    for i in range(len(poly)):
        n += (poly[i] - poly[0]).cross(poly[(i + 1) % len(poly)] - poly[0])
    if n.length < 1e-9:
        return [(0, 0)] * len(poly)
    n.normalize()
    if n.z < 0: n = -n
    t = Vector((0, 0, 1)).cross(n)
    t = Vector((1, 0, 0)) if t.length < 1e-3 else t.normalized()
    b = n.cross(t)
    return [(p.dot(t), p.dot(b)) for p in poly]


def mesh_of(polys, name, smooth=35):
    me = bpy.data.meshes.new(name)
    verts, idx = [], []
    for p in polys:
        idx.append(list(range(len(verts), len(verts) + len(p)))); verts += p
    me.from_pydata(verts, [], idx)
    lay = me.uv_layers.new(name='UV')
    k = 0
    for p in polys:
        for u in _uv(p):
            lay.data[k].uv = u; k += 1
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
    return me


def flush():
    for m, polys in _faces.items():
        me = mesh_of(polys, m)
        me.materials.append(mat(m))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(m, me))
    _faces.clear()


def prism(m, pts, z, h, top=None):
    """pts: (x, y) outline, raised from z by h."""
    lo, hi = [(x, y, z) for x, y in pts], [(x, y, z + h) for x, y in pts]
    face(top or m, *hi); face(m, *lo)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        face(m, lo[i], lo[j], hi[j], hi[i])


def box(x, y, w, d, h, m, z=0.0, top=None):
    prism(m, [(x, y), (x + w, y), (x + w, y + d), (x, y + d)], z, h, top)


def ngon(x, y, r, n, turn=0.0):
    return [(x + r * math.cos(turn + i * 2 * math.pi / n), y + r * math.sin(turn + i * 2 * math.pi / n)) for i in range(n)]


def cyl(x, y, r, h, m, z=0.0, n=28, top=None, turn=0.0):
    prism(m, ngon(x, y, r, n, turn), z, h, top)


def loft(m, rings, cap=True):
    """rings: lists of (x, y, z) with equal length, from the bottom to the top."""
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            q = [a[i], a[j], b[j], b[i]]
            if (Vector(q[2]) - Vector(q[3])).length < 1e-5: q = q[:3]
            face(m, *q)
    if cap:
        face(m, *rings[-1]) if (Vector(rings[-1][0]) - Vector(rings[-1][1])).length > 1e-4 else None
        face(m, *rings[0])


def turned(x, y, profile, m, n=28, turn=0.0):
    """A solid of revolution with n sides: profile is a list of (radius, z)."""
    loft(m, [[(px, py, z) for px, py in ngon(x, y, max(r, 1e-6), n, turn)] for r, z in profile])


def cone(x, y, r, h, m, z=0.0, n=28, turn=0.0):
    turned(x, y, [(r, z), (r * 1.0, z + 0.02), (0, z + h)], m, n, turn)


def flared_roof(x, y, r, h, m, z, n=4, lift=0.12, top=0.0, turn=None, ridge=None):
    """A curved eastern roof: n sides, corners that turn up. ridge: material of the ribs on its corners."""
    turn = math.pi / 4 if turn is None else turn
    seg, rings = 6, []
    for k in range(9):
        t = k / 8
        rad = top + (r - top) * (1 - t) ** 1.0
        zz = z + h * (t ** 1.55)
        ring = []
        c = ngon(x, y, rad, n, turn)
        for i in range(n):
            a, b = c[i], c[(i + 1) % n]
            for s in range(seg):
                f = s / seg
                up = lift * (abs(2 * f - 1) ** 2.6) * (1 - t) ** 2
                ring.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, zz + up))
        rings.append(ring)
    under = [(p[0], p[1], p[2] - 0.05) for p in rings[0]]
    loft(m, [under] + rings)
    if ridge:
        for i in range(n):
            for k in range(8):
                rod(rings[k][i * seg], rings[k + 1][i * seg], 0.022, ridge)


def rod(a, b, r, m, n=8):
    A, B = Vector(a), Vector(b)
    d = (B - A)
    if d.length < 1e-6: return
    d.normalize()
    u = d.cross(Vector((0, 0, 1)));  u = Vector((1, 0, 0)) if u.length < 1e-3 else u.normalized()
    w = d.cross(u)
    ring = lambda P: [tuple(P + (u * math.cos(i * 2 * math.pi / n) + w * math.sin(i * 2 * math.pi / n)) * r) for i in range(n)]
    loft(m, [ring(A), ring(B)])


def gable(x, y, w, d, z, rise, m, wall, along='y', over=0.07, thick=0.05):
    """A saddle roof. along: the direction of its ridge."""
    if along == 'y':
        P = lambda a, b, c: (x + a, y + b, c)
        W, D = w, d
    else:
        P = lambda a, b, c: (x + b, y + a, c)
        W, D = d, w
    k = rise / (W / 2)
    for b in (0, D):
        face(wall, P(0, b, z), P(W / 2, b, z + rise), P(W, b, z))
    for s in (0, 1):
        e = lambda a: a if s == 0 else W - a
        a0, a1, zl = -over, W / 2, z - over * k
        for q in ([(a0, -over, zl), (a1, -over, z + rise), (a1, D + over, z + rise), (a0, D + over, zl)],):
            up = [P(e(a), b, c + thick) for a, b, c in q]; lo = [P(e(a), b, c) for a, b, c in q]
            face(m, *up); face(m, *lo)
            for i in range(4):
                j = (i + 1) % 4
                face(m, lo[i], lo[j], up[j], up[i])
    r0, r1 = P(W / 2, -over, z + rise + thick), P(W / 2, D + over, z + rise + thick)
    rod(r0, r1, 0.03, m)


def hip(x, y, w, d, z, rise, m, over=0.1, inset=None):
    x0, y0, x1, y1 = x - over, y - over, x + w + over, y + d + over
    k = inset if inset is not None else min(w, d) / 2
    if w >= d: a, b = (x0 + k, (y0 + y1) / 2, z + rise), (x1 - k, (y0 + y1) / 2, z + rise)
    else: a, b = ((x0 + x1) / 2, y0 + k, z + rise), ((x0 + x1) / 2, y1 - k, z + rise)
    c = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    if w >= d: fs = [(c[0], c[1], b, a), (c[1], c[2], b), (c[2], c[3], a, b), (c[3], c[0], a)]
    else: fs = [(c[0], c[1], a), (c[1], c[2], b, a), (c[2], c[3], b), (c[3], c[0], a, b)]
    for f in fs: face(m, *f)
    prism(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z - 0.05, 0.05)
    rod(a, b, 0.03, m)
    for p, q in ((c[1], b if w >= d else a), (c[2], b), (c[3], a if w >= d else b)): rod(p, q, 0.026, m)


# ---------------------------------------------------------------- walls: windows, doors, signs
def slab_on(side, at, a0, z0, a1, z1, out, m, back=0.02):
    """A thin box on a wall. side 'L': the wall y = at. side 'R': the wall x = at. a runs along the wall."""
    if side == 'L': box(a0, at - back, a1 - a0, out + back, z1 - z0, m, z0)
    else: box(at - back, a0, out + back, a1 - a0, z1 - z0, m, z0)


def window(side, at, a, z, w, h, trim='card#F4EDE0', bar=True, sill=True, glass='#35607F', share=0.7):
    g = ('lit' if rnd.random() < share else 'glass') + glass
    f = min(0.025, w * 0.14)
    slab_on(side, at, a - f, z - f, a + w + f, z + h + f, 0.022, trim)
    slab_on(side, at, a, z, a + w, z + h, 0.028, g)
    if bar and w > 0.12:
        slab_on(side, at, a + w / 2 - 0.007, z, a + w / 2 + 0.007, z + h, 0.036, trim)
    if sill:
        slab_on(side, at, a - 0.04, z - f - 0.025, a + w + 0.04, z - f, 0.06, trim)


def windows(x, y, w, d, z, h, floors, nl, nr=None, fill=(0.56, 0.58), **kw):
    """Rows of windows on both walls that the camera sees."""
    fh = h / floors
    for side, at, s, ln, n in (('L', y + d, x, w, nl), ('R', x + w, y, d, nr or nl)):
        for i in range(floors):
            for j in range(n):
                cw = ln / n
                window(side, at, s + cw * (j + (1 - fill[0]) / 2), z + fh * (i + (1 - fill[1]) / 2), cw * fill[0], fh * fill[1], **kw)


def door(side, at, a, w, h, m='plank#7A4A2C', z=0.0, trim='card#F4EDE0'):
    slab_on(side, at, a - 0.03, z, a + w + 0.03, z + h + 0.03, 0.025, trim)
    slab_on(side, at, a, z, a + w, z + h, 0.035, m)


def awning(side, at, a, w, z, colors, out=0.24, drop=0.12):
    n = max(3, round(w / 0.09))
    for i in range(n):
        s, e, m = a + w * i / n, a + w * (i + 1) / n, colors[i % len(colors)]
        P = (lambda u, o, c: (u, at + o, c)) if side == 'L' else (lambda u, o, c: (at + o, u, c))
        for dz in (0, 0.018):
            face(m, P(s, 0, z - dz), P(e, 0, z - dz), P(e, out, z - drop - dz), P(s, out, z - drop - dz))
        face(m, P(s, out, z - drop), P(e, out, z - drop), P(e, out, z - drop - 0.05), P(s, out, z - drop - 0.05))


def sign(side, at, a, z, w, h, m, out=0.05, bars=2):
    slab_on(side, at, a, z, a + w, z + h, out, m)
    tall = h > w
    for i in range(bars + 1 if tall else 1):
        if tall:
            c = z + h * (i + 0.5) / (bars + 1)
            slab_on(side, at, a + w * 0.25, c - h * 0.1, a + w * 0.75, c + h * 0.1, out + 0.008, 'card#FFF6DC')
        else:
            slab_on(side, at, a + w * 0.12, z + h * 0.35, a + w * 0.88, z + h * 0.65, out + 0.008, 'card#FFF6DC')


def rooftop(x, y, w, d, z, tank=True):
    """Parapet, a stair house, a steel tank and cooling units."""
    t = 0.05
    for a in ((x, y, w, t), (x, y + d - t, w, t), (x, y + t, t, d - 2 * t), (x + w - t, y + t, t, d - 2 * t)):
        box(*a, 0.09, 'card#E9E1D3', z)
    if w > 0.8:
        box(x + w * 0.16, y + d * 0.16, w * 0.36, d * 0.4, 0.26, 'card#E4DAC8', z)
    if tank:
        cyl(x + w * 0.72, y + d * 0.35, 0.11, 0.2, 'metal#C9D2D8', z + 0.05, 16)
    box(x + w * 0.62, y + d * 0.66, 0.16, 0.12, 0.09, 'card#D5D9DA', z)


# ---------------------------------------------------------------- things that repeat
def proto(name, make):
    if name not in _protos:
        _protos[name] = make()
    return _protos[name]


def put(me, x, y, z=0.0, s=1.0, turn=None, sz=None):
    o = bpy.data.objects.new(me.name, me)
    o.location = V(x, y, z)
    o.scale = (s, s, sz or s)
    o.rotation_euler[2] = rnd.uniform(0, 6.28) if turn is None else turn
    bpy.context.scene.collection.objects.link(o)
    return o


def ico(r, sub, lump, freq, seed, squash=1.0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        n = noise.noise(v.co * freq + Vector((seed * 3.1, seed * 1.7, seed)))
        n += 0.5 * noise.noise(v.co * freq * 2.3 + Vector((seed, seed * 2.2, 5)))
        v.co *= r * (1 + lump * n)
        v.co.z *= squash
    return bm


def join(parts, name, mats):
    """parts: (bmesh, matrix, index of the material)."""
    out = bmesh.new()
    for bm, mx, mi in parts:
        bm.transform(mx)
        for f in bm.faces: f.material_index = mi; f.smooth = True
        tmp = bpy.data.meshes.new('t'); bm.to_mesh(tmp); bm.free()
        out.from_mesh(tmp); bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new(name); out.to_mesh(me); out.free()
    for m in mats: me.materials.append(mat(m))
    me.set_sharp_from_angle(angle=math.radians(40))
    return me


def stick(r, h, r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r2 if r2 is not None else r * 0.7, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    return bm


def tree(x, y, size=1.0, leaf='leaf#5E9A3C', kind='round'):
    v = rnd.randrange(3)

    def round_tree():
        r = random.Random(v * 11 + 3)
        parts = [(stick(0.05, 0.36), Matrix(), 0)]
        for i in range(8):
            a, q = r.uniform(0, 6.28), r.uniform(0.02, 0.2)
            p = Matrix.Translation((math.cos(a) * q, math.sin(a) * q, 0.42 + r.uniform(0, 0.34)))
            parts.append((ico(r.uniform(0.15, 0.23), 3, 0.42, 2.6, v * 9 + i, 0.9), p, 1))
        return join(parts, 'round', ['plain#6B4A32', leaf])

    def pine():
        parts = [(stick(0.045, 0.3), Matrix(), 0)]
        for k in range(5):
            bm = bmesh.new()
            n, r0, z0, hh = 20, 0.29 - k * 0.05, 0.16 + k * 0.17, 0.32
            tip = bm.verts.new((0, 0, z0 + hh))
            ring = [bm.verts.new((r0 * (1 if i % 2 else 0.72) * math.cos(i * 2 * math.pi / n + k), r0 * (1 if i % 2 else 0.72) * math.sin(i * 2 * math.pi / n + k), z0 - (0.05 if i % 2 else 0))) for i in range(n)]
            for i in range(n): bm.faces.new((ring[i], ring[(i + 1) % n], tip))
            bm.faces.new(ring[::-1])
            parts.append((bm, Matrix(), 1))
        me = join(parts, 'pine', ['plain#6B4A32', leaf]); me.set_sharp_from_angle(angle=0.3)
        return me

    def palm():
        parts = [(stick(0.045, 0.85, 0.03), Matrix(), 0)]
        for i in range(11):
            bm = bmesh.new(); a = i * 2 * math.pi / 11
            prev = None
            for s in range(6):
                t = s / 5; q, z, w = 0.42 * t, 0.86 + 0.16 * math.sin(t * 2.2) - 0.2 * t * t, 0.075 * math.sin(math.pi * min(1, t + 0.12)) + 0.004
                e = [bm.verts.new((q * math.cos(a) - w * math.sin(a) * k, q * math.sin(a) + w * math.cos(a) * k, z - abs(k) * 0.03)) for k in (-1, 0, 1)]
                if prev:
                    bm.faces.new((prev[0], prev[1], e[1], e[0])); bm.faces.new((prev[1], prev[2], e[2], e[1]))
                prev = e
            parts.append((bm, Matrix(), 1))
        return join(parts, 'palm', ['plain#8A6B4A', leaf])

    put(proto((kind, v, leaf), {'round': round_tree, 'pine': pine, 'palm': palm}[kind]), x, y, 0, size * rnd.uniform(0.9, 1.1))


def trees(pts, leaves, size=1.0, kind='round'):
    for i, p in enumerate(pts):
        tree(p[0], p[1], (p[2] if len(p) > 2 else 1.0) * size, leaves[i % len(leaves)], kind)


def bush(x, y, s=1.0, leaf='leaf#6FA83F', z=0.0):
    v = rnd.randrange(3)
    put(proto(('bush', v, leaf), lambda: join([(ico(0.13, 3, 0.55, 3.2, v + 20, 0.75), Matrix.Translation((0, 0, 0.05)), 0)], 'bush', [leaf])), x, y, z, s * rnd.uniform(0.8, 1.2))


def meadow(x0, y0, x1, y1, n, keep=None, leaves=('leaf#7DB23F', 'leaf#94C24B', 'leaf#5E9A3C'), flowers=('plain#F2607A', 'plain#FFD23F', 'plain#FFFFFF', 'plain#A873E0'), z=0.0):
    """Clumps of grass and a few flowers. keep(x, y): False where nothing grows."""
    for i in range(n):
        x, y = rnd.uniform(x0 + 0.05, x1 - 0.05), rnd.uniform(y0 + 0.05, y1 - 0.05)
        if keep and not keep(x, y): continue
        if rnd.random() < 0.13:
            c = rnd.choice(flowers)
            put(proto(('fl', c), lambda: join([(stick(0.008, 0.1), Matrix(), 0), (ico(0.034, 2, 0.3, 4, 2, 0.7), Matrix.Translation((0, 0, 0.11)), 1)], 'flower', ['plain#5E9A3C', c])), x, y, z, rnd.uniform(0.9, 1.3))
            continue
        l, v = rnd.choice(leaves), rnd.randrange(3)

        def tuft():
            r, bm = random.Random(v), bmesh.new()
            for k in range(9):
                a, q, h = r.uniform(0, 6.28), r.uniform(0, 0.05), r.uniform(0.05, 0.11)
                b = Vector((math.cos(a) * q, math.sin(a) * q, 0)); s = Vector((math.sin(a), -math.cos(a), 0)) * 0.014
                bm.faces.new([bm.verts.new(p) for p in (b - s, b + s, b + Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, h)))])
            return join([(bm, Matrix(), 0)], 'tuft', [l])
        put(proto(('tuft', v, l), tuft), x, y, z, rnd.uniform(0.7, 1.4))


def person(x, y, z=0.0, s=1.0):
    c, skirt, hair = rnd.choice(['#D9483B', '#2F6FC4', '#F0B429', '#3E9A6B', '#E77FA2', '#F2EEE4', '#7A56B3']), rnd.random() < 0.45, rnd.choice(['#2B211C', '#4A3224', '#8A5A34'])
    low = rnd.choice(['#34435C', '#5B4636', '#C9B796'])

    def make():
        ball = lambda r, zz, q=1: (ico(r, 2, 0, 1, 1, q), Matrix.Translation((0, 0, zz)))
        parts = [(stick(0.062 if skirt else 0.036, 0.13, 0.034), Matrix(), 1 if not skirt else 0), (stick(0.044, 0.11, 0.03), Matrix.Translation((0, 0, 0.115)), 0)]
        for k in (-1, 1): parts.append((stick(0.013, 0.1), Matrix.Translation((0.045 * k, 0, 0.115)), 0))
        b, m = ball(0.036, 0.262); parts.append((b, m, 2))
        b, m = ball(0.038, 0.275, 0.85); parts.append((b, m, 3))
        return join(parts, 'person', ['plain' + c, 'plain' + low, 'plain#E8B48F', 'plain' + hair])
    put(proto(('p', c, skirt, hair, low), make), x, y, z, 0.92 * s)


def people(pts, z=0.0):
    for p in pts: person(*p[:2], z)


def car(x, y, along, color, kind='car', z=0.0):
    """along 'x' or 'y'. x, y is its middle."""
    L, W, H = {'car': (0.62, 0.3, 0.13), 'bus': (1.25, 0.36, 0.42), 'van': (0.7, 0.32, 0.3)}[kind]
    P = (lambda a, b: (x + a, y + b)) if along == 'x' else (lambda a, b: (x + b, y + a))
    def bx(a, b, l, w, h, zz, m, t=0.0):
        lo = [P(a, b), P(a + l, b), P(a + l, b + w), P(a, b + w)]; hi = [P(a + t, b + t * 0.4), P(a + l - t, b + t * 0.4), P(a + l - t, b + w - t * 0.4), P(a + t, b + w - t * 0.4)]
        loft(m, [[(*p, zz) for p in lo], [(*p, zz + h) for p in hi]])
    body = 'gloss' + color
    bx(-L / 2, -W / 2, L, W, H, z + 0.06, body, 0.015)
    if kind == 'car':
        bx(-L * 0.28, -W * 0.44, L * 0.58, W * 0.88, 0.1, z + 0.06 + H, 'glass#26394A', 0.07)
        bx(-L * 0.16, -W * 0.37, L * 0.34, W * 0.74, 0.02, z + 0.16 + H, body)
    else:
        bx(-L * 0.46, -W / 2 - 0.006, L * 0.92, W + 0.012, 0.13, z + 0.06 + H * 0.5, 'lit#26394A')
        bx(-L * 0.4, -W * 0.3, L * 0.3, W * 0.6, 0.05, z + 0.06 + H, 'card#E8E8E4')
        bx(-L / 2 - 0.006, -W * 0.42, L + 0.012, W * 0.84, 0.15, z + 0.06 + H * 0.45, 'glass#26394A')
    for a in (-L * 0.3, L * 0.3):
        for b in (-W / 2, W / 2):
            p, q = P(a, b - 0.02), P(a, b + 0.02)
            rod((*p, z + 0.06), (*q, z + 0.06), 0.06, 'plain#22252A', 14)
    for b in (-W * 0.32, W * 0.32):
        p = P(L / 2, b); q = P(L / 2 + 0.012, b); rod((*p, z + 0.13), (*q, z + 0.13), 0.028, 'lamp#FFF2CC')


def scooter(x, y, along, color):
    P = (lambda a, b: (x + a, y + b)) if along == 'x' else (lambda a, b: (x + b, y + a))
    for a in (-0.1, 0.1): rod((*P(a, -0.012), 0.045), (*P(a, 0.012), 0.045), 0.045, 'plain#22252A', 12)
    c = [P(-0.13, -0.03), P(0.06, -0.03), P(0.06, 0.03), P(-0.13, 0.03)]
    prism('gloss' + color, c if along == 'x' else c[::-1], 0.07, 0.05)
    rod((*P(0.08, 0), 0.06), (*P(0.055, 0), 0.19), 0.016, 'gloss' + color); rod((*P(0.055, -0.06), 0.19), (*P(0.055, 0.06), 0.19), 0.01, 'plain#22252A')
    if rnd.random() < 0.6: person(*P(-0.04, 0), 0.06, 0.8)


def lamp(x, y, arm=(0, 0)):
    cyl(x, y, 0.035, 0.05, 'metal#3E4A52', 0, 10)
    rod((x, y, 0), (x, y, 0.78), 0.014, 'metal#3E4A52')
    tx, ty = x + arm[0] * 0.18, y + arm[1] * 0.18
    rod((x, y, 0.78), (tx, ty, 0.8), 0.012, 'metal#3E4A52')
    turned(tx, ty, [(0.02, 0.74), (0.045, 0.77), (0.03, 0.81)], 'lamp#FFF2CC', 12)
    if NIGHT:
        glow(tx, ty, 0.66, 2.2)


def glow(x, y, z, watt, color='#FFC27A', r=0.05):
    l = bpy.data.lights.new('glow', 'POINT'); l.energy = watt; l.color = rgb(color)[:3]; l.shadow_soft_size = r
    o = bpy.data.objects.new('glow', l); o.location = V(x, y, z); bpy.context.scene.collection.objects.link(o)


def stall(x, y, colors, w=0.55, d=0.42, side='L'):
    for a in (0, w):
        for b in (0, d): rod((x + a, y + b, 0), (x + a, y + b, 0.52), 0.013, 'plank#8A5A34')
    box(x + 0.03, y + d * 0.35, w - 0.06, d * 0.6, 0.2, 'plank#A06A3C')
    for i in range(14):
        c = rnd.choice(['#E2502F', '#F2A81D', '#6DAA35', '#F6D04A', '#C93A5B'])
        put(proto(('fruit', c), lambda: join([(ico(0.032, 2, 0, 1, 1), Matrix(), 0)], 'fruit', ['plain' + c])), x + rnd.uniform(0.08, w - 0.08), y + d * rnd.uniform(0.42, 0.88), 0.22)
    n = 6
    for i in range(n):
        a, b, m = x - 0.05 + (w + 0.1) * i / n, x - 0.05 + (w + 0.1) * (i + 1) / n, colors[i % len(colors)]
        for dz in (0, 0.02):
            face(m, (a, y - 0.05, 0.62 - dz), (b, y - 0.05, 0.62 - dz), (b, y + d + 0.1, 0.48 - dz), (a, y + d + 0.1, 0.48 - dz))
        face(m, (a, y + d + 0.1, 0.48), (b, y + d + 0.1, 0.48), (b, y + d + 0.1, 0.42), (a, y + d + 0.1, 0.42))
    if NIGHT: glow(x + w / 2, y + d * 0.9, 0.38, 0.9)


def boat(x, y, l, hull, roof, z=0.0):
    w = l * 0.34
    out = lambda k, zz, e: [(x - l / 2 * k, y - w * 0.36 * k, zz + e * 0.4), (x + l * 0.22, y - w / 2 * k, zz), (x + l / 2 * k + 0.02, y, zz + e), (x + l * 0.22, y + w / 2 * k, zz), (x - l / 2 * k, y + w * 0.36 * k, zz + e * 0.4)]
    loft('plank' + hull, [out(0.7, z - 0.02, 0), out(1, z + 0.17, 0.06)])
    box(x - l * 0.33, y - w * 0.27, l * 0.5, w * 0.54, 0.15, 'card#F6EAD0', z + 0.16)
    windows(x - l * 0.33, y - w * 0.27, l * 0.5, w * 0.54, z + 0.16, 0.15, 1, 4, 2, bar=False, sill=False)
    box(x - l * 0.36, y - w * 0.34, l * 0.56, w * 0.68, 0.035, 'plank' + roof, z + 0.31)


# ---------------------------------------------------------------- ground
def patch(x0, y0, x1, y1, m, z=0.012):
    box(x0, y0, x1 - x0, y1 - y0, z + 0.05, m, -0.05)


def ground(water=None):
    """The base with its soil and 2 streets that cross. water: outline of the rest of the ground if a river cuts it."""
    outline = water or [(0, 0), (10, 0), (10, 10), (0, 10)]
    prism('soil#8C6A48', outline, -SLAB, SLAB - 0.16)
    prism('grass#6E9A3A', outline, -0.16, 0.12, 'grass#7DAA45')
    prism('road#5B616B', [(4.45, 0), (5.75, 0), (5.75, 10), (4.45, 10)], -0.05, 0.055)
    prism('road#5B616B', [(0, 4.45), (10, 4.45), (10, 5.75), (0, 5.75)], -0.05, 0.056)
    for x0, y0, x1, y1 in ((0, 0, 4.4, 4.4), (5.8, 0, 10, 4.4), (0, 5.8, 4.4, 10)) + (() if water else ((5.8, 5.8, 10, 10),)):      # curbs
        for a in ((x0, y0, x1, y0 + 0.07), (x0, y1 - 0.07, x1, y1), (x0, y0 + 0.07, x0 + 0.07, y1 - 0.07), (x1 - 0.07, y0 + 0.07, x1, y1 - 0.07)):
            box(a[0], a[1], a[2] - a[0], a[3] - a[1], 0.055, 'card#D9D2C4', 0)
    dash = lambda x, y, w, d: box(x, y, w, d, 0.004, 'card#F3F1EA', 0.006)
    for v in (0.25, 1.15, 2.05, 2.95, 6.75, 7.65, 8.55, 9.4):
        dash(v, 5.08, 0.45, 0.045); dash(5.08, v, 0.045, 0.45)
    for i in range(6):
        s = 4.53 + i * 0.205
        dash(3.85, s, 0.45, 0.11); dash(5.9, s, 0.45, 0.11); dash(s, 3.85, 0.11, 0.45); dash(s, 5.9, 0.11, 0.45)


def pond(outline_r, cx, cy, wob=0.12, seed=1, rim='stone#C9BDA4', color='water#3E93A8'):
    """A pond: a stone rim, then water. Returns inside(x, y, margin)."""
    rad = lambda a: outline_r * (1 + wob * math.sin(2 * a + seed) + wob * 0.6 * math.sin(3 * a + seed * 2))
    ring = lambda k, z: [(cx + (rad(i * math.pi / 32) + k) * math.cos(i * math.pi / 32), cy + (rad(i * math.pi / 32) + k) * math.sin(i * math.pi / 32), z) for i in range(64)]
    loft(rim, [ring(0.12, 0), ring(0.12, 0.07), ring(0.02, 0.07), ring(0.0, 0.02)], cap=False)
    face(color, *ring(0.03, 0.035))
    return lambda x, y, m=0.0: math.hypot(x - cx, y - cy) < rad(math.atan2(y - cy, x - cx)) + 0.12 + m


# ---------------------------------------------------------------- light, camera, render
def cloud(x, y, z, s, seed):
    r = random.Random(seed)
    parts = []
    for i in range(13):
        t = r.uniform(-1, 1); size = 0.42 * (1 - 0.6 * abs(t)) * r.uniform(0.8, 1.15)
        parts.append((ico(size, 4, 0.12, 2.0, seed + i, 0.92), Matrix.Translation((t * 0.75, r.uniform(-0.16, 0.16), size * 0.55 + r.uniform(0, 0.22) * (1 - abs(t)))), 0))
    me = join(parts, 'cloud', ['plain#FFFFFF'])
    m = me.materials[0]; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Subsurface Weight'].default_value = 0.7; b.inputs['Subsurface Radius'].default_value = (0.4, 0.4, 0.4)
    b.inputs['Emission Color'].default_value = (0.8, 0.88, 1, 1); b.inputs['Emission Strength'].default_value = 0.02 if NIGHT else 0.1
    o = put(me, x, y, z, s, math.radians(45))
    v = o.modifiers.new('one', 'REMESH'); v.mode = 'VOXEL'; v.voxel_size = 0.028; v.use_smooth_shade = True      # one skin over all puffs
    f = o.modifiers.new('soft', 'SMOOTH'); f.factor = 0.5; f.iterations = 7
    t = bpy.data.textures.new('puff', 'CLOUDS'); t.noise_scale = 0.13; t.noise_depth = 3
    d = o.modifiers.new('puff', 'DISPLACE'); d.texture = t; d.strength = 0.09; d.mid_level = 0.5


def render(path, width=960, samples=96, shadow=True):
    flush()
    sc = bpy.context.scene
    if shadow:
        me = bpy.data.meshes.new('floor'); me.from_pydata([(-30, 30, -SLAB), (40, 30, -SLAB), (40, -40, -SLAB), (-30, -40, -SLAB)], [], [(0, 1, 2, 3)])
        fl = bpy.data.objects.new('floor', me); fl.is_shadow_catcher = True; sc.collection.objects.link(fl)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = rgb('#5C7FE0') if NIGHT else rgb('#CFE2F5'); bg.inputs[1].default_value = 0.3 if NIGHT else 0.95
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 0.6 if NIGHT else 3.4; sun.angle = math.radians(7)
    sun.color = rgb('#8FB0FF')[:3] if NIGHT else rgb('#FFF0D8')[:3]
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
    so.rotation_euler = (V(0, 0, 0) - V(6.5, 0.2, 7.5)).to_track_quat('-Z', 'Y').to_euler()      # from the right, so the shadow falls to the left
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = CANVAS_W * UNIT; cam.clip_end = 200
    co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    back = V(1, 1, 1).normalized()
    # The middle of the picture lies CANVAS_H / 2 below its top, and the back corner lies TOP below it.
    up = Vector((0, 0, 1)); up = (up - back * up.dot(back)).normalized()
    co.location = V(0, 0, 0) + up * ((TOP - CANVAS_H / 2) * UNIT) + back * 60
    co.rotation_euler = back.to_track_quat('Z', 'Y').to_euler()
    r = sc.render
    r.engine = 'CYCLES'; r.film_transparent = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, round(width * CANVAS_H / CANVAS_W), 100
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = path
    r.threads_mode = 'AUTO'
    c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transmission_bounces = 2; c.caustics_reflective = False; c.sample_clamp_indirect = 4
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0.8 if NIGHT else 0.2
    bpy.ops.render.render(write_still=True)
