"""Özgün müzik, yağmur, efekt ve sesi karıştırır; kareleri videoya çevirir. python birlestir.py metin/x.json is_klasoru cikti.mp4 [yalniz-ses]"""
import sys,json,subprocess as sp,numpy as np,soundfile as sf,mido
from pathlib import Path
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
J=json.loads(Path(sys.argv[1]).read_text()); IS=Path(sys.argv[2]); CK=sys.argv[3]; Z=json.loads((IS/'zaman.json').read_text()); S=Z['satir']; T=Z['sure']; SR=48000; rng=np.random.default_rng(J.get('tohum',3)); n=int(T*SR)
suz=lambda x,a,b,tip='band',d=2: sosfilt(butter(d,[a,b] if tip=='band' else a,tip,fs=SR,output='sos'),x)
son=S[-1]['bas']
# ---------- müzik: re minör piyano, viyolonsel, yaylılar; son söz ölçü başına denk gelir ----------
olc=max(4,round(son/(240/66))); BR=son/olc; TPB=480; tik=lambda t:int(round(t*TPB*2))  # 120 bpm: 1 sn = 960 tik
AK=[(38,[62,65,69]),(34,[62,65,70]),(41,[60,65,69]),(36,[60,64,67]),(43,[58,62,67]),(38,[57,62,65]),(34,[58,62,65]),(33,[57,61,64])]
UM=[(34,[58,62,65]),(41,[57,60,65]),(36,[60,64,67]),(38,[57,62,65])]   # sona doğru aydınlanan bölüm
dizi=[AK[i%8] for i in range(olc)]; dizi[-4:]=UM
if olc>4: dizi[-1]=(36,[60,64,70])
ol=[]
def not_(k,p,b,s,h): ol.append((b+rng.normal()*.008*(k==0),p,s,int(np.clip(h+rng.normal()*4,12,120)),k))
EZG=[[(0,74,.5),(.5,72,.25),(.75,70,.25)],[(0,69,.75),(.75,70,.25)],[(0,72,.5),(.5,69,.5)],[(0,67,1)],[(0,70,.5),(.5,69,.25),(.75,67,.25)],[(0,65,.75),(.75,67,.25)],[(0,65,.5),(.5,62,.5)],[(0,64,.5),(.5,61,.5)]]
for i,(bas,ak) in enumerate(dizi):
    b=i*BR; g=.55 if i<2 else .75 if i<olc-4 else .95
    not_(0,bas,b,BR*.98,52*g+10); not_(0,bas+12,b+BR*.5,BR*.45,38*g)
    for k,q in enumerate([ak[0],ak[1],ak[2],ak[1],ak[2],ak[1],ak[0],ak[1]]):
        if k or i: not_(0,q,b+BR*k/8,BR*.3,(44-6*(k%2))*g)
    if i%2==1 or i>=olc-4: not_(0,ak[2]+12,b+BR*.25*(1+i%3),BR*.6,46*g)
    if i>=max(2,olc//3):
        for o,p,u in EZG[i%8] if i<olc-4 else [(0,[74,72,72,77][i-olc+4],.6),(.6,[70,69,76,74][i-olc+4],.4)]: not_(1,p-12,b+o*BR,u*BR*1.02,74)
    for q in ak: not_(2,q,b,BR*1.03,30+26*i/olc)
for q in (41,48,57,60,65,69): not_(0,q,son+.02*(q%5),T-son,60); not_(2,q+(12 if q<50 else 0),son,T-son-.3,50)
not_(1,65,son,(T-son)*.8,66); not_(0,77,son+BR*.5,2,44); not_(0,81,son+BR*.75,2,38)
m=mido.MidiFile(ticks_per_beat=TPB); tr=mido.MidiTrack(); m.tracks.append(tr); ev=[]
for k,pr in ((0,0),(1,42),(2,48)): ev.append((0,0,mido.Message('program_change',channel=k,program=pr)));ev.append((0,0,mido.Message('control_change',channel=k,control=7,value=(105,78,62)[k])));ev.append((0,0,mido.Message('control_change',channel=k,control=10,value=(58,76,50)[k])))
for i in range(olc+1): ev.append((tik(i*BR+.04),3,mido.Message('control_change',channel=0,control=64,value=127))); ev.append((tik(i*BR),0,mido.Message('control_change',channel=0,control=64,value=0)))
for b,p,s,h,k in ol: b=max(0,b); ev.append((tik(b),2,mido.Message('note_on',channel=k,note=int(p),velocity=h))); ev.append((tik(b+s),1,mido.Message('note_off',channel=k,note=int(p))))
t0=0
for t,_,x in sorted(ev,key=lambda e:(e[0],e[1])): x.time=t-t0; t0=t; tr.append(x)
m.save(IS/'muzik.mid'); sp.run(['fluidsynth','-ni','-q','-g','.6','-r',str(SR),'-o','synth.reverb.active=1','-o','synth.reverb.room-size=.8','-o','synth.reverb.level=.7','-F',str(IS/'muzik.wav'),'/usr/share/sounds/sf2/FluidR3_GM.sf2',str(IS/'muzik.mid')],check=True,capture_output=True)
mz=sf.read(IS/'muzik.wav')[0][:n]; mz=np.pad(mz,((0,n-len(mz)),(0,0))); mz=np.stack([suz(mz[:,c],5200,0,'low',1) for c in (0,1)],1); mz/=np.sqrt(np.mean(mz**2))
# ---------- ses ----------
v=sf.read(IS/'ses.wav',dtype='float32')[0][:n]; v=np.pad(v,(0,n-len(v))); v=suz(v,65,0,'high')
ir=rng.normal(size=int(.5*SR))*np.exp(-np.arange(int(.5*SR))/SR*11); ir=suz(ir,300,4000); ir/=np.sqrt(np.sum(ir**2)); vs=v+fftconvolve(v,ir)[:n]*.07
zr=np.sqrt(np.convolve(v*v,np.ones(9600)/9600,'same')); d=np.clip(zr/.05,0,1); d=sosfiltfilt(butter(1,2.2,fs=SR,output='sos'),d); kis=1-.42*np.clip(d,0,1)
# ---------- yağmur ve efektler ----------
t=np.arange(n)/SR; plan=[]
for i,s in enumerate(S): plan+=[(ad,s['bas']+(s['son']-s['bas'])*o) for ad,o in J['sahneler'][i]['plan']]
plan=[(ad,b,plan[i+1][1] if i+1<len(plan) else T) for i,(ad,b) in enumerate(plan)]
x=rng.normal(size=(n,2)); yg=np.stack([suz(x[:,c],700,7500)*.7+suz(x[:,c],150,500)*.8 for c in (0,1)],1); yg/=np.sqrt(np.mean(yg**2))
s9=S[-2]; az=np.interp(t,[s9['bas'],s9['son']-1,son+.6],[1,.25,0]); 
for ad,a,b in plan:
    if ad in ('semsiye','asansor','yukari','kap','sofra','firin','kek','soba','radyo','radyo2','kurye','kurye2','sira','sira2','numara','priz','sigorta','priz2'): az*=1-.88*np.clip(np.minimum((t-a)/.12,(b-t)/.12),0,1)
fx=np.zeros((n+SR*3,2)); koy=lambda a,y,g,pan=0.: fx.__setitem__(slice(int(a*SR),int(a*SR)+len(y)),fx[int(a*SR):int(a*SR)+len(y)]+np.stack([y*g*(1-pan),y*g*(1+pan)],1))
for _ in range(int(son*9)):
    a=rng.uniform(0,son-.5)
    if az[int(a*SR)]<.3: continue
    q=np.arange(int(.07*SR))/SR; f=rng.uniform(900,2600); koy(a,np.sin(2*np.pi*(f+2500*q)*q)*np.exp(-q*70),rng.uniform(.002,.008),rng.uniform(-.8,.8))
q=np.arange(int(2.8*SR))/SR; gk=suz(rng.normal(size=len(q)),35,140)*np.minimum(1,q*3)*np.exp(-q*1.3); koy(0,gk/np.abs(gk).max(),.10)   # uzak gök gürültüsü
def civ(sd):
    r=np.random.default_rng(sd); o=np.zeros(int(.42*SR))
    for j in range(r.integers(2,5)):
        q=np.arange(int(.065*SR))/SR; f=r.uniform(2700,4300); y=np.sin(2*np.pi*(f*q+r.uniform(-9000,14000)*q*q))*np.sin(np.pi*q/.065)**1.5; i=int(j*.095*SR); o[i:i+len(y)]+=y
    return o
SK=S[-2]['kelime'][-1][2]
for ad,a,b in plan:
    if ad=='telefon':
        for o in (.3,.62): q=np.arange(int(.2*SR))/SR; koy(a+o,np.sign(np.sin(2*np.pi*155*q))*np.sin(np.pi*q/.2)**.4*(1+np.sin(2*np.pi*31*q)),.012)
        for o,f in ((.3,1318),(.42,1760)): q=np.arange(int(1.1*SR))/SR; koy(a+o,(np.sin(2*np.pi*f*q)+.3*np.sin(4*np.pi*f*q))*np.exp(-q*6),.035)
    if ad=='semsiye':
        for j in range(4): koy(a+.3+j*.75+rng.uniform(0,.3),civ(j),.006,rng.uniform(-.7,.7))
    if ad in ('asansor','yukari'):   # kapı motoru ve kat zili
        for o,u in ([(.5+2.7*j,.5) for j in range(4)] if ad=='asansor' else [(.85,1.1)]):
            if a+o+u>b: continue
            q=np.arange(int(u*SR))/SR; y=suz(rng.normal(size=len(q)),120,900); koy(a+o,y/np.abs(y).max()*np.sin(np.pi*q/u)**.5,.016)
            q=np.arange(int(.18*SR))/SR; koy(a+o+u,np.sin(2*np.pi*85*q)*np.exp(-q*28),.05)
        for o in ([] if ad=='asansor' else [2.15,2.7,3.25]):
            if a+o<b: q=np.arange(int(.9*SR))/SR; koy(a+o,(np.sin(2*np.pi*988*q)+.35*np.sin(2*np.pi*1976*q))*np.exp(-q*7),.022)
    # kısa sesler: (an, frekans, sönme, güç)
    for o,f,sn,gc in {'kek':[(2.3,1568,5,.02)],'kurye':[(.1,988,5,.018),(.32,784,5,.018)],'pazar':[(.7,240,30,.05),(1.4,200,30,.05)],'etiket':[(.7,1318,7,.02)],'sira':[(1.1,880,5,.022),(1.35,1175,5,.022)],'sira2':[(.7,880,5,.022),(.95,1175,5,.022)],'priz':[(.45+.6*j,190,40,.05) for j in range(4)],'sigorta':[(.58,95,14,.09),(.58,1900,60,.03)],'priz2':[(.6,190,40,.05),(1.1,1318,6,.018)]}.get(ad,[]):
        if a+o<b: q=np.arange(int(1.1*SR))/SR; koy(a+o,(np.sin(2*np.pi*f*q)+.35*np.sin(4*np.pi*f*q))*np.exp(-q*sn),gc)
    if ad in ('radyo','radyo2'):   # cızırtı; ikincisinde yayın netleşir
        q=np.arange(int((b-a)*SR))/SR; y=suz(rng.normal(size=len(q)),900,5200); y=y/np.abs(y).max()*np.minimum(1,np.minimum(q,(b-a)-q)/.12)*(.7+.3*np.sin(2*np.pi*3*q)); koy(a,y*(np.exp(-q*4) if ad=='radyo2' else 1),.03)
    if ad=='kap':   # buzluk uğultusu
        q=np.arange(int((b-a)*SR))/SR; koy(a,(np.sin(2*np.pi*50*q)+.5*np.sin(2*np.pi*100*q)+.25*np.sin(2*np.pi*150*q))*np.minimum(1,np.minimum(q,(b-a)-q)/.15),.007)
    if ad=='sofra':   # tabağın masaya konması
        q=np.arange(int(.5*SR))/SR; koy(a+1.1,(np.sin(2*np.pi*1870*q)+.6*np.sin(2*np.pi*3120*q)+.8*np.sin(2*np.pi*210*q))*np.exp(-q*22),.02)
    if ad=='kapiac':   # dükkân kapısının çanı
        for o,f in ((.5,2093),(.66,2637),(.86,2093),(1.05,2637)): q=np.arange(int(1.2*SR))/SR; koy(a+o,(np.sin(2*np.pi*f*q)+.4*np.sin(2*np.pi*f*2.76*q))*np.exp(-q*6),.014)
    if ad=='son':
        kes=S[-1]['kelime'][2][1]
        a=SK+2.1   # kuşlar ekranda belirince öter
        for j in range(9): 
            z=a+.05+j*(kes-a-.45)/9
            if kes-a>.6 and z>a: koy(z,civ(20+j),.012,(-.8,.7,-.3,.4,.9,-.6,.1,-.9,.5)[j])
mik=np.stack([vs,vs],1)+mz*(J.get('muzik',.0145)*kis*np.interp(t,[0,.4,son-.2,son+.8,T-.9,T],[.6,1,1,1.35,1.2,0]))[:,None]+yg*(.0060*az*(1-.3*np.clip(d,0,1)))[:,None]+fx[:n]
sf.write(IS/'karisim.wav',mik,SR); r=lambda y:round(20*np.log10(np.sqrt(np.mean(y**2))+1e-9),1); ko=d>.8; print('konuşma sırasında dB: ses',r(vs[ko]),'müzik+ortam',r((mik-np.stack([vs,vs],1))[ko]),'| ölçü',olc,round(240/BR),'bpm')
o=sp.run(['ffmpeg','-hide_banner','-i',str(IS/'karisim.wav'),'-af','loudnorm=I=-14:TP=-1.3:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; o=json.loads(o[o.rindex('{'):])
af=f"loudnorm=I=-14:TP=-1.3:LRA=11:measured_I={o['input_i']}:measured_TP={o['input_tp']}:measured_LRA={o['input_lra']}:measured_thresh={o['input_thresh']}:offset={o['target_offset']}:linear=true,aresample=48000"
if len(sys.argv)>4: sp.run(['ffmpeg','-v','error','-y','-i',str(IS/'karisim.wav'),'-af',af,str(IS/'son.wav')],check=True); sys.exit()
sp.run(['ffmpeg','-v','error','-y','-framerate','30','-i',str(IS/'kare/%05d.jpg'),'-i',str(IS/'karisim.wav'),'-af',af,'-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',CK],check=True)
print(sp.run(['ffmpeg','-hide_banner','-i',CK,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-420:])
