# Belediye Başkanı - 3B sanat kiti (Blender / Cycles). Birim: 1 arsa = 1.0
# +X = ekranda sol-alt yüz (güneş alan), +Y = sağ-alt yüz (gölgede)
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix

ELEV = math.radians(30)
TILE_PX = 256                 # tam çözünürlükte elmas genişliği

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1.,)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); global SNOWG
    SNOWG = None

# ---------------------------------------------------------------- malzemeler
MATS = {}
SNOWG = None
NIGHT = {'on': 0.0}

def edge_mix(n, l, val, mean):
    """Karo kenarında (|x|,|y| → .5) gürültüyü ortalamaya çeker: yan yana karolar dikişsiz birleşir."""
    g = n.new('ShaderNodeNewGeometry'); s = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], s.inputs[0]); out = []
    def m(op, a, b=0.):
        q = n.new('ShaderNodeMath'); q.operation = op
        for k, x in enumerate((a, b)):
            if isinstance(x, (int, float)): q.inputs[k].default_value = x
            else: l.new(x, q.inputs[k])
        return q.outputs[0]
    e = m('MAXIMUM', m('ABSOLUTE', s.outputs[0]), m('ABSOLUTE', s.outputs[1])); r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value = .30; r.inputs[2].default_value = .49; r.inputs[3].default_value = 1; r.inputs[4].default_value = 0; l.new(e, r.inputs[0])
    return m('ADD', m('MULTIPLY', m('SUBTRACT', val, mean), r.outputs[0]), mean)

def snow_group():
    """Yukarı bakan yüzeylere kar serpen ortak düğüm grubu."""
    global SNOWG
    if SNOWG: return SNOWG
    g = bpy.data.node_groups.new('Kar', 'ShaderNodeTree')
    g.interface.new_socket('Renk', in_out='INPUT', socket_type='NodeSocketColor')
    g.interface.new_socket('Tut', in_out='INPUT', socket_type='NodeSocketFloat')
    g.interface.new_socket('Renk', in_out='OUTPUT', socket_type='NodeSocketColor')
    g.interface.new_socket('Kar', in_out='OUTPUT', socket_type='NodeSocketFloat')
    n, l = g.nodes, g.links
    i = n.new('NodeGroupInput'); o = n.new('NodeGroupOutput')
    v = n.new('ShaderNodeValue'); v.name = 'KAR'; v.outputs[0].default_value = 0
    geo = n.new('ShaderNodeNewGeometry'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['True Normal'], sep.inputs[0])
    noi = n.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = 9; noi.inputs['Detail'].default_value = 5; l.new(geo.outputs['Position'], noi.inputs['Vector'])
    ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .55; l.new(edge_mix(n, l, noi.outputs[0], .5), ad.inputs[0]); l.new(sep.outputs[2], ad.inputs[2])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .82; mr.inputs[2].default_value = 1.02; l.new(ad.outputs[0], mr.inputs[0])
    m1 = n.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; l.new(mr.outputs[0], m1.inputs[0]); l.new(v.outputs[0], m1.inputs[1])
    m2 = n.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; l.new(m1.outputs[0], m2.inputs[0]); l.new(i.outputs['Tut'], m2.inputs[1])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(m2.outputs[0], mx.inputs[0]); l.new(i.outputs['Renk'], mx.inputs[6]); mx.inputs[7].default_value = srgb('#c0c5cf')
    l.new(mx.outputs[2], o.inputs['Renk']); l.new(m2.outputs[0], o.inputs['Kar'])
    SNOWG = g; return g

GRASS = {'ilkbahar': ('#6f9c3c', '#8bab4a'), 'yaz': ('#75923f', '#8f9a4c'), 'sonbahar': ('#8a8f45', '#a3914e'), 'kis': ('#7f8a4e', '#8f8a5a')}
def set_season(se):
    """Kit kurulmadan önce çağrılır."""
    a, b = GRASS[se]; OVER['grass'] = dict(color=a, color2=b, kind='grass'); OVER['grass_r'] = dict(color={'ilkbahar': '#659c39', 'yaz': '#64903c', 'sonbahar': '#7d8c42', 'kis': '#76854a'}[se], color2=b, kind='grass')
OVER = {}
def set_snow(k): snow_group().nodes['KAR'].outputs[0].default_value = k

def mat(name, color='#ffffff', rough=.8, metal=0, var=.10, scale=14, kind=None, color2=None, emit=None, estr=0, snow=1., spec=.35, su=1., sv=1.):
    """kind: None | tile (kiremit) | brick | paver | stripe | corr (oluklu) | grass | leaf | soil"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    c0 = srgb(color); c1 = srgb(color2) if color2 else tuple(x * .72 for x in c0[:3]) + (1,)
    def mathn(op, a, bb=None, cc=None):
        q = n.new('ShaderNodeMath'); q.operation = op
        for k, x in enumerate((a, bb, cc)):
            if x is None: continue
            if isinstance(x, (int, float)): q.inputs[k].default_value = x
            else: l.new(x, q.inputs[k])
        return q.outputs[0]
    def mixc(f, a, bb, mode='MIX'):
        q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode
        if isinstance(f, (int, float)): q.inputs[0].default_value = f
        else: l.new(f, q.inputs[0])
        for k, x in ((6, a), (7, bb)):
            if isinstance(x, tuple): q.inputs[k].default_value = x
            else: l.new(x, q.inputs[k])
        return q.outputs[2]
    geo = n.new('ShaderNodeNewGeometry')
    def noise(sc, det=4, vec=None):
        q = n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = det
        l.new(vec or geo.outputs['Position'], q.inputs['Vector']); return q.outputs[0]
    uvn = n.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap'; sep = n.new('ShaderNodeSeparateXYZ'); l.new(uvn.outputs[0], sep.inputs[0]); U, V = sep.outputs[0], sep.outputs[1]
    nz = noise(scale); rng = n.new('ShaderNodeMapRange'); rng.inputs[1].default_value = .3; rng.inputs[2].default_value = .7; l.new(nz, rng.inputs[0])
    rv_ = edge_mix(n, l, rng.outputs[0], .5) if name in ('asphalt', 'asph_d', 'curb', 'dirt', 'line') else rng.outputs[0]
    col = mixc(mathn('MULTIPLY', rv_, var), c0, c1); height = None
    if kind in ('tile', 'corr'):
        ru, rv = (34 * su, 26 * sv) if kind == 'tile' else (30 * su, 1)
        uu = mathn('MULTIPLY', U, ru); vv = mathn('MULTIPLY', V, rv)
        barrel = mathn('ABSOLUTE', mathn('SINE', mathn('MULTIPLY', uu, math.pi)))
        if kind == 'tile':
            cell = n.new('ShaderNodeCombineXYZ'); l.new(mathn('FLOOR', uu), cell.inputs[0]); l.new(mathn('FLOOR', vv), cell.inputs[1])
            wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '2D'; l.new(cell.outputs[0], wn.inputs['Vector'])
            ramp = n.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
            e[0].color = tuple(x * .62 for x in c0[:3]) + (1,); e[1].color = tuple(min(1, x * 1.35 + .02) for x in c0[:3]) + (1,)
            q = e.new(.5); q.color = c0; l.new(wn.outputs['Value'], ramp.inputs[0])
            big = noise(5, 3); br = n.new('ShaderNodeMapRange'); br.inputs[1].default_value = .42; br.inputs[2].default_value = .66; l.new(big, br.inputs[0])
            col = mixc(mathn('MULTIPLY', br.outputs[0], .55), ramp.outputs[0], c1)
            fr = mathn('FRACT', vv); step = mathn('SUBTRACT', 1, fr)
            height = mathn('ADD', mathn('MULTIPLY', barrel, .6), mathn('MULTIPLY', step, .9))
            dk = mathn('MULTIPLY', mathn('GREATER_THAN', fr, .84), .45); col = mixc(dk, col, (.05, .02, .015, 1))
            col = mixc(mathn('MULTIPLY', mathn('SUBTRACT', 1, barrel), .4), col, (.08, .03, .02, 1))
        else:
            height = barrel; col = mixc(mathn('MULTIPLY', mathn('SUBTRACT', 1, barrel), .35), col, c1)
    elif kind in ('brick', 'paver'):
        t = n.new('ShaderNodeTexBrick'); l.new(uvn.outputs[0], t.inputs['Vector'])
        t.inputs['Scale'].default_value = (22 if kind == 'brick' else 15) * su; t.inputs['Color1'].default_value = c0; t.inputs['Color2'].default_value = c1
        t.inputs['Mortar'].default_value = tuple(x * .55 for x in c0[:3]) + (1,); t.inputs['Mortar Size'].default_value = .025
        if kind == 'paver': t.inputs['Brick Width'].default_value = .5; t.inputs['Row Height'].default_value = .5; t.offset = 0
        col = mixc(mathn('MULTIPLY', rng.outputs[0], .25), t.outputs[0], tuple(x * .6 for x in c0[:3]) + (1,))
    elif kind == 'stripe':
        f = mathn('GREATER_THAN', mathn('FRACT', mathn('MULTIPLY', U, 9 * su)), .5); col = mixc(f, c0, c1)
    elif kind == 'grass':
        a = noise(5, 5); b2 = noise(70, 3); ar = n.new('ShaderNodeMapRange'); ar.inputs[1].default_value = .35; ar.inputs[2].default_value = .65; l.new(a, ar.inputs[0])
        col = mixc(ar.outputs[0], c0, c1); br = n.new('ShaderNodeMapRange'); br.inputs[1].default_value = .3; br.inputs[2].default_value = .72; l.new(b2, br.inputs[0])
        col = mixc(.55, col, mixc(br.outputs[0], tuple(x * .62 for x in c0[:3]) + (1,), tuple(min(1, x * 1.32) for x in c0[:3]) + (1,))); height = b2
    elif kind == 'soil':
        f = mathn('SINE', mathn('MULTIPLY', U, 90 * su)); col = mixc(mathn('MULTIPLY_ADD', f, .5, .5), c0, c1); height = f
    elif kind == 'leaf':
        # Her yaprak kendi tonunda
        at = n.new('ShaderNodeAttribute'); at.attribute_name = 'ton'; col = mixc(at.outputs['Fac'], c1, c0)
    if height is not None:
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55 if kind != 'grass' else .8; bp.inputs['Distance'].default_value = .006; l.new(height, bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    if kind not in ('leaf', 'grass') and emit is None:   # zemine yakın hafif kir
        sp = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'], sp.inputs[0])
        dr = n.new('ShaderNodeMapRange'); dr.inputs[1].default_value = .09; dr.inputs[2].default_value = .0; dr.inputs[3].default_value = 0; dr.inputs[4].default_value = .28; l.new(sp.outputs[2], dr.inputs[0])
        col = mixc(mathn('MULTIPLY', dr.outputs[0], rv_), col, (.12, .09, .06, 1))
    sg = n.new('ShaderNodeGroup'); sg.node_tree = snow_group(); l.new(col, sg.inputs['Renk']); sg.inputs['Tut'].default_value = snow
    l.new(sg.outputs['Renk'], b.inputs['Base Color'])
    if kind == 'leaf':
        b.inputs['Subsurface Weight'].default_value = 0
        tr = n.new('ShaderNodeBsdfTranslucent'); l.new(sg.outputs['Renk'], tr.inputs[0]); ms = n.new('ShaderNodeMixShader'); ms.inputs[0].default_value = .38
        l.new(b.outputs[0], ms.inputs[1]); l.new(tr.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], n['Material Output'].inputs[0])
    if emit:
        # Kameraya görünen parlaklık doymasın (camın içi okunur), çevreye saçılan ışık güçlü kalsın
        b.inputs['Emission Color'].default_value = srgb(emit); m['estr'] = estr; on = n.new('ShaderNodeValue'); on.name = 'GECE'; on.outputs[0].default_value = 0
        lp = n.new('ShaderNodeLightPath'); gl = 'glass' in name or 'curtain' in name; vis = min(estr, 1.) if not gl else mathn('MULTIPLY_ADD', noise(26, 2), 1.15, .0) if estr > 1 else estr
        cam = mathn('MULTIPLY', lp.outputs['Is Camera Ray'], vis); oth = mathn('MULTIPLY', mathn('SUBTRACT', 1., lp.outputs['Is Camera Ray']), estr)
        l.new(mathn('MULTIPLY', mathn('ADD', cam, oth), on.outputs[0]), b.inputs['Emission Strength'])
    # yüzey verisi (parlaklık, yansıtırlık): oyun içindeki ışık hesabı için ayrı katman
    ao = n.new('ShaderNodeOutputAOV'); ao.aov_name = 'yuz'; cb = n.new('ShaderNodeCombineColor'); refl = 1. if (spec >= .8 or metal > .4) and rough < .4 else .35 if metal > .3 else 0.
    cb.inputs[0].default_value = 1 - rough; cb.inputs[1].default_value = refl; cb.inputs[2].default_value = 0; l.new(cb.outputs[0], ao.inputs[0])
    MATS[name] = m; return m

def set_night(on):
    for m in bpy.data.materials:
        if 'estr' in m: m.node_tree.nodes['GECE'].outputs[0].default_value = 1 if on else 0

def M(name):
    """Hazır palet."""
    P = {
        'wall_white': dict(color='#f1ebdd', color2='#d8cbb2', var=.5, scale=7), 'wall_cream': dict(color='#ecd9b0', color2='#cdb482', var=.5, scale=7),
        'wall_yellow': dict(color='#efc668', color2='#cf9f45', var=.5, scale=7), 'wall_peach': dict(color='#eeb08c', color2='#cf8963', var=.5, scale=7),
        'wall_blue': dict(color='#9cc3cf', color2='#77a2b0', var=.5, scale=7), 'wall_green': dict(color='#b5c99a', color2='#8fa877', var=.5, scale=7), 'wall_pink': dict(color='#e3a7a0', color2='#c4837c', var=.5, scale=7),
        'wall_grey': dict(color='#c9c9c4', color2='#a5a6a3', var=.5, scale=7),
        'stone': dict(color='#b9ab92', color2='#8d8069', kind='brick', su=1.1), 'brick': dict(color='#b4583f', color2='#8f4230', kind='brick', su=1.3),
        'roof': dict(color='#b9593a', color2='#7f4a36', kind='tile', snow=.45), 'roof_old': dict(color='#a8684b', color2='#7a5f4a', kind='tile', snow=.45), 'roof_new': dict(color='#c4633f', color2='#985039', kind='tile', snow=.45),
        'roof_grey': dict(color='#7d8388', color2='#5f666b', kind='corr', rough=.55), 'roof_blue': dict(color='#41749c', color2='#2f5877', kind='corr', rough=.5),
        'kar': dict(color='#bfc5d0', color2='#aeb6c6', var=.4, scale=12, rough=.95, spec=.1, snow=0),
        'roof_flat': dict(color='#a7a49c', color2='#87847c', var=.7, scale=10),
        'trim': dict(color='#f7f4ec', var=.1), 'wood': dict(color='#6d4327', color2='#4a2c19', var=.7, scale=30), 'wood_l': dict(color='#a97747', color2='#7f5530', var=.7, scale=30),
        'dark': dict(color='#33363b', rough=.6), 'metal': dict(color='#b9c0c6', rough=.35, metal=.7), 'steel': dict(color='#7f8a93', rough=.45, metal=.5),
        'concrete': dict(color='#b8b5ac', color2='#96938a', var=.8, scale=10), 'conc_d': dict(color='#8f8d86', color2='#716f69', var=.8, scale=10),
        'glass': dict(color='#4d7286', color2='#38596c', rough=.12, spec=.9, snow=0, emit='#ffd08a', estr=0.05), 'glass_on': dict(color='#4d7286', color2='#38596c', rough=.12, spec=.9, snow=0, emit='#ffc273', estr=3.4),
        'glass_cool': dict(color='#4d7286', color2='#38596c', rough=.12, spec=.9, snow=0, emit='#e6ecf6', estr=1.7),
        'curtain': dict(color='#3b6582', color2='#7ba0b3', rough=.08, spec=1., var=.8, scale=4, snow=0), 'curtain_on': dict(color='#3b6582', color2='#7ba0b3', rough=.08, spec=1., var=.8, scale=4, snow=0, emit='#ffd79a', estr=1.7),
        'curtain3': dict(color='#8c6c46', color2='#c39a68', rough=.08, spec=1., var=.8, scale=4, snow=0), 'curtain3_on': dict(color='#8c6c46', color2='#c39a68', rough=.08, spec=1., var=.8, scale=4, snow=0, emit='#ffd79a', estr=1.7), 'curtain4_on': dict(color='#24425f', color2='#4f7696', rough=.08, spec=1., var=.8, scale=4, snow=0, emit='#ffd79a', estr=1.7), 'curtain4': dict(color='#24425f', color2='#4f7696', rough=.08, spec=1., var=.8, scale=4, snow=0),
        'curtain2': dict(color='#3d7f80', color2='#7fb5ae', rough=.08, spec=1., var=.8, scale=4, snow=0),
        'lamp': dict(color='#fff3cf', emit='#ffcf85', estr=26, snow=0), 'neon_b': dict(color='#5db4e8', emit='#59b8ff', estr=9, snow=0), 'neon_r': dict(color='#e6493b', emit='#ff5a45', estr=9, snow=0), 'neon_g': dict(color='#3aa866', emit='#4dff9b', estr=6, snow=0), 'neon_w': dict(color='#fbf7ee', emit='#fff0d0', estr=6, snow=0),
        'red': dict(color='#cf3329', rough=.6), 'flag': dict(color='#d8101c', rough=.7, snow=0, var=.05), 'blue': dict(color='#2f6fb0', rough=.6), 'yellow': dict(color='#f1b62c', rough=.6), 'green': dict(color='#3f8f4d', rough=.6), 'orange': dict(color='#e87f2e', rough=.6), 'purple': dict(color='#8a56b0', rough=.6), 'white': dict(color='#fbfaf5', rough=.6), 'teal': dict(color='#2f9b98', rough=.6),
        'awn_r': dict(color='#d23b30', color2='#f7f1e4', kind='stripe'), 'awn_g': dict(color='#2f8a52', color2='#f7f1e4', kind='stripe'), 'awn_b': dict(color='#2f74b5', color2='#f7f1e4', kind='stripe'), 'awn_y': dict(color='#efaa27', color2='#f7f1e4', kind='stripe'),
        'grass': dict(color='#75923f', color2='#8f9a4c', kind='grass'), 'grass_r': dict(color='#64903c', color2='#739c44', kind='grass'), 'pitch': dict(color='#4f9a3a', color2='#5da845', kind='grass'), 'pitch2': dict(color='#63ac48', color2='#6fb552', kind='grass'),
        'kemer': dict(color='#33454b', color2='#25343a', snow=0), 'basak': dict(color='#fbe29a', color2='#dcb568', kind='leaf'), 'cayir': dict(color='#b6c268', color2='#7f9a42', kind='leaf'), 'cayir_s': dict(color='#cdbd7c', color2='#9c9450', kind='leaf'), 'fl_yy': dict(color='#ffcb2b', var=.05), 'saman': dict(color='#e0bd62', color2='#b98f3f', var=1, scale=40), 'stone_r': dict(color='#b3aa9a', color2='#857c6d', var=1, scale=20),
        'soil': dict(color='#8a6340', color2='#6a4a2f', kind='soil'), 'dirt': dict(color='#b39a6e', color2='#94804f', var=1, scale=9), 'gravel': dict(color='#c4b89c', color2='#a29676', var=1, scale=40),
        'paver': dict(color='#c9beaa', color2='#b4a48e', kind='paver'), 'paver_r': dict(color='#b4705a', color2='#c58a72', kind='paver', su=1.3), 'paver_g': dict(color='#b9b8b2', color2='#a2a19b', kind='paver', su=1.0),
        'asphalt': dict(color='#6e7074', color2='#5b5d61', var=1, scale=26, rough=.9, snow=.24), 'asph_d': dict(color='#606267', color2='#505257', var=1, scale=6, rough=.9, snow=.30), 'line': dict(color='#ecebe4', color2='#c9c8c2', var=1, scale=40, snow=.3), 'curb': dict(color='#d5d1c5', color2='#b6b2a6', var=.8, scale=20),
        'water': dict(color='#3f9ab0', color2='#2f7f99', rough=.06, spec=1., snow=.6), 'pool': dict(color='#52c3d6', color2='#3aa9c4', rough=.06, spec=1., snow=.6),
        'bark': dict(color='#6b4c34', color2='#4b3423', var=1, scale=40, snow=0), 'lime': dict(color='#efece2', snow=0),
        'leaf': dict(color='#7fae3c', color2='#3c6b22', kind='leaf', snow=1.1), 'leaf_oak': dict(color='#6a9a35', color2='#2f5a1f', kind='leaf', snow=1.1), 'leaf_pine': dict(color='#4d7d3e', color2='#1f4326', kind='leaf', snow=1.3), 'leaf_cyp': dict(color='#456f35', color2='#1f3f22', kind='leaf', snow=.8), 'leaf_olive': dict(color='#93a274', color2='#5a6a45', kind='leaf', snow=1.1),
        'leaf_fr': dict(color='#93ba45', color2='#527d29', kind='leaf', snow=1.1), 'leaf_bl': dict(color='#f9c3d2', color2='#d9799a', kind='leaf'), 'leaf_blw': dict(color='#fbf3f0', color2='#e2bfc2', kind='leaf'), 'leaf_sp': dict(color='#a9cf55', color2='#6a9a34', kind='leaf'), 'leaf_au1': dict(color='#d9912f', color2='#9c5222', kind='leaf'), 'leaf_au2': dict(color='#dcb53d', color2='#a87e26', kind='leaf'), 'leaf_au3': dict(color='#c4602f', color2='#83351c', kind='leaf'),
        'fl_r': dict(color='#e8433f', kind='leaf', color2='#b0222a'), 'fl_y': dict(color='#ffd23c', kind='leaf', color2='#e09a1c'), 'fl_p': dict(color='#e77fc0', kind='leaf', color2='#a8468a'), 'fl_w': dict(color='#ffffff', kind='leaf', color2='#dcd6ee'),
        'solar': dict(color='#1d3557', color2='#28487a', rough=.12, spec=1., snow=.6), 'fruit_o': dict(color='#f28a24'), 'fruit_g': dict(color='#7fb23c'), 'fruit_r': dict(color='#d8352c'), 'fruit_y': dict(color='#f5cf45'), 'fruit_p': dict(color='#6d3a72'), 'skin': dict(color='#e0ac85'), 'tire': dict(color='#1f2022', snow=0),
    }
    return mat(name, **OVER.get(name, P[name]))

# ---------------------------------------------------------------- geometri
class Kit:
    """Yüzleri malzemeye göre biriktirir; sonunda her malzeme için tek ağ kurar."""
    def __init__(s, seed=1):
        s.g = {}; s.rng = random.Random(seed); s.nr = np.random.default_rng(seed); s.ground = False; s.T = Matrix.Identity(4); s.leaves = {}
        s.lit = .45; s.season = 'yaz'; s.nb = 0; s.flags = []
    def at(s, x=0, y=0, z=0, r=0, sc=1): s.T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z') @ Matrix.Scale(sc, 4); return s
    def home(s): s.T = Matrix.Identity(4); return s
    def face(s, m, pts, uv=None):
        key = (m, s.ground); v, f, u = s.g.setdefault(key, ([], [], []))
        b = len(v); P = [s.T @ Vector(p) for p in pts]; v.extend(P); f.append(tuple(range(b, b + len(P))))
        if uv is None:
            q = [Vector(p) for p in pts]; nn = (q[1] - q[0]).cross(q[2] - q[0]); a = max(range(3), key=lambda k: abs(nn[k]))
            uv = [(p[1], p[2]) if a == 0 else (p[0], p[2]) if a == 1 else (p[0], p[1]) for p in q]
        u.extend(uv)
    def box(s, m, x, y, z, w, d, h, r=0, top=None, taper=0):
        """x,y merkez, z taban"""
        s.nb = getattr(s, 'nb', 0) + 1; e = (s.nb % 17) * .00007; h += e; w += e; d += e   # üst üste binen eş yüzeyler siyah çıkmasın
        c, sn = math.cos(math.radians(r)), math.sin(math.radians(r))
        def R(a, b, zz): return (x + a * c - b * sn, y + a * sn + b * c, zz)
        w2, d2 = w / 2, d / 2; wt, dt = w2 - taper, d2 - taper
        B = [(-w2, -d2), (w2, -d2), (w2, d2), (-w2, d2)]; Tt = [(-wt, -dt), (wt, -dt), (wt, dt), (-wt, dt)]
        for k in range(4):
            a, b = B[k], B[(k + 1) % 4]; ta, tb = Tt[k], Tt[(k + 1) % 4]; L = w if k % 2 == 0 else d
            s.face(m, [R(*a, z), R(*b, z), R(*tb, z + h), R(*ta, z + h)], [(0, z), (L, z), (L, z + h), (0, z + h)])
        s.face(top or m, [R(*p, z + h) for p in Tt], [(p[0], p[1]) for p in Tt]); s.face(m, [R(*p, z) for p in B[::-1]])
    def cyl(s, m, x, y, z, r, h, n=12, r2=None, top=None, ax='z', cap=True):
        r2 = r if r2 is None else r2; P, Q = [], []
        for k in range(n):
            a = 2 * math.pi * k / n; ca, sa = math.cos(a), math.sin(a)
            if ax == 'z': P.append((x + r * ca, y + r * sa, z)); Q.append((x + r2 * ca, y + r2 * sa, z + h))
            elif ax == 'x': P.append((x, y + r * ca, z + r * sa)); Q.append((x + h, y + r2 * ca, z + r2 * sa))
            else: P.append((x + r * sa, y, z + r * ca)); Q.append((x + r2 * sa, y + h, z + r2 * ca))
        for k in range(n):
            j = (k + 1) % n; s.face(m, [P[k], P[j], Q[j], Q[k]], [(k / n, 0), ((k + 1) / n, 0), ((k + 1) / n, h), (k / n, h)])
        if cap: s.face(top or m, Q); s.face(m, P[::-1])
    def sph(s, m, x, y, z, r, sz=1, n=10, half=False, sx=1, sy=1):
        rows = n // 2; t0 = 0 if half else -math.pi / 2
        for i in range(rows):
            a, b = t0 + (math.pi / 2 - t0) * i / rows, t0 + (math.pi / 2 - t0) * (i + 1) / rows
            for k in range(n):
                p, q = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
                f = lambda e, g: (x + r * sx * math.cos(e) * math.cos(g), y + r * sy * math.cos(e) * math.sin(g), z + r * sz * math.sin(e))
                s.face(m, [f(a, p), f(a, q), f(b, q), f(b, p)] if i < rows - 1 else [f(a, p), f(a, q), f(b, p)], None)
    def snowcap(s, p, th=.016, step=.03):
        """Çatı yüzüne (ilk kenar saçak) dalgalı kenarlı kalın kar örtüsü."""
        q = [Vector(a) for a in p]; e = q[1] - q[0]; L = e.length; e /= L; nrm = (q[1] - q[0]).cross(q[2] - q[0]).normalized(); 
        if nrm.z < 0: nrm = -nrm
        up = (q[2] - q[0]) - e * (q[2] - q[0]).dot(e); H = up.length; up /= H; k = max(4, int(L / step)); R = s.rng; ph = R.random() * 6; a0 = (q[-1] - q[0]).dot(e) / H; a1 = (q[2] - q[1]).dot(e) / H
        low = []; 
        for i in range(k + 1):
            f = i / k; v = min(H * .5, H * (.10 + .055 * math.sin(f * 9 + ph) + .05 * R.random())); u0, u1 = a0 * v, L + a1 * v; low.append(q[0] + e * (u0 + (u1 - u0) * f) + up * v)
        top = [Vector(a) for a in q[2:]]; O = nrm * th
        s.face('kar', [tuple(a + O) for a in low] + [tuple(a + O * .8) for a in top], [(0, 0)] * (len(low) + len(top)))
        for a, b in zip(low, low[1:]): s.face('kar', [tuple(a - up * .004), tuple(b - up * .004), tuple(b + O), tuple(a + O)], [(0, 0)] * 4)
    def hip(s, m, x, y, z, w, d, h, over=.035, ridge=None, eave='trim', th=.012):
        """Kırma çatı; uzun kenar boyunca mahya."""
        W, D = w / 2 + over, d / 2 + over; rl = abs(W - D) if ridge is None else ridge
        s.box(eave, x, y, z - th, 2 * W, 2 * D, th)
        z0, z1 = z, z + h
        if W >= D: A, B = (x - rl, y, z1), (x + rl, y, z1)
        else: A, B = (x, y - rl, z1), (x, y + rl, z1)
        c = [(x - W, y - D, z0), (x + W, y - D, z0), (x + W, y + D, z0), (x - W, y + D, z0)]
        def F(*p):
            e = Vector(p[1]) - Vector(p[0]); L = e.length; e = e / L; o = Vector(p[0]); nrm = e.cross(Vector(p[2]) - o).normalized(); up = nrm.cross(e)
            s.face(m, list(p), [((Vector(q) - o).dot(e), (Vector(q) - o).dot(up)) for q in p])
            if s.season == 'kis': s.snowcap(p)
        if W >= D: F(c[0], c[1], B, A); F(c[2], c[3], A, B); F(c[1], c[2], B); F(c[3], c[0], A)
        else: F(c[1], c[2], B, A); F(c[3], c[0], A, B); F(c[0], c[1], A); F(c[2], c[3], B)
        def rid(p, q):
            p, q = Vector(p), Vector(q); dirr = (q - p); L = dirr.length; k = max(2, int(L / .035))
            if s.season == 'kis': s.tube('kar', p + Vector((0, 0, .008)), q + Vector((0, 0, .008)), .013); return
            for i in range(k): s.sph(m, *(p.lerp(q, (i + .5) / k)), .012, .7, 6)
        rid(A, B) if rl > .01 else None
        for a, b in ((c[0], A), (c[1], B if W >= D else A), (c[2], B), (c[3], A if W >= D else B)): rid(a, b)
    def tube(s, m, p, q, r, r2=None, n=6):
        d = (q - p); d.normalize(); ax = d.orthogonal().normalized(); bx = d.cross(ax); r2 = r if r2 is None else r2
        c = [(ax * math.cos(2 * math.pi * i / n) + bx * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n): j = (i + 1) % n; s.face(m, [tuple(p + c[i] * r), tuple(p + c[j] * r), tuple(q + c[j] * r2), tuple(q + c[i] * r2)])
    def gable(s, m, wall, x, y, z, w, d, h, over=.03, axis='x'):
        """axis: mahya yönü"""
        W, D = w / 2, d / 2; o = over
        if axis == 'x':
            s.face(wall, [(x + W, y - D, z), (x + W, y + D, z), (x + W, y, z + h)]); s.face(wall, [(x - W, y + D, z), (x - W, y - D, z), (x - W, y, z + h)])
            L = math.hypot(D + o, h); k = h / D * o
            for sg in (1, -1):
                p = [(x + W + o, y + sg * (D + o), z - k), (x - W - o, y + sg * (D + o), z - k), (x - W - o, y, z + h), (x + W + o, y, z + h)]
                if sg < 0: p = [p[1], p[0], p[3], p[2]]
                s.face(m, [(a, b, c + .008) for a, b, c in p], [(0, 0), (w, 0), (w, L), (0, L)]); s.face('trim', [(a, b, c - .008) for a, b, c in p][::-1]); s.season == 'kis' and s.snowcap([(a, b, c + .010) for a, b, c in p])
        else:
            s.face(wall, [(x + W, y + D, z), (x - W, y + D, z), (x, y + D, z + h)]); s.face(wall, [(x - W, y - D, z), (x + W, y - D, z), (x, y - D, z + h)])
            L = math.hypot(W + o, h); k = h / W * o
            for sg in (1, -1):
                p = [(x + sg * (W + o), y - D - o, z - k), (x + sg * (W + o), y + D + o, z - k), (x, y + D + o, z + h), (x, y - D - o, z + h)]
                if sg < 0: p = [p[1], p[0], p[3], p[2]]
                s.face(m, [(a, b, c + .008) for a, b, c in p], [(0, 0), (d, 0), (d, L), (0, L)]); s.face('trim', [(a, b, c - .008) for a, b, c in p][::-1]); s.season == 'kis' and s.snowcap([(a, b, c + .010) for a, b, c in p])
        if s.season == 'kis': s.tube('kar', Vector((x - W - o * (axis == 'x'), y, z + h + .012)) if axis == 'x' else Vector((x, y - D - o, z + h + .012)), Vector((x + W + o, y, z + h + .012)) if axis == 'x' else Vector((x, y + D + o, z + h + .012)), .017)
    # --- cephe
    def gl(s): return 'glass_on' if s.rng.random() < s.lit else 'glass'
    def win(s, side, fx, u, z, w=.05, h=.07, frame='trim', sill=True, g=None, shutter=None):
        """side 'x' (sol yüz) / 'y' (sağ yüz); fx: yüzeyin konumu; u: yüz boyunca merkez"""
        t = .006
        def b(m, uu, zz, ww, hh, dd):
            if side == 'x': s.box(m, fx + dd / 2, uu, zz, dd, ww, hh)
            else: s.box(m, uu, fx + dd / 2, zz, ww, dd, hh)
        b(frame, u, z, w + .014, h + .014, t); b(g or s.gl(), u, z + .007, w, h, t + .002)
        b(frame, u, z + .007, .005, h, t + .005)
        if sill: b('trim', u, z - .006, w + .026, .008, .014)
        if shutter:
            for sg in (-1, 1): b(shutter, u + sg * (w / 2 + .018), z + .004, .02, h + .004, .009)
    def door(s, side, fx, u, z, w=.06, h=.1, m='wood', canopy=None):
        def b(mm, uu, zz, ww, hh, dd):
            if side == 'x': s.box(mm, fx + dd / 2, uu, zz, dd, ww, hh)
            else: s.box(mm, uu, fx + dd / 2, zz, ww, dd, hh)
        b('trim', u, z, w + .018, h + .01, .006); b(m, u, z, w, h, .01); b('conc_d', u, 0, w + .03, max(z, .012), .04)
        if canopy: b(canopy, u, z + h + .012, w + .05, .01, .06)
    def balcony(s, side, fx, u, z, w, dep=.06, band='wall_white', rail=None, h=.045):
        def b(mm, uu, zz, ww, hh, d0, dd):
            if side == 'x': s.box(mm, fx + d0 + dd / 2, uu, zz, dd, ww, hh)
            else: s.box(mm, uu, fx + d0 + dd / 2, zz, ww, dd, hh)
        b('concrete', u, z - .012, w, .012, 0, dep); b(band, u, z, w, h, dep - .008, .008)
        for sg in (-1, 1): b(band, u + sg * (w / 2 - .004), z, .008, h, 0, dep)
        b('trim', u, z + h, w + .004, .006, dep - .012, .014)
    # --- çatı üstü / bahçe
    def solar(s, x, y, z, r=0):
        T = s.T; s.T = T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
        s.face('solar', [(.045, -.035, .008), (.045, .035, .008), (-.01, .035, .05), (-.01, -.035, .05)]); s.cyl('metal', -.02, -.042, .062, .014, .084, 10, ax='y'); s.box('steel', -.02, -.03, 0, .006, .006, .05); s.box('steel', -.02, .03, 0, .006, .006, .05); s.T = T
    def dish(s, x, y, z, r=.022):
        s.box('steel', x, y, z, .005, .005, .03); s.cyl('white', x, y, z + .03, r * .4, .008, 10, r2=r, ax='x')
    def chimney(s, x, y, z, h=.09, m='wall_white'): s.box(m, x, y, z, .034, .034, h); s.box('roof', x, y, z + h, .046, .046, .01); s.box('dark', x, y, z + h + .01, .018, .018, .012)
    def ac(s, side, fx, u, z):
        if side == 'x': s.box('trim', fx + .009, u, z, .018, .034, .024); s.cyl('conc_d', fx + .018, u, z + .012, .009, .002, 10, ax='x')
        else: s.box('trim', u, fx + .009, z, .034, .018, .024); s.cyl('conc_d', u, fx + .018, z + .012, .009, .002, 10, ax='y')
    def fence(s, m, pts, h=.045, step=.03):
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b); k = max(1, int(L / step))
            for i in range(k + 1): t = i / k; s.box(m, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0, .007, .007, h)
            r = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            for zz in (h * .4, h * .8): s.box(m, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zz, L, .005, .006, r)
    def wall(s, m, pts, h=.05, t=.022, cap='trim'):
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b); r = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            s.box(m, cx, cy, 0, L + t, t, h, r)
            if cap: s.box(cap, cx, cy, h + 0, L + t + .008, t + .008, .008, r)
    def leafblob(s, m, x, y, z, r, n=900, size=.013, sz=1., core=True, shell=.55, up=.35):
        """Yaprak bulutu: rastgele yönlü küçük yapraklar."""
        d = s.nr.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; rad = (r if r < .035 else r * (1 + .13 * np.sin(d @ s.nr.normal(size=3) * 3.4 + s.nr.random() * 6) + .09 * np.sin(d @ s.nr.normal(size=3) * 6 + s.nr.random() * 6))[:, ]) * (shell + (1 - shell) * s.nr.random(n) ** .5)
        c = d * rad[:, None]; c[:, 2] *= sz; nrm = d + s.nr.normal(size=(n, 3)) * .55; nrm[:, 2] += up; nrm /= np.linalg.norm(nrm, axis=1)[:, None]
        t = np.cross(nrm, s.nr.normal(size=(n, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(nrm, t)
        sc = size * (.6 + .8 * s.nr.random(n))[:, None]; c += np.array([x, y, z])
        q = np.stack([c - t * sc, c - b * sc * .55, c + t * sc, c + b * sc * .55], 1)
        ton = np.clip(.35 + .4 * (c[:, 2] - z) / (r * sz) + .55 * (s.nr.random(n) - .3), 0, 1)
        TT = np.array(s.T); q = q @ TT[:3, :3].T + TT[:3, 3]
        s.leaves.setdefault((m, s.ground), []).append((q, ton))
        if core: s.sph('core_' + m, x, y, z, r * shell * 1.02, sz, 8)
    def bush(s, x, y, r=.035, m='leaf', n=260, z=None): s.leafblob(m, x, y, (r * .7 if z is None else z), r, n, .010, .85)
    def hedge(s, a, b, h=.045, t=.035, m='leaf_cyp'):
        L = math.dist(a, b); k = max(2, int(L / .03))
        for i in range(k): f = (i + .5) / k; s.leafblob(m, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, h * .55, t * .62, 110, .009, h / t * .8)
    def flowers(s, x, y, w, d, n=60, cols=('fl_r', 'fl_y', 'fl_p', 'fl_w')):
        if s.season == 'kis': return
        if s.season == 'sonbahar': cols = ('leaf_au2', 'fl_y', 'leaf_olive', 'leaf_au3'); n = n // 2
        for i in range(n): s.leafblob(s.rng.choice(cols), x + (s.rng.random() - .5) * w, y + (s.rng.random() - .5) * d, .014 + .008 * s.rng.random(), .006, 7, .007, core=False)
        for i in range(n // 3): s.leafblob('leaf', x + (s.rng.random() - .5) * w, y + (s.rng.random() - .5) * d, .006, .01, 12, .007, core=False)
    def trunk(s, x, y, h, r, lean=0, limed=False):
        px, py, k = x, y, 5
        for i in range(k):
            z0, z1 = h * i / k, h * (i + 1) / k; a = 1 - .45 * i / k; m = 'lime' if limed and z1 <= h * .55 else 'bark'
            s.cyl(m, px, py, z0, r * a, z1 - z0 + .002, 8, r * (1 - .45 * (i + 1) / k)); px += lean * .5 / k
    def tree(s, x, y, h=.42, kind='oak', leaf=None, limed=False, dens=1.):
        R = s.rng; se = s.season
        if kind in ('oak', 'fruit', 'poplar'):
            if se == 'kis': st = s.rng.getstate(); s.baretree(x, y, h * (1.05 if kind != 'poplar' else 1.1), limed, slim=kind == 'poplar'); s.rng.setstate(st); return
            if se == 'ilkbahar': leaf = {'fruit': 'leaf_bl' if int(abs(x * 100)) % 2 else 'leaf_blw', 'oak': 'leaf_sp', 'poplar': 'leaf_sp'}[kind]
            if se == 'sonbahar': leaf = {'fruit': 'leaf_au3', 'oak': 'leaf_au1', 'poplar': 'leaf_au2'}[kind] if int(abs(x * 100 + y * 37)) % 3 else 'leaf_au2'

        if kind == 'cypress':
            lf = leaf or 'leaf_cyp'; s.trunk(x, y, h * .15, .012)
            for i in range(9): f = i / 8; rr = h * .13 * math.sin(math.pi * (.16 + .84 * (1 - f) ** .8)) + .006; s.leafblob(lf, x, y, h * (.13 + .84 * f), rr, int(330 * dens * (1.1 - f)), .010, 1.5, up=.7)
        elif kind == 'poplar':
            lf = leaf or 'leaf'; s.trunk(x, y, h * .4, .013, limed=limed)
            for i in range(9): f = i / 8; rr = h * .125 * (math.sin(math.pi * (.2 + .72 * f)) + .15); s.leafblob(lf, x + R.uniform(-.012, .012), y + R.uniform(-.012, .012), h * (.24 + .72 * f), rr, int(300 * dens), .0115, 1.25, up=.6)
        elif kind == 'pine':
            lf = leaf or 'leaf_pine'; s.trunk(x, y, h * .5, .017)
            for i in range(8):
                f = i / 7; rr = h * .30 * (1 - f) ** .85 + .012; zz = h * (.2 + .74 * f); k = 7 if i < 5 else 4
                for j in range(k): a = 2 * math.pi * (j / k) + i * .7; s.leafblob(lf, x + math.cos(a) * rr * .55, y + math.sin(a) * rr * .55, zz + R.uniform(-.008, .008) - rr * .12, max(rr * .55, h * .030), int(120 * dens), .0115, .5 if i < 5 else 1.3, up=.6, core=i < 6)
        else:
            # Gövde çatallanır, her dalın ucunda ayrı büyüklükte yaprak kümesi; arada gökyüzü görünür
            if kind == 'fruit' and se == 'ilkbahar': s.baretree(x, y, h * .98, limed, bloom=leaf); return
            lf = leaf or 'leaf_oak'; big = kind == 'oak'; fork = Vector((x + R.uniform(-.03, .03) * h, y + R.uniform(-.03, .03) * h, h * R.uniform(.27, .33))); r0 = h * (.043 if big else .036)
            base = Vector((x, y, 0)); mid = base.lerp(fork, .5) + Vector((R.uniform(-.012, .012), R.uniform(-.012, .012), 0)) * h * 2; bm = 'lime' if limed else 'bark'
            s.tube(bm, base - Vector((0, 0, .004)), base + Vector((0, 0, h * .03)), r0 * 1.45, r0, 8); s.tube(bm, base + Vector((0, 0, h * .03)), mid, r0, r0 * .84, 8); s.tube('bark', mid, fork, r0 * .84, r0 * .74, 8)
            k = 6 if big else 5; tw = R.uniform(0, 6.28); lobes = [(R.uniform(-.05, .05), R.uniform(-.05, .05), R.uniform(.76, .82), R.uniform(.17, .20))]
            for q in range(k): a = tw + 2 * math.pi * q / k + R.uniform(-.28, .28); d = R.uniform(.19, .29) * (1 if big else .82); lobes.append((math.cos(a) * d, math.sin(a) * d, R.uniform(.50, .70), R.uniform(.125, .185) * (1 if big else .9)))
            if big: a = tw + 1; lobes += [(math.cos(a) * .12, math.sin(a) * .12, .62, .18), (-math.cos(a) * .14, -math.sin(a) * .14, .60, .17)]
            for lx, ly, lz, lr in lobes:
                c = Vector((x + lx * h, y + ly * h, lz * h)); s.tube('bark', fork, c, r0 * .42, r0 * .16, 6); rr = lr * h
                s.leafblob(lf, c.x, c.y, c.z, rr, int(900 * dens * (rr / .06) ** 1.6), .0092, .80, shell=.5)
                for q in range(4): a = R.uniform(0, 6.28); e = rr * R.uniform(.62, .92); s.leafblob(lf, c.x + math.cos(a) * e, c.y + math.sin(a) * e, c.z + rr * R.uniform(-.25, .45), rr * R.uniform(.34, .52), int(210 * dens), .0088, .85, core=False, shell=.2)
    def baretree(s, x, y, h=.42, limed=False, slim=False, bloom=None):
        """Kışın yapraksız ağaç; bloom verilirse dalları çiçekle dolar"""
        R_ = s.rng.uniform
        def br(p, d, L, r, lv):
            q = p + d * L; k = 5; ax = d.orthogonal().normalized(); bx = d.cross(ax)
            P = [p + (ax * math.cos(2 * math.pi * i / k) + bx * math.sin(2 * math.pi * i / k)) * r for i in range(k)]; Q = [q + (ax * math.cos(2 * math.pi * i / k) + bx * math.sin(2 * math.pi * i / k)) * r * .66 for i in range(k)]
            for i in range(k): j = (i + 1) % k; s.face('lime' if limed and lv == 0 else 'barkw', [tuple(P[i]), tuple(P[j]), tuple(Q[j]), tuple(Q[i])])
            if bloom and lv >= 2: s.leafblob(bloom, *(p.lerp(q, .55)), h * R_(.072, .105) * (1.1 if lv >= 4 else .85), 62 if lv >= 4 else 40, .0074, .8, core=False, shell=.15)
            if bloom and lv >= 4 and s.rng.random() < .16: s.leafblob('leaf_sp', *q, h * .03, 8, .008, .8, core=False, shell=.2)
            if lv >= (4 if bloom else 5): return
            for i in range(3 if lv in (0, 1, 2) else 2):
                a = 2 * math.pi * (i / 3 + s.rng.random() * .25); sp = s.rng.uniform(.45, .85) * (.42 if slim else 1); nd = (d + (ax * math.cos(a) + bx * math.sin(a)) * sp + Vector((0, 0, .18))).normalized(); br(q, nd, L * s.rng.uniform(.62, .8), r * .62, lv + 1)
        br(Vector((x, y, 0)), Vector((0, 0, 1)), h * .34, h * .036, 0)
    def lamp(s, x, y, h=.2, r=0, arm=.05):
        s.cyl('dark', x, y, 0, .006, h, 6, .004); a = math.radians(r); s.box('dark', x + math.cos(a) * arm / 2, y + math.sin(a) * arm / 2, h - .004, arm, .005, .005, r); s.box('lamp', x + math.cos(a) * arm, y + math.sin(a) * arm, h - .012, .022, .012, .008, r)
    def flag(s, x, y, h=.5, w=.13):
        s.cyl('metal', x, y, 0, .006, h, 8, .004); s.sph('yellow', x, y, h, .009); s.flags = getattr(s, 'flags', []) + [(x, y, h - .012, w)]; return
        k = 8; hh = w * .62; f = lambda i: (x + .006 + w * i / k * .72, y + .006 - w * i / k * .72 * -.0 + .02 * math.sin(i * 1.0) , h - .012 - .010 * i / k)
        P = [f(i) for i in range(k + 1)]
        # ekrana dönük dalgalanan bayrak (−X+Y yönünde)
        P = [(x - w * i / k * .7071 + .012 * math.sin(i * .95), y + w * i / k * .7071 + .012 * math.sin(i * .95), h - .012 - .008 * i / k) for i in range(k + 1)]
        for i in range(k): a, b = P[i], P[i + 1]; s.face('flag', [(a[0], a[1], a[2] - hh), (b[0], b[1], b[2] - hh), b, a]); 
        def pt(u, v, o=.004): i = min(k - 1, int(u * k)); t = u * k - i; a, b = P[i], P[i + 1]; return (a[0] + (b[0] - a[0]) * t + o, a[1] + (b[1] - a[1]) * t + o, a[2] + (b[2] - a[2]) * t - hh * v)
        asp = w / hh; N = 22; out = []; cx, R1, R2, c2 = .36, .25, .2, .425
        for i in range(N): a = 2 * math.pi * i / N; a2 = 2 * math.pi * (i + 1) / N; s.face('white', [pt(cx + R1 * math.cos(a) / asp, .5 + R1 * math.sin(a)), pt(cx + R1 * math.cos(a2) / asp, .5 + R1 * math.sin(a2)), pt(cx, .5)][::-1])
        for i in range(N): a = 2 * math.pi * i / N; a2 = 2 * math.pi * (i + 1) / N; s.face('flag', [pt(c2 + R2 * math.cos(a) / asp, .5 + R2 * math.sin(a), .006), pt(c2 + R2 * math.cos(a2) / asp, .5 + R2 * math.sin(a2), .006), pt(c2, .5, .006)][::-1])
        sx = .60
        for i in range(5):
            a = math.pi + 2 * math.pi * i / 5; b1, b2 = a + math.pi / 5, a - math.pi / 5; r1, r2 = .125, .05
            s.face('white', [pt(sx + r1 * math.cos(a) / asp, .5 + r1 * math.sin(a), .008), pt(sx + r2 * math.cos(b1) / asp, .5 + r2 * math.sin(b1), .008), pt(sx, .5, .008), pt(sx + r2 * math.cos(b2) / asp, .5 + r2 * math.sin(b2), .008)])
    def car(s, x, y, r=0, m='red', kind='sedan'):
        T = s.T; s.T = T @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(r), 4, 'Z'); vehicle(s, kind, m); s.T = T
    def person(s, x, y, top='red', pants='blue', r=0, h=.075, step=0):
        T = s.T; s.T = T @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(r), 4, 'Z') @ Matrix.Scale(h / .075, 4)
        a = .012 * math.sin(step); s.box(pants, a, .005, 0, .009, .008, .034); s.box(pants, -a, -.005, 0, .009, .008, .034); s.box(top, 0, 0, .031, .014, .024, .026); s.box(top, -a * .8, .0145, .034, .008, .006, .022); s.box(top, a * .8, -.0145, .034, .008, .006, .022)
        s.sph('skin', 0, 0, .066, .0095, 1.05, 8); s.sph('hair', -.002, 0, .069, .0098, .95, 8, half=True); s.T = T
    # --- sahneye aktar
    def flush(s, coll):
        out = []
        for (m, gr), (v, f, u) in s.g.items():
            me = bpy.data.meshes.new(m); me.from_pydata([tuple(p) for p in v], [], f); uvl = me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv', [c for p in u for c in p])
            me.materials.append(getm(m)); o = bpy.data.objects.new(m, me); o['ground'] = gr; coll.objects.link(o); out.append(o)
        for (m, gr), L in s.leaves.items():
            q = np.concatenate([a for a, _ in L]).reshape(-1, 3); ton = np.concatenate([b for _, b in L]); nq = len(ton)
            me = bpy.data.meshes.new('L' + m); me.vertices.add(nq * 4); me.vertices.foreach_set('co', q.astype(np.float32).ravel()); me.loops.add(nq * 4); me.loops.foreach_set('vertex_index', np.arange(nq * 4, dtype=np.int32)); me.polygons.add(nq); me.polygons.foreach_set('loop_start', np.arange(0, nq * 4, 4, dtype=np.int32)); me.update(calc_edges=True)
            at = me.attributes.new('ton', 'FLOAT', 'FACE'); at.data.foreach_set('value', ton.astype(np.float32)); me.uv_layers.new(name='UVMap')
            me.materials.append(getm(m)); o = bpy.data.objects.new('L' + m, me); o['ground'] = gr; coll.objects.link(o); out.append(o)
        return out

def getm(m):
    if m.startswith('core_'):
        base = M(m[5:]); c = srgb({'leaf_bl': '#d793a6', 'leaf_blw': '#cbbcae'}.get(m[5:], '#2c4a1e')) if 'au' not in m else srgb('#8a4a1c')
        return MATS.get(m) or mat(m, '#24401c' if 'au' not in m and 'bl' not in m else ('#8a4a1c' if 'au' in m else '#c9a0a4'), snow=.9)
    if m == 'barkw': return mat('barkw', '#6f5c4b', color2='#4e3f33', var=1, scale=30, snow=.8)
    if m == 'hair': return mat('hair', '#3a2a20', snow=0)
    return M(m)

def vehicle(s, kind, m):
    """+X ileri. Uzunluk ~0.19"""
    def wheels(xs, w, r=.017):
        for x in xs:
            for y in (-w / 2, w / 2 - .012): s.cyl('tire', x, y, r, r, .012, 12, ax='y'); s.cyl('metal', x, y + (.0115 if y > 0 else -.001), r, r * .55, .0015, 10, ax='y')
    def lights(x, w, z=.034): 
        for sg in (-1, 1): s.box('lampcar', x, sg * (w / 2 - .014), z, .004, .016, .009); s.box('neon_r', -x, sg * (w / 2 - .014), z, .004, .016, .009)
    def cab(pts, w, body, glass='glass_v', inset=.007):
        """Yan profili (x,z) verilen kabin; camlı yüzler"""
        W = w / 2; n = len(pts)
        for sg in (1, -1): p = [(a, sg * (W - (inset if b > pts[0][1] + .001 else 0)), b) for a, b in pts]; s.face(glass, p if sg < 0 else p[::-1])
        for i in range(n - 1):
            a, b = pts[i], pts[i + 1]; ia = 0 if a[1] <= pts[0][1] + .001 else inset; ib = 0 if b[1] <= pts[0][1] + .001 else inset; roof = abs(a[1] - b[1]) < .004
            s.face(body if roof else glass, [(a[0], -W + ia, a[1]), (a[0], W - ia, a[1]), (b[0], W - ib, b[1]), (b[0], -W + ib, b[1])][::-1])
        # direkler
        for a, b in zip(pts, pts[1:]):
            for sg in (1, -1): s.box(body, (a[0] + b[0]) / 2, sg * (W - inset * .6), min(a[1], b[1]) if abs(a[1] - b[1]) < .004 else (a[1] + b[1]) / 2, max(.006, abs(a[0] - b[0]) if abs(a[1] - b[1]) < .004 else .007), .003, .004)
        mid = (pts[1][0] + pts[2][0]) / 2
        for sg in (1, -1): s.box(body, mid, sg * (W - inset * .45), pts[0][1], .007, .004, pts[1][1] - pts[0][1])
    if kind in ('sedan', 'taxi', 'hatch'):
        L = .185 if kind != 'hatch' else .16; w = .082; s.box(m, 0, 0, .014, L, w, .030, taper=.003); s.box(m, .0, 0, .040, L * .97, w * .95, .008, taper=.006); s.box('dark', L / 2, 0, .016, .004, w * .8, .010); s.box('dark', -L / 2, 0, .016, .004, w * .8, .010)
        cab([(.045, .047), (.018, .076), (-.045, .076), (-.075 if kind != 'hatch' else -.072, .047)], w * .92, m); wheels((.055, -.055), w + .002); lights(L / 2, w)
        if kind == 'taxi':
            s.box('neon_w', -.012, 0, .076, .014, .034, .011); 
            for i in range(9): s.box('dark' if i % 2 else 'white', -.055 + i * .0135, w / 2 - .001, .034, .0135, .003, .006); s.box('dark' if i % 2 else 'white', -.055 + i * .0135, -w / 2 + .001, .034, .0135, .003, .006)
    elif kind == 'dolmus':
        L, w = .23, .09; s.box(m, 0, 0, .016, L, w, .046, taper=.002); cab([(.112, .062), (.09, .104), (-.108, .104), (-.113, .062)], w * .97, m, inset=.005); s.box(m, -.01, 0, .104, .19, w * .86, .006, taper=.004)
        s.box('white', 0, w / 2, .036, L * .96, .002, .010); s.box('white', 0, -w / 2, .036, L * .96, .002, .010); s.box('neon_w', .1, 0, .108, .012, .05, .012); wheels((.07, -.07), w + .002, .019); lights(L / 2, w, .036)
        for i in (-.06, -.02, .055): 
            for sg in (1, -1): s.box(m, i, sg * (w * .485 - .001), .062, .006, .004, .042)
    elif kind == 'bus':
        L, w = .36, .098; s.box(m, 0, 0, .018, L, w, .045, taper=.002); s.box('white', 0, 0, .062, L * .995, w * .985, .006); cab([(.178, .066), (.172, .118), (-.176, .118), (-.178, .066)], w * .98, 'white', inset=.003); s.box('white', 0, 0, .117, L * .97, w * .93, .008, taper=.004); s.box('concrete', -.06, 0, .125, .09, .06, .010); s.box('neon_y', .177, 0, .104, .004, .06, .011); wheels((.115, -.11), w + .002, .021); lights(L / 2, w, .03)
        for i in range(-4, 5):
            for sg in (1, -1): s.box('white' if i % 3 else m, i * .036, sg * (w * .49), .066, .005, .003, .05)
    elif kind == 'truck':   # temizlik kamyonu
        w = .094; s.box('white', .095, 0, .02, .07, w, .05, taper=.002); cab([(.129, .07), (.122, .104), (.066, .104), (.064, .07)], w * .96, 'white', inset=.004); s.box(m, -.045, 0, .026, .2, w * 1.02, .088, taper=.006); s.box('conc_d', -.15, 0, .03, .03, w * .9, .07, taper=.008); s.box('neon_o', .095, 0, .106, .014, .05, .008); s.box('white', -.045, w * .51, .06, .1, .002, .02); s.box('white', -.045, -w * .51, .06, .1, .002, .02); wheels((.095, -.05, -.095), w + .004, .021); lights(.13, w)
    elif kind == 'pickup':
        w = .084; s.box(m, 0, 0, .016, .2, w, .032, taper=.002); cab([(.055, .048), (.034, .08), (-.012, .08), (-.016, .048)], w * .93, m); 
        for sg in (1, -1): s.box(m, -.058, sg * (w / 2 - .003), .048, .08, .005, .012)
        s.box(m, -.098, 0, .048, .005, w, .012)
        for i in range(7): s.sph(s.rng.choice(['fruit_o', 'fruit_r', 'fruit_g']), -.085 + (i % 4) * .017, -.022 + (i // 4) * .04 + s.rng.random() * .01, .055, .013, 1, 8)
        wheels((.06, -.058), w + .002, .019); lights(.1, w)
    elif kind == 'tractor':
        s.box(m, .035, 0, .04, .085, .034, .03, taper=.003); s.box('dark', -.03, 0, .035, .06, .036, .02); s.cyl('dark', .05, .01, .07, .004, .035, 6)
        for y in (-.045, .028): s.cyl('tire', -.035, y, .034, .034, .018, 14, ax='y'); s.cyl('yellow', -.035, y - .001, .034, .017, .02, 10, ax='y')
        for y in (-.032, .02): s.cyl('tire', .06, y, .018, .018, .012, 12, ax='y'); s.cyl('yellow', .06, y - .001, .018, .009, .014, 10, ax='y')
        s.box(m, -.035, .037, .068, .05, .022, .005); s.box(m, -.035, -.037, .068, .05, .022, .005)
        for a in ((-.06, -.03), (-.06, .03), (-.005, -.03), (-.005, .03)): s.box('dark', *a, .05, .004, .004, .06)
        s.box(m, -.033, 0, .11, .072, .076, .006); s.person(-.03, 0, 'blue', 'dark', 0, .06)
    elif kind == 'ambulance':
        w = .092; s.box('white', 0, 0, .016, .22, w, .05, taper=.002); cab([(.108, .066), (.08, .1), (.045, .1), (.043, .066)], w * .96, 'white', inset=.004); s.box('white', -.035, 0, .064, .15, w * .98, .05, taper=.003); s.box('red', -.02, w / 2 + .0005, .04, .2, .002, .012); s.box('red', -.02, -w / 2 - .0005, .04, .2, .002, .012); s.box('neon_b', .05, .018, .102, .014, .026, .01); s.box('neon_r', .05, -.018, .102, .014, .026, .01)
        for sg in (1, -1): s.box('blue', -.05, sg * (w / 2 + .0005), .070, .026, .002, .022)
        wheels((.07, -.065), w + .002, .019); lights(.11, w)

_getm0 = getm
def getm(m):
    if m == 'lampcar': return mat('lampcar', '#fff8e0', emit='#fff1c8', estr=14, snow=0)
    if m == 'glass_v': return mat('glass_v', '#2a3b48', color2='#1d2b36', rough=.08, spec=1., snow=.3)
    if m == 'neon_y': return mat('neon_y', '#ffb52e', emit='#ffab2e', estr=6, snow=0)
    if m == 'neon_o': return mat('neon_o', '#ff8f1f', emit='#ff8a1f', estr=8, snow=0)
    if m.startswith('car_'): return mat(m, '#' + m[4:], rough=.28, spec=.8, var=.05, snow=.8)
    return _getm0(m)

# ---------------------------------------------------------------- HDR gökyüzü (hem pişirmede ışık kaynağı, hem oyunda yansıma)
def gokyuzu(guc):
    wd = bpy.data.worlds.new('w'); wd['guc'] = guc; wd.use_nodes = True; nt = wd.node_tree; n, l = nt.nodes, nt.links; bg = n['Background']; bg.inputs[1].default_value = guc
    sky = n.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; sky.sun_elevation = math.radians(50); sky.sun_rotation = math.radians(117.5); sky.altitude = 300; sky.aerosol_density = 1.1; sky.ozone_density = 1.2
    def m(op, *a):
        q = n.new('ShaderNodeMath'); q.operation = op
        for k, x in enumerate(a):
            if isinstance(x, (int, float)): q.inputs[k].default_value = x
            else: l.new(x, q.inputs[k])
        return q.outputs[0]
    def mix(f, a, b):
        q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'
        for k, x in ((0, f), (6, a), (7, b)):
            if isinstance(x, (int, float, tuple)): q.inputs[k].default_value = x
            else: l.new(x, q.inputs[k])
        return q.outputs[2]
    sc_ = n.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; l.new(sky.outputs[0], sc_.inputs[0]); sc_.inputs[3].default_value = SKYK
    tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sp.inputs[0]); z = m('MAXIMUM', sp.outputs[2], .03)
    cv = n.new('ShaderNodeCombineXYZ'); l.new(m('DIVIDE', sp.outputs[0], m('ADD', z, .12)), cv.inputs[0]); l.new(m('DIVIDE', sp.outputs[1], m('ADD', z, .12)), cv.inputs[1])   # bulutlar düz bir tabakada
    no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .85; no.inputs['Detail'].default_value = 7; no.inputs['Roughness'].default_value = .58; l.new(cv.outputs[0], no.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .50; mr.inputs[2].default_value = .68; l.new(no.outputs[0], mr.inputs[0]); cov = m('MULTIPLY', mr.outputs[0], m('MINIMUM', m('MULTIPLY', z, 5.), .92))
    c = mix(cov, sc_.outputs[0], (1.55, 1.50, 1.44, 1)); up = n.new('ShaderNodeMapRange'); up.inputs[1].default_value = -.02; up.inputs[2].default_value = .015; l.new(sp.outputs[2], up.inputs[0])
    l.new(mix(up.outputs[0], (.36, .36, .27, 1), c), bg.inputs[0]); return wd   # ufkun altı: çimenden seken ışık
SKYK = .135
HR = .62     # parlak yerler için pay: resim bu katsayıyla yazılır, oyun geri açar
CR, CU, CF = Vector((-.70711, .70711, 0)), Vector((-.35355, -.35355, .86603)), Vector((.61237, .61237, .5))
def srgb8(x):
    x = np.clip(x, 0, 1); return (np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - .055) * 255 + .5).astype(np.uint8)
def cek(path, yuz=None):
    """Sahneyi HDR olarak çizer; renk PNG'si ve istenirse yüzey verisi (kamera uzayında yön + parlaklık) yazar."""
    import OpenEXR, os
    from PIL import Image
    sc = bpy.context.scene; im = sc.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'NONE' if 'NONE' in [e.identifier for e in im.bl_rna.properties['exr_codec'].enum_items] else 'ZIPS'
    t = f'/tmp/_exr{os.getpid()}.exr'; sc.render.filepath = t; bpy.ops.render.render(write_still=True)
    with OpenEXR.File(t, separate_channels=True) as f: C = {k: v.pixels.astype(np.float32) for q in f.parts for k, v in q.channels.items() if 'Noisy' not in k}
    g = lambda s_, ch: next(v for k, v in C.items() if s_ in k and k.endswith('.' + ch))
    A = np.clip(g('Combined', 'A'), 0, 1); a = np.maximum(A, 1e-4)[..., None]; rgb = np.stack([g('Combined', c) for c in 'RGB'], -1) / a
    Image.fromarray(np.dstack([srgb8(rgb * HR), (A * 255 + .5).astype(np.uint8)]), 'RGBA').save(path, compress_level=2)
    if yuz:
        N = np.stack([g('Normal', c) for c in 'XYZ'], -1); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-4)[..., None]; Y = [g('yuz', c) / a[..., 0] for c in 'RG']
        o = np.stack([N @ np.array(CR), N @ np.array(CU)], -1) * .5 + .5; b = np.clip(np.where(Y[1] > .2, .5 + .5 * Y[1] * np.clip(Y[0], 0, 1), .5 * np.clip(Y[0], 0, 1)), 0, 1)
        Image.fromarray(np.dstack([(np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), (b * 255 + .5).astype(np.uint8), (A * 255 + .5).astype(np.uint8)]), 'RGBA').save(yuz, compress_level=2)
def temas_mat():
    m = bpy.data.materials.new('temas'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .30; ao.samples = 16; em = n.new('ShaderNodeEmission'); l.new(ao.outputs['AO'], em.inputs[0]); l.new(em.outputs[0], n['Material Output'].inputs[0]); return m
# ---------------------------------------------------------------- sahne / ışık / kamera
def scene(samples=32, scale=1.0, w=384, h=704, cy=.0):
    """w,h: tam çözünürlük pikseli. Arsa merkezi, karenin alttan 'anc' pikselindedir."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 4; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    sc.render.film_transparent = True; sc.render.use_persistent_data = True; sc.render.threads_mode = 'AUTO'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.compression = 15; c.pixel_filter_type = 'BLACKMAN_HARRIS'; c.filter_width = 1.35
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 100
    d = Vector((math.cos(ELEV) * .7071, math.cos(ELEV) * .7071, math.sin(ELEV))); cam.location = d * 20; cam.rotation_euler = (math.pi / 2 - ELEV, 0, math.radians(135))
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.angle = math.radians(1.6); sun.data.energy = 4.25; sun.data.color = (1, .93, .82)
    tr = Vector((-1.0, .52, 0)).normalized() * math.cos(math.radians(50)); tr.z = -math.sin(math.radians(50)); sun.rotation_euler = tr.to_track_quat('-Z', 'Y').to_euler()
    sc.world = gokyuzu(.80); vl = sc.view_layers[0]; vl.use_pass_normal = True; a = vl.aovs.add(); a.name = 'yuz'; a.type = 'COLOR'
    frame(w, h, scale); return sc

def frame(w, h, scale=1., anc=96):
    """Arsa merkezi karede (w/2, h-anc) pikseline düşer (tam çözünürlük)."""
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = int(round(100 * scale))
    cam = sc.camera; ppu = TILE_PX / math.sqrt(2); cam.data.ortho_scale = max(w, h) / ppu
    up = (h / 2 - anc) / ppu; f = Vector((math.sin(ELEV) * -.7071, math.sin(ELEV) * -.7071, math.cos(ELEV)))
    d = Vector((math.cos(ELEV) * .7071, math.cos(ELEV) * .7071, math.sin(ELEV))); cam.location = d * 20 + f * up

def set_day(on=True):
    sc = bpy.context.scene; bpy.data.objects['sun'].hide_render = not on; sc.world.node_tree.nodes['Background'].inputs[1].default_value = sc.world['guc'] if on else 0
