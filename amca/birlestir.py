"""Kareleri, sesi, altyazıyı, efekt ve müziği birleştirir. python birlestir.py icerik/x.json is cikti.mp4"""
import sys,json,shutil,subprocess as sp,numpy as np,soundfile as sf
from pathlib import Path
from scipy.signal import butter,sosfilt
from PIL import ImageFont
J=json.loads(Path(sys.argv[1]).read_text()); IS=Path(sys.argv[2]); CK=sys.argv[3]; KOK=Path(__file__).resolve().parent.parent; Z=json.loads((IS/'zaman.json').read_text()); SAH=J['sahneler']; T=Z[-1]['son']; SR=48000; FN=KOK/'sablon/font/ArchivoReel.ttf'
rng=np.random.default_rng(3)
# ---------- altyazı: tek satır, okunan kelime sarı ----------
BOY=110; f=ImageFont.truetype(str(FN),BOY); zam=lambda t:f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ES=J.get('yaz',{}); sat=[]
for s in Z:
    w=[list(x) for x in s['kelime']]
    for a,b in ES.items():
        h=a.split(); 
        for i in range(len(w)-len(h),-1,-1):
            if all(w[i+k][0].strip('.,!?:').lower()==h[k].lower() for k in range(len(h))): w[i:i+len(h)]=[[b+w[i+len(h)-1][0][len(w[i+len(h)-1][0].rstrip('.,!?:')):],w[i][1],w[i+len(h)-1][2]]]
    gr=[]; 
    for x in w:
        if gr and len(gr[-1])<4 and gr[-1][-1][0][-1] not in '.!?:,' and f.getlength(' '.join(q[0] for q in gr[-1]+[x]))<850: gr[-1].append(x)
        else: gr.append([x])
    for k in range(len(gr)-1,0,-1):   # tek kısa kelime satırda yalnız kalmasın
        if len(gr[k])==1 and len(gr[k][0][0])<5 and f.getlength(' '.join(q[0] for q in gr[k-1]+gr[k]))<870: gr[k-1]+=gr.pop(k)
    for k,g in enumerate(gr): sat.append((g,gr[k+1][0][1] if k+1<len(gr) else min(s['son'],g[-1][2]+.35)))
ass=f"""[Script Info]
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: y,Archivo Reel,{round(BOY*sum(f.getmetrics())/BOY)},&H00E2F0F8,&H00E2F0F8,&H00202A18,&H70101408,0,0,0,0,100,100,0,0,1,3,4,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
for g,son in sat:
    for i,(k,a,b) in enumerate(g):
        bs=a; bt=g[i+1][1] if i+1<len(g) else son; ps='' if i else r'\fscx90\fscy90\t(0,110,\fscx100\fscy100)'
        ass+=f"Dialogue: 0,{zam(bs)},{zam(bt)},y,,0,0,0,,{{\\pos(505,1446)\\blur0.6{ps}}}"+' '.join((r'{\c&H3CC0FF&}'+q[0]+r'{\c&HE2F0F8&}') if n==i else q[0] for n,q in enumerate(g))+'\n'
(IS/'alt.ass').write_text(ass)
# ---------- ses ----------
n=int((T+.05)*SR); v,sr=sf.read(IS/'ses.wav',dtype='float32'); assert sr==SR,sr
v=np.pad(v,(0,max(0,n-len(v))))[:n]; fx=np.zeros(n+SR*3); mz=np.zeros(n+SR*6); tt=lambda d:np.arange(int(d*SR))/SR
def ekle(b,t,x,g=1.): i=int(max(0,t)*SR); m=min(len(x),len(b)-i); b[i:i+m]+=x[:m]*g
def cin(): t=tt(1.4); return sum(a*np.sin(2*np.pi*q*t)*np.exp(-t*d) for q,a,d in((2380,.5,5),(3970,.35,7),(6120,.22,11),(8230,.1,16)))*np.minimum(1,t*1500)
def esinti(d=.34): t=tt(d); x=rng.normal(size=len(t)); lo=sosfilt(butter(2,[500,2600],'band',fs=SR,output='sos'),x); return lo*np.sin(np.pi*t/d)**2.4*.5
def tok(): t=tt(.22); return (np.sin(2*np.pi*(95*t+22*(1-np.exp(-t*50))/50*50/8))*np.exp(-t*26)+sosfilt(butter(2,[900,4200],'band',fs=SR,output='sos'),rng.normal(size=len(t)))*np.exp(-t*85)*.5)
def ates(d):   # alev uğultusu ve çıtırtı
    t=tt(d); y=sosfilt(butter(2,[90,700],'band',fs=SR,output='sos'),rng.normal(size=len(t)))*(.8+.3*np.sin(t*7)*np.sin(t*3.1))
    for _ in range(int(d*13)): i=rng.integers(0,max(1,len(t)-900)); y[i:i+900]+=rng.normal(size=900)*np.exp(-np.arange(900)/rng.uniform(40,220))*rng.uniform(.3,1.5)
    return y*np.minimum(1,np.minimum(t*12,(d-t)*8))
def parla():   # suyun buhara dönüp alevi patlatması
    t=tt(1.7); x=rng.normal(size=len(t)); return (sosfilt(butter(2,[70,900],'band',fs=SR,output='sos'),x)*1.1*np.exp(-t*2.2)+sosfilt(butter(2,[3000,9000],'band',fs=SR,output='sos'),x)*.35*np.exp(-t*3.2))*np.minimum(1,t*18)
def tel(q,d=1.6,par=.45):   # telli çalgı
    N=int(SR/q); b=sosfilt(butter(1,2600+par*3000,fs=SR,output='sos'),rng.uniform(-1,1,N)); y=np.zeros(int(d*SR)); y[:N]=b
    for i in range(N,len(y),N):
        a=y[i-N:i]; e=np.r_[y[i-N-1] if i>N else 0,a[:-1]]; m=min(N,len(y)-i); y[i:i+m]=(.4985*(a+e))[:m]
    return y*np.exp(-tt(d)*1.5)
ekle(fx,.0,cin(),.30); ekle(fx,.13,cin(),.20)
for k,(s,sb) in enumerate(zip(Z,SAH)):
    b=s['bas']; tip=sb['sablon']
    if k: ekle(fx,b-.16,esinti(),.30)
    if tip=='buyutec': ekle(fx,b+.5,esinti(.8),.20); ekle(fx,b+1.5,tok(),.20)
    if tip=='karsilastirma': ekle(fx,b+.6,esinti(.6),.22); ekle(fx,b+1.72,tok(),.42); ekle(fx,b+1.97,tok(),.42)
    if tip=='etiket': w=next((a for q,a,_ in s['kelime'] if q.lower().startswith('yerli')),b+2); ekle(fx,w-.5,esinti(.6),.25); ekle(fx,w+.12,cin(),.26)
    if tip=='kimlik': [ekle(fx,a+.02,tok(),.34) for q,a,_ in s['kelime'] if q.lower().startswith(('fotoğraf','imza','seri'))]
    if tip=='efsane': ekle(fx,b+sb.get('damga_an',(s['son']-b)*.62)-.02,tok(),.60)
    if tip in('adim','liste'): n_=len(sb['maddeler']); [ekle(fx,b+.27+q*(s['son']-b-.7)/n_,tok(),.32) for q in range(n_)]
    if tip=='ocak' or sb.get('ocak')=='alev':
        hl=sb.get('hal','alev'); d=s['son']-b; bl=lambda k,v: next((a for q,a,_ in s['kelime'] if q.lower().startswith(k)),b+v); kes=d if hl!='kapak' else min(d,bl('kapağı',.5)-b+1.45); ekle(fx,b,ates(kes),.16)
        if hl=='su': t0=max(b+.9,bl('buhar',1.4)); ekle(fx,b+.45,esinti(.5),.16); ekle(fx,t0-.05,parla(),.55)
        if hl=='dugme': ekle(fx,bl('ocağı',d*.55)+.35,tok(),.45)
        if hl=='kapak': ekle(fx,b+kes-.03,tok(),.55); ekle(fx,b+kes,cin()*.5,.18)
    if tip=='imza': ekle(fx,b+.25,cin(),.18); ekle(fx,s['son']-.62,cin(),.30); ekle(fx,s['son']-.49,cin(),.20)
bpm=96; vr=60/bpm; NT=lambda m:440*2**((m-69)/12)
MEL=[(0,62),(.5,65),(1,69),(1.5,67),(2,65),(3,64),(4,62),(4.5,64),(5,65),(6,60),(6.5,64),(7,62)]; BAS=[(0,38),(1.5,45),(2,38),(3,45),(4,36),(5.5,43),(6,41),(7,45)]
onb={}
def nt(m,d,p):
    if (m,p) not in onb: onb[(m,p)]=tel(NT(m),d,p)
    return onb[(m,p)]
for c in range(int(T/(8*vr))+1):
    for q,m in MEL:
        if c%2==0 or q not in(1.5,4.5,6.5): ekle(mz,(c*8+q)*vr+rng.uniform(0,.012),nt(m,1.6,.5),.30*rng.uniform(.8,1))
    for q,m in BAS: ekle(mz,(c*8+q)*vr,nt(m,1.4,.1),.42)
    for q in range(8): ekle(mz,(c*8+q)*vr,tok(),.10 if q%2 else .20)
mz=mz[:n]; fx=fx[:n]; mz*=np.minimum(1,np.arange(n)/SR/.4)*np.clip((T-np.arange(n)/SR)/.5,0,1)
z=np.sqrt(np.convolve(v*v,np.ones(4800)/4800,'same')); kis=np.convolve(np.clip(z/.04,0,1),np.ones(9600)/9600,'same'); mz*=.026/np.sqrt(np.mean(mz**2))*(1-.62*kis)
gec=int(.011*SR); L=v+fx*.55+mz; R=v+fx*.5+np.r_[np.zeros(gec),mz[:-gec]]*.95; sf.write(IS/'karisim.wav',np.stack([L,R],1)*.7,SR)
o=sp.run(['ffmpeg','-hide_banner','-i',IS/'karisim.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; o=json.loads(o[o.rindex('{'):])
ln=f"loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={o['input_i']}:measured_TP={o['input_tp']}:measured_LRA={o['input_lra']}:measured_thresh={o['input_thresh']}:offset={o['target_offset']}:linear=true"
# ---------- görüntü ----------
Y,X=np.mgrid[:1920,:1080]; from PIL import Image
al=np.clip((Y-1180)/330,0,1)**1.3*105; Image.fromarray(np.dstack([np.full((1920,1080,3),(10,22,18),np.uint8),al.astype(np.uint8)])).save(IS/'gecis.png')
kesim=[round(s['bas']*15) for s in Z]+[len(list((IS/'kare').glob('?????.png')))]; par=[]
def sahne(q):   # ara kareler yalnız sahne içinde üretilir
    i,(a,b)=q; p=IS/f's{i}.mkv'; d=IS/f'ara{i}'; shutil.rmtree(d,ignore_errors=True); d.mkdir()
    sp.run(['ffmpeg','-v','error','-y','-framerate','15','-start_number',str(a),'-i',IS/'kare/%05d.png','-frames:v',str(2*(b-a)),'-vf','tpad=stop_mode=clone:stop=2,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none','-start_number','0','-compression_level','1',d/'%05d.png'],check=True)
    for k in range(a,b):   # gerçek kareler ve çizilmiş ara kareler tahminin yerine geçer
        shutil.copy(IS/f'kare/{k:05d}.png',d/f'{2*(k-a):05d}.png'); h=IS/f'kare/{k:05d}_5.png'
        if h.exists(): shutil.copy(h,d/f'{2*(k-a)+1:05d}.png')
    sp.run(['ffmpeg','-v','error','-y','-framerate','30','-i',d/'%05d.png','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.55:3:3:0,format=yuv444p','-c:v','libx264','-crf','8','-preset','veryfast',p],check=True); shutil.rmtree(d); return f"file '{p.resolve()}'"
from concurrent.futures import ThreadPoolExecutor
par=list(ThreadPoolExecutor(4).map(sahne,enumerate(zip(kesim,kesim[1:]))))
(IS/'par.txt').write_text('\n'.join(par))
sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',IS/'par.txt','-i',IS/'gecis.png','-i',IS/'karisim.wav','-filter_complex',f"[0][1]overlay=format=auto,ass={IS/'alt.ass'}:fontsdir={FN.parent},noise=alls=3:allf=t,format=yuv420p[v];[2]{ln},aresample=48000[a]",'-map','[v]','-map','[a]','-c:v','libx264','-profile:v','high','-crf','18','-maxrate','9M','-bufsize','16M','-preset','medium','-r','30','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',CK],check=True); print('tamam',CK)
