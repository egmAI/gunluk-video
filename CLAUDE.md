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
4. Yalnızca `icerik/<id>.json` yaz; `001-tarih-farki-v3.json` örnektir. Kod ve şablona dokunma. 8-11 kısa sahne, 20-40 saniye, konuşur gibi cümleler, ilk cümle en çok 5 kelimelik bir uyarı ya da merak, sonunda yorum sorusu. En az 5 giriş düşün, en iyisini yaz.
   Klip: `{"ara": "ingilizce somut nesne + hareket"}`; betik Pexels'ten dikey, en az 1080 piksel klibi kendisi seçer ve kimliğini dosyaya yazar. Sahne başına 1-3 klip, her klip yaklaşık 1,5 saniye. İnce ayar: `bas` (saniye), `odak` (0 sol, 1 sağ), `zum`, `isik`. Tanınan kişileri kötü gösteren sahne kurma.
   Kart: asıl bilgiyi gösteren etiket ve damga; videoda en çok 2.
5. `bash kurulum.sh`, `NODE_PATH=$(npm root -g) python3 kurgu.py icerik/<id>.json`, `python3 sistem.py denetle <id>`.
6. Saniyede bir kareden tek bir özet görsel yap ve bir kez bak: `ffmpeg -i cikti/<id>.mp4 -vf "fps=1,scale=180:-1,tile=10x4" -frames:v 1 ozet.jpg`. Uymayan klibin yalnızca `ara` ya da `odak` değerini değiştir, `id` ve `url` alanlarını silip yeniden üret. En çok 2 düzeltme turu.
7. Videoyu `main` dalına gönder. Bağlantı: `https://raw.githubusercontent.com/egmAI/gunluk-video/<commit>/cikti/<id>.mp4`; açıldığını kontrol et.
8. Metricool'da önümüzdeki 30 günün planına bak; aynı metin ya da video varsa ekleme.
9. `createScheduledPost`: ayarlardaki ağlar ve saat. Saat "en iyi" ise `getBestTimeToPostByNetwork`; hesabın kendi verisi yetersizse 19:00. Geçmiş saate planlama, ertesi güne al.
   `mod` "taslak" ise `draft: true`; "otomatik" ise `draft: false`. Instagram `type: REEL`, `isAiGenerated`; TikTok `isAigc` = `yapay_zeka_etiketi`. Açıklama kısa, 3-5 hashtag, sonunda "Görüntüler: Pexels".
10. `python3 sistem.py kaydet ...`, `main` dalına gönder, sahibine video bağlantısı ve taslağı bildir.

Yalnızca Pexels çekimleri, `sablon/font` içindeki yazı tipleri ve kodla üretilen müzik kullanılır. Ham Pexels kliplerini depoya koyma.
`PEXELS_API_KEY` ortamdan ya da ağ geçidinden gelir; değerini yazma, sorma.

## Az token kuralı
Kod dosyalarını okuma, alt ajan açma, uzun günlük yazdırma. Konu başına en çok 3 arama ve 2 sayfa oku. Ara mesaj yazma; sonunda tek kısa mesaj ver.
