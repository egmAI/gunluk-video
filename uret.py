"""Kullanım: python3 uret.py icerik/001-tarih-farki.json  ->  cikti/<id>.mp4 + <id>.jpg"""
import os,json,sys,subprocess,wave,warnings,shutil
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
import ses as sesler
K=Path(__file__).resolve().parent; FPS=30
z=json.loads(Path(sys.argv[1]).read_text()); C=Path(os.environ.get("CIKTI") or K/"cikti"); G=C/"gecici"
shutil.rmtree(G,ignore_errors=True); G.mkdir(parents=True)
v=sesler.ac(os.environ.get("SES") or json.loads((K/"ayarlar.json").read_text())["ses"])
SR=None
def oku(m):
    global SR
    a,SR,kb=v.oku(m); i=np.where(abs(a)>.012)[0]; p=max(0,i[0]-SR//110)
    return a[p:i[-1]+SR//24],kb and [max(0,x-p/SR) for x in kb]
t=.12; ses=[]; vurus=[]
for s in z["sahneler"]:
    s["bas"]=0 if not ses else t-.12; s["parca"]=[]
    for m in s["metin"]:
        a,kb=oku(m); d=len(a)/SR; ses.append((t,a)); ws=m.split(); L=[len(w)+2 for w in ws]; k=[];c=0
        for j,(w,l) in enumerate(zip(ws,L)): k.append({"w":w,"bas":t+(kb[j] if kb else d*c/sum(L))}); c+=l
        s["parca"].append({"bas":t,"kelime":k}); t+=d+.13
    t+=.12; s["son"]=t-.12; vurus.append(s["bas"])
sure=t+.9; z["sahneler"][-1]["son"]=sure; z["sure"]=sure
# ses karışımı: anlatım + kodla üretilmiş ritim (telifsiz)
n=int(sure*SR); x=np.zeros(n); mz=np.zeros(n); rng=np.random.default_rng(1)
def koy(b,at,a):
    i=int(at*SR); a=a[:max(0,n-i)]; b[i:i+len(a)]+=a
for at,a in ses: koy(x,at,a)
x*=.85/abs(x).max(); q=np.arange(int(.5*SR))/SR; bt=60/104
kick=np.sin(2*np.pi*(48*q+6*(1-np.exp(-q*30))))*np.exp(-q*9)
hat=rng.normal(size=len(q))*np.exp(-q*70); nota=[55,55,65.4,49]
for i in range(int(sure/bt*2)):
    at=i*bt/2
    if i%4==0: koy(mz,at,.5*kick)
    if i%2: koy(mz,at,.07*hat)
    f=nota[i//8%4]*(2 if i%8 in(3,6) else 1)*2
    if i%8 in(0,3,5,6): koy(mz,at,.28*np.sin(2*np.pi*f*q)*np.exp(-q*7))
for b in vurus[1:]: koy(mz,b,.35*np.convolve(rng.normal(size=int(.23*SR)),np.ones(SR//1800)/(SR//1800),"same")*np.hanning(int(.23*SR)))
y=np.clip(x+mz*.26,-1,1)
with wave.open(str(G/"ses.wav"),"wb") as w: w.setparams((1,2,SR,0,"NONE","")); w.writeframes((y*32000).astype("<i2").tobytes())
(G/"zaman.json").write_text(json.dumps(z,ensure_ascii=False)); print(f"süre {sure:.1f} sn")
P=4; ps=[subprocess.Popen(["node",str(K/"kare.js"),str(G),str(i),str(P),str(FPS)]) for i in range(P)]
if any([p.wait() for p in ps]): sys.exit("kare üretimi başarısız")
o=C/f"{z['id']}.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i",str(G/"%05d.jpg"),"-i",str(G/"ses.wav"),"-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p","-vf","scale=out_color_matrix=bt709:out_range=tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-af","loudnorm=I=-14:TP=-1.5","-ar","44100","-c:a","aac","-b:a","160k","-movflags","+faststart",str(o)],check=True)
shutil.copy(G/"00030.jpg",C/f"{z['id']}.jpg"); print(o)
