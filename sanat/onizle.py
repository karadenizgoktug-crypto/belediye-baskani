# Hızlı önizleme: python onizle.py cikti.png olcek ornek ad:v:lv ...
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, models, bpy, time
from PIL import Image
out, scale, smp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); mode = os.environ.get('MOD', 'gun'); ims = []
for a in sys.argv[4:]:
    n, v, lv = a.split(':'); t = time.time(); kit.reset(); f = models.BUILD[n][0]; k = kit.Kit(hash_ := sum(map(ord, a))); f(k, int(v), int(lv)); H = int(os.environ.get('BOY', 420)); kit.scene(smp, scale, 384, H); k.flush(bpy.context.scene.collection)
    # çevre zemin
    g = kit.Kit(); g.box('grass', 0, 0, -.03, 6, 6, .03); g.flush(bpy.context.scene.collection)
    if mode == 'kar': kit.set_snow(1)
    if mode == 'gece': kit.set_day(False); kit.set_night(True)
    bpy.context.scene.render.filepath = '/tmp/w/_p.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open('/tmp/w/_p.png').convert('RGBA').copy()); print(a, round(time.time() - t, 1), 's', file=sys.stderr)
c = int(os.environ.get('SUT', 4)); w, h = ims[0].size; R = Image.new('RGB', (w * min(c, len(ims)), h * -(-len(ims) // c)), '#889')
for i, m in enumerate(ims): R.paste(m, ((i % c) * w, (i // c) * h), m)
R.save(out)
