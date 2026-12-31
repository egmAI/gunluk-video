"""Hayvan mırıltısı: her sözü aynı hece ritminde m/n'li anlamsız sese çevirir, kendi ürettiğimiz tınıyla okur, yumuşatır. python mirilti.py metin/x.json is_klasoru"""
import sys,json,re,hashlib,subprocess as sp,numpy as np,soundfile as sf
from pathlib import Path
K=Path(__file__).resolve().parent; J=json.loads(Path(sys.argv[1]).read_text()); O=Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True); SR=48000
UN='aeıioöuü'
def mir(soz):   # "Beni sadece" -> "Meni namene"
    c=[]
    for w in soz.split():
        son=re.search(r'[.,!?]+$',w); h=re.sub(r'[^a-zçğıöşü]','',w.replace('İ','i').replace('I','ı').lower()); o='';n=0
        for i,q in enumerate(h):
            if q in UN: o+=('mnm'[(n+len(h))%3] if (not o or o[-1] in UN) else '')+q; n+=1
            elif i==len(h)-1 and n: o+='m' if q in 'mbpvfulr' else ''
        c.append(o+(son.group() if son else ''))
    return ' '.join(c)
AYAR={'kopek':dict(ref='mirilti-kopek.wav',ton='humming softly, curious, sweet, gentle, small animal',pit=3.0,lp=3000,orta=195),'karga':dict(ref='mirilti-karga.wav',ton='humming low, calm, warm, thoughtful',pit=0,lp=2100,orta=92)}
def ad(s): return O/f"mir-{hashlib.sha1((s['kim']+s['soz']+str(AYAR[s['kim']])).encode()).hexdigest()[:10]}.wav"
ger=[s for s in J['sahneler'] if not ad(s).exists()]
if ger:
    import torch,librosa; torch.jit.script=lambda f=None,*a,**k:f
    import voxcpm.model.voxcpm2 as _v
    if 'avx512_bf16' not in Path('/proc/cpuinfo').read_text(): _v.pick_runtime_dtype=lambda d,x:'float32'
    from voxcpm import VoxCPM; from huggingface_hub import snapshot_download
    m=VoxCPM.from_pretrained(snapshot_download('openbmb/VoxCPM2',revision='7936080b41163874f38610f46f438e2c0757f9fd'),load_denoiser=False,optimize=False)
    for s in ger:
        a=AYAR[s['kim']]; t=mir(s['soz']); hece=sum(q in UN for q in t); iyi=None
        for d in range(3):
            torch.manual_seed(5+d*9); w=np.asarray(m.generate(text=f"({a['ton']}){t}",reference_wav_path=str(K/'ses'/a['ref']),max_len=int(hece*2.6+14)),'float32'); r=m.tts_model.sample_rate
            y=librosa.resample(w,orig_sr=r,target_sr=16000); f=librosa.pyin(y,fmin=55,fmax=450,sr=16000)[0]; g=f[~np.isnan(f)]; p=float(np.median(g))*2**(a['pit']/12) if len(g)>9 else 1; u=len(w)/r/hece; far=abs(np.log2(p/a['orta']))+2*max(0,abs(np.log2(u/.2))-.5)+max(0,.6-len(g)/max(1,len(f)))
            if iyi is None or far<iyi[0]: iyi=(far,w,p,u)
            if far<.35: break
        sf.write(O/'ham.wav',iyi[1],r); sp.run(['ffmpeg','-v','error','-y','-i',str(O/'ham.wav'),'-af',f"rubberband=pitch={2**(a['pit']/12)}:pitchq=quality:formant=shifted,highpass=f=70,lowpass=f={a['lp']}:p=1,lowpass=f={a['lp']*1.6}:p=1,aresample={SR}",str(ad(s))],check=True); print(s['kim'],'|',t,'| sn',round(len(iyi[1])/r,2),'perde',round(iyi[2]),'hece',round(iyi[3],2),'puan',round(iyi[0],2),flush=True)
t=.35; satir=[]; par=[np.zeros(int(t*SR),'float32')]
for s in J['sahneler']:
    a=sf.read(ad(s),dtype='float32')[0]; e=np.sqrt(np.convolve(a*a,np.ones(960)/960,'same')); k=np.where(e>.08*e.max())[0]; a=a[max(0,k[0]-1400):k[-1]+3800]; a[:900]*=np.linspace(0,1,900); a[-2800:]*=np.linspace(1,0,2800); a=a*(.062/np.sqrt(np.mean(a[np.abs(a)>.1*np.abs(a).max()]**2))); sure=len(a)/SR; oku=len(s['soz'])/17+.5; ara=s.get('ara',.4)+max(.2,oku-sure)
    kel=s['soz'].split(); ag=np.cumsum([0]+[len(x)+1+(3 if x[-1] in '.,' else 0) for x in kel]); z=.04+(sure-.1)*ag/ag[-1]
    satir.append(dict(bas=round(t,3),son=round(t+sure+ara,3),kelime=[[w,round(t+z[i],3),round(t+z[i+1],3)] for i,w in enumerate(kel)])); par+=[a,np.zeros(int(ara*SR),'float32')]; t+=sure+ara
v=np.concatenate(par); sf.write(O/'ses.wav',v,SR); n=int(np.ceil(t*30)); g=np.array([np.sqrt(np.mean(v[max(0,int(i*SR/30)-600):int(i*SR/30)+1000]**2)) for i in range(n)]); g=np.clip((g-.012)/.10,0,1)**.8*.62; y=g.copy()
for i in range(1,n): y[i]=y[i-1]+(g[i]-y[i-1])*(.7 if g[i]>y[i-1] else .45)
(O/'zaman.json').write_text(json.dumps(dict(sure=round(t,3),satir=satir,agiz=[round(float(x),3) for x in y]),ensure_ascii=False)); print('TOPLAM',round(t,2))
