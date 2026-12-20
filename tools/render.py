# Meridian No. 01 (fictional watch): model and renders.  blender -b -P render.py -- <mode> <outdir>
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from studio import *
from mathutils import Vector
MODE, OUT = args()[:2]
random.seed(7)

STEEL, GOLD = '#d5d8de', '#d8b47a'
case_m = mat('case', STEEL, 1, .2)
brushed = mat('brushed', STEEL, 1, .36, bump=('noise', 120, .18, .004), aniso=.8)
hand_m = mat('handm', STEEL, 1, .16)
plate = mat('plate', '#b9bdc4', 1, .34, bump=('noise', 60, .25, .006))
brass = mat('brass', '#c99f5c', 1, .3)
steel2 = mat('steel2', '#cfd3da', 1, .22)
blued = mat('blued', '#27406e', 1, .24)
ruby = mat('ruby', '#b0143c', 0, .08, trans=.6, ior=1.76)
red = mat('red', '#d9502e', .3, .35)
STRAPS = {'brown': ('#6a3f24', '#d8bf9a'), 'black': ('#15151a', '#8d8f98'), 'navy': ('#1d2c4a', '#c7cede')}
leather = mat('leather', STRAPS['brown'][0], 0, .5, bump=('cells', 42, .35, .012))
thread = mat('thread', STRAPS['brown'][1], 0, .55)
dial_m = mat('dial', '#ffffff', .45, .38, image=os.path.join(HERE, 'dial-blue.png'))
lume = mat('lume', '#e9f0e2', 0, .4)

root = empty('root')
G = {k: [] for k in ('strap', 'case', 'dial', 'index', 'hour', 'minute', 'second', 'movement', 'rotor', 'glass', 'bezel')}
def add(group, o): G[group].append(o); return o

# case, bezel, crown, lugs
add('case', lathe('case', [(1.9, -.62), (2.06, -.58), (2.17, -.42), (2.2, -.2), (2.17, -.02), (2.08, .05), (1.9, .05), (1.9, -.62)], case_m, root))
add('case', lathe('caseflank', [(2.201, -.36), (2.212, -.2), (2.201, -.06)], brushed, root))
add('bezel', lathe('bezel', [(1.87, .04), (2.12, .04), (2.14, .12), (2.05, .24), (1.93, .27), (1.87, .2), (1.87, .04)], case_m, root))
add('case', cyl('crown', .25, .3, (2.34, 0, -.22), case_m, root, 'x', .03))
add('case', cyl('stem', .14, .2, (2.18, 0, -.22), brushed, root, 'x'))
for i in range(30):
    a = i / 30 * 2 * math.pi
    add('case', cyl('knurl', .022, .24, (2.34, math.cos(a) * .25, -.22 + math.sin(a) * .25), case_m, root, 'x', 0, 8))
for sx in (-1, 1):
    for sy in (-1, 1):
        pts = [Vector((sx * 1.14, sy * (1.55 + 1.2 * t), -.22 - .34 * t * t)) for t in [i / 24 for i in range(25)]]
        add('case', sweep('lug', pts, lambda t: (.17 - .05 * t, .2 - .09 * t, 3.2), case_m, root))

# leather strap, both halves curling behind the case
def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * u**3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t**3
for sy in (-1, 1):
    cps = [Vector((0, sy * 2.2, -.34)), Vector((0, sy * 4.3, -.45)), Vector((0, sy * 4.0, -3.0)), Vector((0, sy * .9, -3.3))]
    path = [bez(*cps, i / 80) for i in range(81)]
    add('strap', sweep('strap', path, lambda t: (1.0 - .14 * t, .115, 3.6), leather, root, csec=48))
    for k in (-1, 1):
        for i in range(2, 76, 3):
            a, b = path[i], path[i + 2]
            def off(p, j):
                tang = (path[min(j + 1, 80)] - path[max(j - 1, 0)]).normalized()
                nor = tang.cross(Vector((1, 0, 0))).normalized()
                if nor.z < 0 and j < 40: nor = -nor
                return p + Vector((k * (.86 - .12 * j / 80), 0, 0)) + nor * .118
            add('strap', sweep('st', [off(a, i), off(b, i + 2)], lambda t: (.014, .012, 2), thread, root, csec=8))
    add('strap', cyl('bar', .07, 2.1, (0, sy * 2.36, -.36), steel2, root, 'x'))

# dial and applied indices
seg = 160
verts = [(0, 0, .02)] + [(1.89 * math.cos(2 * math.pi * i / seg), 1.89 * math.sin(2 * math.pi * i / seg), .02) for i in range(seg)]
uvs = [(.5 + v[0] / 3.78, .5 + v[1] / 3.78) for v in verts]
add('dial', mesh('dial', verts, [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)], dial_m, root, uvs=uvs, smooth=False))
add('index', lathe('rehaut', [(1.82, .02), (1.88, .02), (1.88, .17), (1.82, .02)], brushed, root))
def baton(angle, r0, r1, w, off=0):
    d = Vector((math.sin(angle), math.cos(angle))); n = Vector((d.y, -d.x))
    pts = [d * r0 + n * (off - w / 2), d * r0 + n * (off + w / 2), d * r1 + n * (off + w / 2), d * r1 + n * (off - w / 2)]
    add('index', prism('baton', [(p.x, p.y) for p in pts], .045, hand_m, root, z=.025, bevel=.012))
for h in range(12):
    a = h * math.pi / 6
    if h == 3:
        add('index', prism('datef', [(1.16, -.15), (1.56, -.15), (1.56, .15), (1.16, .15)], .025, hand_m, root, z=.02))
        add('index', prism('datew', [(1.19, -.12), (1.53, -.12), (1.53, .12), (1.19, .12)], .01, lume, root, z=.04, bevel=0))
        add('index', text('20', .2, mat('ink', '#14161b', 0, .5), root, (1.36, 0, .052)))
    elif h == 0:
        baton(a, 1.32, 1.66, .06, -.05); baton(a, 1.32, 1.66, .06, .05)
    else:
        baton(a, 1.42, 1.66, .07)

# hands (modelled pointing at 12)
def dauphine(group, length, width, tail, z):
    add(group, prism(group + 'a', [(0, -tail), (-width / 2, 0), (0, length), (0, 0)], .022, hand_m, root, z=z, bevel=.004))
    add(group, prism(group + 'b', [(0, -tail), (0, 0), (0, length), (width / 2, 0)], .03, hand_m, root, z=z, bevel=.004))
    add(group, cyl(group + 'hub', width * .75, .04, (0, 0, z + .015), hand_m, root, bevel=.008))
dauphine('hour', 1.08, .2, .26, .075)
dauphine('minute', 1.64, .15, .32, .12)
add('second', prism('sec', [(-.016, -.45), (.016, -.45), (.008, 1.74), (-.008, 1.74)], .018, red, root, z=.175, bevel=.003))
add('second', cyl('sec-w', .075, .022, (0, -.4, .184), red, root, bevel=.006))
add('second', cyl('sec-c', .09, .08, (0, 0, .17), red, root, bevel=.012))
add('second', cyl('pin', .035, .09, (0, 0, .19), hand_m, root, bevel=.01))

# movement
def gear(x, y, z, r, teeth, m, spokes=5):
    pts = []
    for i in range(teeth * 4):
        a = i / (teeth * 4) * 2 * math.pi
        rr = r if i % 4 in (1, 2) else r * (1 - 2.2 / teeth)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    add('movement', prism('gear', pts, .05, m, root, z=z, bevel=.006))
    add('movement', lathe('rim', [(r * .62, z + .05), (r * .72, z + .05), (r * .72, z + .075), (r * .62, z + .075)], m, empty('g', root), seg=64, closed=True))
    G['movement'][-1].parent.location = (x, y, 0)
    for k in range(spokes):
        a = k / spokes * 2 * math.pi; d, n = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        c = Vector((x, y))
        add('movement', prism('spoke', [tuple(c + n * .02), tuple(c - n * .02), tuple(c + d * r * .65 - n * .02), tuple(c + d * r * .65 + n * .02)], .02, m, root, z=z + .05, bevel=.004))
    add('movement', cyl('jwl', max(.05, r * .12), .07, (x, y, z + .085), ruby, root, bevel=.015))
def screw(x, y, z):
    add('movement', cyl('screw', .07, .04, (x, y, z), blued, root, bevel=.012))
    s = add('movement', cyl('slot', .012, .12, (x, y, z + .022), steel2, root, 'x', 0, 8)); s.rotation_euler.z = random.random() * 3
add('movement', cyl('mainplate', 1.84, .1, (0, 0, -.33), plate, root, bevel=.02, seg=128))
for r in (1.72, 1.55):
    add('movement', lathe('groove', [(r, -.275), (r + .02, -.27), (r + .04, -.275)], steel2, root))
for spec in [(-.55, .55, -.27, .66, 40, brass), (.35, .8, -.25, .42, 28, steel2), (.8, .15, -.27, .5, 32, brass),
             (-.9, -.35, -.25, .36, 24, steel2), (.55, -.55, -.27, .3, 20, brass), (-.15, -.15, -.24, .22, 16, steel2)]:
    gear(*spec)
add('movement', lathe('balance', [(.5, -.2), (.58, -.2), (.58, -.14), (.5, -.14)], brass, empty('b', root), closed=True))
G['movement'][-1].parent.location = (-.2, -1.05, 0)
for k in range(3):
    s = add('movement', cyl('bspoke', .022, 1.05, (-.2, -1.05, -.17), brass, root, 'x', 0, 12)); s.rotation_euler.z = k * math.pi / 3
spiral = [Vector((-.2 + (.05 + t * .05) * math.cos(t), -1.05 + (.05 + t * .05) * math.sin(t), -.12)) for t in [i / 12 for i in range(0, 200)] if t < 7.2]
add('movement', sweep('hair', spiral, lambda t: (.006, .006, 2), blued, root, up=(0, 0, 1), csec=6))
def bridge(pts, z):
    add('movement', prism('bridge', pts, .07, plate, root, z=z, bevel=.03))
    for x, y in (pts[0], pts[len(pts) // 2]): screw(x * .92, y * .92, z + .09)
bridge([(.6, 1.6), (1.45, .9), (1.62, .3), (1.15, .38), (.82, .72), (.45, 1.2)], -.2)
bridge([(-1.65, .25), (-1.55, -.75), (-.95, -1.35), (-.82, -.95), (-1.2, -.45), (-1.25, .15)], -.2)
bridge([(.25, -1.68), (1.15, -1.25), (1.5, -.6), (1.02, -.72), (.72, -1.05), (.2, -1.3)], -.2)

# winding rotor behind the movement
outer = [(1.76 * math.cos(a), 1.76 * math.sin(a)) for a in [math.pi + i / 40 * math.pi for i in range(41)]]
inner = [(.34 * math.cos(a), .34 * math.sin(a)) for a in [2 * math.pi - i / 20 * math.pi for i in range(21)]]
add('rotor', prism('rotor', outer + inner, .07, brushed, root, z=-.5, bevel=.025))
add('rotor', cyl('axle', .3, .12, (0, 0, -.47), case_m, root, bevel=.03))
for r in (1.45, 1.6):
    add('rotor', lathe('rline', [(r, -.42), (r + .025, -.415), (r + .05, -.42)], brass, root, seg=160))
t = add('rotor', text('MERIDIAN  CALIBRE M1', .16, brass, root, (0, -1.1, -.415), spacing=1.25))

# domed sapphire: mostly transparent with a faint reflection
gm = bpy.data.materials.new('glass'); gm.use_nodes = True
nt = gm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
tr, gl, mix = nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeBsdfGlossy'), nt.nodes.new('ShaderNodeMixShader')
gl.inputs['Roughness'].default_value = .14; mix.inputs['Fac'].default_value = .011
nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
add('glass', lathe('glass', [(1.87, .25), (1.7, .33), (1.2, .4), (.6, .43), (.001, .44)], gm, root))

# ---------------- studio ----------------
world(.55)
area((-6, -5, 8), 650, 5); area((7, -2, 4), 260, 4, color=(1, .9, .8)); area((-5, 5, 3), 420, .8, 6, (.75, .85, 1)); area((3, 6, 6), 300, 3); area((0, -7, 2), 90, 6)
setup()

def style(metal='steel', dial='blue', strap='brown'):
    c = STEEL if metal == 'steel' else GOLD
    for m in (case_m, brushed, hand_m): set_color(m, c)
    set_image(dial_m, os.path.join(HERE, f'dial-{dial}.png'))
    set_color(leather, STRAPS[strap][0]); set_color(thread, STRAPS[strap][1])

ALL = [o for objs in G.values() for o in objs]
def show(visible, holdout=()):
    for o in ALL: o.hide_render = True; o.is_holdout = False
    for k in visible:
        for o in G[k]: o.hide_render = False
    for k in holdout:
        for o in G[k]: o.hide_render = False; o.is_holdout = True
def pose(h, m, s):
    for group, turns in (('hour', (h % 12 + m / 60) / 12), ('minute', m / 60), ('second', s / 60)):
        a = -turns * 2 * math.pi
        for o in G[group]:
            base = o.get('base')
            if base is None:
                base = o['base'] = [*o.location, o.rotation_euler.z]
            x, y = base[0], base[1]
            o.location.x, o.location.y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
            o.rotation_euler.z = base[3] + a
LAYERS = ('strap', 'case', 'bezel', 'dial', 'index', 'hour', 'minute', 'second')
ASSEMBLED = LAYERS + ('glass',)
BASE_Z = {o: o.location.z for o in ALL}
OFFSET = {'glass': 3.5, 'bezel': 2.55, 'second': 2.0, 'minute': 1.75, 'hour': 1.5, 'index': .95, 'dial': .55, 'movement': -.6, 'rotor': -1.55, 'case': -2.55, 'strap': -2.55}
def explode(k):
    for group, objs in G.items():
        for o in objs: o.location.z = BASE_Z[o] + OFFSET[group] * k

def hero(metal, dial, strap, name, w=1600, h=1600, samples=128):
    style(metal, dial, strap); show(ASSEMBLED); pose(10, 9, 36); view(-22, 56, 24, (0, 0, -.7), 105)
    render(OUT, name, w, h, samples)

def layers():
    view(0, 90, 30, ortho=8.6); pose(0, 0, 0)
    for s in STRAPS:
        style(strap=s); show(('strap',), ('case', 'bezel')); render(OUT, f'l-strap-{s}', 1500, 1500, 64)
    for metal in ('steel', 'gold'):
        style(metal); show(('case', 'bezel'), ('strap', 'dial')); render(OUT, f'l-case-{metal}', 1500, 1500, 96)
        for dial in ('blue', 'silver', 'green'):
            style(metal, dial); show(('dial', 'index'), ('case', 'bezel')); render(OUT, f'l-dial-{dial}-{metal}', 1500, 1500, 64)
        for hand in ('hour', 'minute', 'second'):
            show((hand,)); render(OUT, f'l-{hand}-{metal}', 1500, 1500, 48)

if MODE == 'test':
    hero('steel', 'blue', 'brown', 'test-hero', 1000, 1000, 48)
    style(); view(0, 90, 30, ortho=8.6); show(ASSEMBLED); render(OUT, 'test-top', 800, 800, 32)
    show(tuple(G)); explode(1); view(-14, 20, 40, (0, 0, -.5), 105); render(OUT, 'test-explode', 1000, 900, 32)
else:
    layers()
    hero('steel', 'blue', 'brown', 'hero-a'); hero('gold', 'silver', 'black', 'hero-b'); hero('steel', 'green', 'navy', 'hero-c')
    style()
    show(('movement', 'rotor', 'case', 'strap'))
    for o in G['rotor']: o.hide_render = True
    view(-18, 62, 11, (.1, .2, -.25), 110, .25, (.1, .4, -.2)); render(OUT, 'macro-movement', 1600, 1200, 160)
    show(ASSEMBLED); pose(10, 9, 36)
    view(62, 30, 11, (2.0, -.2, -.2), 110, .25, (2.4, -.1, -.1)); render(OUT, 'macro-crown', 1600, 1200, 160)
    view(-20, 58, 11, (-.2, .55, .1), 115, .22, (0, .7, .1)); render(OUT, 'macro-dial', 1600, 1200, 160)
    show(tuple(G))
    for i in range(36):
        k = i / 35; e = k * k * (3 - 2 * k)
        explode(e); view(-22 + 8 * e, 56 - 38 * e, 24 + 17 * e, (0, 0, -.7 + .2 * e), 105)
        render(OUT, f'explode-{i:02d}', 1300, 1200, 56)
