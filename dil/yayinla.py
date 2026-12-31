# yayin kopyasi: python yayinla.py www cikti  (yapı resimleri tek dosyada toplanır)
import sys,re,os,shutil,glob,base64,json
src,d=sys.argv[1:3]; shutil.rmtree(d,ignore_errors=True); shutil.copytree(src,d)
B={os.path.basename(f)[:-5]:'data:image/webp;base64,'+base64.b64encode(open(f,'rb').read()).decode() for p in('bina','ikon') for f in sorted(glob.glob(f'{d}/sehir/{p}-*.webp'))}
for n in B: os.remove(f'{d}/sehir/{n}.webp')
open(d+'/resimler.js','w').write('window.BBR='+json.dumps(B,separators=(',',':'))+';\n')
pat=re.compile(r'sehir/((?:bina|ikon)-(?:\$\{(?:[^{}]|\{[^{}]*\})*\}|[\w])*)\.webp')
def f(m):
    t=m.group(1); 
    return '${BBR[`'+t+'`]}' if '${' in t else None
# yayında sayfa hep index.html'dir (Türkçe); başka dil seçiliyse o dilin dosyası aynı adrese yazılır
GEC='''if (d !== BU) { document.write('<body style="background:#1b1446"><plaintext style="display:none">'); var hazir = new Promise(function (o) { window.addEventListener('load', o); });
      hazir.then(function () { return fetch(VAR[d]); }).then(function (r) { if (!r.ok) throw 0; return r.text(); })
      .then(function (t) { document.open(); document.write(t); document.close(); })
      .catch(function () { localStorage.setItem('belediye_baskani_dil', 'tr'); location.reload(); }); }'''
META='</title>\n<meta name="claude:search" content="Şehir kurma ve belediye yönetim oyunu; Türkçe, İngilizce, Almanca, Fransızca, Rusça. City builder, mayor simulation.">'
for kod in ('tr','en','de','fr','ru'):
    hedef=('index' if kod=='tr' else kod)+'.html'; s=open(src+('/index.html' if kod=='tr' else '/'+hedef),encoding='utf8').read()
    x='location.replace(DILLER[e.target.value][1])'; assert s.count(x)==1; s=s.replace(x,'location.reload()')
    x='if (d !== BU) location.replace(VAR[d] + location.search + location.hash);'; assert s.count(x)==1; s=s.replace(x,GEC if kod=='tr' else ''); s=s.replace('</title>',META,1)
    out=[];last=0
    for m in pat.finditer(s):
        t=m.group(1); out.append(s[last:m.start()])
        if '${' in t: out.append('${BBR[`'+t+'`]}')
        else: out.append(B[t])
        last=m.end()
    s=''.join(out)+s[last:]
    i=s.index('<script src="harita.js"') if '<script src="harita.js"' in s else s.index('<script'); s=s[:i]+'<script src="resimler.js"></script>\n'+s[i:]
    open(d+'/'+hedef,'w',encoding='utf8').write(s)
print(len(B), sum(len(x) for x in B.values())/1e6,'MB')
print(' '.join(sorted(os.path.relpath(f,d) for f in glob.glob(d+'/**/*',recursive=True) if os.path.isfile(f))))
