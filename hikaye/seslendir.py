"""Metni iki karakterin sesiyle okur; ses.wav ve zaman.json yazar. python seslendir.py metin/x.json is_klasoru"""
import sys,json,re,subprocess as sp,difflib,hashlib,numpy as np,soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly
K=Path(__file__).resolve().parent; J=json.loads(Path(sys.argv[1]).read_text()); O=Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True)
sade=lambda s: re.sub(r'[^a-zçğıöşü0-9]','',s.replace('İ','i').replace('I','ı').lower())
def anahtar(s): return O/f"soz-{hashlib.sha1((s['kim']+s['soz']+s.get('ton','')+str(s.get('tohum',5))).encode()).hexdigest()[:10]}.wav"
gerek=[s for s in J['sahneler'] if not anahtar(s).exists()]
if gerek:
    import torch; torch.jit.script=lambda f=None,*a,**k: f
    from voxcpm import VoxCPM
    from huggingface_hub import snapshot_download
    m=VoxCPM.from_pretrained(snapshot_download('openbmb/VoxCPM2',revision='7936080b41163874f38610f46f438e2c0757f9fd'),load_denoiser=False,optimize=False)
    import librosa
    perde=lambda w,sr: float(np.nanmedian(librosa.pyin(librosa.resample(np.asarray(w,'float32'),orig_sr=sr,target_sr=16000),fmin=45,fmax=260 if s['kim']=='karga' else 550,sr=16000)[0]))
    ORTA={'karga':84,'kopek':300}; TARZ={'karga':'very deep, calm, slow, strong emphasis','kopek':'hurt, trembling, expressive'}   # karakterin perdesi cümleden cümleye kaymasın
    for s in gerek:
        iyi=None
        for d in range(5):
            torch.manual_seed(s.get('tohum',5)+d*11); w=m.generate(text='('+s.get('ton',TARZ[s['kim']])+')'+s['soz'],reference_wav_path=str(K/f"ses/{s['kim']}.wav")); r=m.tts_model.sample_rate; f=perde(w,r); u=len(w)/r/len(s['soz']); fark=abs(np.log2(f/ORTA[s['kim']]))+(1 if not .035<u<.13 else 0)
            if iyi is None or fark<iyi[0]: iyi=(fark,w,f)
            if fark<.19: break
        sf.write(anahtar(s),iyi[1],r); print('ses',s['kim'],round(len(iyi[1])/r,2),'sn, perde',round(iyi[2]),'deneme',d+1,flush=True)
from faster_whisper import WhisperModel
W=WhisperModel('small',device='cpu',compute_type='int8'); t=.35; satir=[]; sr=48000; par=[np.zeros(int(t*sr),'float32')]
for s in J['sahneler']:
    h=s.get('hiz',1); f=anahtar(s); g=O/'hiz.wav'; sp.run(['ffmpeg','-v','error','-y','-i',str(f),'-af',f'atempo={h}',str(g)],check=True)
    a,sr0=sf.read(g,dtype='float32'); a=resample_poly(a,sr,sr0).astype('float32') if sr0!=sr else a
    e=np.sqrt(np.convolve(a*a,np.ones(960)/960,'same')); k=np.where(e>.012)[0]; a=a[max(0,k[0]-int(.03*sr)):k[-1]+int(.12*sr)]; a[-960:]*=np.linspace(1,0,960); a=a*(.075/np.sqrt(np.mean(a[np.abs(a)>.01]**2))); sure=len(a)/sr
    seg,_=W.transcribe(resample_poly(a,1,3).astype('float32'),language='tr',word_timestamps=True); duy=[w for g in seg for w in g.words]; kel=s['soz'].split(); A=[sade(w) for w in kel]; B=[sade(w.word) for w in duy]; z=[None]*len(kel); son=0
    for i in range(len(A)):
        for j in range(son,min(len(B),i+5)):
            if difflib.SequenceMatcher(None,A[i],B[j]).ratio()>.7: z[i]=(duy[j].start,duy[j].end); son=j+1; break
    i=0
    while i<len(z):
        if z[i]: i+=1; continue
        j=i
        while j<len(z) and not z[j]: j+=1
        b=z[i-1][1] if i else .02; c=z[j][0] if j<len(z) else sure-.08; L=np.cumsum([0]+[len(x)+1 for x in A[i:j]])/sum(len(x)+1 for x in A[i:j])
        for q in range(i,j): z[q]=(b+(c-b)*L[q-i],b+(c-b)*L[q-i+1])
        i=j
    print(f"{s['kim']} {sure:.2f}s benzerlik {difflib.SequenceMatcher(None,''.join(A),''.join(B)).ratio():.2f} |",' '.join(w.word.strip() for w in duy))
    ara=s.get('ara',.4); satir.append(dict(bas=round(t,3),son=round(t+sure+ara,3),kelime=[[w,round(t+x,3),round(t+y,3)] for w,(x,y) in zip(kel,z)])); par+=[a,np.zeros(int(ara*sr),'float32')]; t+=sure+ara
v=np.concatenate(par); sf.write(O/'ses.wav',v,sr)
n=int(np.ceil(t*30)); g=np.array([np.sqrt(np.mean(v[max(0,int(i*sr/30)-600):int(i*sr/30)+1000]**2)) for i in range(n)]); g=np.clip((g-.012)/.13,0,1)**.75; y=g.copy()
for i in range(1,n): y[i]=y[i-1]+(g[i]-y[i-1])*(.75 if g[i]>y[i-1] else .45)
(O/'zaman.json').write_text(json.dumps(dict(sure=round(t,3),satir=satir,agiz=[round(float(x),3) for x in y]),ensure_ascii=False)); print('TOPLAM',round(t,2))
