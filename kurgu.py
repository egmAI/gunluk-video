"""Gerçek çekimlerle video kurar.  python3 kurgu.py icerik/<id>.json  ->  cikti/<id>.mp4 + .jpg
Sahne: {"metin": "...", "klip": [{"id", "url" ya da "ara", "bas", "odak"}], "vurgu": ["kelime"], "kart": {...}}
kart: {"ust","ana","renk","sahne": kaç sahne kalacağı, "damga": "...", "damga_sahne": kaçıncı sahnede vurulacağı}
"""
import json, os, re, shutil, subprocess, sys, urllib.parse, urllib.request, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import ses as sesler

K = Path(__file__).resolve().parent; FPS, SR = 30, 48000
C = Path(os.environ.get("CIKTI") or K / "cikti"); G = C / "gecici"; H = K / "klip"
z = json.loads(Path(sys.argv[1]).read_text()); S = z["sahneler"]
shutil.rmtree(G, ignore_errors=True); G.mkdir(parents=True); H.mkdir(exist_ok=True)
kos = lambda *a: subprocess.run([str(x) for x in a], check=True)


def pexels(yol):
    # Anahtar ortamdan gelir ya da ağ geçidi ekler; koda yazılmaz.
    r = urllib.request.Request("https://api.pexels.com/" + yol, headers={"Authorization": os.environ.get("PEXELS_API_KEY", "ag-gecidi"), "User-Agent": "gunluk-video"})
    with urllib.request.urlopen(r, timeout=60) as f: return json.load(f)


def indir(k, kullanilan):
    if "url" not in k:
        if "id" in k: v = pexels(f"v1/videos/videos/{k['id']}")
        else:
            l = pexels("v1/videos/search?" + urllib.parse.urlencode({"query": k["ara"], "orientation": "portrait", "size": "medium", "per_page": 15}))["videos"]
            v = next((v for v in l if v["id"] not in kullanilan and v["duration"] >= 4), None) or sys.exit(f"klip bulunamadı: {k['ara']}")
        k["id"] = v["id"]
        d = [f for f in v["video_files"] if f["file_type"] == "video/mp4" and min(f["width"] or 0, f["height"] or 0) >= 1080]
        k["url"] = min(d, key=lambda f: f["width"] * f["height"])["link"] if d else sys.exit(f"{v['id']}: yeterli çözünürlük yok")
    kullanilan.add(k["id"]); p = H / f"{k['id']}.mp4"
    if not p.exists():
        with urllib.request.urlopen(urllib.request.Request(k["url"], headers={"User-Agent": "gunluk-video"}), timeout=180) as r: p.write_bytes(r.read())
    return p


# --- ses ---
v = sesler.ac(os.environ.get("SES") or json.loads((K / "ayarlar.json").read_text())["ses"])
t, parca = .15, []
for s in S:
    a, sr, kb = v.oku(s["metin"]); i = np.where(abs(a) > .012)[0]; p = max(0, i[0] - sr // 110); a = a[p:i[-1] + sr // 20]
    if sr != SR: a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a)
    d = len(a) / SR; w = s["metin"].split(); L = np.cumsum([0] + [len(x) + 2 for x in w])
    s["bas"], s["ses_son"] = t, t + d
    s["kelime"] = [(x, t + (max(0, kb[j] - p / sr) if kb else d * L[j] / L[-1])) for j, x in enumerate(w)]
    parca.append((t, a)); t += d + s.get("bosluk", .16)
S[0]["bas"] = 0; sure = t + .5; n = int(sure * SR)
for s, e in zip(S, S[1:] + [None]): s["son"] = e["bas"] if e else sure
rng = np.random.default_rng(3); ses = np.zeros(n); fon = np.zeros((n, 2)); ef = np.zeros((n, 2))
def koy(b, at, a):
    i = max(0, int(at * SR)); a = a[:max(0, n - i)]
    b[i:i + len(a)] += a if a.ndim == b.ndim else a[:, None]
def suz(x, alt, ust):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f * (fr > alt) * (fr < ust), len(x))
for at, a in parca: koy(ses, at, a * .9 / abs(a).max())
bar = 60 / 92 * 4; q = np.arange(int((bar + 1.2) * SR)) / SR; zarf = np.clip(q / .8, 0, 1) * np.clip((bar + 1.2 - q) / 1.2, 0, 1)
for b in range(int(sure / bar) + 1):
    for f in ((110, 164.8, 220, 261.6), (87.3, 130.8, 220, 261.6), (130.8, 196, 246.9, 329.6), (98, 146.8, 196, 293.7))[b % 4]:
        koy(fon, b * bar, np.stack([sum(np.sin(2 * np.pi * f * h * (1 + c) * q) / h ** 2 for h in (1, 2, 3)) for c in (-.002, .002)], 1) * zarf[:, None] * .05)
    qk = np.arange(int(.35 * SR)) / SR; vur = np.sin(2 * np.pi * (46 * qk + 4 * (1 - np.exp(-qk * 35)))) * np.exp(-qk * 11)
    for vr in (0, 2.5): koy(fon, b * bar + vr * bar / 4, vur * .28)
    for vr in range(8): koy(fon, b * bar + (vr + .5) * bar / 8, suz(rng.normal(size=2400), 7000, 16000) * np.exp(-np.arange(2400) / 500) * .035)
qw = np.arange(int(.4 * SR)) / .4 / SR; hisirti = suz(rng.normal(size=len(qw)), 500, 5000) * np.sin(np.pi * qw) ** 3 * .22
qb = np.arange(SR) / SR; darbe = np.sin(2 * np.pi * (38 * qb + 5 * (1 - np.exp(-qb * 20)))) * np.exp(-qb * 5) * .55
koy(ef, 0, darbe)

# --- kareler ---
kartlar, yer = [], []
for i, s in enumerate(S):
    if k := s.get("kart"):
        son = S[min(len(S), i + k.get("sahne", 1)) - 1]["son"]
        kartlar.append({x: k[x] for x in ("ust", "ana", "renk")}); yer.append((s["bas"] + .15, son, "kart")); koy(ef, s["bas"] + .05, hisirti)
        if k.get("damga"):
            at = S[i + k.get("damga_sahne", 0)]; at = at["kelime"][k.get("damga_kelime", 0)][1]
            kartlar.append({"damga": k["damga"], "renk": k["renk"]}); yer.append((at, son, "damga")); koy(ef, at, darbe * .8)
(G / "kart.json").write_text(json.dumps(kartlar)); kos("node", K / "kart.js", G)
kes, kullanilan = [], set()
for s in S:
    f0, f1, m = round(s["bas"] * FPS), round(s["son"] * FPS), len(s["klip"])
    for j, k in enumerate(s["klip"]):
        a, b = f0 + (f1 - f0) * j // m, f0 + (f1 - f0) * (j + 1) // m
        kes.append((indir(k, kullanilan), k, a, b))
        if a and not s.get("kart"): koy(ef, a / FPS - .16, hisirti * (.7 if j == 0 else .4))


def kesit(i):
    p, k, a, b = kes[i]; d = (b - a) / FPS; o = k.get("odak", .5); u = k.get("zum", 1)
    # girişte kısa bir vuruş, sonra yavaş yakınlaşma
    zm = f"{u}*(1.02+0.05*t/{d:.3f}+0.07*exp(-t*14))"
    vf = (f"setpts=(PTS-STARTPTS)/{k.get('hiz', 1)},fps={FPS},scale=w='2*trunc(max(1080,1920*iw/ih)*{zm}/2)':h=-2:eval=frame:flags=lanczos,"
          f"crop=1080:1920:'(iw-1080)*{o}':'(ih-1920)*{k.get('odak_y', .5)}',unsharp=5:5:0.6,eq=contrast=1.07:saturation=1.14:gamma={k.get('isik', 1)},vignette=PI/8,setsar=1,format=yuv420p")
    kos("ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", k.get("bas", 0), "-i", p, "-an", "-vf", vf, "-frames:v", b - a, "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", G / f"k{i:02}.mp4")


with ThreadPoolExecutor(2) as ex: list(ex.map(kesit, range(len(kes))))
(G / "liste.txt").write_text("".join(f"file 'k{i:02}.mp4'\n" for i in range(len(kes))))

# --- altyazı: en çok 3 kelimelik öbek, söylenen kelime renkli ---
zaman = lambda x: f"{int(x // 3600)}:{int(x // 60 % 60):02}:{x % 60:05.2f}"
sade = lambda x: re.sub(r"[^\wçğıöşü]", "", x.replace("İ", "i").replace("I", "ı").lower())
ass = ["[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\nYCbCr Matrix: TV.709\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\n"
       "Style: A,Archivo Reel,150,&H00FFFFFF,&H00100C0A,&H90000000,0,1,11,5,5,90,110,0\n\n[Events]\nFormat: Layer,Start,End,Style,Text"]
for s in S:
    vurgu = {sade(x) for x in s.get("vurgu", [])}; ob, g = [], []
    for w in s["kelime"]:
        g.append(w)
        if len(g) == 3 or re.search(r"[.,!?]$", w[0]) or sum(len(x[0]) for x in g) > 15: ob.append(g); g = []
    if g: ob.append(g)
    for i, g in enumerate(ob):
        son = ob[i + 1][0][1] if i + 1 < len(ob) else min(s["son"], s["ses_son"] + .12)
        for j, (_, bas) in enumerate(g):
            bit = g[j + 1][1] if j + 1 < len(g) else son
            yazi = " ".join(("{\\c&H20D4FF&\\fscx106\\fscy106}" if m == j else "{\\c&H5A5AFF&}" if sade(x) in vurgu and m < j else "{\\c&HFFFFFF&\\fscx100\\fscy100}") + x + "{\\fscx100\\fscy100}" for m, (x, _) in enumerate(g))
            gir = "{\\fad(50,0)\\fscx82\\fscy82\\t(0,90,\\fscx100\\fscy100)}" if j == 0 else ""
            ass.append(f"Dialogue: 0,{zaman(bas if j or i else s['bas'])},{zaman(bit)},A,{{\\pos(530,{s.get('yazi_y', 1230)})}}{gir}{yazi}")
(G / "alt.ass").write_text("\n".join(ass) + "\n")

y = ses[:, None] * .95 + fon * .5 + ef * .5; y = np.tanh(y * 1.1); y[-SR // 3:] *= np.linspace(1, 0, SR // 3)[:, None]
with wave.open(str(G / "ses.wav"), "wb") as w: w.setparams((2, 2, SR, 0, "NONE", "")); w.writeframes((y / abs(y).max() * 31000).astype("<i2").tobytes())
gir, fl, son = [], "[0:v]null[v0];", "v0"
for i, (a, b, tur) in enumerate(yer):
    gir += ["-loop", "1", "-framerate", str(FPS), "-t", f"{sure:.2f}", "-i", str(G / f"kart{i}.png")]; T = f"(t-{a:.3f})"
    if tur == "kart": konum, on = f"x='(W-w)/2-15':y='200-900*exp(-{T}*9)*cos({T}*9)+6*sin({T}*1.6)'", f"[{i+2}:v]format=rgba,null"
    else: konum, on = f"x='(W-w)/2-15':y='600-h/2+6*sin({T}*1.6)'", f"[{i+2}:v]format=rgba,scale=w='2*trunc(iw*(1+1.4*exp(-max(0,{T})*16))/2)':h=-2:eval=frame"
    fl += f"{on}[p{i}];[{son}][p{i}]overlay={konum}:enable='between(t,{a:.3f},{b:.3f})':eval=frame[v{i+1}];"; son = f"v{i+1}"
fl += f"[{son}]ass={G}/alt.ass:fontsdir={K}/sablon/font,format=yuv420p[v]"
o = C / f"{z['id']}.mp4"
kos("ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", G / "liste.txt", "-i", G / "ses.wav", *gir, "-filter_complex", fl, "-map", "[v]", "-map", "1:a", "-t", f"{sure:.2f}",
    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "9M", "-bufsize", "16M", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", o)
kos("ffmpeg", "-y", "-v", "error", "-ss", "1", "-i", o, "-frames:v", "1", C / f"{z['id']}.jpg")
Path(sys.argv[1]).write_text(json.dumps({k: ([{x: y for x, y in s.items() if x not in ("bas", "son", "ses_son", "kelime")} for s in S] if k == "sahneler" else v) for k, v in z.items()}, ensure_ascii=False, indent=1) + "\n")
print(o, f"{sure:.1f} sn, {o.stat().st_size / 1e6:.1f} MB")
