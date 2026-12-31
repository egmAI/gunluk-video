"""Metni iki karakterin sesiyle okur; ses.wav ve zaman.json yazar. python seslendir.py metin/x.json is_klasoru"""
import sys,json,re,subprocess as sp,difflib,hashlib,numpy as np,soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly
K=Path(__file__).resolve().parent; J=json.loads(Path(sys.argv[1]).read_text()); O=Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True)
sade=lambda s: re.sub(r'[^a-zçğıöşü0-9]','',s.replace('İ','i').replace('I','ı').lower())
an=lambda s:hashlib.sha1((s['kim']+s.get('oku',s['soz'])+str(s.get('tohum',5))).encode()).hexdigest()[:10]   # soyle.py ile aynı
import librosa
ORTA={'karga':95,'kopek':194}; TEMPO={'karga':4.9,'kopek':5.7}; ES={'karga':(.42,.68),'kopek':(.34,.58)}   # perde (Hz), hece/sn, virgül ve nokta duraklaması (sn): örnek türden ölçüldü
hece=lambda x:sum(c in 'aeıioöuü' for c in x.replace('I','ı').lower())
from faster_whisper import WhisperModel
W=WhisperModel('small',device='cpu',compute_type='int8'); t=.35; satir=[]; sr=48000; par=[np.zeros(int(t*sr),'float32')]
def kes(a):
    e=np.sqrt(np.convolve(a*a,np.ones(960)/960,'same')); k=np.where(e>.05*np.percentile(e,95))[0]; return a[max(0,k[0]-int(.03*sr)):k[-1]+int(.12*sr)]
def sec(s):
    # altı okumadan en anlaşılır, temposu ve perdesi karaktere en uygun, en canlı olanı seç
    iyi=None; hd=''.join(sade(w) for w in s['soz'].split())
    for f in sorted(O.glob(f'al-{an(s)}-*.wav')):
        a=kes(sf.read(f,dtype='float32')[0]); q=resample_poly(a,1,3).astype('float32'); w=[x for g in W.transcribe(q,language='tr',word_timestamps=True,beam_size=1)[0] for x in g.words]
        if not w: continue
        bz=difflib.SequenceMatcher(None,hd,''.join(sade(x.word) for x in w)).ratio(); e=librosa.feature.rms(y=a,frame_length=1920,hop_length=480)[0]; kon=(e>.06*np.percentile(e,95)).sum()*.01; tm=hece(s['soz'])/kon
        p=librosa.pyin(q,fmin=55,fmax=420,sr=16000,hop_length=320)[0]; p=p[~np.isnan(p)]; od=np.median(p); cn=12*np.log2(np.percentile(p,90)/np.percentile(p,10))
        pu=14*max(0,.97-bz)+1.6*abs(np.log2(tm/TEMPO[s['kim']]))+3*max(0,abs(np.log2(od/ORTA[s['kim']]))-.08)-.05*min(cn,12)
        if iyi is None or pu<iyi[0]: iyi=(pu,a,tm,od,cn,f.name[-5])
    pu,a,tm,od,cn,no=iyi; h=float(np.clip(TEMPO[s['kim']]/tm,.92,1.1))*s.get('hiz',1); print('okuma',no,'tempo %.1f perde %.0f canlılık %.1f hız x%.2f'%(tm,od,cn,h),flush=True); return a,h
def es_ver(a,kel,kim):
    # noktalama yerindeki sessizliği karakterin ölçülü duraklamasına getir
    w=[x for g in W.transcribe(resample_poly(a,1,3).astype('float32'),language='tr',word_timestamps=True)[0] for x in g.words]
    if len(w)!=len(kel): print('  uyarı: duraklama ayarı atlandı',len(w),len(kel)); return a
    e=np.sqrt(np.convolve(a*a,np.ones(720)/720,'same')); esik=.06*np.percentile(e,95); par=[]; son=0
    for i,k in enumerate(kel[:-1]):
        if k[-1] not in ',.?!': continue
        m=int((w[i].end+w[i+1].start)/2*sr); l,r=max(son,m-int(.22*sr)),min(len(a),m+int(.22*sr)); c=l+int(np.argmin(e[l:r])); x=y=c
        while x>son and e[x]<esik: x-=48
        while y<len(a)-1 and e[y]<esik: y+=48
        if y-x<960: x,y=c,c
        x=min(x+int(.05*sr),c) if x<c else c; y=max(y-int(.03*sr),c) if y>c else c
        p=a[son:x].copy(); f=min(480,len(p)); p[-f:]*=np.linspace(1,0,f); par+=[p,np.zeros(int(ES[kim][k[-1]!=',']*sr)-int(.08*sr),'float32')]; son=min(y,len(a)-1)
    q=a[son:].copy(); q[:240]*=np.linspace(0,1,240); return np.concatenate(par+[q]).astype('float32')
for s in J['sahneler']:
    a,h=sec(s); g=O/'hiz.wav'; sf.write(g,a,sr); sp.run(['ffmpeg','-v','error','-y','-i',str(g),'-af',f'atempo={h}',str(O/'hiz2.wav')],check=True); a=kes(sf.read(O/'hiz2.wav',dtype='float32')[0]); a=es_ver(a,s['soz'].split(),s['kim'])
    a[-960:]*=np.linspace(1,0,960); a=a*(.075/np.sqrt(np.mean(a[np.abs(a)>.01]**2))); sure=len(a)/sr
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
