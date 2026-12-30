# gunluk-video

Instagram Reels ve TikTok için kodla üretilen kısa Türkçe bilgi videoları (1080×1920, seslendirme + altyazı).

## Kullanım

```bash
bash kurulum.sh
python3 kurgu.py icerik/001-tarih-farki-v3.json
```

Gerekenler: Python 3, ffmpeg, Node.js ve Playwright (Chromium). Çıktı `cikti/` klasörüne yazılır.

- `ayarlar.json`: mod, sıklık, saat, konu, duraklat
- `sistem.py`: ayar denetimi, konu ve hata kaydı, tekrar koruması
- `icerik/`: her videonun senaryosu
- `kurgu.py`: gerçek çekim, altyazı, kart, ses efekti ve müziği birleştirir
- `ses.py`: seslendirme; `kart.js`, `sablon/`: kart tasarımı ve yazı tipleri
- `uret.py`, `kare.js`: ilk denemenin eski çizim sistemi

Yazı tipleri: Archivo ve Doto (SIL Open Font License, `lisanslar/`). Ses: EMA Lightning (Apache-2.0) ya da Piper `tr_TR-fahrettin-medium` (CC0).

Görüntüler: [Pexels](https://www.pexels.com) (Pexels License).
