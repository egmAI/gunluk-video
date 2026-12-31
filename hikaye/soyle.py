"""Her cümle için birkaç okuma üretir (ZONOS3-Mini, Apache-2.0). python soyle.py metin/x.json is_klasoru ; ses/kopek.wav ve ses/karga.wav bizim özgün seslerimiz"""
import sys,json,hashlib,torch,numpy as np,soundfile as sf,torchaudio.functional as F
from pathlib import Path
K=Path(__file__).resolve().parent; J=json.loads(Path(sys.argv[1]).read_text()); O=Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True); N=6
PLAK={'kopek':3,'karga':-1.5}   # yarım ton: perde ve gövde birlikte değişir, bozulma olmaz
HIZ={'kopek':11.5,'karga':12.5} # örnek türün ölçülen temposu: köpek ~5,7, karga ~4,9 hece/sn
an=lambda s:hashlib.sha1((s['kim']+s.get('oku',s['soz'])+str(s.get('tohum',5))).encode()).hexdigest()[:10]
g=[s for s in J['sahneler'] if not (O/f'al-{an(s)}-{N-1}.wav').exists()]
if g:
    from transformers import AutoProcessor,Zonos3MiniForConditionalGeneration as Z
    torch.set_num_threads(4); I='Zyphra/ZONOS3-Mini'; p=AutoProcessor.from_pretrained(I); m=Z.from_pretrained(I,dtype=torch.float32).eval()
    for s in g:
        k=s['kim']; c=[[{"role":"user","content":[{"type":"audio","url":str(K/f'ses/{k}.wav')},{"type":"text","text":s.get('oku',s['soz'])}]}]]*2
        torch.manual_seed(s.get('tohum',5)); i=p.apply_chat_template(c,tokenize=True,return_dict=True,processor_kwargs={"language":"tr","text_normalization":False,"condition_values":{"speaking_rate":s.get("konusma",HIZ[k]),"fmax":20000.}})
        t=[]
        for b in range(N//2):
            with torch.inference_mode(): o=m.generate(**i,return_dict_in_generate=True)
            q=[str(O/f'ham{b}{j}.wav') for j in range(2)]; p.save_audio(p.decode(o.audio_sequences,o.sequences),q); t+=q
        for j,f in enumerate(t):
            y,sr=sf.read(f,dtype='float32'); y=y if y.ndim==1 else y[:,0]; o2=int(round(sr*2**(PLAK[k]/12)/100)*100); sf.write(O/f'al-{an(s)}-{j}.wav',F.resample(torch.tensor(y),o2,48000).numpy(),48000); Path(f).unlink()
        print('okundu',k,s['soz'][:30],flush=True)
