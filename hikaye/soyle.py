"""Her cümle için birkaç okuma üretir (VoxCPM2, Apache-2.0). python soyle.py metin/x.json is_klasoru
Temel sesler proje dosyalarında durur (izinli, depoya konmaz); `duygu` alanı okumanın ruh hâlini seçer: kopek kirgin|savunma|aci|sevgi, karga gercek|ogut|kapanis"""
import sys,json,hashlib,os,torch,time,numpy as np,soundfile as sf,torchaudio.functional as F
from pathlib import Path
R=Path(os.environ.get('SESLER','/mnt/project-files/sesler/temel-sesler')); J=json.loads(Path(sys.argv[1]).read_text()); O=Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True); N=4
PLAK={'kopek':-2,'karga':-1}   # yarım ton: perde ve gövde birlikte değişir; ses kaynağın aynısı olmaz
def an(s): return hashlib.sha1('|'.join(map(str,('v2',s['kim'],s.get('oku',s['soz']),s['duygu'],s.get('tohum',5)))).encode()).hexdigest()[:10]
if __name__=='__main__':
    g=[(s,j) for s in J['sahneler'] for j in range(N) if not (O/f'al-{an(s)}-{j}.wav').exists()]
    if g:
        torch.jit.script=lambda f=None,*a,**k: f
        import voxcpm.model.voxcpm2 as V
        if 'avx512_bf16' not in open('/proc/cpuinfo').read(): V.pick_runtime_dtype=lambda d,x:'float32'
        from voxcpm import VoxCPM
        from huggingface_hub import snapshot_download
        m=VoxCPM.from_pretrained(snapshot_download('openbmb/VoxCPM2',revision='7936080b41163874f38610f46f438e2c0757f9fd'),load_denoiser=False,optimize=False); r=m.tts_model.sample_rate
        for s,j in g:
            k=s['kim']; q=R/f"{k}-{s['duygu']}"; torch.manual_seed(s.get('tohum',5)+j*11); t=time.time()
            w=np.asarray(m.generate(text=s.get('oku',s['soz']),prompt_wav_path=f'{q}.wav',prompt_text=Path(f'{q}.txt').read_text(),reference_wav_path=str(R/f'{k}.wav')),'float32')
            y=F.resample(torch.tensor(w),int(round(r*2**(PLAK[k]/12)/100)*100),48000).numpy(); f=O/f'al-{an(s)}-{j}.wav'; sf.write(str(f)+'.tmp',y,48000,format='WAV'); os.replace(str(f)+'.tmp',f); print('okundu',j,k,s['soz'][:26],round(time.time()-t),'sn',flush=True)
