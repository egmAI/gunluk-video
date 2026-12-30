"""Metni Tecrübe Amca'nın sesiyle okur, kelime zamanlarını çıkarır. python seslendir.py icerik/x.json is_klasoru"""
import sys,json,re,difflib,hashlib,numpy as np,soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly
K=Path(__file__).resolve().parent; J=json.loads(Path(sys.argv[1]).read_text()); O=Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True)
sade=lambda s: re.sub(r'[^a-zçğıöşü0-9]','',s.replace('İ','i').replace('I','ı').lower())
def anahtar(s): return O/f"soz-{hashlib.sha1((s+str(J.get('tohum',5))).encode()).hexdigest()[:10]}.wav"
gerek=[s['soz'] for s in J['sahneler'] if not anahtar(s['soz']).exists()]
if gerek:
    import torch; torch.jit.script=lambda f=None,*a,**k: f
    from voxcpm import VoxCPM
    from huggingface_hub import snapshot_download
    m=VoxCPM.from_pretrained(snapshot_download('openbmb/VoxCPM2',revision='7936080b41163874f38610f46f438e2c0757f9fd'),load_denoiser=False,optimize=False)
    for s in gerek:
        torch.manual_seed(J.get('tohum',5)); w=m.generate(text=s,reference_wav_path=str(K/'ses/amca.wav')); sf.write(anahtar(s),w,m.tts_model.sample_rate); print('ses',len(w)/m.tts_model.sample_rate,flush=True)
from faster_whisper import WhisperModel
W=WhisperModel('small',device='cpu',compute_type='int8'); t=.0; cikti=[]; parca=[]; uyari=[]
for s in J['sahneler']:
    a,sr=sf.read(anahtar(s['soz']),dtype='float32'); e=np.sqrt(np.convolve(a*a,np.ones(960)/960,'same')); k=np.where(e>.012)[0]; a=a[max(0,k[0]-int(.03*sr)):k[-1]+int(.10*sr)]; a[-480:]*=np.linspace(1,0,480); a=a*(.075/np.sqrt(np.mean(a[np.abs(a)>.01]**2))); sure=len(a)/sr
    seg,_=W.transcribe(resample_poly(a,1,sr//16000).astype('float32'),language='tr',word_timestamps=True); duy=[w for g in seg for w in g.words]; kel=s['soz'].split(); A=[sade(w) for w in kel]; B=[sade(w.word) for w in duy]
    z=[None]*len(kel)
    for i in range(len(A)):
        for j in range(max(0,i-4),min(len(B),i+5)):
            if z[i] is None and difflib.SequenceMatcher(None,A[i],B[j]).ratio()>.7 and (not [q for q in z[:i] if q] or duy[j].start>=max(q[1] for q in z[:i] if q)-.05): z[i]=(duy[j].start,duy[j].end)
    i=0
    while i<len(z):   # duyulmayan kelimeleri harf sayısına göre aralığa yay
        if z[i]: i+=1; continue
        j=i
        while j<len(z) and not z[j]: j+=1
        b=z[i-1][1] if i else .02; c=z[j][0] if j<len(z) else sure-.08; L=np.cumsum([0]+[len(x)+1 for x in A[i:j]])/sum(len(x)+1 for x in A[i:j])
        for q in range(i,j): z[q]=(b+(c-b)*L[q-i],b+(c-b)*L[q-i+1])
        i=j
    oran=difflib.SequenceMatcher(None,''.join(A),''.join(B)).ratio(); print(f"{sure:.2f}s benzerlik {oran:.2f} |",' '.join(w.word.strip() for w in duy)); 
    bos=s.get('ara',.16); cikti.append(dict(bas=round(t,3),son=round(t+sure+bos,3),kelime=[[w,round(t+x,3),round(t+y,3)] for w,(x,y) in zip(kel,z)])); parca+= [a,np.zeros(int(bos*sr),'float32')]; t+=sure+bos
sf.write(O/'ses.wav',np.concatenate(parca),sr); (O/'zaman.json').write_text(json.dumps(cikti,ensure_ascii=False)); print('TOPLAM',round(t,2))
