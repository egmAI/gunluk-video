"""Türkçe seslendirme. oku(metin) -> (örnekler, örnekleme hızı, kelime başlangıçları ya da None)."""
import hashlib, json, re, unicodedata, urllib.request
from pathlib import Path
import numpy as np

S = Path(__file__).resolve().parent / "ses"
# EMA Lightning (Apache-2.0, canberkkkkkk), ONNX dönüşümü: ozcancelik/ema-lightning-onnx
ADRES = "https://huggingface.co/ozcancelik/ema-lightning-onnx/resolve/13c431db0356b2f7fafb1247cd823ec0d777c820/"
DOSYA = {
    "text.onnx": "ad5d4885b5d218f63d976a6e562334ea0194aec54847a6c6482d328e784089f0",
    "sound.onnx": "958364217360cecaa92dc5ff2170d19f3c9f6995fd5e61241ea4068971a46a59",
    "decoder.onnx": "396c06a8e5711fd40bfd2c3f4f33851feb2ad07a86485833844e0ae8ff637b17",
    "meta.json": "76627201405723633f5319a208ed7dea63c42acbf3ca997671bccdca9d9186b2",
}


class Ema:
    def __init__(self, hiz=1.0, tohum=0):
        import onnxruntime as ort
        S.mkdir(exist_ok=True)
        for ad, ozet in DOSYA.items():
            p = S / ad
            if not p.exists():
                with urllib.request.urlopen(ADRES + ad, timeout=120) as r: veri = r.read()
                if hashlib.sha256(veri).hexdigest() != ozet: raise SystemExit(f"{ad} beklenen dosya değil")
                p.write_bytes(veri)
        self.m = json.loads((S / "meta.json").read_text())
        self.no = {c: i for i, c in enumerate(self.m["vocab"])}
        self.text, self.sound, self.dec = (ort.InferenceSession(str(S / f"{n}.onnx")) for n in ("text", "sound", "decoder"))
        self.hiz, self.tohum = hiz, tohum

    def sade(self, t):
        import normalizer_tr
        t = normalizer_tr.Normalizer().normalize(t).normalized_text if re.search(r"\d", t) else t
        t = t.replace("’", "'").replace("İ", "i").replace("I", "ı").lower()
        t = "".join(c if c in "çğıöşü" else "".join(x for x in unicodedata.normalize("NFKD", c) if not unicodedata.combining(x)) for c in t)
        t = re.sub(r"\s+", " ", "".join(c if c in self.no else " " for c in t)).strip()
        return t if t[-1] in ".!?" else t.rstrip(",;:- ") + "."

    def oku(self, metin):
        t = self.sade(metin); ids = np.array([[self.no[c] for c in t]], np.int64)
        kelimeler = t.split(" "); n = len(kelimeler)
        # harfin kelimesi; boşluk sonraki kelimeye aittir
        cw = np.cumsum([c == " " for c in t]); ilk = np.array([np.argmax(cw == w) for w in range(n)])
        h, d = self.text.run(None, {"ids": ids}); d = d[0] / self.hiz
        top = np.zeros(n); np.add.at(top, cw, d); adet = np.clip(np.round(top), 1, 250).astype(int); T = adet.sum()
        fw = np.repeat(np.arange(n), adet); bas = np.cumsum(adet) - adet; fp = (np.arange(T) - bas[fw]) / adet[fw]
        c = np.maximum(d, 1e-4); son = np.cumsum(c); once = son - c; tc = np.zeros(n); np.add.at(tc, cw, c)
        cp = np.clip((son - once[ilk[cw]] - .5 * c) / tc[cw], 0, 1)
        wl = np.bincount(cw, minlength=n); wo = np.cumsum(wl) - wl; f = np.float32
        g = np.random.default_rng(self.tohum).normal(size=(1, len(self.m["times"]), T, self.m["latent_dim"])).astype(f)
        lat, = self.sound.run(None, {"h": h, "cg": (wo[cw] + cp * wl[cw])[None].astype(f), "fg": (wo[fw] + fp * wl[fw])[None].astype(f),
                                     "cw": cw[None].astype(np.int64), "fw": fw[None].astype(np.int64), "noise": g})
        a, = self.dec.run(None, {"z": np.ascontiguousarray(lat.transpose(0, 2, 1))})
        sr, hop = self.m["sample_rate"], self.m["hop"]
        return a[0], sr, list(bas * hop / sr) if n == len(metin.split()) else None


class Piper:
    def __init__(self):
        from piper import PiperVoice
        self.v = PiperVoice.load(str(S / "tr_TR-fahrettin-medium.onnx"))

    def oku(self, metin):
        from piper import SynthesisConfig
        p = list(self.v.synthesize(metin, SynthesisConfig(length_scale=.92)))
        return np.concatenate([c.audio_float_array for c in p]), 22050, None


def ac(ad): return {"ema": Ema, "piper": Piper}[ad]()
