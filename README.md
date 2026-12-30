# gunluk-video

Instagram Reels ve TikTok için kodla üretilen kısa Türkçe bilgi videoları (1080×1920, seslendirme + altyazı).

## Kullanım

```bash
bash kurulum.sh
python3 uret.py icerik/001-tarih-farki.json
```

Gerekenler: Python 3, ffmpeg, Node.js ve Playwright (Chromium). Çıktı `cikti/` klasörüne yazılır.

- `ayarlar.json`: mod, sıklık, saat, konu, duraklat
- `sistem.py`: ayar denetimi, konu ve hata kaydı, tekrar koruması
- `icerik/`: her videonun metni (.json) ve sahneleri (.js)
- `sablon/`: ortak animasyonlar ve yazı tipleri
- `ses.py`, `uret.py`, `kare.js`: seslendirme, birleştirme, kare çizimi

Yazı tipleri: Archivo ve Doto (SIL Open Font License, `lisanslar/`). Ses: EMA Lightning (Apache-2.0) ya da Piper `tr_TR-fahrettin-medium` (CC0).
