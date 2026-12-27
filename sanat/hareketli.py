# Araç ve insan sayfaları + çimen dokusu. python hareketli.py cikti [ornek]
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, kit, cevre, numpy as np
from mathutils import Vector, Matrix
out = sys.argv[1]; smp = int(sys.argv[2]) if len(sys.argv) > 2 else 48; what = sys.argv[3] if len(sys.argv) > 3 else 'arac,insan,cimen'
PPU = 256 / math.sqrt(2); r = Vector((-.70711, .70711, 0)); g = Vector((.70711, .70711, 0))
def R(p): bpy.context.scene.render.filepath = p; bpy.ops.render.render(write_still=True)
def sheet(name, cols, rows, cw, ch, put, foot):
    """hücre (c,r): ayak noktası hücrenin (cw/2, ch-foot) pikselinde"""
    W, H = cols * cw, rows * ch; kit.reset(); k = kit.Kit(5)
    for rr in range(rows):
        for c in range(cols):
            px, py = (c + .5) * cw - W / 2, (rr + 1) * ch - foot - H / 2
            p = r * (px / PPU) + g * (py / PPU / .5); k.T = Matrix.Translation(p); put(k, c, rr)
    k.home(); sc = kit.scene(smp, 1, W, H); obs = k.flush(sc.collection); sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
    cam = sc.camera; cam.data.ortho_scale = max(W, H) / PPU; d = Vector((math.cos(kit.ELEV) * .7071, math.cos(kit.ELEV) * .7071, math.sin(kit.ELEV))); cam.location = d * 40; cam.data.clip_end = 200
    q = kit.Kit(); q.box('asphalt', 0, 0, -.034, 60, 60, .03); gr = q.flush(sc.collection)[0]; gr.visible_camera = False
    R(f'{out}/{name}.png')
    kit.set_day(False); kit.set_night(True); R(f'{out}/{name}.isik.png'); kit.set_day(True); kit.set_night(False)
    for o in obs: o.visible_camera = False
    gr.hide_render = True; c = kit.Kit(); c.face('white', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)]); c.flush(sc.collection)[0].is_shadow_catcher = True; R(f'{out}/{name}.golge.png')
if 'arac' in what:
    def car(k, c, rr): T = k.T; kd, m = cevre.VEH[rr]; k.car(0, 0, c * 22.5, m, kd); k.T = T
    sheet('arac', 16, len(cevre.VEH), 88, 76, car, 28)
if 'insan' in what:
    def ppl(k, c, rr): t, p, h = cevre.PPL[rr % 8]; k.person(0, 0, t, p, (c // 6) * 45, .080 if rr % 8 != 5 else .062, (c % 6) / 6 * 2 * math.pi)
    sheet('insan', 48, 8, 22, 26, ppl, 7)
if 'cimen' in what:
    kit.reset(); k = kit.Kit(9); n = 90000; rg = k.nr; L = 2.0
    x, y = rg.random(n) * L - 1, rg.random(n) * L - 1
    # kümelenme: periyodik gürültü
    f = np.zeros(n)
    for q in range(26): a, b = rg.integers(-5, 6), rg.integers(-5, 6); f += np.cos(math.pi * (a * x + b * y) + rg.random() * 6.28)
    f = f / f.std(); a = rg.random(n) * 6.28; h = .020 * (.6 + .8 * rg.random(n)) * (1 + .18 * np.clip(f, -2, 2)); w = .0036
    P = []
    for ox in (-L, 0, L):
        for oy in (-L, 0, L):
            m = (abs(x + ox) < 1.06) & (abs(y + oy) < 1.06); xx, yy, aa, hh = x[m] + ox, y[m] + oy, a[m], h[m]; ln = hh * .75
            b = np.stack([xx, yy, 0 * xx], 1); t = b + np.stack([np.cos(aa) * ln, np.sin(aa) * ln, hh], 1); s = np.stack([-np.sin(aa), np.cos(aa), 0 * aa], 1) * w
            P.append((np.stack([b - s, b + s, t + s * .3, t - s * .3], 1), np.clip(.5 + .22 * f[m] + .5 * (rg.random(m.sum()) - .5), 0, 1)))
    k.leaves[('cim', False)] = P; kit.MATS.clear(); kit.mat('cim', '#86a34a', color2='#566f2c', kind='leaf', snow=0); kit.mat('toprak2', '#7a7a48', color2='#5f6a38', var=1, scale=12)
    k.box('toprak2', 0, 0, -.02, 3, 3, .02); kit._o = kit.M; kit.M = lambda m: kit.MATS.get(m) or kit._o(m)
    sc = kit.scene(max(64, smp), 1, 512, 512); k.flush(sc.collection); cam = sc.camera; cam.data.ortho_scale = L; cam.location = (0, 0, 10); cam.rotation_euler = (0, 0, math.radians(90)); R(f'{out}/cimen.png')
