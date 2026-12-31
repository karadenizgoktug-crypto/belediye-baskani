// Dil altyapısı: www/index.html (Türkçe kaynak) içindeki yazıları bulur.
// Her yazı bir "birim"dir; şablonlardaki ${...} parçaları {0}, {1}… olur.
const acorn = require('acorn');

const HARF = /[A-Za-zÇĞİÖŞÜçğıöşü]/;
const TR = /[ÇĞİÖŞÜçğıöşü]/;

// Bir <script> gövdesindeki metin ve şablon sabitleri
function betikBirimleri(kod, kayma) {
  const birim = [];
  const agac = acorn.parse(kod, { ecmaVersion: 'latest', sourceType: 'script' });
  (function gez(n, ust, alan) {
    if (!n || typeof n.type !== 'string') return;
    if (n.type === 'Literal' && typeof n.value === 'string') {
      birim.push({ tur: 'metin', metin: n.value, bas: kayma + n.start, son: kayma + n.end, anahtar: ust && ust.type === 'Property' && alan === 'key' });
    } else if (n.type === 'TemplateLiteral') {
      let metin = '';
      n.quasis.forEach((q, i) => { metin += q.value.cooked + (i < n.expressions.length ? `{${i}}` : ''); });
      birim.push({ tur: 'sablon', metin, bas: kayma + n.start, son: kayma + n.end, ifadeler: n.expressions.map(e => [kayma + e.start, kayma + e.end]) });
    }
    for (const k in n) {
      const v = n[k];
      if (Array.isArray(v)) v.forEach(x => gez(x, n, k));
      else if (v && typeof v === 'object' && k !== 'value') gez(v, n, k);
      else if (v && typeof v === 'object' && v.type) gez(v, n, k);
    }
  })(agac, null, null);
  return birim;
}

// Sayfanın sabit HTML bölümündeki yazılar ve görünen öznitelikler
function htmlBirimleri(parca, kayma) {
  const birim = [];
  const bos = parca.replace(/<!--[\s\S]*?-->/g, m => ' '.repeat(m.length));
  for (const m of bos.matchAll(/>([^<>]+)</g)) {
    const ham = m[1], ic = ham.trim();
    if (!ic) continue;
    const bas = kayma + m.index + 1 + ham.indexOf(ic);
    birim.push({ tur: 'html', metin: ic, bas, son: bas + ic.length });
  }
  for (const m of bos.matchAll(/\s(?:placeholder|title|aria-label|alt|content|lang|value)="([^"]+)"/g)) {
    const bas = kayma + m.index + m[0].length - 1 - m[1].length;
    birim.push({ tur: 'html', metin: m[1], bas, son: bas + m[1].length });
  }
  return birim;
}

function birimler(sayfa) {
  const hepsi = []; let i = 0;
  for (const m of sayfa.matchAll(/<(script|style)\b[^>]*>([\s\S]*?)<\/\1>/g)) {
    const ic = m.index + m[0].indexOf('>') + 1;
    hepsi.push(...htmlBirimleri(sayfa.slice(i, ic), i));
    if (m[1] === 'script' && m[2].trim()) hepsi.push(...betikBirimleri(m[2], ic));
    i = m.index + m[0].length - 9;
  }
  hepsi.push(...htmlBirimleri(sayfa.slice(i), i));
  return hepsi.sort((a, b) => a.bas - b.bas);
}

module.exports = { birimler, HARF, TR };

// Birimi çevrilecek parçalara böler: <b>, <br> gibi satır içi etiketler parçada
// kalır, öteki etiketler sınırdır. Yer tutucular parça içinde {0}'dan başlar.
const ETIKET = /<(?!\/?(?:b|br|i|em|strong)\s*\/?>)[^<>]*>/g;
const OZNITELIK = /\b(?:title|placeholder|aria-label|alt|data-tip)="([^"]*)"/g;
function parcalar(metin) {
  const sonuc = [];
  const ekle = (bas, son) => {
    let ham = metin.slice(bas, son);
    const on = ham.length - ham.trimStart().length; ham = ham.trim();
    if (!ham || !HARF.test(ham.replace(/<[^>]*>|\{\d+\}|&\w+;/g, ''))) return;
    const yer = [];
    const anahtar = ham.replace(/\{(\d+)\}/g, (_, n) => { yer.push(+n); return `{${yer.length - 1}}`; });
    sonuc.push({ anahtar, bas: bas + on, son: bas + on + ham.length, yer });
  };
  let i = 0;
  for (const m of metin.matchAll(ETIKET)) {
    ekle(i, m.index);
    for (const o of m[0].matchAll(OZNITELIK)) { const b = m.index + o.index + o[0].length - 1 - o[1].length; ekle(b, b + o[1].length); }
    i = m.index + m[0].length;
  }
  ekle(i, metin.length);
  return sonuc;
}
module.exports.parcalar = parcalar;
