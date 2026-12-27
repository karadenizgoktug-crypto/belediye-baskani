# Çevre: yollar, ağaçlar, tarlalar, araçlar, insanlar, küçük eşyalar
import math
from mathutils import Matrix, Vector
A, SW = .27, .5      # asfalt yarı genişliği

# maske bitleri (oyun): 1=y-1  2=x+1  4=y+1  8=x-1 ; oyun x -> blender +Y, oyun y -> blender +X
ARM = {1: (-1, 0), 2: (0, 1), 4: (1, 0), 8: (0, -1)}

def road(k, mask, city=True):
    k.ground = True; R = k.rng; arms = [ARM[b] for b in (1, 2, 4, 8) if mask & b]; n = len(arms); a = A if city else .2
    asf = 'asphalt' if city else 'asph_d'
    def strip(m, d, hw, h, t0=0., t1=.5, off=0.):
        cx, cy = d[0] * (t0 + t1) / 2, d[1] * (t0 + t1) / 2; L = t1 - t0
        if d[0]: k.box(m, cx, off, 0, L, hw * 2, h)
        else: k.box(m, off, cy, 0, hw * 2, L, h)
    if city:
        k.box('paver_r' if 0 else 'paver_g', 0, 0, -.02, 1., 1., .02 + .026)       # kaldırım
        # asfalt çukur: kaldırımın üstüne koyu yüzey değil, gerçek bordür: 4 köşe + kolsuz kenarlar
        k.g.clear()
        for sx in (-1, 1):
            for sy in (-1, 1): k.box('paver_g', sx * (a + (.5 - a) / 2), sy * (a + (.5 - a) / 2), 0, .5 - a, .5 - a, .026)
        for b, d in ARM.items():
            if not mask & b:
                if d[0]: k.box('paver_g', d[0] * (a + (.5 - a) / 2), 0, 0, .5 - a, 2 * a, .026)
                else: k.box('paver_g', 0, d[1] * (a + (.5 - a) / 2), 0, 2 * a, .5 - a, .026)
        k.box(asf, 0, 0, 0, 1., 1., .004)
        cw = .020   # bordür taşı + kırmızı şerit
        def curb(x, y, w, d): k.box('curb', x, y, 0, w, d, .030)
        for b, d in ARM.items():
            if mask & b:
                for s in (-1, 1):
                    if d[0]: curb(d[0] * (a + .5) / 2, s * (a + cw / 2), .5 - a, cw)
                    else: curb(s * (a + cw / 2), d[1] * (a + .5) / 2, cw, .5 - a)
            else:
                if d[0]: curb(d[0] * (a + cw / 2), 0, cw, 2 * a)
                else: curb(0, d[1] * (a + cw / 2), 2 * a, cw)
        for sx in (-1, 1):
            for sy in (-1, 1): k.box('curb', sx * (a + cw / 2), sy * (a + cw / 2), 0, cw, cw, .030)
        # kırmızı-gri kilit taşı şeridi
        for b, d in ARM.items():
            if mask & b:
                for s in (-1, 1): 
                    if d[0]: k.box('paver_r', d[0] * (a + .5) / 2, s * .40, 0, .5 - a, .075, .0272)
                    else: k.box('paver_r', s * .40, d[1] * (a + .5) / 2, 0, .075, .5 - a, .0272)
            else:
                if d[0]: k.box('paver_r', d[0] * .40, 0, 0, .075, .88 - .02, .0272)
                else: k.box('paver_r', 0, d[1] * .40, 0, .88 - .02, .075, .0272)
        z = .0048
        if n == 0: k.cyl('curb', 0, 0, 0, .12, .025, 24); k.cyl('grass_r', 0, 0, 0, .10, .034, 24)
    else:
        z = .0068
        if n == 0: k.cyl('dirt', 0, 0, 0, .30, .003, 24); k.cyl(asf, 0, 0, 0, .23, .006, 24)
        else:
            k.cyl('dirt', 0, 0, 0, a + .045, .003, 24); k.cyl(asf, 0, 0, 0, a, .006, 24)
            for d in arms: strip('dirt', d, a + .045, .0032); strip(asf, d, a, .0062)
    # çizgiler
    def dash(d, t0, t1, w=.011): strip('line', d, w / 2, z, t0, t1)
    if n == 2 and mask in (5, 10):
        for d in arms: dash(d, 0, .0625); dash(d, .1875, .3125); dash(d, .4375, .5)
    elif n == 2:   # dönüş
        for d in arms: dash(d, .36, .5)
        cx = sum(d[0] for d in arms) * .36; cy = sum(d[1] for d in arms) * .36
        for i in range(3):
            t = (i + .5) / 3 * math.pi / 2; a0 = math.atan2(-arms[0][1] - 0, -arms[0][0]); 
            p = Vector((cx, cy)) + Vector((-(arms[0][0]) * 1, -(arms[0][1]) * 1)) * .36 * math.sin(t) + Vector((-(arms[1][0]), -(arms[1][1]))) * .36 * math.cos(t)
            tg = Vector((-(arms[0][0]), -(arms[0][1]))) * math.cos(t) - Vector((-(arms[1][0]), -(arms[1][1]))) * math.sin(t)
            k.box('line', p.x, p.y, 0, .1, .011, z + .0001 * i, math.degrees(math.atan2(tg.y, tg.x)))
    elif n == 1: dash(arms[0], .05, .175); dash(arms[0], .3, .425)
    elif n >= 3 and city:
        for d in arms:
            for i in range(7):   # yaya geçidi
                o = -.225 + i * .075
                if d[0]: k.box('line', d[0] * .345, o, 0, .10, .036, z)
                else: k.box('line', o, d[1] * .345, 0, .036, .10, z)
            strip('line', d, .13, z, .425, .437, 0) if 0 else None
            # dur çizgisi (sağ şerit)
            if d[0]: k.box('line', d[0] * .43, d[0] * -.13 * -1, 0, .014, .24, z)
            else: k.box('line', -d[1] * .13 * 1, d[1] * .43, 0, .24, .014, z)
    elif n >= 3:
        for d in arms: dash(d, .3, .425)
    if city and n and R.random() < 2: k.cyl('conc_d', .06, .08, 0, .026, z + .0002, 14)
    k.ground = False

BH = .21
def bz(x): return BH * (1 + math.cos(math.pi * x / 1.25)) / 2 if abs(x) < 1.25 else 0.
ARCH = [(0, .30, .165), (-.66, .20, .085), (.66, .20, .085)]      # merkez, yarı açıklık, yükseklik
def intr(x):
    for c, r, h in ARCH:
        if abs(x - c) < r: return h * math.sqrt(max(0, 1 - ((x - c) / r) ** 2))
    return -.03
def bridge(k, front=False):
    """Kemerli, hafif kambur taş köprü. Su düzlemi z=0; gözlerin arasından dere görünür. front: yalnız öndeki korkuluk (araçların önüne çizilir)."""
    k.ground = False; n = 150; L = 1.5; W = .235; xs = [-L + 2 * L * i / n for i in range(n + 1)]
    for a, b in zip(xs, xs[1:]):
        za, zb = bz(a), bz(b); end = max(abs(a), abs(b)) > 1.26   # uçlar: düz toprak yol
        if not front:
            for y0, y1, m, o in ((-.245, .245, 'dirt' if end else 'curb', .003), (-.2, .2, 'asph_d', .0062)): k.face(m, [(a, y0, za + o), (b, y0, zb + o), (b, y1, zb + o), (a, y1, za + o)], [(a, y0), (b, y0), (b, y1), (a, y1)])
        if end: continue
        for s in ((1,) if front else (-1, 1)):
            y = s * W; q = lambda yy, z0, z1, z2, z3, m: k.face(m, ([(a, yy, z0), (b, yy, z1), (b, yy, z2), (a, yy, z3)][::-1] if s > 0 or yy > 0 else [(a, yy, z0), (b, yy, z1), (b, yy, z2), (a, yy, z3)]), [(a, z0), (b, z1), (b, z2), (a, z3)])
            if not front: q(y + .022, intr(a), intr(b), zb, za, 'stone'); q(y - .022, za, zb, zb + .05, za + .05, 'stone') if s < 0 else None
            if s < 0 or front:
                q(y + .022, za, zb, zb + .05, za + .05, 'stone'); q(y - .022, za, zb, zb + .05, za + .05, 'stone') if front else None
                k.face('curb', [(a, y - .03, za + .056), (b, y - .03, zb + .056), (b, y + .03, zb + .056), (a, y + .03, za + .056)]); k.face('curb', [(a, y + .03, za + .046), (b, y + .03, zb + .046), (b, y + .03, zb + .056), (a, y + .03, za + .056)][::-1])
        if not front and intr((a + b) / 2) > -.02: k.face('stone', [(a, -W, intr(a)), (b, -W, intr(b)), (b, W, intr(b)), (a, W, intr(a))][::-1], [(a * 3, 0), (b * 3, 0), (b * 3, .5), (a * 3, .5)])
    for x in (-1.25, 1.25):
        for s in ((1,) if front else (-1,)): k.box('stone', x, s * W, 0, .075, .075, .10); k.box('curb', x, s * W, .10, .09, .09, .016); k.sph('curb', x, s * W, .125, .025, 1, 10)
    if front: return
    for c, r, h in ARCH:      # kemer taşları
        m = 15
        for i in range(m):
            t0, t1 = math.pi * (i + .06) / m, math.pi * (i + .94) / m; k.face('curb', [(c + rr * math.cos(t), W + .025, max(-.03, (h + rr - r) * math.sin(t))) for rr, t in ((r, t0), (r, t1), (r + .034, t1), (r + .034, t0))])
    for x in (-.40, .40): k.cyl('stone', x, W + .01, -.03, .062, .13, 10, .055); k.cyl('curb', x, W + .01, .10, .062, .03, 10, .01)   # sel yaran
    k.box('curb', 0, W + .024, bz(0) - .006, .05, .006, .045)
    for i in range(12):
        x = -1.375 + i * .25; h2 = .0625; k.face('line', [(x - h2, -.0055, bz(x - h2) + .0085), (x + h2, -.0055, bz(x + h2) + .0085), (x + h2, .0055, bz(x + h2) + .0085), (x - h2, .0055, bz(x - h2) + .0085)])

def field(k, kind, *_):
    k.ground = True; R = k.rng; se = k.season
    if kind == 'bugday':
        k.box('dirt', 0, 0, 0, 1., 1., .003); k.ground = False
        m = {'ilkbahar': 'leaf_sp', 'yaz': 'basak', 'sonbahar': None, 'kis': None}[se]
        if m:
            for i in range(34): rowleaf(k, m, -.485 + i * .0294, 150 if se == 'yaz' else 60, .048 if se == 'yaz' else .03)
        else:
            for i in range(20): rowleaf(k, 'basak', -.47 + i * .05, 26, .014)
    elif kind == 'aycicegi':
        k.box('soil', 0, 0, 0, 1., 1., .003); k.ground = False
        if se in ('yaz', 'ilkbahar'):
            for i in range(8):
                for j in range(9):
                    x, y = -.43 + i * .123, -.45 + j * .112 + R.uniform(-.01, .01); h = .085 if se == 'yaz' else .04; k.leafblob('leaf_fr', x, y, h * .5, h * .42, 34, .014, 1, core=False)
                    if se == 'yaz': k.cyl('fl_yy', x + .012, y - .008, h + .012, .021, .004, 9, ax='x'); k.cyl('wood', x + .0165, y - .008, h + .012, .010, .002, 8, ax='x')
    elif kind == 'sebze':
        k.box('soil', 0, 0, 0, 1., 1., .003); k.ground = False
        if se != 'kis':
            for i in range(9):
                for j in range(13): k.leafblob(['leaf_fr', 'leaf', 'leaf_olive'][i % 3], -.44 + i * .11, -.46 + j * .077, .02, .024, 26, .012, core=False)
    elif kind == 'nadas':
        k.box('soil' if se in ('ilkbahar', 'kis') else 'dirt', 0, 0, 0, 1., 1., .003); k.ground = False
        if se in ('yaz', 'sonbahar'):
            for i in range(22): rowleaf(k, 'basak', -.477 + i * .0455, 50, .012)
    elif kind == 'zeytin':
        k.ground = False
        for i in range(3):
            for j in range(3): x, y = -.33 + i * .33 + R.uniform(-.03, .03), -.33 + j * .33 + R.uniform(-.03, .03); k.trunk(x, y, .07, .012); k.leafblob('leaf_olive', x, y, .11, .07, 420, .011, .8); k.leafblob('leaf_olive', x + .03, y + .03, .13, .05, 220, .011, .8)
    k.ground = False

def rowleaf(k, m, x, n, h):
    import numpy as np
    r = k.nr; y = r.random(n) - .5; xx = x + r.normal(size=n) * .006; zz = h * (.75 + .5 * r.random(n)); w = .008
    q = np.stack([np.stack([xx, y - w / 2, zz * 0], 1), np.stack([xx, y + w / 2, zz * 0], 1), np.stack([xx + r.normal(size=n) * .012 + .006, y + w, zz], 1), np.stack([xx + r.normal(size=n) * .012 + .006, y - w, zz], 1)], 1)
    k.leaves.setdefault((m, k.ground), []).append((q, r.random(n)))

def nature(k, kind, *_):
    R = k.rng
    if kind == 'cinar': k.tree(0, 0, .56, 'oak')
    elif kind == 'mese': k.tree(0, 0, .44, 'oak')
    elif kind == 'kavak': k.tree(0, 0, .74, 'poplar')
    elif kind == 'kavak2': k.tree(0, 0, .62, 'poplar')
    elif kind == 'cam': k.tree(0, 0, .62, 'pine')
    elif kind == 'cam2': k.tree(0, 0, .48, 'pine')
    elif kind == 'selvi': k.tree(0, 0, .52, 'cypress')
    elif kind == 'meyve': k.tree(.01, 0, .34, 'fruit')
    elif kind == 'meyve2': k.tree(0, 0, .30, 'fruit')
    elif kind == 'cadde': k.tree(0, 0, .36, 'fruit', limed=True)
    elif kind == 'cali':
        if k.season != 'kis': k.leafblob('leaf_oak' if k.season != 'sonbahar' else 'leaf_au2', 0, 0, .035, .055, 420, .012, .8); k.leafblob('leaf' if k.season != 'sonbahar' else 'leaf_au1', .05, .03, .025, .038, 240, .011, .8)
        else: k.leafblob('leaf_cyp', 0, 0, .035, .05, 420, .012, .8); k.leafblob('leaf_cyp', .05, .03, .025, .038, 240, .011, .8)
    elif kind == 'ot':
        if k.season != 'kis':
            for i in range(6): x, y = R.uniform(-.09, .09), R.uniform(-.09, .09); blade(k, 'leaf_sp' if k.season == 'ilkbahar' else 'cayir' if k.season == 'yaz' else 'cayir_s', x, y, 14, .042)
    elif kind == 'cicek':
        if k.season in ('ilkbahar', 'yaz'): k.flowers(0, 0, .26, .26, 34 if k.season == 'ilkbahar' else 18, ('fl_r', 'fl_y', 'fl_w') if k.season == 'ilkbahar' else ('fl_y', 'fl_w', 'fl_p'))
    elif kind == 'tas':
        for i in range(4): k.sph('stone_r', R.uniform(-.06, .06), R.uniform(-.06, .06), 0, R.uniform(.015, .04), .75, 7, sx=1.2)
    elif kind in ('balya', 'balya2'):
        if k.season in ('ilkbahar', 'kis'): return
        for i, (x, y) in enumerate(((-.12, -.05), (.1, .1)) if kind == 'balya' else ((.03, 0),)): k.cyl('saman', x, y - .04, .045, .045, .08, 16, ax='y')
    elif kind == 'saz':
        import numpy as np
        for i in range(7): x, y = R.uniform(-.08, .08), R.uniform(-.08, .08); k.leaves.setdefault(('leaf_fr' if k.season in ('yaz', 'ilkbahar') else 'basak', False), []); blade(k, 'leaf_fr' if k.season in ('yaz', 'ilkbahar') else 'basak', x, y, 14, .11)

def blade(k, m, x, y, n, h):
    import numpy as np
    r = k.nr; a = r.random(n) * 6.28; b = np.stack([x + .012 * np.cos(a), y + .012 * np.sin(a), a * 0], 1); t = b + np.stack([np.cos(a) * .03, np.sin(a) * .03, h * (.6 + .5 * r.random(n))], 1); w = np.stack([-np.sin(a), np.cos(a), a * 0], 1) * .004
    k.leaves.setdefault((m, k.ground), []).append((np.stack([b - w, b + w, t + w * .2, t - w * .2], 1), r.random(n)))

def prop(k, kind, *_):
    if kind == 'lamba0': k.lamp(0, 0, .24, 0, .07)          # +X yönüne (oyun +y)
    elif kind == 'lamba1': k.lamp(0, 0, .24, 180, .07)
    elif kind == 'lamba2': k.lamp(0, 0, .24, 90, .07)
    elif kind == 'lamba3': k.lamp(0, 0, .24, -90, .07)
    elif kind == 'durak':
        k.box('dark', -.05, -.1, 0, .008, .008, .13); k.box('dark', -.05, .1, 0, .008, .008, .13); k.box('blue', -.02, 0, .13, .09, .23, .01); k.box('glass', -.055, 0, .02, .004, .19, .1); k.box('wood_l', -.03, 0, .03, .03, .16, .006); k.box('neon_w', -.03, .108, .02, .05, .006, .09)
    elif kind == 'insaat':
        k.ground = True; k.box('dirt', 0, 0, 0, .96, .96, .004); k.ground = False
        for f in range(3): k.box('concrete', -.08, -.08, f * .16, .56, .56, .014); [k.box('concrete', x, y, f * .16, .03, .03, .16) for x in (-.33, -.08, .17) for y in (-.33, -.08, .17)]
        for u in (-.36, -.18, 0, .2):
            k.box('steel', .235, u, 0, .006, .006, .56); k.box('steel', u, .235, 0, .006, .006, .56)
        for z in (.15, .3, .45): k.box('wood_l', .225, -.08, z, .045, .6, .006); k.box('wood_l', -.08, .225, z, .6, .045, .006); k.box('steel', .24, -.08, z + .06, .004, .6, .004); k.box('steel', -.08, .24, z + .06, .6, .004, .004)
        k.box('yellow', .36, -.33, 0, .03, .03, .85); k.box('yellow', .16, -.33, .8, .62, .022, .022); k.box('dark', .42, -.33, .76, .06, .05, .05); k.box('dark', .0, -.33, .55, .003, .003, .25); k.box('wood_l', .0, -.33, .52, .08, .05, .03)
        for i in range(3): k.box('brick', .3 + .0, .1 + i * .07, 0, .06, .05, .04)
        k.person(.34, .32, 'orange', 'blue', 30); k.person(.2, .38, 'yellow', 'dark', 160); k.car(-.2, .38, 90, 'car_e0a526', 'pickup')
    elif kind == 'koyevi':
        k.box('stone', 0, 0, 0, .34, .28, .14); k.hip('roof_old', 0, 0, .14, .34, .28, .1); k.win('x', .17, .06, .04, .045, .05); k.door('y', .14, 0, .01, .05, .09); k.chimney(-.05, .02, .2, .08); k.box('wood_l', -.30, .02, 0, .16, .2, .1); k.gable('roof_old', 'wood_l', -.30, .02, .1, .16, .2, .06, .02, 'y'); k.tree(.28, .22, .3, 'fruit')
        for i in range(4): k.sph('white', .3 + i * .05, -.2 + (i % 2) * .08, .024, .019, .8, 8, sx=1.3); k.sph('dark', .325 + i * .05, -.2 + (i % 2) * .08, .028, .008, 1, 6)
    elif kind == 'kayik':
        k.box('wood', 0, 0, 0, .16, .05, .025, taper=-.008); k.box('white', 0, 0, .02, .166, .056, .008); k.box('wood_l', 0, 0, .02, .02, .05, .012); k.person(-.02, 0, 'blue', 'dark', 0, .06)
    elif kind == 'direk': k.box('wood', 0, 0, 0, .014, .014, .42); k.box('wood', 0, 0, .37, .010, .14, .010)
    elif kind == 'cit': k.fence('wood_l', [(0, -.5), (0, .5)], .045, .08)
    elif kind == 'tabela':
        k.box('steel', 0, -.14, 0, .008, .008, .2); k.box('steel', 0, .14, 0, .008, .008, .2); k.box('blue', .004, 0, .12, .008, .36, .12); k.box('white', .008, 0, .127, .002, .34, .106); k.box('blue', .0095, 0, .131, .002, .332, .098)

VEH = [('taxi', 'car_f2b91d'), ('sedan', 'car_c0392b'), ('sedan', 'car_ececea'), ('sedan', 'car_2f6699'), ('hatch', 'car_6d747b'), ('hatch', 'car_2f7d57'), ('dolmus', 'car_f0c22e'), ('dolmus', 'car_3f86c0'), ('bus', 'car_c8322b'), ('truck', 'car_3e9a4a'), ('pickup', 'car_e6e2d6'), ('tractor', 'car_c73527'), ('ambulance', 'white')]
PPL = [('red', 'blue', 'hair'), ('teal', 'dark', 'hair'), ('orange', 'wood', 'hair'), ('purple', 'dark', 'hair'), ('blue', 'conc_d', 'hair'), ('yellow', 'blue', 'hair'), ('green', 'dark', 'hair'), ('white', 'blue', 'hair')]
