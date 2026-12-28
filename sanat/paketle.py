# Pişen parçaları atlaslara dizer. python paketle.py bake_klasoru ../www/sehir
import sys, os, json, glob, math
import numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True); SE = ['ilkbahar', 'yaz', 'sonbahar', 'kis']; ANC = 96; PG = 2048; HR = .62   # kit.HR ile aynı: parlak yerler için pay
Q = int(os.environ.get('KALITE', 84))
def load(p): return Image.open(p).convert('RGBA') if os.path.exists(p) else None
def bbox(im, th=6): return im.getchannel('A').point(lambda v: 255 if v > th else 0).getbbox()
def union(a, b): return b if a is None else a if b is None else (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
def bleed(im):
    """Saydam piksellere komşu rengini yay (kenarda koyu saçak olmasın)."""
    a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; rgb = a[..., :3] * al; w = al.copy(); acc, ww = rgb.copy(), w.copy()
    for s in (1, 2, 4):
        for ax in (0, 1):
            for d in (-s, s): acc = acc + np.roll(rgb, d, ax) * .25; ww = ww + np.roll(w, d, ax) * .25
        rgb, w = acc, ww
    f = acc / np.maximum(ww, 1e-4); out = a.copy(); m = al[..., 0] < .02; out[m, :3] = f[m]; return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
class Pack:
    def __init__(s, size, pad): s.S, s.p, s.pages, s.items = size, pad, [], []
    def place(s, rects):   # raf dizme (yükseklik sırası)
        pos = {}; pg = 0; x = y = s.p; rowh = 0
        for key, w, h in sorted(rects, key=lambda r: (-r[2], -r[1])):
            if x + w + s.p > s.S: x = s.p; y += rowh + s.p; rowh = 0
            if y + h + s.p > s.S: pg += 1; x = y = s.p; rowh = 0
            pos[key] = (pg, x, y, w, h); x += w + s.p; rowh = max(rowh, h)
        s.n = pg + 1; return pos
meta = {}; col, sh, imgs, shi = [], [], {}, {}
for j in sorted(glob.glob(f'{src}/*.json')):
    n = os.path.basename(j)[:-5]; I = json.load(open(j)); W, H = I['W'], I['H']; ANC = I.get('anc', 96); meta[n] = dict(h=I.get('hubs') or None, c=I.get('chim') or None, f=I.get('fl') or None)
    for lay in 'og':
        S = {s: load(f'{src}/{n}.{lay}.{s}.png') or load(f'{src}/{n}.{lay}.yaz.png') if s != 'kis' else load(f'{src}/{n}.{lay}.{s}.png') for s in SE}; L = load(f'{src}/{n}.{lay}.isik.png')
        if L is not None and L.width != W: L = L.resize((W, H), Image.BILINEAR)
        if L is not None and n.startswith('factory'): L = L.convert('RGB').point(lambda v: int(v * .45))   # çatı pencereleri fener gibi parlamasın
        if lay == 'g' and L is not None:   # ışığın yayıldığı zemin: kırp
            la = np.asarray(L.convert('RGB')).max(2); m = la > 5; ys, xs = np.nonzero(m); lb = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1) if len(xs) > 40 else None
            lb = (max(lb[0], 20), max(lb[1], H - 220), min(lb[2], W - 20), lb[3]) if lb else None
        bb = None
        for im in S.values(): bb = union(bb, bbox(im) if im else None)
        if bb is None and not (lay == 'g' and L is not None and lb): continue
        if bb is not None: imgs[n, lay] = (S, L if lay == 'o' else None, bb); col.append(((n, lay), bb[2] - bb[0], bb[3] - bb[1])); meta[n][lay] = [bb[0] - W / 2, bb[1] - (H - ANC)]
        if lay == 'g' and L is not None and lb: shi[n, 'i'] = (L, lb); sh.append(((n, 'i'), (lb[2] - lb[0]) // 4 + 1, (lb[3] - lb[1]) // 4 + 1)); meta[n]['i'] = [lb[0] - W / 2, lb[1] - (H - ANC), lb[2] - lb[0], lb[3] - lb[1]]
    G = load(f'{src}/{n}.golge.png')
    if G:
        te = load(f'{src}/{n}.temas.png'); ta = np.asarray(te.convert('RGB')).astype(np.float32)[..., 0] if te else np.full((G.height, G.width), 1e3)
        ta = ta / 255; ta = np.where(ta <= .04045, ta / 12.92, ((ta + .055) / 1.055) ** 2.4) / .62; ta = np.clip((1 - np.clip(ta, 0, 1)) * 1.2 - .07, 0, 1); T_ = Image.fromarray((ta * 255).astype(np.uint8)); G = Image.merge('RGBA', (T_, T_, T_, G.getchannel('A')))   # R=temas, A=güneş gölgesi
        bb = union(bbox(G, 10), T_.filter(ImageFilter.MinFilter(3)).point(lambda v: 255 if v > 10 else 0).getbbox())
        if bb: shi[n, 's'] = (G, bb); sh.append(((n, 's'), bb[2] - bb[0], bb[3] - bb[1])); meta[n]['s'] = [(bb[0] - 256) * 2, (bb[1] - (512 - 200) / 2) * 2, (bb[2] - bb[0]) * 2, (bb[3] - bb[1]) * 2]
P = Pack(PG, 4); pos = P.place(col); print('renk sayfası', P.n)
for s in SE + ['isik']:
    for pg in range(P.n):
        A = Image.new('RGBA' if s != 'isik' else 'RGB', (PG, PG))
        for k, (p, x, y, w, h) in pos.items():
            if p != pg: continue
            S, L, bb = imgs[k]; im = L if s == 'isik' else S[s]
            if im is None: continue
            c = im.crop(bb); A.paste(c if s != 'isik' else c.convert('RGB'), (x, y))
        if s == 'isik': A.resize((PG // 2, PG // 2), Image.BOX).save(f'{dst}/isik-{pg}.webp', quality=78, method=4)
        else: bleed(A).save(f'{dst}/{s}-{pg}.webp', quality=Q, alpha_quality=92, method=4, exact=True)
for pg in range(P.n):   # yüzey verisi: kamera uzayında yön (RG) + parlaklık (B), yarı çözünürlük
    A = np.zeros((PG, PG, 4), np.uint8); A[..., :3] = (128, 200, 40)
    for k, (p, x, y, w, h) in pos.items():
        q = load(f'{src}/{k[0]}.{k[1]}.yuz.png') if p == pg else None
        if q is None: continue
        A[y:y + h, x:x + w] = np.asarray(q.crop(imgs[k][2]))
    f = A.astype(np.float32); a = f[..., 3:] / 255; f = f[..., :3] * a; ds = lambda v: (v[0::2, 0::2] + v[1::2, 0::2] + v[0::2, 1::2] + v[1::2, 1::2]) / 4; f, a = ds(f), ds(a); base_ = np.array([128, 200, 40], np.float32); o = np.where(a > .02, f / np.maximum(a, 1e-3), base_)
    Image.fromarray(np.clip(np.where(a > .02, o, base_), 0, 255).astype(np.uint8)).save(f'{dst}/yuzey-{pg}.webp', quality=88, method=4)
for k, (p, x, y, w, h) in pos.items(): meta[k[0]][k[1]] += [p, x, y, w, h]
P2 = Pack(2048, 3); ps = P2.place(sh); print('gölge sayfası', P2.n)
hh = max(y + h for (p, x, y, w, h) in ps.values()) + 4; hh = 2048 if P2.n > 1 or hh > 1024 else 1024
for pg in range(P2.n):   # R=gölge  (ışık lekeleri ayrı resimde)
    A = Image.new('L', (2048, hh)); A2 = Image.new('L', (2048, hh)); B = Image.new('RGB', (2048 // 1, hh)); any_ = 0
    for k, (p, x, y, w, h) in ps.items():
        if p != pg: continue
        im, bb = shi[k]
        if k[1] == 's': (A.paste(im.crop(bb).getchannel('A'), (x, y)), A2.paste(im.crop(bb).getchannel('R'), (x, y)))
        else:   # ışık lekesi: kenarda yumuşakça sönsün, kırpma çizgisi görünmesin
            any_ = 1; q = np.asarray(im.crop(bb).convert('RGB').resize((w, h), Image.BOX)).astype(np.float32); fx, fy = np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * .22), np.minimum(np.arange(h), np.arange(h)[::-1]) / (h * .22); f = np.clip(fx, 0, 1)[None, :] * np.clip(fy, 0, 1)[:, None]; f = f * f * (3 - 2 * f)
            q = np.maximum(q - 3, 0); q = 165 * (1 - np.exp(-q / 170)) * f[..., None] * np.array([1.0, .86, .66]); B.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), (x, y))
    Image.merge('RGB', (A, A2, A2)).save(f'{dst}/golge-{pg}.webp', quality=86, method=4); B.save(f'{dst}/leke-{pg}.webp', quality=80, method=4)
for k, (p, x, y, w, h) in ps.items(): meta[k[0]][k[1]] += [p, x, y, w, h]
for m in meta.values():
    for q in list(m):
        if m[q] is None: del m[q]
json.dump(dict(pages=P.n, sp=P2.n, sh=hh, hr=HR, yz=1, m=meta), open(f'{dst}/atlas.json', 'w'), separators=(',', ':'), ensure_ascii=False)
# hareketliler
for n in ('arac', 'insan'):
    if os.path.exists(f'{src}/{n}.png'): bleed(load(f'{src}/{n}.png')).save(f'{dst}/{n}.webp', quality=88, method=4, exact=True); load(f'{src}/{n}.isik.png').convert('RGB').save(f'{dst}/{n}-isik.webp', quality=80); g = load(f'{src}/{n}.golge.png').getchannel('A'); g = g.resize((g.width // 2, g.height // 2), Image.BOX); Image.merge('RGB', (g, g, g)).save(f'{dst}/{n}-golge.webp', quality=80)
if os.path.exists(f'{src}/cimen.png'):
    a = np.asarray(Image.open(f'{src}/cimen.png').convert('RGB')).astype(np.float32); a = a / a.mean((0, 1)) * 128; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{dst}/cimen.webp', quality=88)
# yapı simgeleri (inşaat listesi)
def ac(im):   # HDR payını geri aç, parlakları omuzla
    if im is None: return None
    a = np.asarray(im).astype(np.float32); c = a[..., :3] / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) / HR; p = c.max(2, keepdims=True); n = 1 - .0676 / (np.maximum(p, .74) - .48); c = np.where(p > .74, c * n / np.maximum(p, 1e-4), c)
    c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); return Image.fromarray(np.dstack([np.clip(c, 0, 1) * 255 + .5, a[..., 3]]).astype(np.uint8), 'RGBA')
for n in sorted(meta):
    parts = n.split('_'); 
    if not ((len(parts) == 3 and not n.startswith(('d_', 'p_'))) or n in ('yol1_10',)): continue
    o, g = ac(load(f'{src}/{n}.o.yaz.png')), ac(load(f'{src}/{n}.g.yaz.png')); H = json.load(open(f'{src}/{n}.json'))['H']; C = Image.new('RGBA', (384, H))
    if not g or n.startswith(('house', 'wind')):   # çimen altlık
        from PIL import ImageDraw
        D = Image.new('RGBA', (384 * 3, H * 3)); cy = (H - ANC) * 3; ImageDraw.Draw(D).polygon([(576, cy - 190), (576 + 380, cy), (576, cy + 190), (576 - 380, cy)], fill=(139, 171, 84, 255)); C = D.resize((384, H), Image.LANCZOS)
    if g: C.alpha_composite(g)
    if o: C.alpha_composite(o)
    bb = bbox(C); c = C.crop(bb); m = max(c.size); m = max(m, 250); Z = Image.new('RGBA', (m, m)); Z.paste(c, ((m - c.width) // 2, m - c.height - (m - c.height) // 2)); 
    if len(parts) == 3: b = c.copy(); b.thumbnail((250, 330), Image.LANCZOS); b.save(f'{dst}/bina-{n}.webp', quality=84, method=4)   # bilgi penceresindeki büyük resim
    if n.endswith('_0_1') or n == 'yol1_10': Z.resize((144, 144), Image.LANCZOS).save(f"{dst}/ikon-{'road' if n == 'yol1_10' else n[:-4]}.webp", quality=86)
print(sum(os.path.getsize(f) for f in glob.glob(f'{dst}/*')) / 1e6, 'MB')
