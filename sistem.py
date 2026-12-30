#!/usr/bin/env python3
"""Ayarları denetler, kaydı tutar, aynı videonun iki kez planlanmasını engeller.

  python3 sistem.py kontrol                 bugün video üretilecek mi?
  python3 sistem.py denetle <id>            üretilen dosya paylaşıma uygun mu?
  python3 sistem.py kaydet <id> --konu "..." --yayin 2027-01-04T19:00 --durum taslak|planlandi --metricool UUID --kaynak URL [...]
  python3 sistem.py durum <id> taslak|planlandi|yayinlandi|iptal
  python3 sistem.py hata "neden"
  python3 sistem.py rapor                   bugün ne oldu?
"""
import argparse, hashlib, json, re, subprocess, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

K = Path(__file__).resolve().parent
KAYIT, HATA = K / "kayit/videolar.json", K / "kayit/hatalar.json"
DURUMLAR = ("taslak", "planlandi", "yayinlandi", "iptal")
oku = lambda p: json.loads(p.read_text())
yaz = lambda p, v: p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n")
dur = lambda neden: sys.exit(f"DUR: {neden}")


def ayarlar():
    a = oku(K / "ayarlar.json")
    tam = lambda k, alt: type(a.get(k)) is int and a[k] >= alt
    if a.get("mod") not in ("taslak", "otomatik"): dur('mod "taslak" ya da "otomatik" olmalı')
    if type(a.get("duraklat")) is not bool: dur("duraklat true ya da false olmalı")
    for k, alt in (("gunluk_sayi", 1), ("kac_gunde_bir", 1), ("aylik_yayin_siniri", 1), ("bekleyen_taslak_siniri", 1)):
        if not tam(k, alt): dur(f"{k} en az {alt} olan bir tam sayı olmalı")
    if a.get("saat") != "en iyi" and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(a.get("saat"))):
        dur('saat "19:00" biçiminde ya da "en iyi" olmalı')
    if not str(a.get("konu", "")).strip(): dur("konu boş")
    if not a.get("aglar") or set(a["aglar"]) - {"instagram", "tiktok"}: dur("aglar instagram ve/veya tiktok olmalı")
    return a


def kontrol(a, simdi):
    if a["duraklat"]: dur("sistem duraklatılmış")
    v = [x for x in oku(KAYIT) if x["durum"] != "iptal"]
    bugun = simdi.date()
    if any(h["zaman"][:10] == str(bugun) for h in oku(HATA)): dur("bugün hata kaydı var, bugün paylaşım yok")
    if sum(x["uretim"] == str(bugun) for x in v) >= a["gunluk_sayi"]: dur("bugünün videosu zaten üretildi")
    gunler = [datetime.fromisoformat(x["uretim"]).date() for x in v]
    onceki = [g for g in gunler if g < bugun]
    if onceki and (bugun - max(onceki)).days < a["kac_gunde_bir"]:
        dur(f"son video {max(onceki)} tarihinde, {a['kac_gunde_bir']} günde bir üretiliyor")
    bekleyen = sum(x["durum"] == "taslak" for x in v)
    if bekleyen >= a["bekleyen_taslak_siniri"]: dur(f"{bekleyen} taslak onay bekliyor")
    ay = sum(x["yayin"][:7] == str(bugun)[:7] for x in v) * len(a["aglar"])
    if ay + len(a["aglar"]) > a["aylik_yayin_siniri"]: dur(f"bu ay {ay} yayın ayrıldı, sınır {a['aylik_yayin_siniri']}")
    print("ÜRET"); print(f"mod: {a['mod']}\nsaat: {a['saat']}\nkonu: {a['konu']}\nses: {a['ses']}")
    print("işlenmiş konular:"); [print(f"- {x['id']}: {x['konu']}") for x in oku(KAYIT)]


def dosya(id):
    p = K / "cikti" / f"{id}.mp4"
    if not re.fullmatch(r"\d{3}-[a-z0-9-]+", id): dur("id 002-kisa-ad biçiminde olmalı")
    if not p.exists(): dur(f"{p.name} yok")
    return p, hashlib.sha256(p.read_bytes()).hexdigest()


def tekrar_mi(id, konu, sha):
    sade = lambda s: " ".join(re.findall(r"\w+", s.replace("İ", "i").replace("I", "ı").lower()))
    for x in oku(KAYIT):
        if x["id"] == id or x["sha256"] == sha or (konu and sade(x["konu"]) == sade(konu)):
            dur(f"bu video ya da konu zaten kayıtlı: {x['id']}")


def denetle(id):
    p, sha = dosya(id)
    tekrar_mi(id, None, sha)
    d = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p]))
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    if (v["width"], v["height"]) != (1080, 1920): dur("boyut 1080x1920 değil")
    if not any(s["codec_type"] == "audio" for s in d["streams"]): dur("ses yok")
    sn = float(d["format"]["duration"])
    if not 20 <= sn <= 40: dur(f"süre {sn:.1f} sn, 20-40 arası olmalı")
    print(f"UYGUN: {sn:.1f} sn, {p.stat().st_size / 1e6:.1f} MB")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="k", required=True)
    s.add_parser("kontrol"); s.add_parser("rapor"); s.add_parser("denetle").add_argument("id")
    s.add_parser("hata").add_argument("neden")
    d = s.add_parser("durum"); d.add_argument("id"); d.add_argument("durum", choices=DURUMLAR)
    e = s.add_parser("kaydet"); e.add_argument("id")
    for f in ("--konu", "--yayin", "--metricool"): e.add_argument(f, required=True)
    e.add_argument("--durum", choices=DURUMLAR[:2], required=True); e.add_argument("--kaynak", nargs="+", required=True)
    o = ap.parse_args(); a = ayarlar(); simdi = datetime.now(ZoneInfo(a["saat_dilimi"]))
    if o.k == "kontrol": kontrol(a, simdi)
    elif o.k == "denetle": denetle(o.id)
    elif o.k == "hata":
        yaz(HATA, oku(HATA) + [{"zaman": simdi.isoformat(timespec="minutes"), "neden": o.neden}]); print("hata kaydedildi")
    elif o.k == "kaydet":
        if o.durum == "planlandi" and a["mod"] != "otomatik": dur("mod taslak: planlandi olarak kaydedilemez")
        _, sha = dosya(o.id); tekrar_mi(o.id, o.konu, sha); datetime.fromisoformat(o.yayin)
        yaz(KAYIT, oku(KAYIT) + [{"id": o.id, "konu": o.konu, "uretim": str(simdi.date()), "yayin": o.yayin[:16],
            "durum": o.durum, "sha256": sha, "metricool": o.metricool, "kaynaklar": o.kaynak}]); print("kaydedildi")
    elif o.k == "durum":
        v = oku(KAYIT); x = next((x for x in v if x["id"] == o.id), None) or dur("kayıt yok")
        x["durum"] = o.durum; yaz(KAYIT, v); print("güncellendi")
    else:
        b = str(simdi.date()); print(f"{b} | mod {a['mod']} | duraklat {a['duraklat']}")
        for x in oku(KAYIT):
            if b in (x["uretim"], x["yayin"][:10]): print(f"- {x['id']}: {x['konu']} | {x['durum']} | yayın {x['yayin']}")
        for h in oku(HATA):
            if h["zaman"][:10] == b: print(f"- HATA {h['zaman']}: {h['neden']}")


main()
