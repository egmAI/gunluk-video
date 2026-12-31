# Ocak, tava, alev, su, kapak. canli.py içinden, yalnızca içerik istediğinde çalışır.
OC=bos('ocak',(0,0,0)); EMY=mat('emayebeyaz',(.80,.76,.66),Roughness=.18,Coat_Weight=.8,Coat_Roughness=.05); CEL=mat('celik',(.62,.62,.60),Metallic=1,Roughness=.24); DOK=mat('dokum',(.022,.021,.021),Roughness=.38,Coat_Weight=.35,Coat_Roughness=.3)
d_=D(DOK); n_=d_.n('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value=70; d_.l(d_.bump(n_.outputs['Fac'],.18,.006),d_.b.inputs['Normal'])
def ok_(o,ust=None): o.parent=ust or OC; return o
def ktu(*a,**k): return ok_(kutu(*a,**k))
ktu((0,0,.19),(2.50,1.60,.26),EMY,.05); ktu((0,0,.325),(2.36,1.46,.02),CEL,.008); [ktu((x,y,.03),(.18,.18,.07),KOY,.02) for x in(-1.05,1.05) for y in(-.6,.6)]
torna([(0,.33),(.36,.33),(.40,.35),(.40,.39),(.33,.40),(.31,.43),(0,.43)],DOK,ust=OC,k=30)
for a_ in range(4):
    c_,s_=math.cos(a_*math.pi/2+math.pi/4),math.sin(a_*math.pi/2+math.pi/4); ok_(tup([(c_*.95,s_*.72,.33),(c_*.94,s_*.71,.43),(c_*.88,s_*.67,.49),(c_*.5,s_*.4,.495),(c_*.16,s_*.13,.495)],.034,DOK,(1,1),1,16))
o=torna([(.68,-.028),(.708,0),(.68,.028),(.652,0),(.68,-.028)],DOK,ust=OC,k=16); o.location.z=.49
# düğme ve basılı kadran
im=Image.new('RGB',(1500,420),(246,238,220)); d=ImageDraw.Draw(im)
d.text((330,210),'KAPALI',font=yz(120),fill=KOYU,anchor='mm'); d.text((1170,210),'AÇIK',font=yz(120),fill=KIRMIZI,anchor='mm')
ok_(levha(baski('kadran2',np.asarray(im)/255.,.35,.5),1.02,.2856*.8,OC,(0,-.802,.19)))
DGM=bos('dugme',(0,0,0)); DGM.parent=OC; DGM.location=(0,-.80,.19)
o=torna([(0,0),(.115,0),(.12,.02),(.105,.10),(.095,.13),(0,.135)],KOY,ust=DGM,k=30); o.rotation_euler=(math.pi/2,0,0)
o=kutu((0,-.145,.0),(.045,.06,.19),KOY,.012); o.parent=DGM; o=kutu((0,-.178,.06),(.016,.006,.06),mat('isaret',(.95,.90,.78),Roughness=.5),.002); o.parent=DGM
# mavi ocak alevi
MVA=bos('mavi',(0,0,0)); MVA.parent=OC; MVA.location=(0,0,.40); mm=mat('mavialev',(0,0,0),Emission_Color=(.05,.25,1,1),Emission_Strength=9,Alpha=.75)
for a_ in range(22): q=a_*2*math.pi/22; o=torna([(0,0),(.028,.0),(.034,.03),(.018,.085),(0,.12)],mm,n=12,ust=MVA,k=8); o.location=(.40*math.cos(q),.40*math.sin(q),0); o.rotation_euler=(0,.75,q)
# tava
TAV=bos('tava',(0,0,0)); TAV.parent=OC; TAV.location=(0,0,.525)
torna([(0,0),(.66,0),(.73,.03),(.90,.27),(.93,.29),(.915,.30),(.875,.285),(.70,.055),(.64,.03),(0,.03)],DOK,ust=TAV,k=60)
YAG=mat('yag',(.85,.42,.05),Roughness=.03,Emission_Color=(1,.33,.03,1),Emission_Strength=.6); torna([(0,.045),(.60,.045),(.725,.115),(.72,.12),(0,.12)],YAG,ust=TAV,k=20)
o=tup([(.84,.10,.22),(1.02,.13,.27),(1.12,.15,.29)],.055,CEL,(1,1),.6,24); ok_(o,TAV); o=tup([(1.08,.145,.285),(1.3,.18,.32),(1.75,.25,.36),(1.95,.28,.36),(1.97,.284,.36)],lambda q:.068+.02*np.sin(q*np.pi)-.03*np.clip(q-.96,0,1)*25,AH,(1,1),.65,32); ok_(o,TAV)
# kapak
KPK=bos('kapak',(0,0,0)); KPK.parent=OC; torna([(0,.27),(.35,.245),(.70,.15),(.88,.04),(.93,.02),(.94,.0),(.92,-.005),(.88,.015),(.70,.125),(.35,.22),(0,.245)],CEL,ust=KPK,k=60); torna([(0,.25),(.10,.26),(.07,.30),(.075,.35),(.13,.39),(.14,.43),(.10,.46),(0,.465)],AH,ust=KPK,k=40)
# alev: gerçek benzetim dokusu, üç katman
ALV=np.load(KOKD/'alev.npz')['a']; AK=[]
for q in range(3):
    im=bpy.data.images.new(f'alev{q}',320,512,float_buffer=True); im.colorspace_settings.name='Non-Color'; m=bpy.data.materials.new(f'alev{q}'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N_=nt.nodes.new
    uv=N_('ShaderNodeUVMap'); tx=N_('ShaderNodeTexImage'); tx.image=im; tx.extension='CLIP'; sp_=N_('ShaderNodeSeparateColor'); r_=N_('ShaderNodeValToRGB'); e_=r_.color_ramp.elements; e_[0].position=.10; e_[0].color=(.42,.010,.0,1); e_[1].position=1.; e_[1].color=(1,.50,.07,1); x=e_.new(.32); x.color=(1,.075,.001,1); x=e_.new(.62); x.color=(1,.22,.004,1)
    al=N_('ShaderNodeMapRange'); al.inputs['From Min'].default_value=.10; al.inputs['From Max'].default_value=.62; al.inputs['To Max'].default_value=.92; gu=N_('ShaderNodeMapRange'); gu.inputs['From Min'].default_value=.1; gu.inputs['To Min'].default_value=.55; gu.inputs['To Max'].default_value=1.55
    em=N_('ShaderNodeEmission'); tr_=N_('ShaderNodeBsdfTransparent'); mx=N_('ShaderNodeMixShader'); ou=N_('ShaderNodeOutputMaterial'); k_=nt.links.new; k_(uv.outputs[0],tx.inputs[0]); k_(tx.outputs[0],sp_.inputs[0]); [k_(sp_.outputs[0],z_.inputs[0]) for z_ in(r_,al,gu)]; k_(r_.outputs[0],em.inputs[0]); k_(gu.outputs[0],em.inputs[1]); k_(al.outputs[0],mx.inputs[0]); k_(tr_.outputs[0],mx.inputs[1]); k_(em.outputs[0],mx.inputs[2]); k_(mx.outputs[0],ou.inputs[0])
    o=levha(m,1,1,OC,(0,0,0)); o.visible_diffuse=False; o.visible_shadow=False; o.data.transform(Matrix.Translation((0,0,.5))); o.data.update(); AK.append((o,im))
ISK=[]
for x_,y_,z_ in((-.25,-.55,1.15),(.2,.35,1.6)): l=bpy.data.lights.new('aleviisik','POINT'); l.color=(1,.42,.10); l.shadow_soft_size=.35; o=bpy.data.objects.new('aleviisik',l); COL.objects.link(o); o.parent=OC; o.location=(x_,y_,z_); ISK.append(o)
# su bardağı, akan su, sıçrayan yağ
BRD=bos('bardak',(0,0,0)); BRD.parent=OC; torna([(0,0),(.20,0),(.215,.03),(.27,.70),(.255,.70),(.20,.05),(0,.04)],CAM,ust=BRD,k=50); SUM=mat('su',(.75,.90,.95),Roughness=0,IOR=1.33,Transmission_Weight=1); SU_=torna([(0,.042),(.198,.052),(.235,.45),(0,.45)],SUM,ust=BRD,k=30)
AKN=ok_(tup([(.66,-.05,2.42),(.44,-.05,2.36),(.27,-.05,2.0),(.16,-.05,1.4),(.10,-.05,.64)],lambda q:.075-.030*q+.008*np.sin(q*40),SUM,(1,1),1,24)); akv=tepe(AKN)
DML=[]; rd_=random.Random(4); dm_=mat('damla',(1,.4,.05),Emission_Color=(1,.30,.03,1),Emission_Strength=5)
for q in range(46): o=torna([(0,-.03),(.021,-.021),(.03,0),(.021,.021),(0,.03)],dm_,n=10,ust=OC,k=5); a_=rd_.uniform(0,6.28); DML.append((o,rd_.uniform(.5,2.6)*math.cos(a_),rd_.uniform(.3,1.6)*math.sin(a_)-.4,rd_.uniform(2.2,5.6),rd_.uniform(.5,1.35),rd_.uniform(0,.45)))
SAC=lambda q:(q%3)*83+17
def alev_kur(t,boy,en,x=0.,kay=0.):
    var=boy>.03
    for q,(o,im) in enumerate(AK):
        goster(o,var)
        if not var: continue
        f=(t*30*(1.+.06*q)+SAC(q)+kay)%298; a=int(f); z=ALV[a]*(1-(f-a))+ALV[a+1]*(f-a); z=z[:,::-1] if q==1 else z; z=np.array(z,np.float32); z=np.kron(z,np.ones((2,2)))/255.; from scipy.ndimage import gaussian_filter as gf; z=gf(z,.9); z[:, :4]=0; z[:,-4:]=0; z[-6:]=0; z[:14]*=np.linspace(.15,1,14)[:,None]
        b=np.empty((512,320,4),np.float32); b[...,:3]=z[...,None]; b[...,3]=1; im.pixels.foreach_set(b.ravel()); im.update(); o.location=(x+(-.17,.15,.0)[q]*en,(-.22,.10,.28)[q],.60); o.scale=(en*(2.55,2.35,2.75)[q],1,boy*(1.95,2.25,1.7)[q])
    for o,g in zip(ISK,(26,34)): goster(o,var); o.data.energy=g*min(3.,boy)*en*(1+.16*gur(t*7,g)); o.location.x=x
def ocak_kur(hal,t,u,L,s,yer=(0,-2.72,Z0),ol=1.,cek=True):
    goster(OC,True); OC.location=yer; OC.scale=(ol,)*3
    for g in(BRD,AKN,KPK): goster(g,False)
    for o,*_ in DML: goster(o,False)
    aci=.78; mavi=1.; boy=en=1.; ax=0.; bul=lambda k,v: next((a-s['bas'] for w,a,b in s['kelime'] if w.lower().startswith(k)),v)
    if hal=='su':
        t0=.45; tb=max(t0+.45,bul('buhar',1.4)); goster(BRD,True); e=yum(u,.1,.75)*(1-yum(u,tb+.35,tb+.9)); BRD.location=(1.35-.45*yum(u,0,.6)+.9*yum(u,tb+.3,tb+1.),-.05,2.10+.5*yum(u,tb+.3,tb+1.)); BRD.rotation_euler=(0,-1.95*e,0); goster(SU_,u<.42); ak=yum(u,.5,tb-.02); bt=yum(u,tb+.25,tb+.5)
        if .5<u<tb+.5:
            goster(AKN,True); v=akv.copy(); ust_,alt_=2.42-1.80*bt,2.42-1.80*ak; q_=np.clip((v[:,2]-.62)/1.80,0,1); r0=np.repeat(np.linspace(0,1,220),24); d0=r0; k=np.clip(d0,bt,max(ak,bt+.001)); hed=np.array([np.interp(k,np.linspace(0,1,220),akv.reshape(220,24,3).mean(1)[:,c]) for c in range(3)]).T; mrk=np.repeat(akv.reshape(220,24,3).mean(1),24,0); koy(AKN,(hed+(v-mrk)*np.where((d0>=bt)&(d0<=ak),1,.02)[:,None]))
        y=yum(u,tb-.03,tb+.28)*(1-.42*yum(u,tb+.9,L)); boy=1+1.25*y; en=1+.38*y
        for o,vx,vy,vz,om,g in DML:
            q=u-tb-g*.6
            if 0<q<om: goster(o,True); o.location=(vx*q,vy*q,.75+vz*q-3.4*q*q); w=1.2*(1-q/om)**.4; o.scale=(w,w,w*1.7)
        if cek: sr=.05*y*math.exp(-max(0,u-tb)*1.6); kamera(ara((1.6,-12.2,-1.3),(-.4,-11.8,-1.9),yum(p_:=u/L)),(.06+sr*math.sin(u*47),-2.7,Z0+1.42+sr*math.sin(u*61)),(0,-3.1,Z0+.9),1.4)
    elif hal=='dugme':
        w_=max(.55,bul('ocağı',L*.55)); q=yum(u,w_-.1,w_+.55); aci=.78-1.56*q; mavi=1-yum(u,w_+.15,w_+.5); boy=1-.25*q
        if cek: kamera(ara((1.5,-8.6,-2.55),(.25,-7.4,-2.9),yum(u,0,w_+.2)),ara((.1,-3.0,Z0+.72),(0,-3.2,Z0+.42),yum(u,0,w_)),(0,-3.55,Z0+.2),1.3)
    elif hal in('kapak','kapali'):
        aci=-.78; mavi=0.; goster(KPK,True); a0=max(.35,bul('kapağı',.5)-.1); a1=a0+1.55; q=yum(u,a0,a1) if hal=='kapak' else 1.; in_=yum(u,a1-.35,a1+.08) if hal=='kapak' else 1.
        KPK.location=(1.75*(1-q),-.10*(1-q),.825+.62*(1-in_)+.2*(1-q)); KPK.rotation_euler=(0,.42*(1-q)*(1 if q<1 else 0),0); boy=(1-.55*q)*(1-in_); en=1-.45*q; ax=-.42*q
        if cek: kamera(ara((-1.7,-12.,-1.2),(.3,-10.2,-2.0),yum(p_:=u/L)),(.04,-2.7,Z0+.95),(0,-3.2,Z0+.8),1.3)
    DGM.rotation_euler=(0,aci,0); goster(MVA,mavi>.02); MVA.scale=(1,1,max(.01,mavi*(1+.05*math.sin(t*40)))); alev_kur(t,boy,en,ax)
PROP.append(OC)
