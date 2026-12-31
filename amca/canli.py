"""Tecrübe Amca sahnelerini çizer. python canli.py icerik/x.json is [kareler: 3,40 | hepsi] [genislik] [ornek]"""
import sys,json,math,os,time,random
from pathlib import Path
KOKD=Path(__file__).resolve().parent; AR=sys.argv[1:]; J=json.loads(Path(AR[0]).read_text()); IS=Path(AR[1]); KF=IS/'kare'; KF.mkdir(parents=True,exist_ok=True)
sys.argv=['model.py','-','100','16','{"agiz":0.12,"gul":0.35}']; __name__='canli'; exec(compile((KOKD/'model.py').read_text(),'model.py','exec'))
import soundfile as sf
from PIL import Image,ImageDraw,ImageFont
from scipy.spatial import cKDTree
FPS=15; ZM=json.loads((IS/'zaman.json').read_text()); SES,SR=sf.read(IS/'ses.wav',dtype='float32'); N=int(ZM[-1]['son']*FPS); SAH=J['sahneler']
yum=lambda x,a=0.,b=1.: (lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
yay=lambda x: 1-math.exp(-6.5*x)*math.cos(9*x) if x>0 else 0.   # yumuşak yaylanma
gur=lambda t,s: math.sin(t*1.1+s)*.5+math.sin(t*2.3+s*2.7)*.3+math.sin(t*3.7+s*1.3)*.2
# ---------- ağız ----------
SEK={'a':(.95,0),'e':(.66,0),'ı':(.42,0),'i':(.38,0),'o':(.68,.75),'ö':(.6,.8),'u':(.36,1),'ü':(.34,1)}
def agiz_izi():
    n=len(ZM) ; m=np.zeros((N+2,2)); w=np.zeros(N+2); ts=(np.arange(N+2)+.5)/FPS
    for s in ZM:
        for kel,a,b in s['kelime']:
            h=[c for c in kel.replace('İ','i').replace('I','ı').lower() if c.isalpha()]; ag=[2. if c in SEK else .8 for c in h]; L=np.cumsum([0]+ag)/sum(ag)
            for c,x,y in zip(h,L[:-1],L[1:]):
                k,d=SEK.get(c,(0.02,.1) if c in 'mbp' else (.12,0) if c in 'fv' else (.27,.15)); e=1.6 if c in 'mbp' else 1.; g_=np.exp(-((ts-(a+(b-a)*(x+y)/2))/max(.036,(b-a)*(y-x)*.6))**2)*e; m+=g_[:,None]*A([k,d]); w+=g_
    m/=np.maximum(w,.25)[:,None]; z=np.array([np.sqrt(np.mean(SES[int(max(0,(q-.04))*SR):int((q+.04)*SR)+1]**2)) for q in ts]); return 1.15*m[:,0]*np.clip(z/.055,0,1.12)**.6,m[:,1]
AGZ,DAR=agiz_izi()
rnd=random.Random(J['id']); KIRPMA=[]; q=.9
while q<N/FPS: KIRPMA.append(q); q+=rnd.uniform(1.7,3.6)
VUR=[(a,b) for s in ZM for kel,a,b in s['kelime'] if len(kel)>5 or kel[-1] in '!?:']
# ---------- kıl bağları ----------
tr=cKDTree(vb); T0={}
for o,yol in KILLAR:
    ad=o.name.split('.')[0]
    if ad in('biyik','sakal'): d_,ix=tr.query(yol[:,1],k=10); T0[o.name]=(o,yol,ix)
    elif ad=='kas': T0[o.name]=(o,yol,np.clip((np.abs(yol[:,0,0])-.1)/.48,0,1))
    elif ad=='kirpik': T0[o.name]=(o,yol,sum(1 for x in T0 if x.startswith('kirpik')))
P0=dict(P); LID0=[kap_v(i,GZ[i],1,P0)[1,8:-8] for i in(0,1)]; DZ0=[o.location.z for o in DIS]
def koy(o,v): o.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); o.data.update()
def kilkoy(o,y): o.data.attributes['position'].data.foreach_set('vector',y.astype(np.float32).ravel()); o.data.update_tag()
# ---------- gövde ve kol iskeleti ----------
def bagla(o,p): bpy.context.view_layer.update(); w=o.matrix_world.copy(); o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted(); o.matrix_world=w
def bos(ad,yer): o=bpy.data.objects.new(ad,None); COL.objects.link(o); o.location=yer; bpy.context.view_layer.update(); return o
DIR=Vector((1.74,-.40,-2.93)); GOV=bos('govde',(0,.1,-4.4)); SAG=bos('sag',DIR)
sagp=[*SAGB,SAGEL]; solp=[*SOLB,SOLEL]
for o in GOVDE:
    if o not in sagp+solp: bagla(o,GOV)
DIL2=Vector((-1.68,-.42,-3.04)); SOL=bos('sol',DIL2); bagla(SAG,GOV); bagla(SOL,GOV)
for o in sagp: bagla(o,SAG)
for o in solp: bagla(o,SOL)
CAYK=bos('cayk',cay.matrix_world.translation); bagla(CAYK,SOL); bagla(cay,CAYK)
kv0=np.empty(len(SAGKOL.data.vertices)*3,np.float32); SAGKOL.data.vertices.foreach_get('co',kv0); kv0=kv0.reshape(-1,3); qw=np.repeat(np.linspace(0,1,220),96); qw=np.clip((qw-.48)/.26,0,1); qw=(qw*qw*(3-2*qw))[:,None]
def tepe(o): v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); return v.reshape(-1,3)
sv0=tepe(SOLKOL)
def coz(P,t,kol=(0,0),sal=1.,kadeh=0.):
    v,ren,_=sekil(v0,P); koy(BAS,v); BAS.data.attributes['renk'].data.foreach_set('color',np.c_[ren,np.ones(len(v))].astype(np.float32).ravel()); dv=v-vb; dv=dv*np.minimum(1,.2/(np.linalg.norm(dv,axis=1,keepdims=True)+1e-9))
    for ad,(o,y,ix) in T0.items():
        if ad.startswith(('biyik','sakal')):
            d_=np.median(dv[ix],1)
            if ad.startswith('biyik'): b=np.abs(y[:,0,0])/.45; d_=d_*.35; d_[:,2]+=.07*(P['gul']-P0['gul'])*b**2-.012*P['agiz']
            kilkoy(o,y+d_[:,None])
        elif ad.startswith('kas'):
            b=ix; dz=(P['kasy']-P0['kasy'])*.09*np.sin(b*np.pi*.8+.4)-(P['kas']-P0['kas'])*.07*(1-b); kilkoy(o,y+np.c_[np.zeros(len(b)),-.25*dz,dz][:,None])
        else: kp=kap_v(ix,GZ[ix],1,dict(P,kapak=max(P['kapak'],P.get('kirp',0)*(ix==1))))[1,8:-8]-LID0[ix]; kilkoy(o,y+np.repeat(kp,2,0)[:,None])
    for o,i,ust in KAPM: koy(o,kap_v(i,GZ[i],ust,dict(P,kapak=max(P['kapak'],P.get('kirp',0)*(i==1)))).reshape(-1,3))
    for o,c in zip(GOZ,GZ): o.rotation_euler=(-P['bak'][1],0,P['bak'][0]-.05*np.sign(c[0]))
    ac=P['agiz']>.1
    for o,z in zip(DIS,DZ0): o.hide_render=not ac; o.location.z=z+.02*(P['agiz']-P0['agiz'])
    DIL.hide_render=not ac; DIL.location.z=-.655-.09*P['agiz']
    kafa.rotation_euler=P['bas']; R=Euler((kol[1],kol[0],0)).to_matrix(); SAG.rotation_euler=(kol[1],kol[0],0); p=kv0-A(DIR); koy(SAGKOL,A(DIR)+p*(1-qw)+(p@np.array(R).T)*qw)
    e_=Euler((-.42*kadeh,.10*kadeh,-.10*kadeh)); SOL.rotation_euler=e_; CAYK.rotation_euler=e_.to_matrix().inverted().to_euler(); p=sv0-A(DIL2); koy(SOLKOL,A(DIL2)+p*(1-qw)+(p@np.array(e_.to_matrix()).T)*qw)
    GOV.rotation_euler=(.006*gur(t,.3)*sal,.011*gur(t*.7,1.)*sal,.022*gur(t*.6,2.)*sal); GOV.scale=(1+.004*math.sin(t*1.9),1+.008*math.sin(t*1.9),1)
def poz(i,t,ifade):
    ix_=np.arange(len(AGZ)); a=float(np.interp(i,ix_,AGZ)); g0,k0,ky0={'ciddi':(.12,.35,.1),'guler':(.62,0,.40)}.get(ifade,(.42,0,.25)); kir=max([0]+[1-abs(t-q)/.10 for q in KIRPMA if abs(t-q)<.10]); v=max([0]+[yum(t,x-.10,x+.08)*(1-yum(t,x+.12,x+.50)) for x,_ in VUR])
    gz=.10*math.copysign(1,math.sin(t*1.3+1))*(abs(math.sin(t*.9))>.8)
    return dict(P0,agiz=.03+a,dar=float(np.interp(i,ix_,DAR))*.9,gul=g0+.12*gur(t,3),kas=k0*(1-.5*v),kasy=ky0+.75*v+.1*gur(t,5),kapak=min(1.08,.06-.10*v+kir*1.05),bak=[gz+.02*gur(t*2,7),.02*gur(t*2,9)],bas=[.03+.085*v+.035*gur(t*1.2,1)-.03*a,.045*gur(t*.9,4),-.04+.09*gur(t*.8,6)])
# ---------- basılı işler ----------
F=str(KOKD.parent/'sablon/font/ArchivoReel.ttf'); yz=lambda b: ImageFont.truetype(F,b); KREM=(246,238,220); KOYU=(28,44,40); SARI=(255,190,40); KIRMIZI=(196,48,36)
def ean(d,x,y,w,h,no='8690000000005'):
    L=['0001101','0011001','0010011','0111101','0100011','0110001','0101111','0111011','0110111','0001011']; G=[''.join('10'[int(c)] for c in s)[::-1] for s in L]; pr=['LLLLLL','LLGLGG','LLGGLG','LLGGGL','LGLLGG','LGGLLG','LGGGLL','LGLGLG','LGLGGL','LGGLGL'][int(no[0])]
    b='101'+''.join((L if p=='L' else G)[int(c)] for p,c in zip(pr,no[1:7]))+'01010'+''.join(''.join('10'[int(q)] for q in L[int(c)]) for c in no[7:])+'101'; m=w/95
    for i,c in enumerate(b):
        uz=i<3 or 45<=i<50 or i>=92
        if c=='1': d.rectangle([x+i*m,y,x+(i+1)*m-1,y+h+(m*5 if uz else 0)],fill=(18,18,20))
    f=yz(int(m*10.5)); yy=y+h+m*1.2
    d.text((x-m*8.5,yy),no[0],font=f,fill=(18,18,20))
    for j in range(6): d.text((x+m*(6.5+7*j),yy),no[1+j],font=f,fill=(18,18,20),anchor='mt'); d.text((x+m*(53.5+7*j),yy),no[7+j],font=f,fill=(18,18,20),anchor='mt')
def sig(d,t,f0,w):
    b=f0
    while yz(b).getlength(t)>w: b-=4
    return yz(b)
def arka(renk,W=1100,H=1560):
    im=Image.new('RGB',(W,H),renk); d=ImageDraw.Draw(im); d.rounded_rectangle([70,70,W-70,640],26,fill=KREM); f=yz(46); d.text((110,105),'Enerji ve besin öğeleri',font=f,fill=KOYU); f=yz(36)
    for i,(a,b) in enumerate([('Enerji','478 kcal'),('Yağ','19 g'),('Karbonhidrat','68 g'),('Şekerler','21 g'),('Lif','3,1 g'),('Protein','7,2 g'),('Tuz','0,7 g')]): y=190+i*60; d.line([110,y-8,W-110,y-8],fill=(170,160,140),width=2); d.text((110,y),a,font=f,fill=KOYU); d.text((W-110,y),b,font=f,fill=KOYU,anchor='ra')
    d.rounded_rectangle([70,720,W-70,1490],26,fill=(252,250,245)); ean(d,195,790,800,520); return np.asarray(im)/255.
def on(ad,renk,W=1100,H=1560,tip=0):
    im=Image.new('RGB',(W,H),renk); d=ImageDraw.Draw(im); d.rectangle([0,0,W,150],fill=KREM); d.text((W/2,75),'GÜNLÜK LEZZET',font=yz(52),fill=renk,anchor='mm'); d.text((W/2,360),ad,font=sig(d,ad,230,W-150),fill=KREM,anchor='mm'); rr=random.Random(tip)
    for x,y,r in((W*.33,900,250),(W*.68,1000,250),(W*.45,1230,250)):
        d.ellipse([x-r-8,y-r+14,x+r+8,y+r+26],fill=tuple(int(c*.7) for c in renk)); n=26
        if tip==0:
            for k in range(n): a=k*2*math.pi/n; d.ellipse([x+r*.93*math.cos(a)-34,y+r*.93*math.sin(a)-34,x+r*.93*math.cos(a)+34,y+r*.93*math.sin(a)+34],fill=(214,152,82))
            d.ellipse([x-r,y-r,x+r,y+r],fill=(222,163,92)); d.ellipse([x-r+38,y-r+38,x+r-38,y+r-38],outline=(188,122,58),width=9)
        else: d.rounded_rectangle([x-r,y-r*.8,x+r,y+r*.8],40,fill=(232,190,118),outline=(196,140,70),width=9)
        for _ in range(16): a=rr.uniform(0,6.28); q=r*.62*rr.random()**.5; d.ellipse([x+q*math.cos(a)-11,y+q*math.sin(a)-11,x+q*math.cos(a)+11,y+q*math.sin(a)+11],fill=(150,90,42))
    return np.asarray(im)/255.
def baski(ad,a,rg=.35,coat=.35):
    m=mat(ad,Roughness=rg,Coat_Weight=coat,Coat_Roughness=.2); d=D(m); tc_=d.n('ShaderNodeUVMap'); t=d.n('ShaderNodeTexImage',image=resim(ad,a)); d.l(tc_.outputs['UV'],t.inputs['Vector']); d.l(t.outputs['Color'],d.b.inputs['Base Color']); n=d.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=90; d.l(d.bump(n.outputs['Fac'],.06,.004),d.b.inputs['Normal']); return m
def levha(m,w,h,ust,yer,rot=(0,0,0)):   # yüzü -y'ye bakan baskılı düzlem
    me=bpy.data.meshes.new('levha'); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]); u=me.uv_layers.new(); 
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): u.data[i].uv=c
    me.materials.append(m); o=bpy.data.objects.new('levha',me); COL.objects.link(o); o.parent=ust; o.location=yer; o.rotation_euler=rot; return o
GRUP={}
def kutu3(ad,isim,renk,tip,w=1.5,h=2.13,dr=.55):
    g=bos(ad,(0,0,0)); m=mat(ad+'k',tuple((c/255)**2.2 for c in renk),Roughness=.4,Coat_Weight=.35); o=kutu((0,0,0),(w,dr,h),m,.022); o.parent=g; levha(baski(ad+'a',arka(renk)),w-.05,h-.05,g,(0,-dr/2-.0015,0)); levha(baski(ad+'o',on(isim,renk,tip=tip)),w-.05,h-.05,g,(0,dr/2+.0015,0),(0,0,math.pi)); return g
def hepsi(g): return [g]+[x for c in g.children for x in hepsi(c)]
def goster(g,ev):
    for o in hepsi(g): o.hide_render=not ev
def kart(ad,metin,w=1.35,h=.42,zemin=KREM,yazi=KOYU):
    W=1200; H=int(W*h/w); im=Image.new('RGB',(W,H),zemin); d=ImageDraw.Draw(im); sat=metin.split('\n'); f=yz(int(min(H*.62/len(sat),min(sig(d,s,400,W*.86).size for s in sat))))
    for i,s in enumerate(sat): d.text((W/2,H/2+(i-(len(sat)-1)/2)*f.size*1.12),s,font=f,fill=yazi,anchor='mm')
    g=bos(ad,(0,0,0)); o=kutu((0,.03,0),(w,.055,h),mat(ad+'k',tuple((c/255)**2.2 for c in zemin),Roughness=.7),.02); o.parent=g; levha(baski(ad,np.asarray(im)/255.,.7,0),w-.03,h-.03,g,(0,.001,0)); return g
Z0=-3.91
sol=next((s.get('sol') for s in SAH if s.get('sol')),{'ad':'BİSKÜVİ','damga':''}); sag=next((s.get('sag') for s in SAH if s.get('sag')),{'ad':'KRAKER','damga':''})
KA=kutu3('ka',sol['ad'],(186,52,38),0); KB=kutu3('kb',sag['ad'],(38,78,128),1); CA=kart('ca',sol['damga'].replace(': ',':\n')); CB=kart('cb',sag['damga'].replace(': ',':\n'))
# büyüteç
BUY=bos('buyutec',(0,0,0)); o=torna([(.40,-.06),(.46,-.06),(.475,0),(.46,.06),(.40,.06),(.40,-.06)],PIR,ust=BUY,k=20); o.rotation_euler=(math.pi/2,0,0)
r_=np.linspace(0,.41,30); e_=.075*(1-(r_/.41)**2)+.004; o=torna(np.r_[np.c_[r_,-e_],np.c_[r_,e_][::-1]],CAM,ust=BUY,k=40); o.rotation_euler=(math.pi/2,0,0); o.visible_shadow=False
o=tup([(.44*.7,0,-.44*.7),(.52*.7,0,-.52*.7),(.62*.7,0,-.62*.7)],.045,PIR,(1,1),1,32); bagla(o,BUY); o=tup([(.60*.7,0,-.60*.7),(.7*.7,0,-.7*.7),(1.1*.7,0,-1.1*.7),(1.52*.7,0,-1.52*.7),(1.56*.7,0,-1.56*.7)],lambda q:.075+.022*np.sin(q*np.pi)+.01*np.sin(q*9),AH,(1,1),1,40); bagla(o,BUY)
# market rafı, x=40'ta kendi ışığıyla
RAF=bos('raf',(40,0,0)); MET=mat('raf',(.72,.74,.74),Roughness=.35,Metallic=.0,Coat_Weight=.3); 
def rk(*a,**k): o=kutu(*a,**k); bagla(o,RAF); return o
rk((40,.9,-.10),(9,2.4,.14),MET); rk((40,-.32,-.18),(9,.10,.50),mat('ray',(.045,.17,.14),Roughness=.4),.02); rk((40,2.1,.6),(9,.1,9),mat('rafarka',(.42,.50,.47),Roughness=.8)); rk((40,.9,2.75),(9,2.4,.14),MET)
rk((40,.9,-2.86),(9,2.4,.14),MET); rk((40,-.32,-2.94),(9,.10,.50),bpy.data.materials['ray'],.02)
for i in range(6):
    r,ad,tp=[((186,52,38),sol['ad'],0),((38,78,128),sag['ad'],1)][i>=3]; w=1.12
    k=bpy.data.objects.new('rk',None); COL.objects.link(k); src=KA if i<3 else KB
    for c in src.children: q=c.copy(); COL.objects.link(q); q.parent=k
    for zk in(1.0,-1.75):
      if zk<0:
        k2=k; k=bpy.data.objects.new('rk',None); COL.objects.link(k)
        for c in (KB if i<3 else KA).children: q=c.copy(); COL.objects.link(q); q.parent=k
      k.location=(40-3.72+i*1.46+(.12 if i>=3 else 0),.35+.03*(i%2),zk-.03); k.scale=(.92,)*3; k.rotation_euler=(0,0,math.pi+.03*math.sin(i*5)); bagla(k,RAF)
def etiket_tex(ad,vurgu):
    W,H=1500,880; im=Image.new('RGB',(W,H),(252,250,244)); d=ImageDraw.Draw(im); d.rectangle([0,0,W,120],fill=KOYU); d.text((60,60),'RAF ETİKETİ',font=yz(56),fill=KREM,anchor='lm'); d.text((60,230),ad,font=yz(110),fill=KOYU,anchor='lm'); d.text((60,330),'300 g',font=yz(58),fill=(110,110,104),anchor='lm'); d.text((60,610),'42,50',font=yz(250),fill=KOYU,anchor='lm'); d.text((60,800),'Birim fiyat: 141,67 TL/kg',font=yz(46),fill=(110,110,104),anchor='lm')
    d.rounded_rectangle([890,330,1440,740],44,fill=KIRMIZI); a,*b=vurgu.split(' '); d.text((1165,465),a,font=sig(d,a,150,470),fill=(255,255,255),anchor='mm'); b=' '.join(b); d.text((1165,615),b,font=sig(d,b,150,470),fill=(255,255,255),anchor='mm'); return np.asarray(im)/255.
vur=next((s['vurgu'] for s in SAH if s.get('sablon')=='etiket'),'YERLİ ÜRETİM'); ETK=bos('etk',(39.9,-.42,-.16)); ETK.rotation_euler=(-.10,0,0); o=kutu((0,.02,0),(1.62,.03,.96),mat('etkk',(.9,.9,.88),Roughness=.3),.01); o.parent=ETK; levha(baski('etiket',etiket_tex(sol['ad'].capitalize().replace('i̇','i') if 0 else sol['ad'],vur),.4,.5),1.59,.933,ETK,(0,-.0005,0))
HAL=bos('halka',(0,0,0)); HAL.parent=ETK; HAL.location=(.442,-.03,-.10); o=torna([(.355,-.012),(.385,-.012),(.39,0),(.385,.012),(.355,.012),(.355,-.012)],mat('halka',(1,.42,.01),Roughness=.25,Coat_Weight=.6),ust=HAL,k=12); o.rotation_euler=(math.pi/2,0,0); o.scale=(1,1,1)
for k_,h_,g_,b_,c_ in(((37.4,-4.5,3.5),(40,.2,.3),330,(3,2),(1,.93,.84)),((43.6,-4.2,1.5),(40,.2,.2),110,(3,4),(.78,.9,1)),((40,-.2,2.55),(40,.6,.4),35,(7,.5),(1,.96,.88))): alan(k_,h_,g_,b_,c_)
AMCALAR=[o for o in hepsi(GOV)]; CAYLAR=hepsi(cay); ALT=bos('altlik',(0,0,0)); o=kutu((0,-2.75,Z0+.21),(2.62,.72,.42),ahsap('acik',(.60,.36,.17),(.36,.19,.08)),.03); o.parent=ALT; PROP=[KA,KB,CA,CB,BUY,ALT]
# elde tutulan kutu
# ---------- genel şablonlar: rakam, adim, liste, efsane (yalnızca JSON'daki yazıyla çalışır) ----------
OZEL={}
def ozel(k,sb):
    g=bos(f'oz{k}',(0,0,0)); tip=sb['sablon']; ic=[]
    if tip=='rakam':
        fo=bpy.data.fonts.load(F); cu=bpy.data.curves.new('rakam','FONT'); cu.font=fo; cu.body=sb['buyuk']; cu.align_x='CENTER'; cu.extrude=.16; cu.bevel_depth=.022; cu.bevel_resolution=4; cu.materials.append(mat('emaye',(.90,.40,.035),Roughness=.22,Coat_Weight=.8,Coat_Roughness=.05)); o=bpy.data.objects.new('rakam',cu); COL.objects.link(o); o.rotation_euler=(math.pi/2,0,0); bpy.context.view_layer.update(); ol=min(2.45/max(.1,o.dimensions.x),1.5/max(.1,o.dimensions.y)); o.scale=(ol,)*3; o.parent=g; ic.append(o)
        if sb.get('alt'): c=kart(f'ozk{k}',sb['alt'],2.1,.40); c.parent=g; ic.append(c); o=kutu((0,.02,.21),(2.62,.55,.42),ahsap('acik2',(.60,.36,.17),(.36,.19,.08)),.03); o.parent=g
    elif tip in('adim','liste'):
        n=len(sb['maddeler']); pano=kutu((0,.12,1.42),(2.55,.10,2.84),AH,.04); pano.parent=g; h=min(.62,2.5/n-.10)
        for q,a in enumerate(sb['maddeler']): c=kart(f'ozk{k}{q}',(f'{q+1}. ' if tip=='adim' else '')+a,2.25,h); c.parent=g; ic.append(c); c['z']=2.84-.20-h/2-q*(h+.10)
    elif tip=='efsane':
        c=kart(f'ozk{k}',sb['iddia']+'\n ',2.45,1.6); c.parent=g; dg=sb.get('damga','YANLIŞ'); im=Image.new('RGB',(1000,340),KREM); d=ImageDraw.Draw(im); d.rounded_rectangle([14,14,986,326],40,outline=KIRMIZI,width=26); d.text((500,170),dg,font=sig(d,dg,220,860),fill=KIRMIZI,anchor='mm'); s_=bos('damga',(0,0,0)); s_.parent=g; o=levha(baski(f'dm{k}',np.asarray(im)/255.,.7,0),1.7,.58,s_,(0,0,0)); ic=[c,s_]
    OZEL[k]=(g,ic)
for k_,sb_ in enumerate(SAH):
    if sb_['sablon'] in('rakam','adim','liste','efsane'): ozel(k_,sb_)
ELK=bos('elk',(0,0,0)); 
for c in KA.children: q=c.copy(); COL.objects.link(q); q.parent=ELK
ELK.location=(cay.matrix_world.translation.x+.06,cay.matrix_world.translation.y-.10,cay.matrix_world.translation.z-.22+.80); ELK.scale=(.66,)*3; ELK.rotation_euler=(0,0,.10); bagla(ELK,GOV)
if any(q.get('ocak') or q['sablon']=='ocak' for q in SAH): exec(compile((KOKD/'ocak.py').read_text(),'ocak.py','exec'))
ELDE=J.get('elde','kutu')!='yok'
if J.get('elde')=='kimlik' or any(q['sablon']=='kimlik' for q in SAH):
    exec(compile((KOKD/'kimlik.py').read_text(),'kimlik.py','exec'))
    if J.get('elde')=='kimlik':
        yr=ELK.matrix_world.copy()
        for c in list(ELK.children): bpy.data.objects.remove(c)
        for c in KML.children:
            if c.type=='MESH': q=c.copy(); COL.objects.link(q); q.parent=ELK; q.matrix_parent_inverse=Matrix.Translation((.0,0,-.36))@Matrix.Scale(.95,4)
def kamera(yer,hd,odak=None,f=.6,lens=70): cm.lens=lens; co.location=yer; co.rotation_euler=(Vector(hd)-Vector(yer)).to_track_quat('-Z','Y').to_euler(); cm.dof.focus_distance=(Vector(odak or hd)-Vector(yer)).length; cm.dof.aperture_fstop=f
ara=lambda a,b,q: tuple(x+(y-x)*q for x,y in zip(a,b))
def kur(i):
    t=i/FPS; n=next((k for k,s in enumerate(ZM) if t<s['son']-1e-6),len(ZM)-1); s=ZM[n]; sb=SAH[n]; u=t-s['bas']; L=s['son']-s['bas']; p=u/L; tip=sb['sablon']; am=tip in('giris','anlat','kapanis','imza')
    for o in AMCALAR: o.hide_render=not am
    for g in PROP: goster(g,False)
    for k_,(g,_) in OZEL.items(): goster(g,k_==n)
    goster(ELK,tip=='giris' and ELDE); 
    if tip=='giris' and ELDE:
        for o in CAYLAR: o.hide_render=True
    if am:
        P=poz(i,t,sb.get('ifade')); v_=max([0]+[yum(t,x-.16,x+.04)*(1-yum(t,x+.10,x+.55)) for x,_ in VUR]); kol=(.05*gur(t,8)-.10*v_,.06*gur(t*1.2,2)+.24-.30*v_)
        if tip=='giris': z=yum(u,L-1.55,L-1.25)*(1-yum(u,L-.25,L)); kol=(.03*gur(t,8)+.17*z*math.sin((u-L)*13),.04)
        if tip=='giris': y=yay(u*1.3); kol=(kol[0],kol[1]+.95*(1-y)); P['kasy']+=.5*(1-yum(u,.25,.7))
        kd=0.
        if tip=='imza': kd=yay(u-.15)*1.; w_=yum(u,L-.75,L-.62)*(1-yum(u,L-.32,L-.18)); P['kirp']=1.08*w_; kol=(.6*yum(u,0,.5),0); P['gul']=.6+.35*yum(u,L-1.2,L-.7)
        coz(P,t,kol,1.,kd)
        if tip=='giris': kamera(ara((.5,-13.4,-.55),(.35,-11.6,-.55),yum(p)),(0,-.3,-1.58),(0,-1.0,-.3))
        if tip=='giris' and sb.get('ocak'): kamera(ara((.5,-14.6,-.75),(.3,-13.0,-.9),yum(p)),(0,-.3,-1.95),(0,-1.6,-1.),1.2)
        elif tip=='giris': pass
        elif tip=='imza': kamera(ara((-.9,-11.6,-.5),(-.35,-10.6,-.5),yum(p)),(-.12,-.5,-1.28),(-.1,-1.1,-.3))
        elif tip=='anlat' and sb.get('ocak'): kamera(ara((-2.2,-13.2,-.8),(-1.3,-12.4,-.9),yum(p)),(.05,-.3,-1.85),(0,-1.6,-1.),1.2)
        elif tip=='anlat': kamera(ara((-2.1,-10.3,-.35),(-1.5,-9.7,-.3),yum(p)),(.36,-.4,-.80),(0,-1.0,0))
        else: kamera(ara((1.5,-11.4,-.45),(.6,-12.8,-.5),yum(p)),(.05,-.4,-1.38),(0,-1.0,-.2))
    if tip=='kimlik': kimlik_kur(u,L,s)
    if tip=='ocak': ocak_kur(sb['hal'],t,u,L,s)
    elif sb.get('ocak'): ocak_kur(sb['ocak'],t,u,L,s,tuple(sb.get('ocak_yer',(.0,-3.0,Z0))),sb.get('ocak_ol',.74),False)
    if tip=='buyutec':
        goster(KA,True); goster(BUY,True); KA.scale=(1,)*3; KA.location=(0,-2.7,Z0+1.075); KA.rotation_euler=(0,0,.30*(1-yum(u,0,1.1))+.04); q=yum(u,.35,1.55); hx,hz=-.60,Z0+.445; BUY.location=ara((2.3,-4.0,Z0+1.3),(hx+.10+.12*yum(u,1.7,L),-3.40,hz+.01),q); BUY.rotation_euler=(0,.5*(1-q)+.03*gur(t,1),0)
        kamera(ara((.9,-9.6,-2.2),(-.50,-7.1,-3.15),yum(u,.15,1.7)),ara((0,-2.7,Z0+1.05),(-.32,-2.9,Z0+.36),yum(u,.15,1.6)),(0,-3.0,Z0+.6),1.0)
    if tip=='karsilastirma':
        for g,x,k_ in((KA,-.88,0),(KB,.88,.12)): goster(g,True); goster(ALT,True); g.scale=(.78,)*3; g.location=(x*.74,-2.75,Z0+.42+.84); g.rotation_euler=(0,0,math.pi*(1-yum(u,.55+k_,1.35+k_))+.10*math.copysign(1,-x)*-1)
        for g,x,t0 in((CA,-.88,1.5),(CB,.88,1.75)): y=yay(u-t0); goster(g,u>t0); g.scale=(.86,)*3; g.location=(x*.74,-3.28,Z0+.20+.9*(1-min(1,yum(u,t0,t0+.22)))); g.rotation_euler=(-.12+.25*(1-y),0,0)
        kamera(ara((-1.5,-12.6,-1.7),(.5,-11.7,-2.2),yum(p)),(0,-2.7,Z0+.74),(0,-3.1,Z0+.8),1.0)
    if tip=='etiket':
        wt=next((a-s['bas'] for w,a,b in s['kelime'] if w.lower().startswith('yerli')),L*.55); q=yum(u,wt-.55,wt+.15); y=yay(u-wt-.1); HAL.scale=(max(.001,y),)*3; goster(HAL,u>wt+.1)
        kamera(ara(ara((42.1,-9.2,1.3),(40.5,-7.0,.45),yum(u,0,wt)),(40.45,-4.5,-.05),q),ara(ara((40.55,0,.5),(40,0,.10),yum(u,0,wt*.9)),(40.22,-.4,-.32),q),ara((40,.1,.5),(40.05,-.42,-.16),q),1.2)
    if n in OZEL:
        g,ic=OZEL[n]; g.location=(0,-2.75,Z0)
        if tip=='rakam':
            y=min(1,yum(u,.05,.30)); ic[0].location=(0,0,.45*(len(ic)>1)+1.6*(1-y)); ic[0].rotation_euler=(math.pi/2,0,.10*math.sin(u*9)*math.exp(-u*3)); 
            if len(ic)>1: q=yum(u,.55,.80); ic[1].location=(0,-.55,.20+1.2*(1-q)); goster(ic[1],u>.55)
        elif tip in('adim','liste'):
            for q,c_ in enumerate(ic): t0=.15+q*(L-.7)/len(ic); y=yay(u-t0); goster(c_,u>t0); c_.location=(0,-.02-.9*(1-min(1,y)),c_['z']); c_.rotation_euler=(.5*(1-y),0,0)
        else:
            ic[0].location=(0,0,.81); t0=sb.get('damga_an',L*.62); y=yum(u,t0-.12,t0); goster(ic[1],u>t0-.12); ic[1].location=(.28,-.03-1.6*(1-y),.31); ic[1].rotation_euler=(0,.16,0); ic[1].scale=(1+.8*(1-y),)*3
        kamera(ara((-.9,-14.6,-1.7),(.5,-13.4,-2.0),yum(p)),(0,-2.7,Z0+(.75 if tip!='adim' and tip!='liste' else 1.15)),(0,-2.9,Z0+.8),1.0)
def kapak():   # ayrı kapak: üstte üç boyutlu başlık, altta Amca
    kp=J['kapak']; kur(int(.9*FPS)); goster(ELK,bool(kp.get('kutu',True)))
    for o in COL.objects:
        if o.parent is None and o.name.split('.')[0] in('caydanlik','kavanoz','saat','nazar'): goster(o,False)
        if o.parent is None and o.type in('MESH','CURVE') and o.location.y>3.9 and o.location.z>.8 and o.dimensions.z<2: o.hide_render=True
    for o in (o for o in COL.objects if o.parent is None and o.name.startswith('tup') and o.matrix_world.to_translation().y==0):
        if min(v.co.y for v in o.data.vertices)>3.9: o.hide_render=True
    P=dict(P0,agiz=.62,dar=.1,gul=.75,kas=0,kasy=.95,kapak=-.08,bak=[.0,.10],bas=[-.05,.03,-.05]); coz(P0,0.); bagla(ELK,CAYK); coz(P,.9,(-.02,-.06),1.,.90)
    if kp.get('ocak'): ocak_kur(kp['ocak'],kp.get('an',1.1),.2,3.,ZM[0],tuple(kp.get('ocak_yer',(.0,-3.0,Z0))),kp.get('ocak_ol',.80),False)
    fo=bpy.data.fonts.load(F)
    def yazi(t,en,boy,x,z,m,der,by=0.):
        cu=bpy.data.curves.new('yz','FONT'); cu.font=fo; cu.body=t; cu.align_x='CENTER'; cu.extrude=der; cu.bevel_depth=.007; cu.offset=-.011; cu.bevel_resolution=4; cu.materials.append(m); o=bpy.data.objects.new('yz',cu); COL.objects.link(o); bpy.context.view_layer.update(); k=min(en/o.dimensions.x,boy/o.dimensions.y); o.scale=(k,k,k); o.rotation_euler=(math.pi/2,0,0); o.location=(x,by,z); return o
    for o in COL.objects:
        if o.type=='LIGHT' and o.location.y>1.5: o.data.energy*=.12 if o.location.x>-2 and o.location.z>4 else .55
    DV.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.022,.125,.13,1)
    ME=mat('emayek',(1,.30,.0),Roughness=.5,Coat_Weight=.1,Emission_Color=(1,.27,.0,1),Emission_Strength=.22); MK=mat('kremk',(.92,.86,.72),Roughness=.5,Emission_Color=(1,.93,.78,1),Emission_Strength=.40)
    z=kp.get('z',2.80); yazi(kp['buyuk'],3.5,1.22,.02,z,ME,.10,1.3)
    for q,s_ in enumerate(kp['satir']): yazi(s_,3.7,.52,.02,z-.70-.64*q,MK,.05,1.3)
    alan((-1.5,-4.5,4.6),(0,1.3,1.6),95,(3,2),(1,.93,.82)).data.energy=30
    kamera((.15,-15.6,.45),(.02,-.3,.62),(0,-1.0,.0),3.)
    if kp.get('ocak'): kamera((.15,-16.6,.55),(.02,-.3,.02),(0,-1.4,-.4),3.5,64)
r=S.render; r.engine='CYCLES'; gen=int(AR[3]) if len(AR)>3 else 720; r.resolution_x,r.resolution_y=gen,gen*16//9; r.resolution_percentage=100; c=S.cycles; c.device='CPU'; c.samples=int(AR[4]) if len(AR)>4 else 16; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.transmission_bounces=7; c.transparent_max_bounces=6; c.caustics_refractive=False; c.caustics_reflective=False; c.use_adaptive_sampling=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.15; r.use_persistent_data=True; r.image_settings.color_mode='RGB'; r.image_settings.compression=30
c.max_bounces=int(os.environ.get('SEK','8')); c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=8; c.adaptive_threshold=float(os.environ.get('ESIK','.03')); c.adaptive_min_samples=6; c.denoising_quality=os.environ.get('DN','BALANCED')
if __name__=='canli':
    if AR[2]=='kapak': kapak(); r.filepath=AR[5]; bpy.ops.render.render(write_still=True); sys.exit()
    li=sorted(range(N),key=lambda q:(q%8!=0,q%4!=0,q%2!=0,q)) if AR[2]=='hepsi' else [int(x) for x in AR[2].split(',')]; bas=time.time()
    for i in li:
        y=(KF if AR[2]=='hepsi' else IS)/f'{"" if AR[2]=="hepsi" else "d"}{i:05d}.png'
        if AR[2]=='hepsi' and y.exists() and y.stat().st_size>50000: continue
        t0=time.time(); kur(i); t1=time.time(); r.filepath=str(y)+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(str(y)+'.tmp.png',y); print('KARE',i,'/',N,round(t1-t0,1),round(time.time()-t1,1),flush=True)
    if AR[2]=='hepsi':   # hızlı hareketlerde ara kareyi tahmin etme, gerçekten çiz
        ku=[np.asarray(Image.open(KF/f'{i:05d}.png').convert('L').resize((90,160),Image.BOX),np.float32) for i in range(N)]; ks={round(s['bas']*FPS) for s in ZM}
        fark=[0 if i+1>=N or i+1 in ks else float(np.sort(np.abs(ku[i+1]-ku[i]).reshape(20,8,18,5).mean((1,3)).ravel())[-6:].mean()) for i in range(N)]; li=[i for i in range(N) if fark[i]>float(os.environ.get('YARI','36'))]; print('YARIM',len(li),[round(x,1) for x in fark],flush=True)
        for i in li:
            y=KF/f'{i:05d}_5.png'
            if y.exists() or os.environ.get('SAY'): continue
            t0=time.time(); kur(i+.5); r.filepath=str(y)+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(str(y)+'.tmp.png',y); print('YARI',i,round(time.time()-t0,1),flush=True)
    print('BITTI',flush=True)
