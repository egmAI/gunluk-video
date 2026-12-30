# gunluk-video

Instagram Reels ve TikTok için kodla üretilen kısa Türkçe bilgi videoları (1080×1920, seslendirme + altyazı).

## Kullanım

```bash
bash kurulum.sh
python3 uret.py icerik/001-tarih-farki.json
```

Gerekenler: Python 3, ffmpeg, Node.js ve Playwright (Chromium). Çıktı `cikti/` klasörüne yazılır.

- `icerik/`: her videonun metni ve sahne sırası
- `sablon/`: sahne tasarımları ve yazı tipleri
- `uret.py`: seslendirme, müzik ve videoyu birleştirir
- `kare.js`: kareleri çizer

Yazı tipleri: Archivo ve Doto (SIL Open Font License). Ses: Piper `tr_TR-fahrettin-medium` (CC0).
