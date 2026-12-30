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

## Video üretme sırası
Herhangi bir adım başarısızsa: o gün paylaşma, `python3 sistem.py hata "neden"` yaz, gönder, sahibine tek cümleyle bildir.
1. `git pull`, sonra `python3 sistem.py kontrol`. "DUR" diyorsa bitir; hata kaydı yazma.
2. Konu seç: günlük hayattan, izleyicinin para, zaman ya da sağlık kaybetmeden bilmek isteyeceği tek bir şey. Aklına ilk geleni alma: en az 8 aday yaz, "bunu bilmiyordum" ve "birine göndermeliyim" etkisi en güçlü olanı seç. İşlenmiş konularla anlamca da çakışmasın.
3. Bilgiyi resmî ya da uzman bir kaynaktan doğrula (bakanlık, mevzuat, üniversite). Güncelliğine bak. Emin değilsen konuyu bırak. Sağlık, hukuk ve para konularında kesin hüküm verme.
4. `icerik/<id>.json` (metin) ve `icerik/<id>.js` (çizimler, `window.S`) yaz; 001'i örnek al. İlk cümle ilk 2 saniyede merak uyandırsın: en az 5 giriş yaz, en iyisini seç. 20-40 saniye, sonunda yorum sorusu.
   `S[tur] = [arka plan, öğeler, üst etiket rengi (isteğe bağlı)]`; öğe: `e(css, metin parçası no, gecikme, efekt, html, sınıf)`. Efektler: none, up, left, right, drop, stamp, cop.
   Yazılar üstte 160, altta 480, sağda 120 piksel içinde kalsın; uygulama düğmeleri orayı kapatır.
5. `bash kurulum.sh`, `NODE_PATH=$(npm root -g) python3 uret.py icerik/<id>.json`, `python3 sistem.py denetle <id>`.
6. Videodan kareler alıp bak: taşan, üst üste binen, yanlış yazılan bir şey varsa düzelt.
7. Videoyu `main` dalına gönder. Bağlantı: `https://raw.githubusercontent.com/egmAI/gunluk-video/<commit>/cikti/<id>.mp4`; açıldığını kontrol et.
8. Metricool'da önümüzdeki 30 günün planına bak; aynı metin ya da video varsa ekleme.
9. `createScheduledPost`: ayarlardaki ağlar ve saat. Saat "en iyi" ise `getBestTimeToPostByNetwork`; hesabın kendi verisi yetersizse 19:00. Geçmiş saate planlama, ertesi güne al.
   `mod` "taslak" ise `draft: true`; "otomatik" ise `draft: false`. Instagram `type: REEL`, `isAiGenerated`; TikTok `isAigc` = `yapay_zeka_etiketi`. Açıklama kısa, 3-5 hashtag.
10. `python3 sistem.py kaydet ...`, `main` dalına gönder, sahibine video bağlantısı ve taslağı bildir.

Yalnızca kendi çizimlerin, `sablon/font` içindeki yazı tipleri ve kodla üretilen müzik kullanılır.
