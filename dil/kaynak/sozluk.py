import json,re,sys
kod=sys.argv[1]; C={a['i']:a['k'] for a in json.load(open('/tmp/w/cev0.json'))}; D={}
import glob
for f in sorted(glob.glob(f'/tmp/w/{kod}/*.txt')):
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\n')
        if not l.strip(): continue
        m=re.match(r'(\d+)\|(.*)$',l)
        if m and '⇒' not in l: k,v=C[int(m[1])],m[2]
        elif '⇒' in l: k,v=l.split('⇒',1)
        else: print('??',l); continue
        v=v.replace('⏎','\n      ')
        D[k]=v.strip() if v.strip() or not v else v
if kod!='ru':
    for i in [3,*range(512,568),*range(1539,1562)]: D.setdefault(C[i],C[i].replace(' Mah.',''))
for k in ('Türkçe','Français','Yılmaz Creative'): D.setdefault(k,k)
if kod=='de':
    D={k:(v if '„' in v else re.sub(r'“([^“”]*)”',r'„\1“',v)) for k,v in D.items()}
    D={k:re.sub(r'(?<=[\d}]) %','\u202f%',v) for k,v in D.items()}
if kod=='fr':
    def bos(v):
        v=re.sub(r' (?=[%!?;»])','\u202f',v); v=re.sub(r'(?<=«) ','\u202f',v); v=re.sub(r' :','\u00a0:',v)
        return re.sub(r'(?<=₺\d) (?=\d{3})|(?<=₺\d\d) (?=\d{3})','\u202f',v)
    D={k:bos(v) for k,v in D.items()}
if kod=='ru':
    D={k:re.sub(r'(?<=₺\d) (?=\d{3})|(?<=₺\d\d) (?=\d{3})','\u00a0',v) for k,v in D.items()}
json.dump(D,open(f'/home/user/belediye-baskani/dil/{kod}.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print(kod,len(D))
