# Tüm sprite'ları pişirir. python pisir.py cikti_klasoru parca/toplam [ornek] [filtre]
import sys, os, time, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, kit, models, cevre
out, part = sys.argv[1], sys.argv[2]; smp = int(sys.argv[3]) if len(sys.argv) > 3 else 48; flt = sys.argv[4].split(',') if len(sys.argv) > 4 else None
pi, pn = map(int, part.split('/')); os.makedirs(out, exist_ok=True); SE = os.environ.get('MEVSIM', 'ilkbahar,yaz,sonbahar,kis').split(','); TH = int(os.environ.get('IPLIK', 2))
E = []
for n, (f, nv, nl) in models.BUILD.items():
    for v in range(nv):
        for l in range(1, nl + 1): E.append((f'{n}_{v}_{l}', lambda k, f=f, v=v, l=l: f(k, v, l), 300 + (560 if n in ('residence', 'finance') else 260 if n in ('apartment', 'lm_hosp', 'techpark', 'hospital') else 120)))
for c in (0, 1):
    for m in range(16): E.append((f'yol{c}_{m}', lambda k, c=c, m=m: cevre.road(k, m, bool(c)), 240))
for t in ('bugday', 'aycicegi', 'sebze', 'nadas', 'zeytin'): E.append((f'tarla_{t}', lambda k, t=t: cevre.field(k, t), 260))
for t in ('cinar', 'mese', 'kavak', 'kavak2', 'cam', 'cam2', 'selvi', 'meyve', 'meyve2', 'cadde', 'cali', 'ot', 'cicek', 'tas', 'balya', 'balya2', 'saz'): E.append((f'd_{t}', lambda k, t=t: cevre.nature(k, t), 320))
for t in ('lamba0', 'lamba1', 'lamba2', 'lamba3', 'durak', 'insaat', 'koyevi', 'kayik', 'direk', 'cit', 'tabela'): E.append((f'p_{t}', lambda k, t=t: cevre.prop(k, t), 320))
E.append(('kopru', cevre.bridge, 420)); E.append(('kopruon', lambda k: cevre.bridge(k, True), 420))
E = [e for i, e in enumerate(E) if (not flt or any(e[0].startswith(x) for x in flt))]
E = [e for i, e in enumerate(E) if i % pn == pi]
R = kit.cek
meta = {}
for name, fn, H in E:
    if os.path.exists(f'{out}/{name}.json'): continue
    t = time.time(); info = {}; W = 640 if name.startswith('kopru') else 384; sw = W
    for se in SE:
        kit.reset(); kit.OVER.clear(); kit.set_season(se); k = kit.Kit(sum(map(ord, name)) * 7 + 1); k.season = se; fn(k)
        sc = kit.scene(smp, 1, W, H); sc.render.threads_mode = 'FIXED'; sc.render.threads = TH; obs = k.flush(sc.collection); anc = 150 if name.startswith('kopru') else 96; kit.frame(W, H, 1, anc)
        if name.startswith(('yol', 'tarla')):   # karo kenarı komşunun altına bir piksel girsin: dikişten çimen sızmasın
            for o in obs:
                if o['ground']: o.scale = (1.03, 1.03, 1) if name.startswith('yol') else (1.012, 1.012, 1)
        G = [o for o in obs if o['ground']]; O = [o for o in obs if not o['ground']]
        g = kit.Kit(); g.box('grass', 0, 0, -.034 if not name.startswith('kopru') else -.40, 8, 8, .03); gr = g.flush(sc.collection)[0]; gr.visible_camera = False
        if se == 'kis': kit.set_snow(1)
        if O:
            for o in G: o.visible_camera = False
            R(f'{out}/{name}.o.{se}.png', f'{out}/{name}.o.yuz.png' if se == 'yaz' else None)
        if G:
            for o in G: o.visible_camera = True
            for o in O: o.hide_render = True
            R(f'{out}/{name}.g.{se}.png', f'{out}/{name}.g.yuz.png' if se == 'yaz' else None)
            for o in O: o.hide_render = False
        if se == 'yaz':
            lights = any('estr' in m and m['estr'] > .1 for o in obs for m in o.data.materials)
            info = dict(o=bool(O), g=bool(G), lit=lights, hubs=getattr(k, 'hubs', []), chim=getattr(k, 'chim', []))
            if lights:
                kit.set_day(False); kit.set_night(True); sc.cycles.samples = max(24, smp)
                if O:
                    for o in G: o.visible_camera = False
                    R(f'{out}/{name}.o.isik.png')
                    for o in G: o.visible_camera = True
                for o in O: o.visible_camera = False
                gr.visible_camera = True      # çevre çimene düşen ışık da
                sc.render.resolution_percentage = 25; sc.cycles.samples = 64; R(f'{out}/{name}.g.isik.png'); sc.render.resolution_percentage = 100; gr.visible_camera = False
                kit.set_day(True); kit.set_night(False); sc.cycles.samples = smp
            info['fl'] = getattr(k, 'flags', []); info['anc'] = anc
            if O and name != 'kopruon':   # gölge
                for o in O: o.visible_camera = False
                for o in G: o.hide_render = True
                gr.hide_render = True
                c = kit.Kit(); c.face('white', [(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)]); co = c.flush(sc.collection)[0]; co.is_shadow_catcher = True
                kit.frame(1024, 512, .5, 200); sc.cycles.samples = 16; R(f'{out}/{name}.golge.png')
                co.is_shadow_catcher = False; co.data.materials.clear(); co.data.materials.append(kit.temas_mat()); sc.cycles.samples = 8; R(f'{out}/{name}.temas.png')   # temas gölgesi (AO)
    info['W'], info['H'] = W, H; json.dump(info, open(f'{out}/{name}.json', 'w')); print(name, round(time.time() - t, 1), flush=True)
