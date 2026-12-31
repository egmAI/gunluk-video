# gunluk-video: Reels + TikTok içerik sistemi

Sahibi kodlama bilmiyor. Onunla Türkçe, kısa ve adım adım konuş; dosya adı ya da komut söyletme.
Tek ayar yeri `ayarlar.json`. Kayıtlar `kayit/` içinde. Değişiklikten sonra `main` dalına gönder ki sonraki çalışma görsün.
Depo herkese açık: şifre, anahtar, e-posta yazma. Gerekirse ortam değişkeni kullan.

## Telefondan gelen istekler
- "duraklat" / "devam et": `duraklat` değerini değiştir.
- "konuyu değiştir: ...": `konu` değerini değiştir. İşlenmiş konu kaydına dokunma.
- "bugün ne paylaşıldı": `python3 sistem.py rapor` çalıştır, ama yayın durumunu Metricool'dan doğrula ve öyle söyle.
- "günde/haftada kaç video", "saat ...": `gunluk_sayi`, `kac_gunde_bir`, `saat`. Ücretsiz Metricool ayda 20 yayın verir, iki ağ = 10 video; sınırı aşacaksa söyle.
- "bu taslağı onaylıyorum": yalnızca o videonun Metricool kaydını taslaktan çıkar, sonra `sistem.py durum <id> planlandi`.
- `mod` değerini yalnızca sahibi açıkça isterse "otomatik" yap.

## YENİ YÖN (31 Aralık 2026, sahibinin kararı): dert ve ilişki hikâyeleri
Yeni videolar `hikaye/` ile yapılır; aşağıdaki Tecrübe Amca bölümleri eski düzeni anlatır, yalnızca Metricool ve onay adımları geçerlidir.
- İki karakter: bilge Karga (fötr şapka, kırmızı atkı) ve dertli Yavru Köpek (hardal bere). 2 boyutlu, gece, yağmurlu sokak masası. Görünüşleri değişmez. Sesler: temel ses kayıtları yalnızca proje dosyalarında (`sesler/temel-sesler`, kaynağı izinli) durur, bu depoya KONMAZ; `soyle.py` onları hafifçe değiştirerek okur. Sahibi sesleri ve tarzı onayladı (31 Aralık 2026); sonraki hikâyeler aynen böyle.
- Metin: `hikaye/metin/<id>.json`, örnek `001-semsiye.json`. 9-11 satır, 35-60 saniye. İlk cümle derdin kendisi. Her videoda tek bir somut benzetme. Köpek kısa ve kırık konuşur, Karga sakin cevap verir. En az iki ara görüntü (telefon, nesne) olsun; yeni nesne gerekiyorsa `ciz.js` ve `kapak.js` içine ekle.
- Son satır her zaman: "Herkes öter, sen kimi dinlediğine bak." Ekranda ötüşen kuşlar susar.
- Metinler özgün olur; başka hesapların sözü, karakteri, şarkısı kullanılmaz. Küçük düşüren, kin ya da kontrol öğütleyen söz yok. Müzik `birlestir.py` içinde bestelenir (FluidR3, MIT lisanslı).
- Açıklama ve etiketler `hikaye/metin/<id>.aciklama.txt`: bir cümle, somut bir yorum sorusu, kapanış sözü, 5 etiket.
- Kapak: iki kısa satır emir cümlesi (`kapak`), altında Köpek ve benzetmenin nesnesi.
- Kapanış ayrı ekran değildir: son konuşma bitince kamera aynı masada yavaşça Karga'ya yaklaşır, şehir aylı geceye döner. Son satırdan önceki satırda `ara` 2.7 kalsın.
- Okuma gerçek insan konuşması gibi duygulu olur: her satıra `duygu` yaz (köpek: kirgin, savunma, aci, sevgi; karga: gercek, ogut, kapanis). Vurgu ya da es için `oku` alanı eklenir.
- Yayın yetkisi (31 Aralık 2026, sahibinin sözü): ocaktaki 10 ücretsiz video hakkı bitene kadar bu seride gün ve saat bize ait, video başına ayrı onay gerekmez. Denetimden geçmeyen video planlanmaz. Hak bitince sahibi elle yükler. Üç projesi var: az token, toplu üretim.
- Saat: 10:00 (ikinci seçenek 18:00). İki ağ ayrı gönderi olarak planlanır, etiketleri farklıdır: Instagram `<id>.aciklama.txt`, TikTok aynı metin, etiketleri `<id>.tiktok.txt`. İki ağda da en çok 5 etiket.
- Yeni nesne sahnesi ve kapağı `hikaye/esya.js` içine eklenir (örnek: kap, sofra, vitrin, kapiac); diğer kodlara dokunma.
- Üretim: `bash hikaye/yap.sh <id>`, yaklaşık 10 dakika. Ses satırlarında benzerlik .90 altındaysa ya da kelime yanlış duyuluyorsa cümleyi değiştir.  Günlükte `Peak` -0.5 üstündeyse sesi sınırla (alimiter 0.82), öyle planla. Birkaç hikâyeyi tek zincirde üret.

## Kalıcı kalite kuralı (sahibinin isteği)
Bütün videoları Tecrübe Amca anlatır; yüzü, sesi, mekânı değişmez. Mekân ve nesneler Amca kadar ayrıntılı, yazılar ve diğer öğeler sade, şık, düzenli olur. Düz çizim, emoji, mor-mavi geçiş yok.
Her video aynı açılır (parmak kalkar, çay kaşığı tınlar) ve aynı biter: `imza` sahnesi, "Bize bunu söylemediler evlat!" Videoda kullanıcı adı yazma; iki hesabın adı farklı.

## Video üretme sırası
Herhangi bir adım başarısızsa: o gün paylaşma, `python3 sistem.py hata "neden"` yaz, gönder, sahibine tek cümleyle bildir.
1. `git pull`, sonra `python3 sistem.py kontrol`. "DUR" diyorsa bitir; hata kaydı yazma.
2. Konu: sahibinin onayladığı havuzdan, işlenmiş konularla anlamca çakışmayan biri.
3. Bilgiyi resmî ya da uzman kaynaktan doğrula, `kaynaklar` alanına yaz. Emin değilsen konuyu bırak. Sağlık, hukuk ve para konularında kesin hüküm verme.
4. `icerik/<id>.json` yaz; örnek `002-barkod-869.json`. 7-9 sahne, 20-35 saniye, toplam 60-75 kelime. 3 kanca yaz, en iyisini seç: ilk 2 saniyede somut ve şaşırtıcı. Arkadaşına anlatır gibi. "Biliyor muydunuz", "şok olacaksınız" yok. Sayıları `soz` içinde yazıyla yaz, ekranda rakam için `yaz` eşlemesi kullan. Sondan bir önceki sahne somut bir yorum sorusu, son sahne `imza`. Amca üst üste iki sahne konuşmasın; art arda iki videonun sahne sırası aynı olmasın.
   Şablonlar: `giris` (Amca, elinde kutu), `anlat` ve `kapanis` (Amca; `ifade`: ciddi, guler), `imza`, `buyutec`, `karsilastirma` (sol, sag: ad, damga), `etiket` (vurgu), `rakam` (buyuk, alt), `adim` ve `liste` (maddeler), `efsane` (iddia, damga). `ocak` (hal: su, dugme, kapak, kapali; Amca sahnelerine `ocak` alanıyla da eklenir). `elde: "yok"` Amca'nın eline çay verir. `kimlik` sahnesi ve `elde: "kimlik"` örnek kimlik kartını gösterir. Modellenmiş nesneler: kutu, kimlik kartı, raf etiketi, ocak, tava, kapak, alev, su bardağı; başka nesne gerekiyorsa `amca/canli.py` içine bir kez ekle, sonra yeniden kullan.
   Kapak videodan kesilmez, ayrı çizilir: `kapak` alanı `buyuk` (tek sayı ya da kelime) ve en çok 2 kısa `satir`; başlık üstte, Amca altta, konunun nesnesi yanında. Her konunun kapağı kendine özel (sahibinin isteği).
5. `bash kurulum.sh`, sonra `bash yap.sh <id>`. Çizim yaklaşık 2 saat sürer; arka planda çalıştır, bitene kadar turu kapatma. Yarıda kalırsa aynı komut kaldığı yerden sürer.
6. `is/<id>/ozet.jpg` görseline bir kez bak. En çok 1 düzeltme turu.
7. Videoyu `main` dalına gönder. Bağlantı: `https://raw.githubusercontent.com/egmAI/gunluk-video/<commit>/cikti/<id>.mp4`; açıldığını kontrol et.
8. Metricool'da önümüzdeki 30 günün planına bak; aynı metin ya da video varsa ekleme.
9. `createScheduledPost`: ayarlardaki ağlar, iki ağa aynı anda, ayarlardaki saat. Geçmiş saate planlama. `mod` "taslak" ise `draft: true`. Instagram `type: REEL`, `isAiGenerated`; TikTok `isAigc` = `yapay_zeka_etiketi`. Açıklama kısa, 3-5 etiket.
10. `python3 sistem.py kaydet ...`, `main` dalına gönder, sahibine video bağlantısı ve taslağı bildir. Yayın yalnızca sahibi o videoyu onaylayınca.

Yayın başladı (ilk video 31 Aralık 2026). Her video ayrı onay ister. Ocak 2027 sonuna kadar en çok 10 video. Hikâye tanıtımını sahibi telefondan elle paylaşır.
Yalnızca kodla üretilen görüntü ve müzik, `sablon/font` yazı tipleri ve `amca/ses/amca.wav` sesi kullanılır. Eski `kurgu.py` ve `uret.py` kullanılmaz.

## Az token kuralı
Kod dosyalarını okuma, alt ajan açma, uzun günlük yazdırma. Konu başına en çok 3 arama ve 2 sayfa oku. Ara mesaj yazma; sonunda tek kısa mesaj ver.
