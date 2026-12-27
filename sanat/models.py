# Bina modelleri. Her fonksiyon k:Kit alır. k.ground=True iken eklenenler zemin katmanına gider.
import math
WALLS = ['wall_white', 'wall_cream', 'wall_yellow', 'wall_peach', 'wall_blue', 'wall_green', 'wall_pink']

def lot(k, m='grass', edge=None):
    k.ground = True
    if m != 'grass': k.box(m, 0, 0, 0, 1., 1., .006)
    if edge:
        for a, b, w, d in ((0, .485, .985, .02), (0, -.485, .985, .02), (.485, 0, .02, .985), (-.485, 0, .02, .985)): k.box(edge, a, b, 0, w, d, .016)
    k.ground = False
def pad(k, m, x, y, w, d, h=.010): k.ground = True; k.box(m, x, y, 0, w, d, h); k.ground = False

def house(k, v=0, lv=1):
    w1 = ['wall_white', 'wall_cream', 'wall_blue', 'wall_yellow'][v]; roof = ['roof', 'roof_old', 'roof', 'roof_new'][v] if lv < 3 else 'roof_new'
    lot(k, 'grass'); R = k.rng; fl = .165
    fx = v % 2
    if lv == 1:
        W, D, H, cx, cy = (.44, .36, .19, -.10, -.08) if not fx else (.36, .44, .19, -.08, -.10)
        k.box('stone', cx, cy, 0, W + .012, D + .012, .035); k.box(w1, cx, cy, .03, W, D, H - .03); k.hip(roof, cx, cy, H, W, D, .13)
        X, Y = cx + W / 2, cy + D / 2
        for u in ((-.11, .11) if not fx else (-.15, .15)): k.win('x', X, cy + u, .07, .05, .065, shutter='teal' if v == 2 else 'green' if v == 1 else None)
        k.door('y', Y, cx + .02, .02, m='wood'); 
        for u in (-.13, .14): k.win('y', Y, cx + u, .07, .05, .065)
        k.chimney(cx - .09, cy - .05, H + .06, .1); k.ground = True; k.box('gravel', cx + .02, .3, 0, .08, .4, .009); k.ground = False
        # sebze bahçesi
        k.ground = True; k.box('soil', .33, .0, 0, .2, .34, .012); k.ground = False
        for i in range(4):
            for j in range(6): k.leafblob(['leaf', 'leaf_fr'][i % 2], .26 + i * .046, -.13 + j * .052, .022, .017, 45, .010, core=False)
        for j in range(3): k.sph(['fruit_r', 'fruit_o', 'fruit_r'][j], .31, -.1 + j * .1, .026, .009, 1, 6)
        k.tree(-.12, .32, .34, 'fruit', 'leaf_fr'); k.fence('wood_l', [(.47, -.46), (.47, .46), (.1, .46)]); k.fence('wood_l', [(-.0, .46), (-.46, .46)])
        if v in (1, 2): k.box('wood_l', .30, .33, 0, .09, .07, .06); k.gable('roof_old', 'wood_l', .30, .33, .06, .09, .07, .035, .012); k.box('white', .37, .27, .0, .02, .012, .016); k.box('white', .40, .36, .0, .02, .012, .016)
        else: k.flowers(.33, .33, .16, .1, 40)
        # çamaşır ipi
        for p in ((-.40, .12), (-.40, .40)): k.box('wood', p[0], p[1], 0, .008, .008, .10)
        k.box('white', -.40, .26, .095, .002, .28, .002)
        for j, c in enumerate(('white', 'red', 'blue', 'yellow', 'white')): k.box(c, -.40, .16 + j * .05, .05 + .008 * (j % 2), .003, .034, .044 - .008 * (j % 2))
    elif lv == 2:
        W, D, cx, cy = (.42, .40, -.10, -.09); H1, H = .165, .345; 
        k.box('stone', cx, cy, 0, W, D, H1); ov = .035
        k.box('wood', cx + ov / 2, cy + ov / 2, H1, W + ov, D + ov, .012); k.box(w1, cx + ov / 2, cy + ov / 2, H1 + .012, W + ov, D + ov, H - H1 - .012)
        X, Y = cx + W / 2, cy + D / 2; X2, Y2 = X + ov, Y + ov
        for u in (-.15, -.05, .05, .15): k.win('x', X2, cy + ov / 2 + u, H1 + .055, .046, .085, 'wood'); k.box('wood', X - .0 + ov * .4, cy + u, H1 - .035, .012, .012, .035)
        for u in (-.15, -.05, .05, .15): k.win('y', Y2, cx + ov / 2 + u, H1 + .055, .046, .085, 'wood')
        for u in (-.12, .12): k.win('x', X, cy + u, .06, .045, .055)
        k.door('y', Y, cx + .02, .02, w=.075, h=.11); k.win('y', Y, cx - .13, .06, .045, .055); k.win('y', Y, cx + .15, .06, .045, .055)
        k.hip(roof, cx + ov / 2, cy + ov / 2, H, W + ov, D + ov, .15, over=.055, eave='wood'); k.chimney(cx - .1, cy - .06, H + .07, .1); k.solar(cx + .11, cy + .02, H + .078, 0); k.dish(cx - .02, cy + .16, H + .04)
        pad(k, 'paver', cx + .02, .3, .1, .4); k.ground = True; k.box('soil', .33, -.24, 0, .2, .28, .012); k.ground = False
        for i in range(4):
            for j in range(5): k.leafblob('leaf_fr' if i % 2 else 'leaf', .26 + i * .046, -.35 + j * .052, .022, .017, 45, .010, core=False)
        k.tree(.30, .22, .36, 'fruit', 'leaf_fr'); k.wall('stone', [(.47, -.46), (.47, .46), (.0, .46)], .055); k.wall('stone', [(-.14, .46), (-.46, .46)], .055); k.flowers(-.3, .36, .2, .1, 50); k.car(-.33, .24, 90, 'car_d8d4c8', 'hatch') if v == 0 else k.bush(-.33, .24, .045)
    else:
        W, D, cx, cy = .50, .44, -.09, -.12; F = .16
        k.box('stone', cx, cy, 0, W, D, F); ov = .03
        for f in (1, 2): k.box('wood', cx + ov / 2, cy + ov / 2, F * f, W + ov, D + ov, .012); k.box(w1, cx + ov / 2, cy + ov / 2, F * f + .012, W + ov, D + ov, F - .012)
        X, Y = cx + W / 2, cy + D / 2; X2, Y2 = X + ov, Y + ov
        for f in (1, 2):
            for u in (-.17, -.085, .085, .17): k.win('x', X2, cy + ov / 2 + u, F * f + .045, .046, .08, 'wood')
            for u in (-.2, -.11, .11, .2): k.win('y', Y2, cx + ov / 2 + u, F * f + .045, .046, .08, 'wood')
        # orta cumba
        k.box(w1, X2 + .02, cy + ov / 2, F * 1, .05, .14, F * 2); 
        for f in (1, 2): k.win('x', X2 + .045, cy + ov / 2 - .03, F * f + .045, .04, .085, 'wood'); k.win('x', X2 + .045, cy + ov / 2 + .03, F * f + .045, .04, .085, 'wood')
        k.balcony('y', Y2, cx + ov / 2, F * 2 + .01, .15, .06, 'wood_l'); k.door('y', Y2, cx + ov / 2, F * 2 + .012, .06, .1); k.win('y', Y2, cx + ov / 2, F + .045, .05, .08, 'wood')
        for u in (-.15, .15): k.win('x', X, cy + u, .05, .05, .06)
        k.door('y', Y, cx + .02, .02, w=.09, h=.115, canopy='wood'); k.win('y', Y, cx - .16, .05, .05, .06); k.win('y', Y, cx + .19, .05, .05, .06)
        k.hip(roof, cx + ov / 2, cy + ov / 2, F * 3, W + ov, D + ov, .16, over=.06, eave='wood'); k.chimney(cx - .13, cy - .06, F * 3 + .07, .11); k.chimney(cx + .1, cy - .1, F * 3 + .06, .11); k.solar(cx + .15, cy + .03, F * 3 + .075); 
        pad(k, 'paver', cx + .02, .3, .14, .38); k.wall('stone', [(.47, -.46), (.47, .46), (.02, .46)], .06); k.wall('stone', [(-.16, .46), (-.46, .46)], .06)
        k.tree(.32, .30, .40, 'oak'); k.flowers(.16, .27, .14, .1, 60); k.flowers(-.32, .28, .2, .16, 70); k.cyl('stone', .33, -.02, 0, .035, .045, 12); k.cyl('water', .33, -.02, .045, .028, .002, 12); k.bush(.36, -.25, .045); k.bush(.36, -.37, .05, 'leaf_olive')

def apartment(k, v=0, lv=1):
    n = (4, 6, 8)[lv - 1]; F = .145; w1 = ['wall_white', 'wall_cream', 'wall_grey'][v]; band = ['wall_peach', 'wall_yellow', 'wall_blue'][v]
    lot(k, 'paver_g'); W, D, cx, cy = .60, .54, -.09, -.11; X, Y = cx + W / 2, cy + D / 2; H = F * n + .02; k.lit = .42
    k.ground = True; k.box('grass', .36, -.1, 0, .2, .74, .012); k.box('grass', -.28, .34, 0, .38, .22, .012); k.ground = False
    shop = lv >= 2
    k.box('conc_d' if not shop else 'wall_grey', cx, cy, 0, W, D, F + .02); k.box(w1, cx, cy, F + .02, W, D, H - F - .02)
    for f in range(1, n + 1): k.box('trim', cx, cy, F * f + .014, W + .012, D + .012, .008)
    # renkli dikey bantlar
    k.box(band, cx, cy, F + .03, .10, D + .008, H - F - .03); k.box(band, cx + W / 2 - .06, cy, F + .03, .124, D + .006, H - F - .03) if v != 2 else None
    for f in range(1, n):
        z = F * f + .02
        for u in (-.17, .17):
            k.balcony('x', X, cy + u, z + .002, .16, .062, band if f % 2 or v == 0 else w1); k.win('x', X, cy + u - .03, z + .02, .055, .095, sill=False); k.win('x', X, cy + u + .045, z + .035, .04, .075, sill=False)
            if k.rng.random() < .4: k.bush(X + .045, cy + u + k.rng.uniform(-.06, .06), .014, 'fl_r' if k.rng.random() < .6 else 'fl_p', 60, z + .05)
            if k.rng.random() < .3:
                for j in range(3): k.box(k.rng.choice(['white', 'blue', 'yellow', 'red']), X + .067, cy + u - .05 + j * .04, z + .005, .003, .03, .036)
        k.win('x', X, cy, z + .045, .05, .07)
        for u in (-.235, .235): k.win('y', Y, cx + u, z + .045, .05, .07); 
        for u in (-.12, .12): k.win('y', Y, cx + u, z + .045, .06, .07)
        k.win('y', Y, cx, z + .05, .04, .055, g='glass_on' if k.rng.random() < .8 else 'glass')
        if k.rng.random() < .55: k.ac('y', Y, cx + .175, z + .03)
    if shop:
        for i, (c, u) in enumerate((('awn_r', -.17), ('awn_g', .17), )): k.win('x', X, cy + u, .015, .2, .095, 'dark', False, 'glass_on'); awning(k, 'x', X, cy + u, .115, .22, c); k.box(['neon_w', 'neon_b'][i], X + .006, cy + u, .135, .01, .16, .02)
        for i in range(5): k.box('wood_l', X + .04, cy - .25 + i * .034, 0, .03, .03, .024); k.sph(['fruit_r', 'fruit_o', 'fruit_g', 'fruit_y', 'fruit_p'][i], X + .04, cy - .25 + i * .034, .024, .013, .7, 8)
    else:
        for u in (-.17, .17): k.win('x', X, cy + u, .05, .08, .06)
    k.door('y', Y, cx, .02, .09, .105, m='glass_on', canopy='trim'); k.win('y', Y, cx - .19, .05, .08, .06); k.win('y', Y, cx + .19, .05, .08, .06)
    if lv < 3:
        k.hip(['roof', 'roof_new', 'roof_old'][v], cx, cy, H, W, D, .13, over=.045); k.chimney(cx - .14, cy + .02, H + .07, .08); k.solar(cx + .12, cy - .06, H + .075); k.solar(cx + .13, cy + .08, H + .068); k.dish(cx - .02, cy + .17, H + .045); k.dish(cx + .06, cy + .2, H + .03)
    else:
        k.box('trim', cx, cy, H, W + .03, D + .03, .012, top='roof_flat')
        for a in ((cx, cy - D / 2, W, .014), (cx, cy + D / 2, W, .014), (cx - W / 2, cy, .014, D), (cx + W / 2, cy, .014, D)): k.box('trim', a[0], a[1], H, a[2], a[3], .04)
        k.box(w1, cx - .1, cy - .06, H, .2, .2, .13); k.hip('roof_new', cx - .1, cy - .06, H + .13, .2, .2, .05, .02)
        k.win('x', cx, cy - .06, H + .03, .05, .07); 
        for i in range(3): k.solar(cx + .17, cy - .18 + i * .13, H + .012)
        k.dish(cx - .2, cy + .2, H + .012, .026); k.box('steel', cx - .1, cy - .06, H + .17, .004, .004, .16); k.bush(cx + .02, cy + .19, .025, 'leaf', 120, H + .05); k.bush(cx + .1, cy + .2, .022, 'fl_p', 90, H + .045)
    k.tree(.35, .32, .36, 'oak', limed=True); k.tree(-.36, .36, .32, 'oak', limed=True); k.hedge((.44, -.42), (.44, .12)); k.car(.345, .02, 90, 'car_b23a34') if not shop else None; k.car(.345, -.24, 90, 'car_e9e6de', 'hatch') if not shop else k.bush(.36, -.3, .04); k.lamp(.2, .44, .2, -90)

def awning(k, side, f, u, z, w, m, dep=.075, dz=.035):
    if side == 'x': k.face(m, [(f, u - w / 2, z + dz), (f + dep, u - w / 2, z), (f + dep, u + w / 2, z), (f, u + w / 2, z + dz)], [(0, 0), (0, dep), (w, dep), (w, 0)] ); k.face(m, [(f + dep, u - w / 2, z - .012), (f + dep, u + w / 2, z - .012), (f + dep, u + w / 2, z), (f + dep, u - w / 2, z)], [(0, 0), (w, 0), (w, .01), (0, .01)])
    else: k.face(m, [(u + w / 2, f, z + dz), (u + w / 2, f + dep, z), (u - w / 2, f + dep, z), (u - w / 2, f, z + dz)], [(w, 0), (w, dep), (0, dep), (0, 0)]); k.face(m, [(u + w / 2, f + dep, z - .012), (u - w / 2, f + dep, z - .012), (u - w / 2, f + dep, z), (u + w / 2, f + dep, z)], [(w, 0), (0, 0), (0, .01), (w, .01)])

def facade(k, side, f, u0, u1, z0, z1, nu, nz, frame='trim', m='curtain', mon='curtain_on', lit=.35, gap=.008):
    """Giydirme cam cephe"""
    du, dz = (u1 - u0) / nu, (z1 - z0) / nz
    for i in range(nu):
        for j in range(nz):
            mm = mon if k.rng.random() < lit else m; a, b = u0 + (i + .5) * du, z0 + j * dz + gap / 2
            if side == 'x': k.box(mm, f + .002, a, b, .006, du - gap, dz - gap)
            else: k.box(mm, a, f + .002, b, du - gap, .006, dz - gap)

def residence(k, v=0, lv=1):
    if v == 2: return residence_round(k, lv)
    if v == 3: return residence_slab(k, lv)
    if v == 4: return residence_terrace(k, lv)
    n = (11, 14, 18)[lv - 1]; F = .125; lot(k, 'paver_g'); cx, cy = -.06, -.06; W = .50; H = F * n + .1; k.lit = .4; fr = 'white' if v == 0 else 'wall_grey'; gm, go = ('curtain', 'curtain_on') if v == 0 else ('curtain2', 'curtain_on')
    k.ground = True; k.box('grass', .36, 0, 0, .2, .9, .012); k.box('grass', -.1, .37, 0, .7, .18, .012); k.box('pool', .36, -.18, .012, .11, .3, .004); k.box('trim', .36, -.18, .011, .14, .33, .004); k.ground = False
    k.box('stone', cx, cy, 0, W + .06, W + .06, .10); facade(k, 'x', cx + W / 2 + .03, cy - .25, cy + .25, .015, .09, 5, 1, mon='glass_on', lit=1); facade(k, 'y', cy + W / 2 + .03, cx - .25, cx + .25, .015, .09, 5, 1, mon='glass_on', lit=1); k.box('trim', cx, cy, .10, W + .09, W + .09, .012)
    k.box(fr, cx, cy, .1, W, W, H - .1); X, Y = cx + W / 2, cy + W / 2
    for f in range(n):
        z = .112 + f * F
        if z + F > H: break
        facade(k, 'x', X, cy - .11, cy + .11, z + .012, z + F, 3, 1, m=gm, mon=go); facade(k, 'y', Y, cx - .11, cx + .11, z + .012, z + F, 3, 1, m=gm, mon=go)
        for u in (-.18, .18):
            k.balcony('x', X, cy + u, z, .115, .045, 'curtain2' if v else 'curtain', h=.035); k.win('x', X, cy + u, z + .008, .085, .09, sill=False)
            k.balcony('y', Y, cx + u, z, .115, .045, 'curtain2' if v else 'curtain', h=.035); k.win('y', Y, cx + u, z + .008, .085, .09, sill=False)
            if k.rng.random() < .3: k.bush(X + .03, cy + u + .03, .013, 'leaf', 50, z + .045)
    k.box('trim', cx, cy, H, W + .02, W + .02, .014, top='roof_flat')
    if lv == 1: k.box(fr, cx - .04, cy - .04, H + .014, .3, .3, .08, top='roof_flat'); k.box('steel', cx - .1, cy - .1, H + .09, .005, .005, .14); k.box('trim', cx, cy, H + .014, .0, .0, 0)
    elif lv == 2: k.box(fr, cx - .03, cy - .03, H + .014, .36, .36, .12); facade(k, 'x', cx + .15, cy - .19, cy + .13, H + .03, H + .12, 5, 1, mon=go, lit=.9); facade(k, 'y', cy + .15, cx - .19, cx + .13, H + .03, H + .12, 5, 1, mon=go, lit=.9); k.box('trim', cx - .03, cy - .03, H + .134, .4, .4, .012); k.bush(cx + .2, cy + .2, .03, 'leaf', 120, H + .04); k.bush(cx + .2, cy, .03, 'leaf', 120, H + .04)
    else:
        for q, (w, h) in enumerate(((.38, .12), (.27, .10), (.15, .10))): z = H + .014 + (0, .12, .22)[q]; k.box(fr, cx, cy, z, w, w, h); facade(k, 'x', cx + w / 2, cy - w / 2 + .01, cy + w / 2 - .01, z + .01, z + h, 4 - q, 1, mon=go, lit=.9); facade(k, 'y', cy + w / 2, cx - w / 2 + .01, cx + w / 2 - .01, z + .01, z + h, 4 - q, 1, mon=go, lit=.9)
        k.cyl('metal', cx, cy, H + .334, .008, .22, 8, .003); k.box('neon_r', cx, cy, H + .55, .012, .012, .012)
    k.box('steel', cx, cy, H, .01, .01, .01); k.tree(.36, .14, .30, 'oak'); k.tree(.36, .36, .34, 'pine'); k.tree(-.32, .38, .34, 'cypress'); k.tree(-.18, .39, .30, 'cypress'); k.hedge((.44, -.44), (.44, .0)); k.lamp(.22, .42, .2, -45); k.box('blue', .27, -.1, .012, .03, .05, .01); k.box('white', .27, -.2, .012, .03, .05, .01)
    k.door('y', cy + W / 2 + .035, cx, .012, .1, .085, 'glass_on', canopy='trim')

def market(k, v=0, lv=1):
    lot(k, 'paver_r'); R = k.rng; A = ['awn_r', 'awn_b', 'awn_g', 'awn_y']
    fr = ['fruit_o', 'fruit_r', 'fruit_g', 'fruit_y', 'fruit_p']
    def stall(x, y, c, r=0, w=.24, d=.15):
        T = k.T; from mathutils import Matrix; k.T = T @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
        for a in (-1, 1):
            for b in (-1, 1): k.box('wood', a * (d / 2 - .01), b * (w / 2 - .01), 0, .008, .008, .15 if a > 0 else .185)
        k.face(c, [(-d / 2 - .02, -w / 2 - .015, .19), (d / 2 + .03, -w / 2 - .015, .145), (d / 2 + .03, w / 2 + .015, .145), (-d / 2 - .02, w / 2 + .015, .19)], [(0, 0), (0, .2), (w, .2), (w, 0)])
        k.face(c, [(d / 2 + .03, -w / 2 - .015, .13), (d / 2 + .03, w / 2 + .015, .13), (d / 2 + .03, w / 2 + .015, .145), (d / 2 + .03, -w / 2 - .015, .145)], [(0, 0), (w, 0), (w, .01), (0, .01)])
        k.box('wood_l', .02, 0, .0, d * .7, w * .94, .05); 
        for i in range(4):
            f = fr[(i + int(x * 10 + y * 7)) % 5]; yy = -w / 2 + (i + .5) * w / 4; k.box('wood', .03, yy, .05, d * .6, w / 4 - .008, .012)
            for q in range(12): k.sph(f, .03 + R.uniform(-.036, .036), yy + R.uniform(-.018, .018), .066 + R.uniform(0, .008), .0095, 1, 6)
        k.T = T
    if lv == 1:
        for i, (x, y) in enumerate(((-.30, -.27), (-.30, .06), (.02, -.27), (.02, .06), (.33, -.27))): stall(x, y, A[i % 4])
        k.pp = [(-.13, -.1), (.17, .02), (.2, -.33), (-.1, .24)]
        # simitçi arabası
        k.box('red', .33, .2, .03, .07, .11, .06); k.box('glass', .33, .2, .09, .065, .105, .045, ); k.face('awn_r', [(.27, .12, .165), (.40, .12, .155), (.40, .28, .155), (.27, .28, .165)], [(0, 0), (0, .1), (.16, .1), (.16, 0)])
        for p in ((.30, .15), (.30, .25), (.36, .15), (.36, .25)): k.box('dark', *p, .13, .004, .004, .03)
        for y in (.16, .24): k.cyl('dark', .37, y - .003, .03, .028, .006, 14, ax='y')
        for i in range(5): k.sph('wood_l', .33, .165 + i * .018, .137, .010, .5, 8)
        k.tree(-.28, .36, .40, 'oak', limed=True); k.lamp(.44, .44, .2, 225)
    else:
        H = .20 if lv == 2 else .24; W, D, cx, cy = .66, .42, -.13, -.22; k.box('wall_cream', cx, cy, 0, W, D, H); X, Y = cx + W / 2, cy + D / 2
        if lv == 2: k.gable('roof', 'wall_cream', cx, cy, H, W, D, .13, .04, 'x')
        else:
            k.box('trim', cx, cy, H, W + .03, D + .03, .012)
            for i in range(3): k.gable('roof_new', 'wall_cream', cx - W / 3 + i * W / 3, cy, H + .012, W / 3, D, .12, .02, 'y'); k.cyl('glass_on', cx - W / 3 + i * W / 3, Y + .012, H + .05, .03, .004, 14, ax='y')
        for i in range(3): u = cx - .22 + i * .22; k.win('y', Y, u, .015, .15, .11, 'wood', False, 'glass_on'); awning(k, 'y', Y, u, .125, .19, A[i], .08); 
        k.win('x', X, cy, .015, .2, .11, 'wood', False, 'glass_on'); awning(k, 'x', X, cy, .125, .26, 'awn_r', .08); k.box('neon_w', cx, Y + .008, H - .035, .3, .01, .026)
        for i, (x, y) in enumerate(((-.31, .27), (.02, .27), (.34, .27), (.36, -.08))): stall(x, y, A[(i + 1) % 4], 90 if y > .1 else 0, .24, .14)
        k.pp = [(-.13, .13), (.2, .1), (.2, .4), (.38, .08)]
        k.tree(.37, -.36, .36, 'oak', limed=True); k.lamp(.44, .44, .2, 225); 
        if lv == 3: k.tree(-.42, .42, .32, 'oak', limed=True)
    cc = ['blue', 'red', 'green', 'purple', 'orange', 'teal']
    for i, p in enumerate(k.pp): k.person(p[0], p[1], cc[(i + v) % 6], ['dark', 'blue', 'wood'][i % 3], i * 80, .078); k.person(p[0] + .035, p[1] + .02, cc[(i + 3) % 6], 'dark', i * 80 + 170, .072)

def park(k, v=0, lv=1):
    lot(k, 'grass_r', 'curb'); k.ground = True
    if v == 0:   # süs havuzu + çınar
        k.box('paver', 0, 0, 0, .13, .97, .010); k.box('paver', 0, 0, 0, .97, .13, .010); k.cyl('paver', 0, 0, 0, .21, .012, 28); k.ground = False
        k.cyl('stone', 0, 0, 0, .125, .034, 24); k.cyl('water', 0, 0, .034, .108, .002, 24); k.cyl('trim', 0, 0, .03, .018, .07, 12); k.cyl('trim', 0, 0, .1, .02, .012, 16, .05); k.cyl('water', 0, 0, .112, .045, .002, 16); None
        for a, b, t, h in ((-.33, -.32, 'oak', .50), (.33, -.33, 'fruit', .34), (-.34, .33, 'fruit', .36)): k.tree(a, b, h, t, limed=t == 'fruit')
        k.flowers(.30, .30, .22, .22, 130); k.flowers(-.18, -.18, .08, .08, 25); k.bush(.42, .13, .04); k.bush(.14, .42, .04)
        for x, y, r in ((.12, .3, 90), (.3, .1, 0), (-.12, -.28, 90)): bench(k, x, y, r)
        k.lamp(.1, -.1, .19, 45); k.person(.2, -.03, 'yellow', 'blue', 40); k.person(.05, .25, 'red', 'dark', 200, .055)
    elif v == 1:  # çocuk parkı
        k.box('paver_r', .05, .05, 0, .62, .62, .010); k.box('dirt', .06, .05, 0, .5, .5, .013); k.ground = False
        # kaydırak
        for a in ((-.12, -.1), (-.12, 0), (-.02, -.1), (-.02, 0)): k.box('blue', *a, 0, .01, .01, .20)
        k.box('yellow', -.07, -.05, .11, .11, .11, .01); k.hip('red', -.07, -.05, .20, .1, .1, .05, .015, eave='red'); k.face('red', [(-.02, -.09, .115), (.17, -.09, .02), (.17, -.02, .02), (-.02, -.02, .115)]); k.box('yellow', .07, -.092, .06, .2, .006, .02); k.box('yellow', .07, -.018, .06, .2, .006, .02)
        for i in range(5): k.box('yellow', -.13, -.05, .02 + i * .02, .006, .08, .005)
        # salıncak
        for x in (-.12, .16): k.box('green', x, .2, 0, .008, .008, .16); 
        k.box('green', .02, .2, .155, .29, .009, .009)
        for x in (-.05, .08): k.box('dark', x - .018, .2, .05, .002, .002, .105); k.box('dark', x + .018, .2, .05, .002, .002, .105); k.box('red', x, .2, .046, .045, .02, .006)
        k.cyl('orange', .24, .06, 0, .008, .03, 8); k.cyl('blue', .24, .06, .03, .055, .008, 16); k.person(.08, .19, 'purple', 'blue', 0, .05); k.person(.23, .02, 'orange', 'dark', 60, .052); k.person(.02, -.05, 'green', 'blue', 0, .05)
        k.tree(-.36, -.34, .42, 'oak'); k.tree(-.36, .3, .33, 'fruit', limed=True); k.tree(.36, -.38, .33, 'fruit', limed=True); k.tree(0, -.39, .3, 'cypress'); k.hedge((.43, -.18), (.43, .42)); k.hedge((-.2, .43), (.36, .43)); bench(k, -.3, .02, 0); k.flowers(-.36, -.05, .1, .3, 40); k.lamp(-.28, .4, .19, -45)
    else:        # çay bahçesi
        k.box('paver', .08, .08, 0, .72, .72, .010); k.ground = False
        k.box('wood_l', -.28, -.26, 0, .26, .3, .13); k.gable('roof_old', 'wood_l', -.28, -.26, .13, .26, .3, .08, .035, 'y'); k.win('x', -.15, -.26, .04, .14, .06, 'wood', False, 'glass_on'); awning(k, 'x', -.15, -.26, .11, .2, 'awn_g', .06); k.chimney(-.32, -.3, .17, .06); k.door('y', -.11, -.28, .01, .05, .09)
        for i, (x, y, c) in enumerate(((.12, -.2, 'red'), (.32, .02, 'yellow'), (.08, .1, 'green'), (.30, .30, 'red'), (.0, .34, 'yellow'))):
            k.cyl('wood', x, y, 0, .006, .15, 6); k.cyl('white', x, y, .05, .04, .006, 12); k.cyl('steel', x, y, 0, .006, .05, 6); k.cyl(c, x, y, .135, .095, .035, 8, .004)
            for a in (30, 150, 270): q = math.radians(a + i * 40); xx, yy = x + .065 * math.cos(q), y + .065 * math.sin(q); k.box('blue' if i % 2 else 'wood_l', xx, yy, 0, .025, .025, .026, a + i * 40); k.box('blue' if i % 2 else 'wood_l', xx + .011 * math.cos(q), yy + .011 * math.sin(q), .02, .005, .025, .03, a + i * 40)
            k.person(x + .085 * math.cos(math.radians(30 + i * 40)), y + .085 * math.sin(math.radians(30 + i * 40)), ['blue', 'purple', 'orange', 'teal', 'red'][i], 'dark', 0, .06)
        k.tree(-.05, -.02, .56, 'oak'); k.tree(-.38, .32, .34, 'fruit', limed=True); k.tree(.38, -.38, .34, 'fruit', limed=True); k.hedge((-.2, .44), (.42, .44)); k.hedge((.44, -.2), (.44, .4)); k.flowers(-.36, .08, .12, .2, 60); k.lamp(-.18, .4, .19, -45)

def bench(k, x, y, r):
    from mathutils import Matrix
    T = k.T; k.T = T @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
    for a in (-.03, .03): k.box('dark', 0, a, 0, .022, .006, .022)
    for i in range(3): k.box('wood_l', -.008 + i * .009, 0, .022, .007, .09, .004)
    for i in range(2): k.box('wood_l', -.014, 0, .03 + i * .011, .004, .09, .007)
    k.T = T

def tank(k, x, y, r, h, m='white'): k.cyl(m, x, y, 0, r, h, 20); k.cyl('steel', x, y, h, r, r * .25, 20, r * .1); k.cyl('steel', x, y, h * .5, r + .002, .006, 20)

def factory(k, v=0, lv=1):
    lot(k, 'concrete'); R = k.rng; k.lit = .7; k.chim = []
    W, D, cx, cy = .62, .46, -.13, -.20; H = .20; X, Y = cx + W / 2, cy + D / 2; wall = 'brick' if lv < 3 else 'wall_grey'
    k.box('conc_d', cx, cy, 0, W + .01, D + .01, .03); k.box(wall, cx, cy, .02, W, D, H - .02); k.box('trim', cx, cy, H, W + .02, D + .02, .012)
    n = 4
    for i in range(n):   # testere çatı, camlar +X'e bakar
        x0 = cx - W / 2 + i * W / n; x1 = x0 + W / n; z = H + .012; h = .075; y0, y1 = cy - D / 2, cy + D / 2
        k.face('roof_grey' if lv < 3 else 'roof_blue', [(x0, y0, z), (x1 - .012, y0, z + h), (x1 - .012, y1, z + h), (x0, y1, z)], [(0, 0), (0, .2), (D, .2), (D, 0)]); k.face('glass_on', [(x1 - .012, y0, z), (x1 - .012, y1, z), (x1 - .012, y1, z + h), (x1 - .012, y0, z + h)])
        k.face(wall, [(x1 - .012, y1, z), (x0, y1, z), (x1 - .012, y1, z + h)])
        for q in range(7): k.box('trim', x1 - .010, y0 + (q + .5) * D / 7, z, .006, .006, h)
    for u in (-.15, 0, .15): k.win('x', X, cy + u, .07, .09, .08, 'dark', True, 'glass_on')
    for u in (-.23, -.08): k.win('y', Y, cx + u, .07, .09, .08, 'dark')
    k.box('steel', cx + .15, Y + .004, .01, .15, .01, .13); 
    for i in range(6): k.box('conc_d', cx + .15, Y + .010, .02 + i * .02, .146, .004, .003)
    k.box('yellow', cx + .15, Y + .006, .14, .17, .012, .01); k.box('neon_w', cx - .1, Y + .006, .165, .24, .008, .024)
    nch = (1, 2, 2)[lv - 1]
    for i in range(nch): x, y = -.36 + i * .13, .14; k.cyl('brick' if lv < 3 else 'white', x, y, 0, .038, .62 + .06 * i, 16, .026); k.cyl('red', x, y, .50 + .06 * i, .0305, .035, 16, .0295); k.cyl('conc_d', x, y, .62 + .06 * i, .03, .012, 16); k.chim.append((x, y, .64 + .06 * i))
    if lv >= 2: tank(k, .34, -.33, .075, .17); tank(k, .34, -.14, .075, .17); k.box('steel', .26, -.23, .1, .05, .012, .012)
    if lv == 3: k.box('wall_grey', -.02, .15, 0, .24, .16, .18); facade(k, 'x', .1, .08, .22, .04, .17, 3, 2, mon='glass_cool', lit=.8); facade(k, 'y', .23, -.13, .09, .04, .17, 5, 2, mon='glass_cool', lit=.8); k.box('trim', -.02, .15, .18, .25, .17, .012, top='roof_flat'); [k.solar(-.08 + i * .07, .15, .19) for i in range(3)]
    for i in range(6 if lv < 3 else 4): k.box(['wood_l', 'blue', 'wood_l', 'orange'][i % 4], .16 + (i % 3) * .055, .34 - (i // 3) * .06, 0, .045, .045, .04 + .02 * (i % 2))
    k.car(.36, .16, 90, 'car_3f7fb5', 'pickup'); k.person(.24, .24, 'orange', 'blue', 30); k.fence('steel', [(.47, -.46), (.47, .02)], .06, .05); k.fence('steel', [(-.46, .47), (.05, .47)], .06, .05); k.tree(-.4, .38, .3, 'cypress'); k.tree(-.27, .39, .28, 'cypress'); k.bush(-.15, .4, .035)

def power(k, v=0, lv=1):
    lot(k, 'gravel'); k.chim = []; k.lit = .8
    def cool(x, y, r, h):
        n = 10; pr = [(r * (1 - .36 * math.sin(min(1, t / .78) * math.pi / 2) + (.07 * max(0, (t - .78) / .22))), h * t) for t in [i / n for i in range(n + 1)]]
        for i in range(n): k.cyl('concrete' if i != 8 else 'red', x, y, pr[i][1], pr[i][0], pr[i + 1][1] - pr[i][1], 28, pr[i + 1][0], cap=False)
        k.cyl('dark', x, y, h * .93, pr[-1][0] * .95, .002, 28)
        for i in range(14): a = 2 * math.pi * i / 14; k.box('conc_d', x + math.cos(a) * r, y + math.sin(a) * r, 0, .01, .01, .03)
        k.chim.append((x, y, h))
    if lv == 1: return powerhouse(k)
    if lv == 2:
        cool(-.24, -.24, .19, .44); k.box('brick', -.25, .20, 0, .26, .28, .16); k.gable('roof_grey', 'brick', -.25, .20, .16, .26, .28, .07, .025, 'y'); [k.win('x', -.12, .20 + u, .04, .05, .08, 'trim', True, 'glass_on') for u in (-.08, 0, .08)]; [k.win('y', .34, -.25 + u, .04, .05, .08, 'trim', True, 'glass_on') for u in (-.07, .07)]
        k.cyl('white', -.02, .30, 0, .032, .56, 16, .022); k.cyl('red', -.02, .30, .45, .0245, .035, 16, .0235); k.chim.append((-.02, .30, .57))
    else: cool(-.25, -.25, .19, .48); cool(-.24, .19, .19, .48)
    x0, y0 = (.12, .2) if lv == 1 else (.2, -.22)
    k.box('wall_cream', x0 + .05, y0, 0, .32, .34, .17); k.box('trim', x0 + .05, y0, .17, .34, .36, .012, top='roof_flat')
    for u in (-.1, 0, .1): k.win('x', x0 + .21, y0 + u, .06, .06, .07, 'dark'); k.win('y', y0 + .17, x0 + .05 + u, .06, .06, .07, 'dark')
    k.box('blue', x0 + .05, y0, .12, .325, .345, .018); k.box('steel', x0, y0, .18, .08, .08, .04); k.cyl('conc_d', x0 + .1, y0 - .08, .18, .025, .05, 12)
    # trafo sahası
    bx, by = (.32, -.28) if lv == 1 else (.28, .22)
    for i in range(3): k.box('steel', bx, by - .1 + i * .1, 0, .08, .06, .07); [k.cyl('orange', bx - .025 + q * .025, by - .1 + i * .1, .07, .006, .03, 8) for q in range(3)]
    for y in (by - .16, by + .16):
        for dx in (-.05, .05): k.box('metal', bx + dx, y, 0, .007, .007, .30)
        k.box('metal', bx, y, .28, .15, .007, .007); k.box('metal', bx, y, .22, .12, .007, .007)
    for dx in (-.05, 0, .05): k.box('dark', bx + dx, by, .286, .002, .32, .002)
    k.fence('steel', [(.47, -.47), (.47, .47), (-.1, .47)], .06, .05); k.tree(-.42, .43, .28, 'cypress'); k.bush(-.3, .43, .035); k.person(.4, .4, 'yellow', 'blue', 30)

def powerhouse(k):
    """Köy santrali: tuğla makine binası, tek baca, küçük trafo sahası"""
    k.ground = True; k.box('grass_r', .02, .40, 0, .96, .16, .012); k.ground = False
    W, D, H, cx, cy = .40, .50, .20, -.20, -.14; X, Y = cx + W / 2, cy + D / 2
    k.box('stone', cx, cy, 0, W + .014, D + .014, .035); k.box('brick', cx, cy, .03, W, D, H - .03); k.gable('roof', 'brick', cx, cy, H, W, D, .13, .035, 'y')
    for u in (-.17, -.06, .05): k.win('x', X, cy + u, .055, .06, .10, 'trim', True, 'glass_on')
    k.door('x', X, cy + .17, .012, .075, .115, 'teal'); [k.win('y', Y, cx + u, .06, .06, .10, 'trim', True, 'glass_on') for u in (-.10, .10)]; k.cyl('neon_w', cx, Y + .002, H + .045, .028, .006, 18, ax='y')
    for q in (-.13, 0, .13): k.cyl('steel', cx, cy + q, H + .125, .014, .035, 10); k.cyl('steel', cx, cy + q, H + .16, .022, .008, 10, .012)
    k.cyl('brick', -.36, .235, 0, .042, .50, 18, .027); k.cyl('trim', -.36, .235, .49, .033, .014, 18); k.chim.append((-.36, .235, .51))
    k.box('wall_cream', .06, .24, 0, .18, .16, .12); k.hip('roof', .06, .24, .12, .18, .16, .06, .02); k.win('x', .15, .24, .04, .05, .05); k.door('y', .32, .06, .01, .045, .08)
    bx, by = .30, -.22
    for i in range(2): k.box('steel', bx, by - .09 + i * .16, 0, .09, .085, .075); [k.box('conc_d', bx + .048, by - .09 + i * .16 - .03 + q * .015, .01, .006, .008, .055) for q in range(5)]; [k.cyl('orange', bx - .025 + q * .025, by - .09 + i * .16, .075, .006, .03, 8) for q in range(3)]
    for y in (by - .18, by + .17):
        for dx in (-.055, .055): k.box('metal', bx + dx, y, 0, .007, .007, .27)
        k.box('metal', bx, y, .25, .16, .007, .007); k.box('metal', bx, y, .20, .13, .007, .007)
    for dx in (-.055, 0, .055): k.box('dark', bx + dx, by, .256, .002, .35, .002)
    k.fence('steel', [(.47, -.47), (.47, .10)], .055, .05); k.fence('steel', [(.47, .10), (.16, .10)], .055, .05)
    k.tree(.36, .36, .36, 'oak', limed=True); k.tree(-.42, .42, .28, 'cypress'); k.bush(-.12, .42, .035); k.bush(.2, .43, .03); k.person(.22, .17, 'yellow', 'blue', 30); k.box('wood_l', .16, -.02, 0, .05, .05, .04); k.box('wood_l', .17, .04, 0, .04, .04, .035)

def tower_base(k, cx, cy, W, D, green=True):
    k.ground = True; k.box('grass', .36, 0, 0, .2, .9, .012); k.box('grass', -.1, .37, 0, .7, .18, .012); k.ground = False
    k.box('stone', cx, cy, 0, W + .06, D + .06, .10); facade(k, 'x', cx + W / 2 + .03, cy - D / 2, cy + D / 2, .015, .09, 5, 1, mon='glass_on', lit=.8); facade(k, 'y', cy + D / 2 + .03, cx - W / 2, cx + W / 2, .015, .09, 5, 1, mon='glass_on', lit=.8); k.box('trim', cx, cy, .10, W + .09, D + .09, .012); k.door('y', cy + D / 2 + .035, cx, .012, .1, .085, 'glass_on', canopy='trim')

def residence_round(k, lv):
    """Yuvarlak kule: her katta beyaz balkon halkası"""
    n = (10, 14, 17)[lv - 1]; F = .125; lot(k, 'paver_g'); cx, cy, r = -.06, -.06, .25; k.lit = .4
    k.ground = True; k.cyl('grass', .33, .33, 0, .13, .012, 24); k.box('grass', .38, -.16, 0, .16, .6, .012); k.box('grass', -.18, .38, 0, .56, .16, .012); k.ground = False
    k.cyl('stone', cx, cy, 0, r + .05, .10, 36); k.cyl('trim', cx, cy, .10, r + .07, .012, 36)
    for i in range(36):
        a, b = 2 * math.pi * i / 36, 2 * math.pi * (i + .82) / 36; q = r + .052; k.face('glass_on' if i % 3 else 'glass', [(cx + q * math.cos(a), cy + q * math.sin(a), .018), (cx + q * math.cos(b), cy + q * math.sin(b), .018), (cx + q * math.cos(b), cy + q * math.sin(b), .088), (cx + q * math.cos(a), cy + q * math.sin(a), .088)])
    N = 30; k.cyl('wall_grey', cx, cy, .1, r - .004, F * n, 30)
    for f in range(n):
        z = .112 + f * F; k.cyl('trim', cx, cy, z - .010, r + .035, .014, 40)
        for i in range(N):
            a, b = 2 * math.pi * (i + .06) / N, 2 * math.pi * (i + .94) / N; m = 'curtain_on' if k.rng.random() < .34 else 'curtain2'; k.face(m, [(cx + r * math.cos(a), cy + r * math.sin(a), z + .006), (cx + r * math.cos(b), cy + r * math.sin(b), z + .006), (cx + r * math.cos(b), cy + r * math.sin(b), z + F - .012), (cx + r * math.cos(a), cy + r * math.sin(a), z + F - .012)])
        for i in range(40):
            a, b = 2 * math.pi * i / 40, 2 * math.pi * (i + 1) / 40; q = r + .034
            if (i + f * 2) % 10 < 7: k.face('trim', [(cx + q * math.cos(a), cy + q * math.sin(a), z + .002), (cx + q * math.cos(b), cy + q * math.sin(b), z + .002), (cx + q * math.cos(b), cy + q * math.sin(b), z + .036), (cx + q * math.cos(a), cy + q * math.sin(a), z + .036)])
        if f % 2:
            a = k.rng.uniform(-.3, 1.9); k.bush(cx + (r + .02) * math.cos(a), cy + (r + .02) * math.sin(a), .015, 'leaf', 60, z + .04)
    H = .112 + n * F; k.cyl('trim', cx, cy, H - .01, r + .04, .02, 40, top='roof_flat'); k.cyl('wall_white', cx, cy, H, r * .6, .10, 30); k.cyl('trim', cx, cy, H + .10, r * .66, .012, 30, top='roof_flat'); [k.bush(cx + .19 * math.cos(a), cy + .19 * math.sin(a), .03, 'leaf', 130, H + .03) for a in (0, .8, 1.6, 2.4, -.8)]
    k.cyl('metal', cx, cy, H + .11, .006, .14, 8, .003)
    k.tree(.34, .34, .34, 'oak'); k.tree(.38, -.38, .32, 'pine'); k.tree(-.38, .40, .32, 'cypress'); k.tree(-.2, .40, .28, 'fruit', limed=True); k.lamp(.22, .42, .2, -45); k.hedge((.45, -.1), (.45, .12)); k.flowers(.38, -.16, .1, .2, 50)

def residence_slab(k, lv):
    """Sıcak renkli, köşe balkonlu dikdörtgen blok"""
    n = (9, 12, 15)[lv - 1]; F = .125; cx, cy, W, D = -.06, -.06, .40, .56; lot(k, 'paver_g'); k.lit = .42; tower_base(k, cx, cy, W, D); H = .112 + n * F; X, Y = cx + W / 2, cy + D / 2
    k.box('wall_cream', cx, cy, .1, W, D, H - .1); k.box('roof_new' if 0 else 'brick', X - .035, cy, .112, .085, .16, H - .06); k.box('brick', cx, Y - .035, .112, .12, .085, H - .06)
    for f in range(n):
        z = .118 + f * F
        for u in (-.20, .20): k.balcony('x', X, cy + u, z, .14, .055, 'trim'); k.win('x', X, cy + u, z + .012, .10, .092, sill=False)
        k.win('x', X + .0075, cy - .035, z + .03, .045, .07); k.win('x', X + .0075, cy + .035, z + .03, .045, .07)
        for u in (-.135, .135): k.balcony('y', Y, cx + u, z, .115, .055, 'trim'); k.win('y', Y, cx + u, z + .012, .08, .092, sill=False)
        k.win('y', Y + .0075, cx, z + .03, .05, .07)
        if k.rng.random() < .35: k.bush(X + .035, cy + .2 + k.rng.uniform(-.04, .04), .013, k.rng.choice(['leaf', 'fl_r']), 50, z + .045)
    k.box('trim', cx, cy, H, W + .03, D + .03, .014, top='roof_flat')
    for a, b, w, d in ((cx, cy - .10, W * .7, .22), (cx, cy + .16, W * .5, .16)): k.box('wall_cream', a, b, H + .014, w, d, .10); k.hip('roof_new', a, b, H + .114, w, d, .06, .025)
    k.box('steel', cx, cy + .02, H, .006, .006, .22); k.solar(cx + .1, cy + .05, H + .014)
    k.tree(.36, .30, .36, 'oak', limed=True); k.tree(.38, -.34, .32, 'fruit', limed=True); k.tree(-.34, .38, .32, 'cypress'); k.tree(-.16, .39, .30, 'fruit', limed=True); k.car(.37, -.02, 90, 'car_2d6aa3'); k.car(.37, -.16, 90, 'car_e9e6de', 'hatch'); k.lamp(.22, .42, .2, -45)

def residence_terrace(k, lv):
    """Basamaklı yeşil teraslı ikiz kütle"""
    n = (10, 13, 16)[lv - 1]; F = .125; cx, cy = -.06, -.06; lot(k, 'paver_g'); k.lit = .4; tower_base(k, cx, cy, .52, .52)
    blocks = [(-.13, -.06, .34, .50, n), (.10, -.16, .24, .30, int(n * .72)), (.094, .08, .24, .22, int(n * .45))]
    for bx, by, w, d, m in blocks:
        H = .112 + m * F; X, Y = bx + w / 2, by + d / 2; k.box('wall_white', bx, by, .1, w, d, H - .1); nu, nv = max(2, round(d / .085)), max(2, round(w / .085))
        for f in range(m):
            z = .112 + f * F; facade(k, 'x', X, by - d / 2 + .012, by + d / 2 - .012, z + .022, z + F - .012, nu, 1, m='curtain4', mon='curtain4_on', lit=.32); facade(k, 'y', Y, bx - w / 2 + .012, bx + w / 2 - .012, z + .022, z + F - .012, nv, 1, m='curtain4', mon='curtain4_on', lit=.32)
            k.box('wood_l', X + .004, by - d / 2 + .02, z, .012, .03, F); k.box('trim', bx, by, z, w + .034, d + .034, .012)
        k.box('trim', bx, by, H, w + .034, d + .034, .012, top='grass_r')
        for i in range(5): k.bush(bx + k.rng.uniform(-.4, .4) * w, by + k.rng.uniform(-.4, .4) * d, .030, k.rng.choice(['leaf', 'leaf_olive', 'leaf_fr']), 150, H + .03)
        k.hedge((X - .01, by - d / 2 + .02), (X - .01, by + d / 2 - .02), .03, .02) if 0 else None
    H = .112 + n * F; k.box('wall_white', -.16, -.1, H + .012, .2, .2, .09, top='roof_flat'); k.solar(-.16, -.12, H + .10); k.solar(-.16, -.02, H + .10)
    k.tree(.37, .26, .34, 'oak'); k.tree(.38, -.36, .34, 'pine'); k.tree(-.36, .39, .30, 'cypress'); k.tree(-.12, .39, .30, 'fruit', limed=True); k.flowers(.38, -.1, .1, .24, 50); k.lamp(.22, .42, .2, -45); k.hedge((.45, -.2), (.45, .1))

def finance_twist(k, lv):
    """Dönerek yükselen kule"""
    from mathutils import Matrix
    n = (15, 18, 21)[lv - 1]; F = .10; lot(k, 'paver'); k.lit = .5; cx, cy = -.05, -.05; k.ground = True; k.box('grass_r', .39, 0, 0, .14, .9, .014); k.box('grass_r', -.05, .40, 0, .7, .12, .014); k.ground = False
    k.cyl('stone', cx, cy, 0, .34, .09, 36); k.cyl('trim', cx, cy, .09, .355, .014, 36)
    for i in range(36): a, b = 2 * math.pi * i / 36, 2 * math.pi * (i + .84) / 36; q = .342; k.face('glass_on', [(cx + q * math.cos(a), cy + q * math.sin(a), .014), (cx + q * math.cos(b), cy + q * math.sin(b), .014), (cx + q * math.cos(b), cy + q * math.sin(b), .082), (cx + q * math.cos(a), cy + q * math.sin(a), .082)])
    for f in range(n):
        w = .44 - .10 * f / n; z = .104 + f * F; ang = -20 + 75 * f / n
        for q in range(4):
            k.T = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(math.radians(ang + 90 * q), 4, 'Z')
            if q == 0: k.box('steel', 0, 0, z, w, w, F); k.box('trim', 0, 0, z - .004, w + .022, w + .022, .014)
            facade(k, 'x', w / 2, -w / 2 + .006, w / 2 - .006, z + .012, z + F - .004, 6, 1, m='curtain4', mon='curtain4_on', lit=.3, gap=.006)
    k.T = Matrix.Identity(4); H = .104 + n * F; k.T = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(math.radians(55), 4, 'Z'); k.box('trim', 0, 0, H - .002, .36, .36, .016, top='roof_flat'); k.box('wall_white', 0, 0, H + .014, .2, .2, .07, top='roof_flat'); k.T = Matrix.Identity(4); k.cyl('metal', cx, cy, H + .08, .010, .24, 10, .003); k.box('neon_r', cx, cy, H + .32, .012, .012, .012)
    for p in ((.39, -.32), (.39, -.05), (.39, .22), (-.3, .40), (-.02, .40)): k.tree(p[0], p[1], .27, 'fruit', limed=True)
    k.lamp(.30, .34, .2, 45); k.person(.33, .1, 'dark', 'dark', 0); k.person(.31, -.2, 'blue', 'dark', 90); k.flowers(.39, .40, .1, .1, 40)

def finance_twin(k, lv):
    """Bronz camlı ikiz blok, aralarında köprü"""
    H = (1.35, 1.65, 1.95)[lv - 1]; lot(k, 'paver'); k.lit = .5; k.ground = True; k.box('grass_r', .39, 0, 0, .14, .9, .014); k.box('grass_r', -.05, .40, 0, .7, .12, .014); k.ground = False
    k.box('stone', -.06, -.06, 0, .62, .62, .10); facade(k, 'x', .25, -.33, .21, .012, .09, 6, 1, mon='glass_on', lit=.9); facade(k, 'y', .25, -.33, .21, .012, .09, 6, 1, mon='glass_on', lit=.9); k.box('trim', -.06, -.06, .10, .65, .65, .014, top='roof_flat')
    for bx, by, w, d, h in ((-.18, -.06, .26, .50, H), (.10, -.10, .20, .36, H * .74)):
        k.box('steel', bx, by, .11, w, d, h - .11); nz = round((h - .114) / .10); X, Y = bx + w / 2, by + d / 2
        facade(k, 'x', X, by - d / 2, by + d / 2, .114, h, round(d / .05), nz, m='curtain3', mon='curtain3_on', lit=.3, gap=.007); facade(k, 'y', Y, bx - w / 2, bx + w / 2, .114, h, round(w / .05), nz, m='curtain3', mon='curtain3_on', lit=.3, gap=.007)
        for q in range(0, nz, 5): z = .114 + q * (h - .114) / nz; k.box('trim', bx, by, z - .004, w + .02, d + .02, .010)
        for a, b in ((X, by - d / 2), (X, by + d / 2), (bx - w / 2, Y)): k.box('trim', a, b, .11, .018, .018, h - .11 + .05)
        k.box('trim', bx, by, h, w + .024, d + .024, .014, top='roof_flat'); k.box('trim', X, by, h + .04, .014, d, .010); k.box('trim', bx, Y, h + .04, w, .014, .010); k.box('conc_d', bx, by, h + .014, w * .5, d * .4, .05); [k.bush(bx + w * .3, by + u * d, .02, 'leaf', 90, h + .035) for u in (-.36, .36)]
    k.cyl('metal', -.18, -.06, H + .06, .010, .26, 10, .003); k.box('neon_r', -.18, -.06, H + .32, .012, .012, .012)
    for p in ((.39, -.32), (.39, -.05), (.39, .22), (-.3, .40), (-.02, .40)): k.tree(p[0], p[1], .27, 'fruit', limed=True)
    k.lamp(.30, .34, .2, 45); k.person(.31, .1, 'dark', 'dark', 0); k.person(.31, -.2, 'teal', 'dark', 90); k.cyl('stone', .39, .41, 0, .05, .03, 18); k.cyl('water', .39, .41, .03, .04, .002, 18)

def techpark_drum(k, lv):
    """Yuvarlak, avlulu araştırma binası"""
    n = (2, 3, 4)[lv - 1]; F = .13; lot(k, 'grass_r'); k.lit = .6; k.ground = True; k.box('paver_g', .08, .08, 0, .8, .8, .010); k.ground = False; cx, cy, r = -.10, -.10, .33; N = 30
    for f in range(n):
        z = f * F; q = r - .018 * f; k.cyl('white', cx, cy, z, q, F, 40, cap=False); 
        for i in range(N): a, b = 2 * math.pi * (i + .05) / N, 2 * math.pi * (i + .95) / N; m = 'glass_cool' if k.rng.random() < .45 else 'curtain2'; e = q + .003; k.face(m, [(cx + e * math.cos(a), cy + e * math.sin(a), z + .022), (cx + e * math.cos(b), cy + e * math.sin(b), z + .022), (cx + e * math.cos(b), cy + e * math.sin(b), z + F - .026), (cx + e * math.cos(a), cy + e * math.sin(a), z + F - .026)])
        k.cyl('trim', cx, cy, z + F - .012, q + .022, .014, 40, top='roof_flat')
    H = F * n; k.cyl('trim', cx, cy, H, .19, .03, 30); k.sph('curtain2', cx, cy, H + .03, .17, .62, 22, True)
    for i in range(11): a = 2 * math.pi * i / 11; [k.box('white', cx + math.cos(a) * .172 * math.cos(t), cy + math.sin(a) * .172 * math.cos(t), H + .03 + .107 * math.sin(t) - .003, .007, .007, .016) for t in [q * .13 for q in range(11)]]
    for i in range(7): a = -.4 + i * .42; k.solar(cx + .255 * math.cos(a), cy + .255 * math.sin(a), H + .003, 0)
    k.box('trim', cx + r + .03, cy, .10, .14, .16, .012); [k.box('trim', cx + r + .09, cy + u, 0, .01, .01, .10) for u in (-.06, .06)]; k.door('x', cx + r + .002, cy, .01, .09, .085, 'glass_cool')
    if lv == 3: k.cyl('metal', cx, cy, H + .13, .006, .18, 8, .003); k.box('neon_b', cx, cy, H + .31, .012, .012, .012)
    k.tree(.36, .36, .36, 'oak'); k.tree(-.4, .40, .32, 'cypress'); k.tree(.42, -.40, .32, 'pine'); k.tree(-.14, .41, .28, 'fruit', limed=True); k.flowers(.38, .06, .1, .16, 40); k.hedge((.46, -.24), (.46, .16)); k.person(.33, -.06, 'white', 'dark', 60); k.person(.34, -.14, 'blue', 'dark', 200); k.lamp(.26, .42, .2, 180)

def school(k, v=0, lv=1):
    lot(k, 'paver_g'); k.lit = .75; F = .155; w = 'wall_yellow'
    k.ground = True; k.box('asphalt', .24, .22, 0, .46, .46, .011); [k.box('line', *a, .011, .001) for a in ((.24, .22, .0, .0),)] if 0 else None
    for a in ((.24, .03, .40, .006), (.24, .41, .40, .006), (.04, .22, .006, .38), (.44, .22, .006, .38), (.24, .22, .006, .38)): k.box('line', a[0], a[1], 0, a[2], a[3], .013)
    k.box('grass', -.36, .3, 0, .22, .34, .012); k.ground = False
    def wing(cx, cy, W, D, n=2):
        H = F * n + .02; k.box('stone', cx, cy, 0, W + .008, D + .008, .03); k.box(w, cx, cy, .02, W, D, H - .02); k.box('trim', cx, cy, F + .01, W + .01, D + .01, .01); k.hip('roof', cx, cy, H, W, D, .11, .04); return cx + W / 2, cy + D / 2, H
    X1, Y1, H = wing(-.13, -.30, .68, .30); X2, Y2, H = wing(-.33, -.02, .28, .34)
    for f in (0, 1):
        for i in range(3): k.win('y', Y1, -.09 + i * .115, F * f + .055, .07, .075)
        for i in range(2): k.win('x', X1, -.37 + i * .14, F * f + .055, .07, .075)
        for i in range(2): k.win('x', X2, -.05 + i * .12, F * f + .055, .07, .075)
        for i in range(2): k.win('y', Y2, -.40 + i * .13, F * f + .055, .07, .075)
    k.box('trim', .02, Y1 + .03, 0, .16, .08, .02); k.door('y', Y1, .02, .02, .1, .11, 'red', canopy='trim'); k.cyl('white', .02, Y1 + .004, .255, .03, .008, 18, ax='y'); k.box('dark', .02, Y1 + .014, .255, .004, .002, .022); k.box('dark', .028, Y1 + .014, .253, .016, .002, .004)
    k.flag(.13, -.03, .46, .13)
    for y, s in ((.05, 1), (.39, -1)): k.box('steel', .24, y, 0, .008, .008, .12); k.box('white', .24, y + .01 * s, .11, .05, .004, .035); k.cyl('orange', .24, y + .022 * s, .115, .013, .002, 12)
    for i, (x, y, c) in enumerate(((.2, .2, 'red'), (.3, .28, 'blue'), (.13, .3, 'yellow'), (.33, .13, 'white'), (.06, .1, 'purple'))): k.person(x, y, c, 'dark', i * 70, .055, i)
    k.sph('orange', .24, .25, .03, .011); k.tree(-.36, .36, .38, 'oak', limed=True); k.wall('wall_cream', [(.475, -.47), (.475, .475), (-.2, .475)], .04); k.flowers(-.3, .19, .1, .06, 40); k.tree(.38, -.36, .30, 'fruit', limed=True)

def mall(k, v=0, lv=1):
    lot(k, 'paver'); H = (.26, .32, .40)[lv - 1]; W, D, cx, cy = .78, .60, -.07, -.15; X, Y = cx + W / 2, cy + D / 2; k.lit = 1
    k.box('wall_grey', cx, cy, 0, W, D, H); k.box('white', cx, cy, H, W + .02, D + .02, .02, top='roof_flat'); k.box('purple', cx - .2, cy, .0, .30, D + .012, H + .03, top='roof_flat')
    facade(k, 'x', X, cy - .27, cy + .27, .02, H - .05, 8, lv + 1, mon='curtain_on', lit=.42); facade(k, 'y', Y, cx - .04, X - .015, .02, H - .05, 6, lv + 1, mon='curtain_on', lit=.42)
    # köşe cam silindir giriş
    k.cyl('steel', X - .03, Y - .03, 0, .117, H + .05, 24)
    for i in range(24):
        for q in range(lv + 2):
            a, b, z0, z1 = 2 * math.pi * (i + .06) / 24, 2 * math.pi * (i + .94) / 24, (H + .05) * q / (lv + 2) + .005, (H + .05) * (q + 1) / (lv + 2) - .005; P = lambda t, z: (X - .03 + .12 * math.cos(t), Y - .03 + .12 * math.sin(t), z); k.face('curtain_on' if q == 0 or k.rng.random() < .35 else 'curtain', [P(a, z0), P(b, z0), P(b, z1), P(a, z1)])
    for z in (.10, .20, .30, .40): 
        if z < H: k.cyl('white', X - .03, Y - .03, z, .124, .010, 24)
    k.cyl('white', X - .03, Y - .03, H + .05, .135, .016, 24); k.cyl('steel', X - .03, Y - .03, H + .066, .09, .02, 20, .06)
    sign(k, 'AVM', 'y', Y + .012, cx - .2, H - .11, .085, 'neon_w'); sign(k, 'AVM', 'x', X + .010, cy - .08, H - .038, .035, 'neon_r')
    for i, c in enumerate(('red', 'yellow', 'blue')): k.box(c, cx - .31 + i * .085, Y + .012, .03, .06, .006, .10); 
    # çatı: tonoz ışıklık ve havalandırma
    [(k.cyl('curtain_on' if q % 3 == 1 else 'curtain', cx - .25 + q * .058, cy - .05, H + .02, .07, .050, 20, ax='x'), k.cyl('trim', cx - .20 + q * .058, cy - .05, H + .02, .073, .008, 20, ax='x')) for q in range(8)] if lv > 1 else None
    for i in range(2 + lv): k.box('metal', cx - .3 + i * .13, cy - .2, H + .02, .07, .07, .035); k.cyl('dark', cx - .3 + i * .13, cy - .2, H + .055, .024, .003, 14)
    for x in (-.4, -.24, -.08, .08): k.tree(x, .40, .25, 'fruit', limed=True)
    k.ground = True; k.box('asphalt', .40, -.1, 0, .16, .76, .011); [k.box('line', .40, -.44 + i * .11, 0, .14, .005, .012) for i in range(7)]; k.ground = False
    for i, (c, kd) in enumerate((('car_c0392b', 'sedan'), ('car_e8e6e0', 'hatch'), ('car_2d6aa3', 'sedan'), ('car_33363b', 'hatch'), ('car_d9a21b', 'sedan'))): k.car(.40, -.385 + [0, 1, 3, 4, 5][i] * .11, 0, c, kd)
    for i, (x, y) in enumerate(((.18, .36), (.25, .40), (.33, .36), (0, .33), (-.15, .34))): k.person(x, y, ['red', 'teal', 'orange', 'purple', 'blue'][i], 'dark', i * 60, .07, i)
    k.lamp(.44, .42, .22, 225)

def sign(k, text, side, f, u, z, h, m):
    """5x7 nokta yazı tabelası"""
    FONT = {'A': '01110 10001 10001 11111 10001 10001 10001', 'V': '10001 10001 10001 10001 10001 01010 00100', 'M': '10001 11011 10101 10101 10001 10001 10001', 'H': '10001 10001 10001 11111 10001 10001 10001', 'P': '11110 10001 10001 11110 10000 10000 10000', 'T': '11111 00100 00100 00100 00100 00100 00100', 'E': '11111 10000 10000 11110 10000 10000 11111', 'R': '11110 10001 10001 11110 10100 10010 10001', 'O': '01110 10001 10001 10001 10001 10001 01110', 'B': '11110 10001 10001 11110 10001 10001 11110', 'L': '10000 10000 10000 10000 10000 10000 11111', 'D': '11110 10001 10001 10001 10001 10001 11110', 'İ': '00100 00000 00100 00100 00100 00100 00100', 'Y': '10001 10001 01010 00100 00100 00100 00100', 'K': '10001 10010 10100 11000 10100 10010 10001', 'N': '10001 11001 10101 10011 10001 10001 10001', 'S': '01111 10000 10000 01110 00001 00001 11110', 'U': '10001 10001 10001 10001 10001 10001 01110', 'G': '01110 10001 10000 10111 10001 10001 01110'}
    p = h / 7; wd = len(text) * 6 * p - p
    for ci, ch in enumerate(text):
        for r, row in enumerate(FONT[ch].split()):
            j = 0
            while j < 5:
                if row[j] == '1':
                    e = j
                    while e < 5 and row[e] == '1': e += 1
                    # sağ yüzde (+Y) ekranda soldan sağa = -x ; sol yüzde (+X) = +y
                    c = -wd / 2 + (ci * 6 + (j + e) / 2) * p; L = (e - j) * p; zz = z + (6 - r) * p
                    if side == 'y': k.box(m, u - c, f, zz, L, .008, p)
                    else: k.box(m, f, u + c, zz, .008, L, p)
                    j = e
                else: j += 1

def wind(k, v=0, lv=1):
    lot(k, 'grass'); k.hubs = []
    pos = [[(-.05, -.05, .95)], [(-.24, -.2, .92), (.2, .14, .78)], [(-.28, -.26, .98), (.1, -.02, .86), (-.12, .3, .74)]][lv - 1]
    for x, y, h in pos: k.cyl('concrete', x, y, 0, .06, .012, 16); k.cyl('white', x, y, .01, .021, h, 16, .012); k.box('white', x - .012, y, h - .002, .075, .032, .032); k.box('white', x + .02, y, h + .003, .03, .026, .022); k.hubs.append((x + .045, y, h + .014))
    k.box('wall_white', .32, -.3, 0, .1, .12, .08); k.box('blue', .32, -.3, .08, .11, .13, .01); k.fence('wood_l', [(.47, -.46), (.47, .46), (-.46, .46)], .04, .08)
    for i in range(4): k.sph('white', .3 + (i % 2) * .09, .27 + (i // 2) * .1, .026, .02, .8, 8, sx=1.35); k.sph('dark', .33 + (i % 2) * .09, .27 + (i // 2) * .1, .03, .008, 1, 6)
    k.bush(-.4, .1, .04); k.flowers(0, .36, .4, .12, 40); k.flowers(.3, .02, .2, .2, 30)

def hospital(k, v=0, lv=1):
    lot(k, 'paver_g'); k.lit = .75; F = .14
    k.box('wall_white', -.16, -.16, 0, .56, .50, F * 5); k.box('wall_blue', -.16, -.16, F * 1 - .01, .57, .51, .02); X, Y = .12, .09
    k.box('wall_white', .20, -.24, 0, .34, .34, F * 2); k.box('trim', .20, -.24, F * 2, .36, .36, .014, top='roof_flat'); k.box('trim', -.16, -.16, F * 5, .58, .52, .016, top='roof_flat')
    for f in range(5):
        for i in range(5): k.win('y', Y, -.38 + i * .11, F * f + .04, .075, .07, g='glass_cool' if k.rng.random() < .7 else 'glass') if not (f == 0 and i in (3, 4)) else None
        for i in range(2 if f > 1 else 0): k.win('x', X, -.30 + i * .11, F * f + .04, .075, .07, g='glass_cool' if k.rng.random() < .7 else 'glass')
        if f > 1: k.win('x', X, .02, F * f + .04, .075, .07, g='glass_cool')
    for f in range(2):
        for i in range(3): k.win('x', .37, -.35 + i * .11, F * f + .04, .075, .07, g='glass_cool')
        for i in range(2): k.win('y', -.07, .20 + i * .11, F * f + .04, .075, .07, g='glass_cool')
    # kırmızı haç yerine hilal işareti (Kızılay beyazı yerine genel H)
    k.box('red', -.02, Y + .012, F * 5 - .16, .16, .012, .15); sign(k, 'H', 'y', Y + .022, -.02, F * 5 - .14, .11, 'neon_w'); k.box('red', X + .012, -.13, F * 5 - .16, .012, .16, .15); sign(k, 'H', 'x', X + .022, -.13, F * 5 - .14, .11, 'neon_w')
    k.cyl('conc_d', -.2, -.18, F * 5 + .016, .16, .02, 28); k.cyl('white', -.2, -.18, F * 5 + .036, .13, .002, 28); k.cyl('conc_d', -.2, -.18, F * 5 + .038, .118, .001, 28); 
    for a in ((-.2, -.215, .1, .014), (-.2, -.145, .1, .014), (-.2, -.18, .014, .07)): k.box('white', a[0], a[1], F * 5 + .039, a[2], a[3], .002)
    # acil girişi
    k.box('red', .06, .20, .115, .2, .22, .014); [k.box('white', x, .29, 0, .01, .01, .115) for x in (-.03, .15)]; k.box('neon_r', .06, .312, .118, .16, .004, .008); k.door('y', Y, .06, .01, .12, .095, 'glass_cool'); k.car(.06, .24, 0, 'white', 'ambulance')
    k.ground = True; k.box('asphalt', .22, .24, 0, .5, .16, .011); k.box('grass', -.3, .36, 0, .34, .2, .012); k.box('grass', .34, .42, 0, .26, .1, .012); k.ground = False
    k.tree(-.4, .36, .34, 'oak', limed=True); k.tree(-.22, .38, .3, 'fruit', limed=True); k.flowers(.32, .42, .18, .05, 40); k.hedge((-.44, .455), (-.14, .455)); k.person(.3, .1, 'white', 'white', 60); k.person(.34, .12, 'teal', 'teal', 200); k.lamp(.44, .1, .2, 180)

def techpark(k, v=0, lv=1):
    if v == 1: return techpark_drum(k, lv)
    lot(k, 'grass_r'); k.lit = .7; k.ground = True; k.box('paver_g', .1, .1, 0, .76, .76, .010); k.ground = False
    n = (3, 4, 5)[lv - 1]; F = .13; W, D, cx, cy = .50, .42, -.14, -.2
    for f in range(n):   # kaydırmalı katlar
        ox = .03 * (f % 2); k.box('white', cx + ox, cy, F * f, W, D, F, top='roof_flat'); facade(k, 'x', cx + ox + W / 2, cy - D / 2 + .012, cy + D / 2 - .012, F * f + .018, F * f + F - .02, 6, 1, m='curtain2', mon='glass_cool', lit=.5); facade(k, 'y', cy + D / 2, cx + ox - W / 2 + .012, cx + ox + W / 2 - .012, F * f + .018, F * f + F - .02, 7, 1, m='curtain2', mon='glass_cool', lit=.5)
    H = F * n; [k.solar(cx - .16 + (i % 3) * .12, cy - .12 + (i // 3) * .12, H + .002) for i in range(6)]; k.bush(cx + .16, cy + .15, .03, 'leaf', 120, H + .03); k.bush(cx + .2, cy + .08, .025, 'leaf', 120, H + .025)
    # kubbe laboratuvar
    k.cyl('white', .28, .24, 0, .165, .035, 28); k.sph('curtain2', .28, .24, .035, .155, .85, 20, True)
    for i in range(10): a = 2 * math.pi * i / 10; [k.box('white', .28 + math.cos(a) * .157 * math.cos(t), .24 + math.sin(a) * .157 * math.cos(t), .035 + .135 * math.sin(t) - .004, .008, .008, .02) for t in [q * .13 for q in range(11)]]
    k.cyl('steel', -.28, .28, 0, .012, .15, 8); k.cyl('wall_grey', -.28, .28, .15, .012, .032, 20, .075); k.sph('steel', -.28, .28, .185, .010); k.box('neon_g', -.02, cy + D / 2 + .008, F * n - .03, .12, .006, .012)
    if lv == 3: k.cyl('white', cx - .1, cy - .1, H, .012, .30, 8, .004); k.box('neon_b', cx - .1, cy - .1, H + .3, .014, .014, .014)
    k.tree(-.42, .1, .32, 'cypress'); k.tree(-.42, .42, .3, 'fruit'); k.tree(.42, -.40, .3, 'fruit'); k.tree(.42, -.15, .28, 'cypress'); k.hedge((.02, .45), (.44, .45)); k.person(.04, .16, 'blue', 'dark', 40); k.person(.08, .18, 'white', 'dark', 200); k.lamp(.08, .4, .2, 180)

def metro(k, v=0, lv=1):
    lot(k, 'paver'); k.lit = 1
    # camlı kemerli giriş
    n = 9; W, L = .34, .52; cx, cy = -.02, -.06
    k.box('stone', cx, cy, 0, L + .04, W + .04, .02)
    P = [(cy + W / 2 * math.cos(math.pi * i / n), .02 + .24 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    for i in range(n):
        a, b = P[i], P[i + 1]
        for q in range(5): x0, x1 = cx - L / 2 + q * L / 5 + .006, cx - L / 2 + (q + 1) * L / 5 - .006; k.face('curtain_on' if (i * 2 + q) % 5 == 0 else 'curtain', [(x1, a[0], a[1]), (x1, b[0], b[1]), (x0, b[0], b[1]), (x0, a[0], a[1])])
        for q in range(6): xx = cx - L / 2 + q * L / 5; k.face('white', [(xx + .008, a[0], a[1] + .004), (xx + .008, b[0], b[1] + .004), (xx - .008, b[0], b[1] + .004), (xx - .008, a[0], a[1] + .004)]); k.face('white', [(xx + .008, a[0], a[1] - .012), (xx + .008, a[0], a[1] + .004), (xx + .008, b[0], b[1] + .004), (xx + .008, b[0], b[1] - .012)][::-1])
    k.face('dark', [(cx + L / 2 - .05, p[0] * 1.0, p[1]) for p in P]); 
    for i in range(6): k.box('concrete', cx + L / 2 + .02 - i * .012, cy, 0, .012, W * .7, .012 + .001 * i)
    k.box('neon_w', cx + L / 2 - .04, cy, .05, .004, W * .55, .012)
    # M totemi
    k.box('dark', .34, .28, 0, .02, .02, .30); k.cyl('red', .33, .28, .365, .085, .024, 28, ax='x'); sign(k, 'M', 'x', .358, .28, .325, .08, 'neon_w'); k.cyl('red', .34, .27, .365, .085, .024, 28, ax='y') if 0 else None
    k.tree(-.38, .36, .38, 'oak', limed=True); k.tree(-.1, .38, .32, 'fruit', limed=True); k.tree(.37, -.38, .34, 'oak', limed=True); bench(k, .1, .36, 90); 
    for i, (x, y) in enumerate(((.33, -.05), (.38, .06), (.30, .12), (.18, .25), (-.2, .28), (.4, -.14))): k.person(x, y, ['red', 'teal', 'orange', 'purple', 'blue', 'green'][i], 'dark', i * 65, .072, i)
    k.lamp(.44, .44, .22, 225); k.ground = True; k.box('yellow', .28, -.06, 0, .02, .34, .0105); k.box('grass', -.38, -.38, 0, .18, .18, .012); k.ground = False; k.flowers(-.38, -.38, .14, .14, 50)

def stadium(k, v=0, lv=1):
    lot(k, 'paver_g'); n = 44; k.lit = 1; k.ground = True
    A, B_ = .30, .22; k.ground = False
    for i in range(9): k.box('pitch' if i % 2 else 'pitch2', -.27 + i * .06 + .03 - .0, 0, 0, .06, .40, .013)
    for a in ((0, .185, .5, .004), (0, -.185, .5, .004), (.25, 0, .004, .37), (-.25, 0, .004, .37), (0, 0, .004, .37), (.21, .07, .08, .004), (.21, -.07, .08, .004), (.17, 0, .004, .14), (-.21, .07, .08, .004), (-.21, -.07, .08, .004), (-.17, 0, .004, .14)): k.box('line', a[0], a[1], .013, a[2], a[3], .001)
    e = lambda t, rx, ry: (math.copysign(abs(math.cos(t)) ** .62, math.cos(t)) * rx, math.copysign(abs(math.sin(t)) ** .62, math.sin(t)) * ry)
    rows = 6
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; sec = (i // 4) % 2
        for r in range(rows):
            f0, f1 = r / rows, (r + 1) / rows; z = .03 + .20 * f1; a0, a1 = e(t0, .30 + .15 * f0, .235 + .15 * f0), e(t1, .30 + .15 * f0, .235 + .15 * f0); b0, b1 = e(t0, .30 + .15 * f1, .235 + .15 * f1), e(t1, .30 + .15 * f1, .235 + .15 * f1); zp = .03 + .20 * f0
            m = 'red' if sec else 'white'; k.face(m, [(*a0, z), (*b0, z), (*b1, z), (*a1, z)]); k.face('concrete', [(*a0, zp if r else 0), (*a0, z), (*a1, z), (*a1, zp if r else 0)])
            if k.rng.random() < .8:
                for q in range(2): g = k.rng.random(); x, y = a0[0] * .45 + b1[0] * .55 + (a1[0] - a0[0]) * (g - .5) * .7, a0[1] * .45 + b1[1] * .55 + (a1[1] - a0[1]) * (g - .5) * .7; k.sph(k.rng.choice(['red', 'white', 'skin', 'blue', 'yellow', 'dark']), x, y, z + .008, .0075, 1.2, 6)
        o0, o1 = e(t0, .455, .39), e(t1, .455, .39); k.face('wall_white' if i % 2 else 'wall_grey', [(*o0, 0), (*o1, 0), (*o1, .24), (*o0, .24)]); u0, u1 = e(t0, .46, .395), e(t1, .46, .395)
        if i % 2: k.face('glass_on', [((u0[0] * .8 + u1[0] * .2), (u0[1] * .8 + u1[1] * .2), .05), ((u0[0] * .2 + u1[0] * .8), (u0[1] * .2 + u1[1] * .8), .05), ((u0[0] * .2 + u1[0] * .8), (u0[1] * .2 + u1[1] * .8), .15), ((u0[0] * .8 + u1[0] * .2), (u0[1] * .8 + u1[1] * .2), .15)])
        # tribün örtüsü
        r0, r1 = e(t0, .475, .41), e(t1, .475, .41); s0, s1 = e(t0, .37, .305), e(t1, .37, .305); c0 = o0
        if (o0[0] + o0[1]) < .12: k.face('white', [(*r0, .30), (*r1, .30), (*s1, .34), (*s0, .34)][::-1]); k.face('steel', [(*r0, .295), (*r1, .295), (*s1, .335), (*s0, .335)]); k.box('metal', *o0, .24, .006, .006, .06)
        else: k.face('red', [(*u0, .225), (*u1, .225), (*u1, .245), (*u0, .245)])
    for x, y in ((-.44, -.44), (.44, -.44), (-.44, .44), (.44, .44)): k.cyl('metal', x, y, 0, .010, .50, 8, .007); k.box('steel', x - math.copysign(.01, x), y - math.copysign(.01, y), .50, .09, .09, .05, 45); [k.box('lamp', x - math.copysign(.047, x) * .8 + q * .02 * (1 if x * y < 0 else -1) * 0, y - math.copysign(.047, y) * .8, .505 + .014 * q, .03, .03, .011, 45) for q in range(3)]
    k.flag(.40, .02 - .0, .36, .1) if 0 else None

def geo(k, v=0, lv=1):
    lot(k, 'dirt'); k.lit = .8; k.chim = []; k.ground = True; k.cyl('water', .24, -.26, 0, .16, .010, 24); k.cyl('gravel', .24, -.26, 0, .19, .008, 24); k.ground = False
    k.box('wall_cream', -.22, -.24, 0, .42, .34, .22); k.gable('roof_blue', 'wall_cream', -.22, -.24, .22, .42, .34, .08, .03, 'x')
    for u in (-.13, 0, .13): k.win('y', -.07, -.22 + u, .06, .07, .09, 'dark')
    k.win('x', -.01, -.24, .06, .16, .09, 'dark')
    for i in range(3): x = -.32 + i * .17; k.box('concrete', x, .16, 0, .13, .2, .14); k.box('steel', x, .16, .14, .135, .205, .012); k.cyl('conc_d', x, .16, .152, .05, .035, 18, .055); k.cyl('dark', x, .16, .186, .045, .002, 18); k.chim.append((x, .16, .2))
    for y in (-.02, .02): 
        for a in range(9): pass
        k.cyl('metal', .02, y + .0, .05, .013, .40, 10, ax='x'); k.cyl('metal', .42, y - .0, .0, .013, .055, 10)
    k.cyl('metal', .1, .04, .05, .013, .34, 10, ax='y'); k.cyl('red', .1, .2, .05, .02, .02, 12, ax='y'); [k.box('conc_d', x, 0, 0, .012, .06, .045) for x in (.1, .22, .34)]
    k.cyl('metal', .32, .28, 0, .035, .20, 14); k.sph('metal', .32, .28, .2, .035, .6, 14, True); k.cyl('red', .32, .28, .1, .0365, .02, 14); k.chim.append((.24, -.26, .02))
    for i in range(12): a = i * .55; k.sph('stone', .24 + .185 * math.cos(a), -.26 + .185 * math.sin(a), .004, .02 + .012 * k.rng.random(), .7, 7)
    k.tree(-.42, .42, .3, 'pine'); k.tree(-.2, .42, .26, 'pine'); k.bush(.4, .42, .035, 'leaf_olive'); k.bush(.05, .4, .03, 'leaf_olive'); k.person(.2, .12, 'orange', 'blue', 20); k.fence('steel', [(.47, -.46), (.47, .47), (.1, .47)], .05, .06)

def cityhall(k, v=0, lv=1):
    lot(k, 'paver'); k.lit = .8; F = .17
    k.ground = True; k.box('paver_r', .26, .0, 0, .12, .9, .0105); k.box('paver_r', 0, .33, 0, .9, .12, .0105); k.box('grass_r', .41, -.24, 0, .12, .42, .014); k.box('grass_r', .41, .30, 0, .12, .28, .014); k.box('grass_r', -.30, .435, 0, .34, .09, .014); k.ground = False
    W, D, cx, cy = .58, .66, -.18, -.10; X, Y = cx + W / 2, cy + D / 2; w = 'wall_cream'
    k.box('stone', cx, cy, 0, W + .014, D + .014, .045); k.box(w, cx, cy, .04, W, D, F * 2 + .01); k.box('trim', cx, cy, F + .035, W + .014, D + .014, .012)
    H = F * 2 + .05; k.hip('roof', cx, cy, H, W, D, .15, .05, eave='trim')
    # orta blok (alınlıklı)
    k.box(w, X + .02, cy, .04, .08, .26, F * 2 + .05); k.gable('roof', w, X - .06, cy, H + .04, .26, .28, .08, .03, 'x')
    for f in (0, 1):
        for u in (-.27, -.18, .18, .27): k.win('x', X, cy + u, F * f + .085, .05, .085)
        for u in (-.21, -.10, .10, .21): k.win('y', Y, cx + u, F * f + .085, .05, .085)
    k.win('y', Y, cx, F + .085, .05, .085); 
    for u in (-.07, 0, .07): k.win('x', X + .06, cy + u, F + .085, .042, .09)
    k.door('y', Y, cx, .045, .07, .105)
    # sütunlu giriş
    for i in range(4): k.box('stone', X + .20 - i * .02, cy, 0, .024, .34 - i * .012, .011 * (i + 1)); 
    k.box('stone', X + .09, cy, 0, .12, .3, .045)
    for u in (-.12, -.042, .042, .12): k.cyl('trim', X + .135, cy + u, .045, .012, F - .03, 12, .010); k.box('trim', X + .135, cy + u, .045, .03, .03, .008); k.box('trim', X + .135, cy + u, F + .008, .03, .03, .008)
    k.box('trim', X + .10, cy, F + .015, .10, .30, .022); k.box('wall_cream', X + .10, cy, F + .037, .09, .29, .006); k.box('wood', X + .063, cy, .045, .006, .07, .115); k.box('glass_on', X + .065, cy, .05, .006, .055, .1)
    k.cyl('white', X + .072, cy, H + .068, .024, .006, 18, ax='x') if 0 else None
    # saat kulesi
    tx, ty = cx - .02, cy; k.box(w, tx, ty, H + .05, .13, .13, .25); k.box('trim', tx, ty, H + .20, .145, .145, .01); k.box('trim', tx, ty, H + .30, .15, .15, .012); k.hip('roof', tx, ty, H + .312, .13, .13, .11, .02, 0)
    k.cyl('neon_w', tx + .065, ty, H + .255, .038, .006, 22, ax='x'); k.cyl('neon_w', tx, ty + .065, H + .255, .038, .006, 22, ax='y')
    k.box('dark', tx + .073, ty, H + .255, .002, .005, .028); k.box('dark', tx + .073, ty + .009, H + .253, .002, .02, .005); k.box('dark', tx, ty + .073, H + .255, .005, .002, .028); k.box('dark', tx - .009, ty + .073, H + .253, .02, .002, .005)
    k.cyl('metal', tx, ty, H + .42, .004, .05, 6); k.sph('yellow', tx, ty, H + .47, .009)
    k.flag(.40, .10, .56, .16); k.tree(.41, -.36, .34, 'cypress'); k.tree(.41, .38, .34, 'cypress'); k.tree(-.4, .43, .28, 'cypress'); k.flowers(.41, -.17, .08, .2, 70); k.flowers(.41, .25, .08, .1, 40); k.flowers(-.22, .435, .2, .05, 50); k.hedge((.46, -.44), (.46, -.02), .035, .025); k.lamp(.3, -.42, .2, 180); k.lamp(.3, .42, .2, 180); k.person(.26, .1, 'blue', 'dark', 30); k.person(.2, .34, 'red', 'dark', 120)

def lm_rail(k, v=0, lv=1):
    lot(k, 'paver'); k.lit = 1; k.ground = True; k.box('gravel', 0, .22, 0, .985, .24, .010); k.ground = False
    for y in (.165, .19, .25, .275): k.box('steel', 0, y, .01, .985, .005, .008)
    for i in range(20): k.box('wood', -.47 + i * .049, .1775, .008, .014, .05, .005); k.box('wood', -.47 + i * .049, .2625, .008, .014, .05, .005)
    # gar binası
    cx, cy, W, D, H = -.05, -.2, .80, .34, .24; k.box('stone', cx, cy, 0, W + .01, D + .01, .05); k.box('wall_peach', cx, cy, .04, W, D, H - .04); k.hip('roof', cx, cy, H, W, D, .13, .05); Y, X = cy + D / 2, cx + W / 2
    for i in range(7):
        u = cx - .33 + i * .11
        if i == 3: continue
        k.win('y', Y, u, .05, .06, .11, 'trim', False, 'glass_on'); k.cyl('glass_on', u, Y + .001, .168, .03, .006, 16, ax='y'); 
    for u in (-.1, 0, .1): k.win('x', X, cy + u, .07, .055, .1)
    k.box('wall_peach', cx, cy, 0, .2, D + .03, .33); k.hip('roof', cx, cy, .33, .2, D + .03, .1, .03); k.cyl('neon_w', cx, Y + .016, .27, .04, .006, 22, ax='y'); k.box('dark', cx, Y + .024, .27, .005, .002, .03); k.box('dark', cx - .009, Y + .024, .268, .02, .002, .005); k.door('y', Y + .015, cx, .02, .1, .14, 'glass_on', canopy='trim')
    k.box('concrete', 0, .06, 0, .96, .13, .028); k.box('yellow', 0, .118, .028, .96, .008, .001)
    for i in range(5): k.box('blue', -.36 + i * .18, .06, .028, .01, .01, .13)
    k.box('roof_blue', 0, .06, .158, .86, .14, .012); 
    # tren
    def wag(x, L, nose=0):
        k.box('white', x, .2625, .022, L, .072, .075); k.box('blue', x, .2625, .035, L + .001, .074, .016); k.box('steel', x, .2625, .097, L * .96, .05, .01)
        for i in range(int(L / .045)): k.box('glass_on', x - L / 2 + .03 + i * .045, .2625, .058, .032, .075, .024)
        if nose: k.box('blue', x + L / 2 + .012, .2625, .022, .026, .066, .06, taper=.008); k.box('glass_v', x + L / 2 + .012, .2625, .06, .03, .06, .022, taper=.008)
    wag(.23, .28, 1); wag(-.08, .30); wag(-.36, .22)
    for i, x in enumerate((-.3, -.1, .12, .3, .38)): k.person(x, .07, ['red', 'teal', 'orange', 'purple', 'blue'][i], 'dark', i * 65, .07, i)
    k.box('grass_r', 0, .42, 0, .96, .1, .012); [k.tree(x, .42, .26, 'fruit', limed=True) for x in (-.4, -.15, .1, .35)]; k.tree(.42, -.35, .34, 'cypress'); k.hedge((-.46, .465), (.46, .465), .03, .025)

def lm_hosp(k, v=0, lv=1):
    lot(k, 'grass_r'); k.lit = .8; k.ground = True; k.box('paver_g', .12, .12, 0, .72, .72, .010); k.box('asphalt', .33, .0, 0, .13, .95, .011); k.ground = False; F = .125
    def blk(cx, cy, W, D, n, m='wall_white'):
        k.box(m, cx, cy, 0, W, D, F * n); X, Y = cx + W / 2, cy + D / 2; k.box('trim', cx, cy, F * n, W + .02, D + .02, .014, top='roof_flat')
        for f in range(n): facade(k, 'x', X, cy - D / 2 + .015, cy + D / 2 - .015, F * f + .03, F * f + F - .015, max(2, int(D / .07)), 1, mon='glass_cool', lit=.6); facade(k, 'y', Y, cx - W / 2 + .015, cx + W / 2 - .015, F * f + .03, F * f + F - .015, max(2, int(W / .07)), 1, mon='glass_cool', lit=.6)
        return X, Y, F * n
    blk(-.3, -.3, .3, .3, 7); X, Y, H = blk(-.02, -.28, .28, .34, 9); blk(-.3, .02, .32, .28, 5); blk(-.03, .03, .28, .24, 3, 'wall_blue')
    k.box('red', X + .012, -.28, H - .19, .012, .17, .16); sign(k, 'H', 'x', X + .022, -.28, H - .17, .12, 'neon_w'); k.cyl('conc_d', -.3, -.3, F * 7 + .014, .13, .016, 24); k.cyl('white', -.3, -.3, F * 7 + .03, .105, .002, 24); k.cyl('conc_d', -.3, -.3, F * 7 + .032, .095, .001, 24)
    for a in ((-.3, -.33, .08, .012), (-.3, -.27, .08, .012), (-.3, -.3, .012, .06)): k.box('white', a[0], a[1], F * 7 + .033, a[2], a[3], .002)
    k.cyl('curtain_on', .1, .16, 0, .09, .2, 24); k.cyl('white', .1, .16, .2, .1, .014, 24); [k.solar(-.12 + i * .09, .03, F * 3 + .012) for i in range(3)]
    k.car(.33, .25, 90, 'white', 'ambulance'); k.car(.33, -.2, 90, 'car_2d6aa3'); k.tree(-.4, .32, .36, 'oak'); k.tree(-.2, .38, .32, 'pine'); k.tree(.02, .4, .3, 'fruit'); k.tree(.44, .4, .28, 'cypress'); k.tree(.44, -.05, .28, 'cypress'); k.tree(.44, -.4, .28, 'cypress'); k.flowers(.16, .38, .12, .1, 50); k.lamp(.24, .4, .2, 0); k.person(.2, .27, 'white', 'white', 60)

def lm_port(k, v=0, lv=1):
    lot(k, 'concrete'); k.lit = .8; k.ground = True; k.box('water', .33, 0, 0, .3, .97, .008); k.box('conc_d', .17, 0, 0, .03, .97, .02); k.ground = False
    for i in range(9): k.cyl('tire', .186, -.44 + i * .11, .012, .012, .008, 10, ax='x')
    CC = ['red', 'blue', 'orange', 'green', 'teal', 'yellow']
    for i in range(3):
        for j in range(4):
            for z in range(k.rng.choice((1, 2, 2, 3))): k.box(CC[(i * 3 + j * 5 + z * 2) % 6], -.38 + i * .085, .02 + j * .125, z * .056, .07, .115, .054); [k.box('dark', -.38 + i * .085 + .036, .02 + j * .125 - .045 + q * .018, z * .056 + .004, .002, .003, .046) for q in range(6)]
    k.box('wall_grey', -.27, -.31, 0, .36, .26, .17); k.gable('roof_blue', 'wall_grey', -.27, -.31, .17, .36, .26, .07, .025, 'x'); k.box('steel', -.09, -.31, 0, .01, .13, .12); k.box('neon_w', -.27, -.178, .14, .2, .006, .02)
    # gemi
    hull = [(.25, -.40), (.41, -.40), (.43, -.3), (.43, .24), (.33, .42), (.23, .24), (.23, -.3)]
    n = len(hull)
    for i in range(n): a, b = hull[i], hull[(i + 1) % n]; s = .93; q = lambda p: ((p[0] - .33) * s + .33, p[1] * s); k.face('red', [(*q(a), 0), (*q(b), 0), (*a, .035), (*b, .035)][:2] + [(*b, .035), (*a, .035)]); k.face('car_1f3a5c', [(*a, .035), (*b, .035), (*b, .10), (*a, .10)])
    k.face('conc_d', [(*p, .098) for p in hull]); k.box('white', .33, -.31, .10, .15, .1, .14); k.box('glass_on', .33, -.257, .2, .13, .004, .02); k.box('glass_on', .407, -.31, .2, .004, .08, .02); k.box('orange', .33, -.35, .24, .05, .03, .05)
    for i in range(2):
        for j in range(4): [k.box(CC[(i + j * 2 + z) % 6], .295 + i * .075, -.19 + j * .1, .10 + z * .052, .068, .092, .05) for z in range(1 + (i + j) % 2)]
    # vinç
    for y in (-.02, .14): k.box('orange', .10, y, 0, .016, .016, .50); k.box('orange', .0, y, 0, .016, .016, .50); k.box('orange', .05, y, .2, .1, .01, .01)
    k.box('orange', .10, .06, .3, .012, .17, .012); k.box('orange', .16, .03, .50, .56, .014, .022); k.box('orange', .16, .09, .50, .56, .014, .022); k.box('orange', .05, .06, .5, .03, .03, .15); k.box('white', .2, .06, .45, .05, .05, .045); [k.box('dark', .33 + a, .06, .24, .003, .003, .26) for a in (-.02, .02)]; k.box('yellow', .33, .06, .225, .07, .1, .014)
    for q in (.42, -.1): 
        for t in range(12): f = t / 11; k.box('orange', .05 + (q - .05) * f, .06, .65 - .14 * f, .03, .005, .005)
    k.person(.12, .3, 'orange', 'blue', 0); k.person(-.05, -.05, 'yellow', 'dark', 60); k.lamp(.13, -.44, .24, 180)

def finance(k, v=0, lv=1):
    if v == 1: return finance_twist(k, lv)
    if v == 2: return finance_twin(k, lv)
    lot(k, 'paver'); k.lit = .5; H = (1.55, 1.85, 2.2)[lv - 1]; cx, cy = -.06, -.06; k.ground = True; k.box('grass_r', .39, 0, 0, .14, .9, .014); k.box('grass_r', -.05, .40, 0, .7, .12, .014); k.ground = False
    k.box('stone', cx, cy, 0, .62, .62, .09); facade(k, 'x', cx + .31, cy - .27, cy + .27, .012, .085, 6, 1, mon='glass_on', lit=1); facade(k, 'y', cy + .31, cx - .27, cx + .27, .012, .085, 6, 1, mon='glass_on', lit=1); k.box('trim', cx, cy, .09, .65, .65, .014)
    parts = [(.50, .104, H * .62), (.40, H * .62, H * .84), (.28, H * .84, H)]
    for w, z0, z1 in parts:
        k.box('steel', cx, cy, z0, w, w, z1 - z0); nz = max(2, round((z1 - z0) / .105)); nu = round(w / .062)
        facade(k, 'x', cx + w / 2, cy - w / 2, cy + w / 2, z0, z1, nu, nz, m='curtain', mon='curtain_on', lit=.35, gap=.009); facade(k, 'y', cy + w / 2, cx - w / 2, cx + w / 2, z0, z1, nu, nz, m='curtain', mon='curtain_on', lit=.35, gap=.009)
        for a in (-1, 1): k.box('trim', cx + w / 2 + .004, cy + a * w / 2, z0, .016, .016, z1 - z0); k.box('trim', cx - w / 2, cy + w / 2 + .004, z0, .016, .016, z1 - z0) if a < 0 else None
        k.box('trim', cx, cy, z1, w + .025, w + .025, .014, top='roof_flat')
    k.cyl('metal', cx, cy, H, .012, .3, 10, .003); k.box('neon_r', cx, cy, H + .3, .012, .012, .012); k.bush(cx + .21, cy + .1, .02, 'leaf', 90, H * .62 + .03); k.bush(cx + .21, cy - .1, .02, 'leaf', 90, H * .62 + .03)
    for p in ((.39, -.32), (.39, -.05), (.39, .22), (-.3, .40), (-.02, .40)): k.tree(p[0], p[1], .27, 'fruit', limed=True)
    k.cyl('stone', .39, .40, 0, .05, .03, 18); k.cyl('yellow', .39, .40, .03, .034, .008, 24); k.cyl('yellow', .385, .40, .075, .038, .012, 24, ax='x'); k.box('white', .399, .40, .055, .003, .008, .04); k.lamp(.28, .30, .2, 45); k.person(.28, .1, 'dark', 'dark', 0); k.person(.27, -.2, 'blue', 'dark', 90)

BUILD = {'house': (house, 4, 3), 'apartment': (apartment, 3, 3), 'residence': (residence, 5, 3), 'market': (market, 1, 3), 'park': (park, 3, 1), 'factory': (factory, 1, 3), 'power': (power, 1, 3), 'school': (school, 1, 1), 'mall': (mall, 1, 3), 'wind': (wind, 1, 3), 'hospital': (hospital, 1, 1), 'techpark': (techpark, 2, 3), 'metro': (metro, 1, 1), 'stadium': (stadium, 1, 1), 'geo': (geo, 1, 1), 'cityhall': (cityhall, 1, 1), 'lm_rail': (lm_rail, 1, 1), 'lm_hosp': (lm_hosp, 1, 1), 'lm_port': (lm_port, 1, 1), 'finance': (finance, 3, 3)}
