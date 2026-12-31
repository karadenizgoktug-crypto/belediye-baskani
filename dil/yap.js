// Kullanım: node dil/yap.js [--eksik]
// www/index.html (Türkçe kaynak) + dil/<kod>.json → www/<kod>.html
// Sözlükte {0} kaynak parçadaki değerleri gösterir; {0#gün|günler} sayıya göre biçim seçer.
const fs = require('fs'), path = require('path');
const { birimler, parcalar, TR } = require('./ortak');
const kok = path.join(__dirname, '..', 'www');
const kaynak = fs.readFileSync(path.join(kok, 'index.html'), 'utf8');
const hepsi = birimler(kaynak);
const YEREL = { en: 'en-GB', de: 'de-DE', fr: 'fr-FR', ru: 'ru-RU' };

function uret(kod) {
  const dil = JSON.parse(fs.readFileSync(path.join(__dirname, kod + '.json'), 'utf8'));
  const eksik = new Set(), kullanilan = new Set(), hatali = [];
  const yuzde = kod === 'de' || kod === 'fr' ? '\u202f%' : '%';

  const cevir = metin => {
    // [parça listesi]: düz yazı ya da { n, bicim }
    const yeni = []; let i = 0;
    for (const p of parcalar(metin)) {
      const c = dil[p.anahtar];
      yeni.push(...duz(metin.slice(i, p.bas)));
      if (c === undefined) { if (TR.test(p.anahtar)) eksik.add(p.anahtar); yeni.push(...duz(metin.slice(p.bas, p.son))); }
      else {
        kullanilan.add(p.anahtar);
        const oznitelik = /="$/.test(metin.slice(0, p.bas)) && metin[p.son] === '"';
        const y = oznitelik ? c.replace(/"/g, '&quot;') : c; let j = 0;
        for (const m of y.matchAll(/\{(\d+)(?:#([^}]*))?\}/g)) {
          if (+m[1] >= p.yer.length) hatali.push(p.anahtar + ' → ' + c);
          yeni.push(y.slice(j, m.index), { n: p.yer[+m[1]], bicim: m[2] && m[2].split('|') }); j = m.index + m[0].length;
        }
        yeni.push(y.slice(j));
      }
      i = p.son;
    }
    yeni.push(...duz(metin.slice(i)));
    return yeni;
  };
  // Çevrilmeyen parçada yalnız yer tutucular ve %{n} sırası düzelir
  const duz = t => {
    const s = []; let j = 0;
    for (const m of t.matchAll(/%\{(\d+)\}|\{(\d+)\}/g)) {
      s.push(t.slice(j, m.index), { n: +(m[1] ?? m[2]) }); if (m[1]) s.push(yuzde); j = m.index + m[0].length;
    }
    s.push(t.slice(j).replace(/%(\d+)(?![\d;"'%])/g, `$1${yuzde}`));
    return s;
  };

  const yaz = (bas, son) => {
    let c = '', i = bas;
    for (const b of hepsi) {
      if (b.bas < i || b.son > son) continue;
      c += kaynak.slice(i, b.bas); i = b.son;
      const parca = cevir(b.metin);
      const asil = parca.map(x => typeof x === 'string' ? x : `{${x.n}}`).join('') === b.metin && !parca.some(x => x.bicim);
      if (b.tur === 'html') c += asil ? b.metin : parca.join('').replace(/"/g, kaynak[b.bas - 1] === '"' ? '&quot;' : '"');
      else if (b.tur === 'metin') c += asil || b.anahtar ? kaynak.slice(b.bas, b.son) : JSON.stringify(parca.map(x => typeof x === 'string' ? x : `{${x.n}}`).join(''));
      else c += '`' + parca.map(x => {
        if (typeof x === 'string') return x.replace(/\\/g, '\\\\').replace(/`/g, '\\`').replace(/\$\{/g, '\\${');
        const e = yaz(...b.ifadeler[x.n]);
        return x.bicim ? '${cogul(' + e + ', ' + x.bicim.map(f => JSON.stringify(f)).join(', ') + ')}' : '${' + e + '}';
      }).join('') + '`';
    }
    return c + kaynak.slice(i, son);
  };

  let sayfa = yaz(0, kaynak.length);
  const degis = (a, b) => { if (!sayfa.includes(a)) throw new Error('bulunamadı: ' + a); sayfa = sayfa.replace(a, b); };
  degis('<html lang="tr">', `<html lang="${kod}">`);
  degis("var BU = 'tr'", `var BU = '${kod}'`);
  degis("DIL = 'tr'", `DIL = '${kod}'`); degis("YEREL = 'tr-TR'", `YEREL = '${YEREL[kod]}'`);
  for (const y of ['dikey', 'yatay']) sayfa = sayfa.replaceAll(`acilis/baslik-${y}.webp`, `acilis/baslik-${y}-${kod}.webp`);
  fs.writeFileSync(path.join(kok, kod + '.html'), sayfa);
  const artik = Object.keys(dil).filter(k => !kullanilan.has(k));
  console.log(kod, 'çevrilen', kullanilan.size, 'eksik', eksik.size, 'kullanılmayan', artik.length, 'hatalı', hatali.length);
  if (process.argv.includes('--eksik')) { for (const k of eksik) console.log('  EKSİK', JSON.stringify(k)); for (const k of artik) console.log('  ARTIK', JSON.stringify(k)); }
  hatali.forEach(k => console.log('  HATALI', k));
  return eksik.size + hatali.length;
}

let sorun = 0;
for (const f of fs.readdirSync(__dirname)) if (/^[a-z]{2}\.json$/.test(f)) sorun += uret(f.slice(0, 2));
process.exitCode = sorun ? 1 : 0;
