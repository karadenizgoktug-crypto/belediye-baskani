# Dil sistemi
- Kaynak dil Türkçe: `www/index.html`. `www/en|de|fr|ru.html` üretilir, elle düzenlenmez.
- Metin değişince: `node dil/yap.js --eksik` eksik çevirileri listeler; `dil/<kod>.json` dosyasına ekle, `node dil/yap.js` çalıştır.
- Yeni dil: `dil/<kod>.json` hazırla; `www/index.html` içindeki `VAR` ve `DILLER` listesine, `dil/yap.js` yerel ayarlarına ekle; `www/acilis/baslik-{dikey,yatay}-<kod>.webp` ve `android/.../values-<kod>/strings.xml` ekle.
- Çoğul: `{0#gün|günler}` (Rusça üç biçim). `kaynak/`: çevirilerin numaralı ham hali ve `sozluk.py`.
