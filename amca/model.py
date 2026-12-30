"""Tecrübe Amca: SDF ile organik yüzey, tek tek kıl, örgü hırka, cam bardak. python amca.py cikti.png yuzde ornek [poz-json]"""
import bpy, sys, json, math, time, numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter, map_coordinates
A=np.array; rng=np.random.default_rng(7)
P=dict(agiz=.50,gul=.60,kas=0.,kasy=.25,kapak=.06,bak=[.0,.0],bas=[.02,.05,-.06])   # açıklık, gülüş, kaş çatma, kaş kaldırma, göz kapağı, bakış, baş dönüşü
if len(sys.argv)>4: P.update(json.loads(sys.argv[4]))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; COL=S.collection
# ---------- SDF ----------
def elip(p,c,r,rot=None):
    q=p-A(c)
    if rot is not None: q=q@np.array(Euler(rot).to_matrix())
    r=A(r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1)+1e-9; return k0*(k0-1)/k1
def kap(p,a,b,r1,r2=None):
    a,b=A(a,float),A(b,float); r2=r1 if r2 is None else r2; ab=b-a; h=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-a-h[...,None]*ab,axis=-1)-(r1+(r2-r1)*h)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def yuzey(f,lo,hi,h):
    lo,hi=A(lo),A(hi); ax=[np.arange(l,u,h) for l,u in zip(lo,hi)]; g=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32); d=np.concatenate([f(s) for s in np.array_split(g,8)])
    v,fc,_,_=marching_cubes(d,0,spacing=(h,)*3); return v+lo,fc[:,::-1]
def normal(v,f):
    n=np.zeros_like(v); t=v[f]; c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    for i in range(3): np.add.at(n,f[:,i],c)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def mesh(ad,v,f,m,renk=None,uv=None,ust=None):
    me=bpy.data.meshes.new(ad); f=np.asarray(f); me.from_pydata(v.tolist() if len(v)<1 else [],[],[]) if 0 else None
    k=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if renk is not None: a=me.attributes.new('renk','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[renk,np.ones(len(v))].astype(np.float32).ravel())
    if uv is not None: a=me.attributes.new('uvw','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',(uv if np.shape(uv)[1]==3 else np.c_[uv,np.zeros(len(v))]).astype(np.float32).ravel())
    me.materials.append(m); o=bpy.data.objects.new(ad,me); COL.objects.link(o)
    if ust: o.parent=ust
    return o
def izgara(nu,nv,kapali=False):
    i,j=np.meshgrid(np.arange(nv-1),np.arange(nu if kapali else nu-1),indexing='ij'); a=i*nu+j; b=i*nu+(j+1)%nu; return np.stack([a,b,b+nu,a+nu],-1).reshape(-1,4)
# ---------- malzeme ----------
def mat(ad,renk=(.8,.8,.8),**k):
    m=bpy.data.materials.new(ad); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*renk,1)
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    m.diffuse_color=(*renk,1); return m
class D:  # kısa düğüm yazımı
    def __init__(s,m): s.t=m.node_tree; s.b=s.t.nodes['Principled BSDF']
    def n(s,tip,**k):
        x=s.t.nodes.new(tip)
        for a,v in k.items(): setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def bump(s,h,guc,mes,once=None):
        x=s.n('ShaderNodeBump'); x.inputs['Strength'].default_value=guc; x.inputs['Distance'].default_value=mes; s.l(h,x.inputs['Height'])
        if once: s.l(once,x.inputs['Normal'])
        return x.outputs['Normal']
def resim(ad,a,veri=False):
    a=np.atleast_3d(a).astype(np.float32); a=np.repeat(a,3,2) if a.shape[2]==1 else a; h,w=a.shape[:2]; i=bpy.data.images.new(ad,w,h,float_buffer=veri); i.colorspace_settings.name='Non-Color' if veri else 'sRGB'; i.pixels.foreach_set(np.dstack([a,np.ones((h,w),np.float32)])[::-1].ravel()); i.pack(); return i
def doku(d,img,olcek,attr='uvw',kutulu=False):
    at=d.n('ShaderNodeAttribute',attribute_name=attr); mp=d.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(*olcek,olcek[0]); d.l(at.outputs['Vector'],mp.inputs['Vector']); t=d.n('ShaderNodeTexImage',image=img,projection='BOX' if kutulu else 'FLAT'); t.projection_blend=.25; d.l(mp.outputs['Vector'],t.inputs['Vector']); return t.outputs['Color']
def cilt(ad):
    m=mat(ad,Roughness=.5,Subsurface_Weight=.22,Subsurface_Scale=.09,Coat_Weight=.04,Coat_Roughness=.4); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.32,.16); d=D(m)
    at=d.n('ShaderNodeAttribute',attribute_name='renk'); tc=d.n('ShaderNodeTexCoord'); nz=d.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5; nz.inputs['Detail'].default_value=8; d.l(tc.outputs['Object'],nz.inputs['Vector'])
    rp=d.n('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.3; rp.color_ramp.elements[0].color=(.8,.72,.68,1); rp.color_ramp.elements[1].position=.62; rp.color_ramp.elements[1].color=(1,1,1,1); d.l(nz.outputs['Fac'],rp.inputs['Fac'])
    mx=d.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=.75; d.l(at.outputs['Color'],mx.inputs[6]); d.l(rp.outputs['Color'],mx.inputs[7]); d.l(mx.outputs[2],d.b.inputs['Base Color'])
    vo=d.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=48; d.l(tc.outputs['Object'],vo.inputs['Vector']); n1=d.bump(vo.outputs['Distance'],.22,.006); n2=d.n('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=26; n2.inputs['Detail'].default_value=6; d.l(tc.outputs['Object'],n2.inputs['Vector']); d.l(d.bump(n2.outputs['Fac'],.3,.014,n1),d.b.inputs['Normal']); return m
TEN=cilt('ten')
def orgu(ad,renk,renk2,olcek,bum=.05,tip='duz'):
    n=96; y,x=np.mgrid[:n,:n]/n; h=np.zeros((n,n))
    for sx,ac in((.27,.62),(.73,-.62)):
        for dy in(-1,0,1):
            u=x-sx; w=y-.5-dy; a=u*math.cos(ac)-w*math.sin(ac); b=u*math.sin(ac)+w*math.cos(ac); h=np.maximum(h,np.sqrt(np.clip(1-(a/.215)**2-(b/.62)**2,0,1))*(.86+.14*np.sin((b*9+a*6)*2*np.pi)))
    if tip=='riba': h=h*(.45+.55*np.abs(np.sin(x*np.pi)))
    i=resim(ad+'h',h,True); m=mat(ad,renk,Roughness=.95,Sheen_Weight=.35,Sheen_Roughness=.45); d=D(m); t=doku(d,i,olcek); r=d.n('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*renk2,1); r.color_ramp.elements[1].color=(*renk,1); r.color_ramp.elements[1].position=.7; d.l(t,r.inputs['Fac']); d.l(r.outputs['Color'],d.b.inputs['Base Color']); d.l(d.bump(t,1,bum),d.b.inputs['Normal']); return m
HIRKA=orgu('hirka',(.035,.17,.115),(.006,.045,.03),(1,1),.07); RIBA=orgu('riba',(.024,.125,.085),(.004,.03,.02),(1,1),.07,'riba')
# ---------- kıl ----------
KILLAR=[]
def kil(ad,yol,rad,m,ust=None):
    n,k=yol.shape[:2]; c=bpy.data.hair_curves.new(ad); c.add_curves([k]*n); c.attributes['position'].data.foreach_set('vector',yol.astype(np.float32).ravel()); r=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); t=np.linspace(0,1,k); r.data.foreach_set('value',np.tile(rad*(1-t**2.2*.85),n).astype(np.float32)); c.materials.append(m); o=bpy.data.objects.new(ad,c); COL.objects.link(o); KILLAR.append((o,yol.astype(np.float32)))
    if ust:o.parent=ust
    return o
def kilmat(ad,renk,rg=.38):
    m=mat(ad,renk,Roughness=rg,Specular_IOR_Level=.6,Subsurface_Weight=0); d=D(m); h=d.n('ShaderNodeHairInfo'); r=d.n('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[c*.35 for c in renk],1); r.color_ramp.elements[1].color=(*[min(1,c*1.35) for c in renk],1); d.l(h.outputs['Random'],r.inputs['Fac']); d.l(r.outputs['Color'],d.b.inputs['Base Color']); return m
KIR=kilmat('kir',(.62,.6,.57)); TUY=kilmat('tuy',(.05,.2,.14),.8)
# ---------- baş ----------
kafa=bpy.data.objects.new('kafa',None); COL.objects.link(kafa)
GZ=A([[-.345,-.715,.10],[.345,-.715,.10]]); GR=.205
def fbas(p):
    p=p.copy(); p[...,0]=np.abs(p[...,0]); d=elip(p,(0,.06,.16),(.86,.93,.98)); d=smin(d,elip(p,(0,-.05,-.40),(.80,.79,.64)),.22); d=smin(d,elip(p,(0,-.66,-.83),(.30,.24,.20)),.2)
    d=smin(d,elip(p,(.45,-.60,-.24),(.33,.26,.25)),.16); d=smin(d,elip(p,(.33,-.80,.36),(.30,.13,.085),(0,-.12,.28)),.13)
    b=kap(p,(0,-.84,.24),(0,-1.09,-.12),.08,.135); b=smin(b,elip(p,(0,-1.09,-.17),(.158,.15,.138)),.07); b=smin(b,elip(p,(.135,-.98,-.21),(.092,.12,.082)),.05); d=smin(d,b,.075)
    e=elip(p,(.93,.10,.0),(.075,.20,.30),(.12,.0,-.42)); e=smin(e,elip(p,(.90,.03,-.24),(.06,.10,.11)),.06); ic=elip(p,(.99,.02,.02),(.055,.115,.19),(.12,0,-.42)); e=np.maximum(e,-ic); d=smin(d,e,.05)
    d=smin(d,elip(p,(0,-.40,-.98),(.46,.36,.17)),.16); return smin(d,kap(p,(0,.12,-.7),(0,.16,-1.7),.47,.52),.14)
v0,fb=yuzey(fbas,(-1.12,-1.36,-1.72),(1.12,1.08,1.2),.0115); v0[:,2]=np.where(v0[:,2]>.70,.70+(v0[:,2]-.70)*.45,v0[:,2]); g=lambda x,s: np.exp(-(x/s)**2)
def sekil(v0,P):
    v=v0.copy(); n=normal(v,fb); x,y,z=v.T; ax=np.abs(x); on=np.clip((-y-.2)/.3,0,1); d=np.zeros(len(v)); ren=np.tile(A([.66,.36,.235]),(len(v),1))
    # kırışıklar
    for z0,g0 in((.47,.022),(.575,.018),(.68,.014)): d-=(g0+.02*max(0,P['kasy']))*g(z-z0-.035*np.cos(x*4.2)-.012*np.sin(x*11),.016)*g(x,.52)*on
    for s in(-1,1):
        k=A([s*.60,-.62,.10]); dx=(x-k[0])*s; dz=z-k[2]
        for a in(-.55,-.12,.3): d-=.017*g(dz*math.cos(a)-dx*math.sin(a),.0125)*np.clip(dx/.05,0,1)*np.clip((.27-dx)/.1,0,1)*on
        gx=(x-s*.345); d+=.026*g(gx,.19)*g(z+.155+.1*(gx**2)*4,.045)*on; d-=.013*g(z+.225-.55*gx**2*1.6,.018)*g(gx,.17)*on
        t=np.clip((-.18-z)/.42,0,1); d-=.034*g((x*s)-(.25+.24*t**.8),.042)*np.clip((z+.66)/.08,0,1)*np.clip((-.17-z)/.06,0,1)*on
        d-=.02*(.3+max(0,P['kas']))*g(x-s*.05,.014)*g(z-.33,.09)*on
    kay=P['agiz']; gy=P['gul']; mz=-.535; W=(.27+.05*gy-.04*kay)*(1-.34*P.get('dar',0))
    # çene açılır
    ce=np.clip((mz-z)/.25,0,1)*np.clip((.35-y)/.6,0,1)*np.clip((z+1.35)/.3,0,1); v[:,2]-=.13*kay*ce; v[:,1]+=.03*kay*ce
    x,y,z=v.T; u=x/W; orta=mz+gy*.075*(u**2-.35); ust=orta+.035*kay*np.sqrt(np.clip(1-u*u,0,1)); alt=orta-.165*kay*np.sqrt(np.clip(1-u*u,0,1))-.004
    onm=(y<-.45)&(np.abs(u)<1.5); ic=np.minimum(ust-z,z-alt); ka=np.clip(1-np.abs(u),0,1)
    da=np.where(z>ust,z-ust,np.where(z<alt,alt-z,0)); w=np.clip((1.12-np.abs(u))/.25,0,1)*onm
    d+=w*np.where(z>=orta,.045*g(da-.028,.032),.062*g(da-.04,.042)); dud=w*np.where(z>=orta,g(da,.05),g(da,.075)); d-=.03*g(z-(alt-.13),.035)*g(x,.17)*onm
    for kn in(ust,alt):
        yk=onm&(np.abs(u)<1)&(np.abs(z-kn)<.0075)&(kay>.12); v[yk,2]=kn[yk]
    z=v[:,2]; ic=np.minimum(ust-z,z-alt)
    oyuk=(ic>.0008)&onm&(np.abs(u)<1); 
    ren=ren*(1-dud[:,None]*.72)+dud[:,None]*.72*A([.50,.165,.135])
    kz=.62*g(np.linalg.norm(v-A([0,-1.14,-.17]),axis=1),.24)+.42*g(np.linalg.norm(np.c_[ax,y,z]-A([.52,-.72,-.2]),axis=1),.27)+.5*g(np.linalg.norm(np.c_[ax,y,z]-A([.98,.08,0]),axis=1),.3); ren=ren*(1-.5*kz[:,None])+.5*kz[:,None]*A([.70,.205,.135])
    sak=np.clip((-.33-z)/.2,0,1)*np.clip((z+1.08)/.15,0,1)*np.clip((.35-y)/.3,0,1)*(1-dud); ren*=1-sak[:,None]*A([.20,.13,.07])
    v=v+n*d[:,None]; v[oyuk,1]+=np.clip(ic[oyuk]/.03,0,1)*.36; ren[oyuk]=A([.26,.045,.04])
    for c in GZ:
        q=v-c; r=np.linalg.norm(q,axis=1); un=q/(r[:,None]+1e-9); m=np.clip((.33-r)/.13,0,1)*(un[:,1]<.2); m=m*m*(3-2*m); v[:,1]+=.075*m; ren*=1-.16*m[:,None]*A([.6,1,.9])
    for sx in(-1,1):
        m=g(np.linalg.norm((v-A([sx*.062,-1.12,-.285]))/A([1.25,1,.7]),axis=1),.034); v[:,2]+=.05*m; ren*=1-.85*m[:,None]
    return v,ren,(mz,W,kay,gy)
vb,rb,ag=sekil(v0,P); KIL={}; BAS=mesh('bas',vb,fb,TEN,rb,ust=kafa); nb=normal(vb,fb)
# gözler
def goz(c):
    n=200; th=np.linspace(0,np.pi,n); ph=np.linspace(0,2*np.pi,n,endpoint=False); T_,F_=np.meshgrid(th,ph,indexing='ij'); q=np.stack([np.sin(T_)*np.cos(F_),-np.cos(T_),np.sin(T_)*np.sin(F_)],-1).reshape(-1,3); a=T_.ravel(); f=F_.ravel()
    a=a/1.22; lif=.5+.25*np.sin(f*37+3*np.sin(f*5))+.25*np.sin(f*83+a*30); r=np.clip(a/.50,0,1); iris=A([.13,.052,.018])*(.5+1.5*lif[:,None])*(.55+1.0*np.exp(-((r-.55)/.25)**2))[:,None]+A([.10,.05,.01])*np.exp(-((r-.42)/.09)**2)[:,None]; iris*=(1-.85*np.clip((r-.84)/.16,0,1))[:,None]
    ak=A([.80,.755,.70])*(1-.10*np.clip((a-.6),0,1))[:,None]-np.clip((a-.8)/1.0,0,1)[:,None]*A([.0,.16,.18])*(.5+.5*np.sin(f*23+a*9)[:,None]**8*1.6); k=np.clip((a-.48)/.05,0,1)[:,None]; ren=iris*(1-k)+ak*k; ren[a<.215]=.003
    m=mat('goz',Roughness=.25,Coat_Weight=1.,Coat_Roughness=.02,Coat_IOR=1.45,Subsurface_Weight=.05,Subsurface_Scale=.03); d=D(m); d.l(d.n('ShaderNodeAttribute',attribute_name='renk').outputs['Color'],d.b.inputs['Base Color']); a=a*1.22; dz=.05*np.exp(-(a/.5)**4); o=mesh('goz',q*(GR*(1+dz))[:,None],izgara(n,n,True),m,np.clip(ren,0,1),ust=kafa); o.location=c
    o.rotation_euler=(-P['bak'][1],0,P['bak'][0]-.05*np.sign(c[0])); return o
GOZ=[goz(A(c)) for c in GZ]
KIRP=[]
KAPM=[]
def kap_v(i,c,ust,P):
    ss=-1 if i==0 else 1; nu,nv=150,46; aa=np.linspace(-1.32,1.32,nu); k=np.sqrt(np.clip(1-(aa/1.32)**2,0,1)); eg=-.05*ss*aa
    ui=(.36-P['kapak']*1.0+.14*P['kasy']-.12*max(0,P['kas'])*(1-ss*aa))*k**.85+eg; ali=(-.42+.14*P['gul']+.55*max(0,P['gul']-.6))*k**.95+eg-.004
    ke=ui if ust else ali; t_=np.linspace(0,1,nv)[:,None]; la=ke+(t_*(1.45-ke) if ust else -t_*(1.35+ke)); R=GR+.016+.012*np.exp(-(t_/.07)**2)+(.012*np.exp(-((t_-.36)/.10)**2)-.012*np.exp(-((t_-.22)/.03)**2) if ust else .012*np.exp(-((t_-.3)/.13)**2)); R=R-.012*(1-k)
    q=np.stack([np.sin(aa)*np.cos(la),-np.cos(aa)*np.cos(la),np.sin(la)*np.ones_like(aa)],-1); vv=c+q*R[...,None]; return vv if ust else vv[:,::-1]
for i,c in enumerate(GZ):
    for ust in(1,0):
        vv=kap_v(i,c,ust,P); nv,nu=vv.shape[:2]; rn=np.ones((nv,nu,1))*A([.63,.32,.21]); e=np.exp(-(np.linspace(0,1,nv)[:,None]/.05)**2)[...,None]; rn=rn*(1-.55*e)+.55*e*A([.55,.17,.13]); o=mesh('kapak',vv.reshape(-1,3),izgara(nu,nv),TEN,rn.reshape(-1,3),ust=kafa); mo=o.modifiers.new('k','SOLIDIFY'); mo.thickness=.018; mo.offset=-1; KAPM.append((o,i,ust))
        if ust: KIRP.append(vv[1,8:-8])
# dişler ve dil
DIS=[]
if 1:
    ds=mat('dis',(.74,.66,.52),Roughness=.18,Subsurface_Weight=.15,Subsurface_Scale=.03,Coat_Weight=.5)
    for i in range(-3,4):
        w=.074 if abs(i)<1 else .062; bpy.ops.mesh.primitive_cube_add(size=1,location=(i*.068,-.715+.022*i*i*.55,-.530+.012*i*i*.5+.02*P['agiz'])); o=bpy.context.object; o.scale=(w*.95,.05,.125); o.rotation_euler=(0,0,i*.13); b=o.modifiers.new('b','BEVEL'); b.width=.014; b.segments=4; o.data.materials.append(ds); bpy.ops.object.shade_smooth(); o.parent=kafa; DIS.append(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=(0,-.60,-.655-.09*P['agiz'])); o=bpy.context.object; o.scale=(.17,.22,.06); o.data.materials.append(mat('dil',(.55,.14,.13),Roughness=.25,Subsurface_Weight=.3,Subsurface_Scale=.05)); bpy.ops.object.shade_smooth(); o.parent=kafa; DIL=o
agac=BVHTree.FromPolygons([Vector(p) for p in vb],fb.tolist())
def isin(xz,y0=-2.):
    o=[]; 
    for x,z in xz:
        h=agac.ray_cast(Vector((x,y0,z)),Vector((0,1,0)))
        if h[0] is not None: o.append((*h[0],*h[1]))
    return A(o)
K=16; t=np.linspace(0,1,K)[None,:,None]
def tel(kok,nor,yon,boy,dal=.01,kalk=.05,duş=.0,kiv=None):
    n=len(kok); L=boy[:,None,None]; yol=kok[:,None]-nor[:,None]*.01+yon[:,None]*L*t+nor[:,None]*(kalk*np.sin(np.pi*np.minimum(1,t*.9+.05)))+A([0,0,-1])*duş*t**2
    if kiv is not None: yol=yol+kiv[:,None]*t**2
    return yol+np.cumsum(rng.normal(size=(n,K,3)),1)*dal/4*t
# bıyık: ortadan yanlara, uçları hafif yukarı
n=11000; s=rng.choice([-1,1],n); b=rng.beta(1.0,1.35,n); xk=s*(.0+b*.45); zk=-.410-.035*b+rng.uniform(-.052,.062,n)*(1-.55*b)+.02*P['gul']*b; r=isin(np.c_[xk,zk]); r=r[r[:,1]>-1.0]; s=np.sign(r[:,0]); b=np.abs(r[:,0])/.45
b=np.clip(b,0,1); yon=np.c_[s*(.05+1.02*b)+rng.normal(size=len(r))*.16*(1-b),-.32+.5*b,-.50*(1-b)-.10]; yon/=np.linalg.norm(yon,axis=1,keepdims=True); boy=(.108+.205*b)*rng.uniform(.75,1.15,len(r)); kv=np.c_[s*.02*np.ones(len(r)),np.zeros(len(r)),.13*b**1.5*rng.uniform(.7,1.2,len(r))]
kil('biyik',tel(r[:,:3],r[:,3:],yon,boy,.012,.05+.07*rng.uniform(0,1,(len(r),1,1)),0,kv),.0042,KIR,kafa)
# kaşlar
n=4200; s=rng.choice([-1,1],n); b=rng.uniform(0,1,n); ck,cy=P['kas'],P['kasy']; xk=s*(.10+.48*b); zk=.335+.075*np.sin(b*2.3)-.06*b+cy*.09*np.sin(b*np.pi*.8+.4)-ck*.07*(1-b)+rng.uniform(-.045,.045,n)*(1-.5*b); r=isin(np.c_[xk,zk]); s=np.sign(r[:,0]); b=np.clip((np.abs(r[:,0])-.1)/.48,0,1)
yon=np.c_[s*(.35+.75*b),-.35+.2*b,.62*(1-b)-.22*b]; yon+=rng.normal(size=yon.shape)*.16; yon/=np.linalg.norm(yon,axis=1,keepdims=True); kil('kas',tel(r[:,:3],r[:,3:],yon,rng.uniform(.09,.2,len(r)),.02,.045,.03),.0042,KIR,kafa)
for kp,c in zip(KIRP,GZ):
    kp=np.repeat(kp,2,0)+rng.normal(size=(len(kp)*2,3))*.003; no=(kp-c)/np.linalg.norm(kp-c,axis=1,keepdims=True); yon=no*.9+A([0,-.3,-.1]); yon/=np.linalg.norm(yon,axis=1,keepdims=True); kil('kirpik',tel(kp,no,yon,rng.uniform(.035,.06,len(kp)),.004,0,0,np.tile(A([0,0,.03]),(len(kp),1))),.0026,KIR,kafa)
# sakal, yan saç
idx=rng.choice(len(vb),160000); q=vb[idx]; m_=(q[:,2]<-.36)&(q[:,2]>-1.08)&(q[:,1]<.25)&((np.abs(q[:,0])>.33)|(q[:,2]<-.80-.13*P['agiz'])); j=idx[m_][:7500]; yon=nb[j]*.6+A([0,-.1,-.75]); yon/=np.linalg.norm(yon,axis=1,keepdims=True); kil('sakal',tel(vb[j],nb[j],yon,rng.uniform(.012,.04,len(j)),.002,.002),.0021,KIR,kafa)
m_=(np.abs(q[:,0])>.56)&(q[:,2]>-.24)&(q[:,2]<.62)&(q[:,1]>-.42+.22*np.clip(-q[:,2],0,1))&(np.abs(nb[idx][:,0])>.25)&~((np.abs(q[:,0])>.85)&(q[:,2]<.27)); j=idx[m_][:9000]; yon=np.c_[np.sign(vb[j][:,0])*.18,np.full(len(j),.55),np.full(len(j),-.7)]; yon/=np.linalg.norm(yon,axis=1,keepdims=True); kil('sac',tel(vb[j],nb[j],yon,rng.uniform(.10,.2,len(j)),.012,.022),.0032,KIR,kafa)
# ---------- kasket ----------
def tuvit():
    n=256; y,x=np.mgrid[:n,:n]; b=(x//32)%2; dg=(x*np.where(b,1,-1)+y)%16; h=(dg<8)*1.; h=gaussian_filter(h,1.,mode='wrap'); w=np.random.default_rng(3).normal(size=(n,n)); w=gaussian_filter(w,1.2,mode='wrap'); w/=w.std(); c=A([.12,.115,.13])*(1-h[...,None])+A([.40,.37,.33])*h[...,None]; c*=(1+.16*w)[...,None]; ip=(np.random.default_rng(5).random((n,n))>.9985)*1.; ip=gaussian_filter(ip,1.6,mode='wrap')*12; c+=ip[...,None]*A([.5,.16,.05]); return np.clip(c,0,1),h+.25*w
tc,th=tuvit(); TUVIT=mat('tuvit',Roughness=.95,Sheen_Weight=.3); d=D(TUVIT); cc=doku(d,resim('tv',tc**(1/2.2)),(2.4,2.4),kutulu=True); hh=doku(d,resim('tvh',th,True),(2.4,2.4),kutulu=True); d.l(cc,d.b.inputs['Base Color']); d.l(d.bump(hh,.9,.02),d.b.inputs['Normal'])
kas=bpy.data.objects.new('kasket',None); COL.objects.link(kas); kas.parent=kafa; kas.location=(0,.03,.70); kas.rotation_euler=(-.02,0,0)
nu,nv=240,110; ph=np.linspace(0,2*np.pi,nu,endpoint=False); tt=np.linspace(0,1,nv); T_,F_=np.meshgrid(tt,ph,indexing='ij'); on=-np.sin(F_); 
pr=np.where(T_<.30,1+.17*np.sin(T_/.30*np.pi/2),1.17*np.sqrt(np.clip(1-((T_-.30)/.70)**2.3,0,1))); zz=np.where(T_<.30,-.02+.20*(T_/.30)**1.2,.18+.235*np.sin((T_-.30)/.70*np.pi/2)); zz=zz-.13*np.clip(on,0,1)*np.clip(T_/.3,0,1)*np.sqrt(np.clip(pr,0,1))+.07*np.clip(-on,0,1)*T_*(1-T_)*2
kr=.016*np.sin(F_*7+T_*5)*np.sin(T_*np.pi)+.011*np.sin(F_*13-T_*9)*np.sin(T_*np.pi); X=.93*pr*np.cos(F_)*(1+kr); Y=1.0*pr*np.sin(F_)*(1+kr)-.07*on*np.clip(T_/.3,0,1)*pr; Z=zz+kr*1.2
vv=np.stack([X,Y,Z],-1).reshape(-1,3); uv=np.c_[X.ravel(),Y.ravel(),Z.ravel()]*.5; o=mesh('sapka',vv,izgara(nu,nv,True),TUVIT,uv,ust=kas) if 0 else mesh('sapka',vv,izgara(nu,nv,True),TUVIT,None,uv,kas); mo=o.modifiers.new('k','SOLIDIFY'); mo.thickness=.035
vv_=vv; nu2,nv2=160,40; a=np.linspace(-1.12,1.12,nu2); b=np.linspace(0,1,nv2); B_,A_=np.meshgrid(b,a,indexing='ij'); uz=.40*np.cos(A_*1.28)**.75; X=np.sin(A_)*(.95+uz*B_*.55); Y=-np.cos(A_)*(.99+uz*B_)-.02; Z=.03-.11*B_**1.4*np.cos(A_)-.10*np.abs(np.sin(A_))**2.2*(1+.4*B_); vv=np.stack([X,Y,Z],-1).reshape(-1,3); o=mesh('siper',vv,izgara(nu2,nv2),TUVIT,None,np.c_[X.ravel(),Y.ravel(),Z.ravel()]*.5,kas); mo=o.modifiers.new('k','SOLIDIFY'); mo.thickness=.05; mo.offset=0; o.data.materials.append(mat('kenar',(.17,.16,.155),Roughness=.95,Sheen_Weight=.3)); mo.material_offset_rim=1; mo=o.modifiers.new('b','BEVEL'); mo.width=.02; mo.segments=3
kb=np.random.default_rng(9); i=kb.choice(len(vv_),5000); sk_=vv_[i]; nn=sk_-A([0,0,-.3]); nn/=np.linalg.norm(nn,axis=1,keepdims=True); kil('kashav',tel(sk_+nn*.01,nn,nn*.5+kb.normal(size=(5000,3))*.6,kb.uniform(.01,.03,5000),.03,.01),.0010,KIR,kas)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.065,location=(0,-.03,.42)); o=bpy.context.object; o.scale=(1,1,.5); o.data.materials.append(TUVIT); bpy.ops.object.shade_smooth(); o.parent=kas
# ---------- gövde ----------
kafa.rotation_euler=P['bas']; kafa.location=(0,-.04,0)
def govde(phi,z,ek=0):
    zt=np.interp(z,[-4.6,-3.9,-3.2,-2.6,-2.1,-1.78,-1.58,-1.46],[1.42,1.48,1.46,1.42,1.33,1.08,.78,.56]); yt=np.interp(z,[-4.6,-3.9,-3.2,-2.6,-2.1,-1.78,-1.58,-1.46],[1.12,1.18,1.12,1.0,.90,.76,.63,.53]); p=2.35; c,s=np.cos(phi),np.sin(phi); r=(np.abs(c)**p+np.abs(s)**p)**(-1/p); y=(yt+ek)*r*s+.12; y=np.where(s<0,y-.10*np.exp(-((z+3.3)/.7)**2)*np.abs(s)**2,y); return (zt+ek)*r*c,y
from scipy.interpolate import PchipInterpolator as PC
_z=[-4.6,-3.9,-3.2,-2.6,-2.1,-1.80,-1.60,-1.46]; _a=PC(_z,[1.42,1.48,1.46,1.42,1.30,1.05,.79,.60]); _b=PC(_z,[1.12,1.18,1.12,1.0,.90,.77,.65,.55])
def govde(phi,z,ek=0):
    p=2.3; c,s=np.cos(phi),np.sin(phi); r=(np.abs(c)**p+np.abs(s)**p)**(-1/p); y=(_b(z)+ek)*r*s+.12; y=np.where(s<0,y-.10*np.exp(-((z+3.3)/.7)**2)*np.abs(s)**2,y); return (_a(z)+ek)*r*c,y
nu,nv=520,300; F_=np.linspace(-np.pi/2+.0,1.5*np.pi,nu,endpoint=False); zz=np.linspace(-4.5,-1.46,nv); Z_,Q_=np.meshgrid(zz,F_,indexing='ij'); X,Y=govde(Q_,Z_); w=.022*np.sin(Z_*5+Q_*3)*np.sin(Q_*4+1)+.018*np.sin(Z_*9-Q_*5); X=X*(1+w*.6);Y=Y*(1+w*.6)
vk=lambda z: np.interp(z,[-3.02,-1.46],[0,.60]); fc=izgara(nu,nv,True); vv=np.stack([X,Y,Z_],-1).reshape(-1,3); fm=vv[fc].mean(1); fc=fc[~((fm[:,1]<.1)&(np.abs(fm[:,0])<vk(fm[:,2])))]; o=mesh('hirka',vv,fc,HIRKA,None,np.c_[(Q_*1.42).ravel()*8.5,Z_.ravel()*11],None); mo=o.modifiers.new('k','SOLIDIFY'); mo.thickness=.06; mo.offset=1
kb=np.random.default_rng(2); i=kb.choice(len(vv),14000); nn=np.c_[vv[i][:,0]/1.4,vv[i][:,1],np.zeros(len(i))]; nn/=np.linalg.norm(nn,axis=1,keepdims=True); kk=(vv[i][:,1]>.1)|(np.abs(vv[i][:,0])>vk(vv[i][:,2])+.06); kil('hav',tel(vv[i][kk]+nn[kk]*.065,nn[kk],nn[kk]*.5+kb.normal(size=(kk.sum(),3))*.6,kb.uniform(.02,.06,kk.sum()),.03,.01),.0011,TUY)
def tup(yol,rad,m,olc,yas=1.,nu=64,ad='tup',normal_y=None):
    yol=A(yol); s=np.linspace(0,1,len(yol)); sp=[PC(s,yol[:,i]) for i in range(3)]; q=np.linspace(0,1,220); c=np.stack([k(q) for k in sp],1); tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); up=A([0,-1,0.]) if normal_y is None else normal_y; u=np.cross(tg,up); u/=np.linalg.norm(u,axis=1,keepdims=True); w=np.cross(u,tg); ph=np.linspace(0,2*np.pi,nu,endpoint=False); R=rad(q) if callable(rad) else np.full(220,rad); R=R[:,None] if R.ndim==1 else R
    if R.shape[1]==1: R=np.repeat(R,nu,1)
    vv=c[:,None]+R[...,None]*(np.cos(ph)[None,:,None]*u[:,None]+yas*np.sin(ph)[None,:,None]*w[:,None]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; o=mesh(ad,vv.reshape(-1,3),izgara(nu,220,True),m,None,np.stack([np.tile(ph,(220,1))*olc[0],np.repeat(L[:,None],nu,1)*olc[1]],-1).reshape(-1,2)); return o
# ön bantlar
def bant(s):
    z=np.linspace(-1.44,-3.02,30); x=s*(vk(z)+.0); ph=[]; 
    yy=[]; 
    for a,b in zip(x,z):
        f=np.linspace(-np.pi,0,900); X,Y=govde(f,np.full(900,b)); yy.append(Y[np.argmin(np.abs(X-a))])
    return np.c_[x,A(yy)-.045,z]
for s in(-1,1): tup(bant(s),.092,RIBA,(1.4,13),.5)
f=np.full(1,-np.pi/2); alt=[(0,float(govde(f,np.full(1,z))[1][0])-.05,z) for z in np.linspace(-2.98,-4.5,20)]; tup(alt,.105,RIBA,(1.4,13),.45)
DUG=mat('dugme',(.10,.045,.018),Roughness=.22,Coat_Weight=.6)
for z in(-3.22,-3.78):
    y=float(govde(f,np.full(1,z))[1][0])-.125; bpy.ops.mesh.primitive_torus_add(major_radius=.062,minor_radius=.020,major_segments=60,minor_segments=20,location=(0,y,z),rotation=(np.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(DUG); bpy.ops.object.shade_smooth(); bpy.ops.mesh.primitive_cylinder_add(radius=.062,depth=.02,vertices=60,location=(0,y+.004,z),rotation=(np.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(DUG)
    for a in(-1,1):
        for b in(-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0095,location=(a*.017,y-.008,z+b*.017)); bpy.context.object.data.materials.append(mat('ip',(.6,.5,.35)))
# gömlek: ince kareli
def kareli():
    n=512; y,x=np.mgrid[:n,:n]; c=np.ones((n,n,3))*A([.80,.79,.75]); ln=lambda q,p,w:((q%p)<w)[...,None]; c=np.where(ln(x,64,6),c*A([.42,.55,.74]),c); c=np.where(ln(y,64,6),c*A([.42,.55,.74]),c); c=np.where(ln(x+30,64,2),c*A([.75,.42,.34]),c); c=np.where(ln(y+30,64,2),c*A([.75,.42,.34]),c); return c
GOM=mat('gomlek',Roughness=.85,Subsurface_Weight=.05,Sheen_Weight=.15); d=D(GOM); d.l(doku(d,resim('kareli',kareli()),(1.35,1.35)),d.b.inputs['Base Color']); nz=d.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=240; d.l(d.bump(nz.outputs['Fac'],.25,.006),d.b.inputs['Normal'])
nu,nv=200,120; F_=np.linspace(-np.pi,0,nu); Z_,Q_=np.meshgrid(np.linspace(-3.2,-1.36,nv),F_,indexing='ij'); X,Y=govde(Q_,np.minimum(Z_,-1.46),-.055); kir=.014*np.sin(Z_*9+X*7)*np.cos(X*5); Y=Y+kir; mesh('gomlek',np.stack([X,Y,Z_],-1).reshape(-1,3),izgara(nu,nv),GOM,None,np.c_[X.ravel(),Z_.ravel()])
z=np.linspace(-1.5,-3.0,16); yo=[float(govde(f,np.full(1,min(k,-1.46)),-.055)[1][0])-.012 for k in z]; nu=12; xx=np.linspace(-.085,.085,nu); mesh('pat',np.stack([np.tile(xx,(16,1)),np.tile(A(yo)[:,None],(1,nu))-.012*(1-(np.abs(xx)/.085)**8),np.tile(z[:,None],(1,nu))],-1).reshape(-1,3),izgara(nu,16),GOM,None,np.c_[np.tile(xx,(16,1)).ravel()+.2,np.tile(z[:,None],(1,nu)).ravel()])
SED=mat('sedef',(.75,.73,.68),Roughness=.15,Coat_Weight=1)
for z in(-1.72,-2.12,-2.5): bpy.ops.mesh.primitive_cylinder_add(radius=.034,depth=.018,vertices=40,location=(0,float(govde(f,np.full(1,z),-.055)[1][0])-.035,z),rotation=(np.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(SED); b=o.modifiers.new('b','BEVEL'); b.width=.006; b.segments=3
# yaka
for s in(-1,1):
    nu,nv=70,30; a=np.linspace(.10,2.9,nu); b=np.linspace(0,1,nv); B_,A_=np.meshgrid(b,a,indexing='ij'); sv=np.exp(-((A_-.10)/.55)**2); h=.20+.27*sv; R=.555+.10*np.sin(B_*np.pi/2)+.055*B_; zc=-1.27-.10*sv; X=s*np.sin(A_)*R*1.0+s*.10*sv*B_; Y=-np.cos(A_)*R*.95+.12-.05*sv*B_; Z=zc-h*B_**1.15+.035*np.sin(B_*np.pi); o=mesh('yaka',np.stack([X,Y,Z],-1).reshape(-1,3),izgara(nu,nv),GOM,None,np.c_[A_.ravel()*.6,Z.ravel()]); mo=o.modifiers.new('k','SOLIDIFY'); mo.thickness=.022
# ---------- eller ----------
TEN2=TEN
def el(poz):
    # parmaklar +z, avuç -y
    bz={'i':(-.155,.245),'o':(-.052,.265),'y':(.052,.25),'s':(.148,.205)}; boy={'i':(.19,.135,.105),'o':(.205,.145,.11),'y':(.19,.135,.105),'s':(.15,.105,.09)}; R={'i':.062,'o':.064,'y':.060,'s':.053}
    ac={'isaret':{'i':(.04,.10,.12),'o':(1.35,1.75,1.0),'y':(1.42,1.75,1.0),'s':(1.45,1.7,1.0)},'tepsi':{'i':(.16,.22,.2),'o':(.12,.2,.2),'y':(.16,.24,.2),'s':(.22,.3,.24)}}[poz]; L=[]; tir=[]
    for k,(x,z) in bz.items():
        p=A([x,0,z-.03]); a=0; r=R[k]; yay=x*(.55 if poz=='tepsi' else .12); seg=[]
        for j,l in enumerate(boy[k]):
            a+=ac[k][j]; q=p+l*A([np.sin(yay)*np.cos(a),-np.sin(a),np.cos(a)]); seg.append((p,q,r*(1-.07*j),r*(1-.07*(j+1)))); p=q
        L.append(seg); dr=A([np.sin(yay)*np.cos(a),-np.sin(a),np.cos(a)]); arka=A([0,np.cos(a),np.sin(a)]); tir.append((q,dr,arka,r*.83))
    if poz=='isaret': bp=[A([-.17,-.04,-.10]),A([-.235,-.17,.045]),A([-.13,-.245,.155]),A([-.015,-.265,.205])]
    else: bp=[A([-.17,-.03,-.10]),A([-.30,-.13,.02]),A([-.33,-.24,.14]),A([-.30,-.30,.245])]
    L.append([(bp[0],bp[1],.088,.076),(bp[1],bp[2],.074,.068),(bp[2],bp[3],.067,.058)]); dr=(bp[3]-bp[2]); dr/=np.linalg.norm(dr); arka=np.cross(dr,A([0,0,1])); arka=A([-.35,-.75,.55]) if poz=='isaret' else A([-.7,-.5,.35]); arka-=dr*(arka@dr); arka/=np.linalg.norm(arka); tir.append((bp[3],dr,arka,.056))
    def f(p):
        d=elip(p,(0,.0,.05),(.215,.098,.245)); d=smin(d,elip(p,(-.12,-.055,-.03),(.105,.085,.16)),.06); d=smin(d,elip(p,(.13,-.045,-.03),(.085,.075,.17)),.06); d=smin(d,kap(p,(0,.0,-.1),(0,.01,-.62),.135,.15),.09); dd=None
        for seg in L:
            e=None
            for a,b,r1,r2 in seg: q=kap(p,a,b,r1,r2); e=q if e is None else smin(e,q,.006)
            for a,b,r1,r2 in seg[1:]: e=smin(e,np.linalg.norm(p-a,axis=-1)-r1*1.0,.004)
            dd=e if dd is None else smin(dd,e,.012)
        return smin(d,dd,.035)
    v,fc=yuzey(f,(-.46,-.50,-.66),(.40,.24,.86),.0085); n=normal(v,fc); dsp=np.zeros(len(v)); ren=np.tile(A([.66,.36,.235]),(len(v),1))
    for seg in L:
        for (a,b,r1,_) in seg[1:]:
            dr=(b-a)/np.linalg.norm(b-a); q=v-a; u=q@dr; rr=np.linalg.norm(q-u[:,None]*dr,axis=1); m=np.exp(-(np.maximum(0,rr-r1*1.3)/.02)**2)
            for k in(-.018,0,.018): dsp-=.0045*g(u-k,.0045)*m
            ren=ren*(1-.35*(g(u,.05)*m)[:,None])+.35*(g(u,.05)*m)[:,None]*A([.68,.24,.17])
    for q,dr,ar,r in tir: m=g(np.linalg.norm(v-q-dr*r*.5,axis=1),.07); ren=ren*(1-.4*m[:,None])+.4*m[:,None]*A([.70,.26,.19])
    kok=bpy.data.objects.new('el',None); COL.objects.link(kok); mesh('elm',v+n*dsp[:,None],fc,TEN2,ren,ust=kok); TR=mat('tirnak',(.62,.33,.25),Roughness=.35,Coat_Weight=.15,Subsurface_Weight=.2,Subsurface_Scale=.03)
    for q,dr,ar,r in tir:
        yn=np.cross(dr,ar); nu=24; a=np.linspace(-.95,.95,nu); b=np.linspace(-1,1,nu); B_,A_=np.meshgrid(b,a,indexing='ij'); kn=np.where(B_>0,1-.25*B_**4,1-.18*B_**2); pt=(q+dr*r*.18)+(B_*r*.72)[...,None]*dr+(np.sin(A_*kn)*r*.90)[...,None]*yn+((np.cos(A_*kn)*r*1.0+.006-np.clip(B_,0,1)**2*r*.10))[...,None]*ar; o=mesh('tirnak',pt.reshape(-1,3),izgara(nu,nu),TR,ust=kok); mo=o.modifiers.new('k','SOLIDIFY'); mo.thickness=.007
    return kok
def kol(yol,rad): return tup(yol,rad,HIRKA,(5.6,11),1.,96,'kol')
def kr_rad(r0,r1,f=0):
    r0*=.94
    def h(q): ph=np.linspace(0,2*np.pi,96,endpoint=False); R=((r0+(r1-r0)*q**1.1)*(.62+.38*np.clip(q/.2,0,1)**.7))[:,None]*np.ones((1,96)); return R*(1+.06*np.sin(q[:,None]*46+2.2*np.sin(ph)+f)*np.exp(-((q[:,None]-.52)/.17)**2)+.035*np.sin(q[:,None]*24+ph*2+f)+.05*np.exp(-((q[:,None]-.9)/.05)**2))
    return h
def bilek(p,yon,r):
    p,yon=A(p),A(yon)/np.linalg.norm(yon); return tup([p-yon*.34,p-yon*.12,p+yon*.07],r,RIBA,(3.2,13),1.,72),tup([p,p+yon*.06,p+yon*.13],r*.86,GOM,(.12,1),1.,72)
# sağdaki kol: parmak yukarıda
yo=A([.03,-.12,1.]); w=A([1.36,-1.15,-1.72]); SAGW=w; SAGKOL=kol([(.55,.16,-2.0),(1.08,.10,-2.08),(1.50,.0,-2.5),(1.76,-.25,-2.95),(1.62,-.78,-2.62),w-yo*.12],kr_rad(.47,.235)); SAGB=bilek(w,yo,.215); e=el('isaret'); SAGEL=e; e.location=w+yo*.58; e.scale=(1.12,)*3; e.rotation_euler=(.10,-.06,.30)
# soldaki kol: çay tabağı
yo=A([.80,-.55,.10]); yo/=np.linalg.norm(yo); w=A([-1.12,-1.45,-2.96]); SOLKOL=kol([(-.55,.16,-2.0),(-1.08,.10,-2.08),(-1.52,.05,-2.5),(-1.76,-.35,-3.0),(-1.55,-1.02,-3.10),w-yo*.12],kr_rad(.47,.235,1.3)); SOLB=bilek(w,yo,.215)
e=el('tepsi'); SOLEL=e; zx=Vector(yo); up=Vector((0,0,1)); yy=-(up-zx*up.dot(zx)).normalized(); xx=yy.cross(zx); e.matrix_world=Matrix.Translation(Vector(w+yo*.60))@Matrix((xx,yy,zx)).transposed().to_4x4()@Matrix.Scale(1.12,4)
# ---------- çay ----------
def torna(pr,m,n=120,ust=None,k=60):
    pr=A(pr,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; q=np.linspace(0,s[-1],k*2); r=PC(s,pr[:,0])(q); z=PC(s,pr[:,1])(q); a=np.linspace(0,2*np.pi,n,endpoint=False); return mesh('torna',np.stack([r[:,None]*np.cos(a),r[:,None]*np.sin(a),np.repeat(z[:,None],n,1)],-1).reshape(-1,3),izgara(n,len(q),True),m,ust=ust)
cay=bpy.data.objects.new('cay',None); COL.objects.link(cay); tp=w+yo*1.02; cay.location=(tp[0]-.02,tp[1]-.02,tp[2]+.215); cay.scale=(1.22,)*3
CAM=mat('cam',(1,1,1),Roughness=0,IOR=1.47,Transmission_Weight=1); CAY=mat('caysu',(.62,.075,.006),Roughness=0,IOR=1.33,Transmission_Weight=1); POR=mat('porselen',(.80,.79,.76),Roughness=.12,Coat_Weight=.7); KIRM=mat('kirmizi',(.50,.022,.018),Roughness=.2,Coat_Weight=.6)
torna([(0,.0),(.13,.0),(.155,.012),(.158,.05),(.135,.12),(.112,.20),(.125,.29),(.158,.38),(.172,.44),(.166,.443),(.152,.38),(.117,.29),(.103,.20),(.126,.12),(.146,.055),(.13,.035),(0,.032)],CAM,ust=cay,k=90)
torna([(0,.034),(.128,.037),(.1445,.057),(.1245,.121),(.1015,.20),(.1155,.29),(.1435,.355),(.1445,.359),(.138,.357),(0,.356)],CAY,ust=cay,k=90)
torna([(0,-.035),(.17,-.035),(.20,-.02),(.33,.03),(.345,.036),(.338,.043),(.20,-.004),(.17,-.012),(0,-.012)],POR,ust=cay); torna([(.318,.034),(.334,.0415),(.338,.0455),(.332,.045),(.316,.037)],KIRM,ust=cay)
bpy.ops.mesh.primitive_cube_add(size=.085,location=(.245,-.06,.052),rotation=(.1,.18,.5)); o=bpy.context.object; b=o.modifiers.new('b','BEVEL'); b.width=.008; b.segments=3; sk=mat('seker',(.93,.92,.90),Roughness=.7,Subsurface_Weight=.4,Subsurface_Scale=.02); d=D(sk); nz=d.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=60; d.l(d.bump(nz.outputs['Fac'],.8,.01),d.b.inputs['Normal']); o.data.materials.append(sk); o.parent=cay
GOVDE=[o for o in COL.objects if o.parent is None]
# ---------- mekân ----------
def ahsap(ad,a,b):
    m=mat(ad,a,Roughness=.38,Coat_Weight=.25,Coat_Roughness=.25); d=D(m); tc=d.n('ShaderNodeTexCoord'); mp=d.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,4,4); d.l(tc.outputs['Object'],mp.inputs['Vector']); n=d.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3.2; n.inputs['Detail'].default_value=9; n.inputs['Distortion'].default_value=1.2; d.l(mp.outputs['Vector'],n.inputs['Vector']); r=d.n('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(*b,1); r.color_ramp.elements[1].position=.66; r.color_ramp.elements[1].color=(*a,1); d.l(n.outputs['Fac'],r.inputs['Fac']); d.l(r.outputs['Color'],d.b.inputs['Base Color']); d.l(d.bump(n.outputs['Fac'],.3,.02),d.b.inputs['Normal']); return m
def kutu(c,s,m,bv=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False); b=o.modifiers.new('b','BEVEL'); b.width=bv; b.segments=3; o.data.materials.append(m); return o
AH=ahsap('ahsap',(.36,.155,.055),(.13,.045,.016)); DV=mat('duvar',(.055,.21,.22),Roughness=.9); d=D(DV); nz=d.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=10; d.l(d.bump(nz.outputs['Fac'],.4,.05),d.b.inputs['Normal'])
kutu((0,-2.6,-4.02),(12,2.3,.22),AH,.05); kutu((0,4.6,-3),(16,.2,24),DV); [kutu((q_*.78,-3.62,-6.4),(.74,.1,4.6),AH,.03) for q_ in range(-7,8)]; kutu((0,4.3,1.05),(9,.95,.13),AH)
for i in range(-9,10): kutu((i*.78,4.44,-3.4),(.72,.1,3.6),AH,.04)
kutu((0,4.36,-1.55),(16,.22,.16),AH)
PIR=mat('pirinc',(.78,.50,.17),Metallic=1,Roughness=.22); BAK=mat('bakir',(.72,.29,.15),Metallic=1,Roughness=.25)
cd=bpy.data.objects.new('caydanlik',None); COL.objects.link(cd); cd.location=(1.55,4.15,1.12); torna([(0,0),(.36,0),(.47,.08),(.50,.3),(.40,.52),(.29,.58),(0,.58)],BAK,ust=cd); torna([(0,.58),(.25,.58),(.35,.68),(.36,.85),(.27,1.0),(.17,1.06),(0,1.08)],BAK,ust=cd); torna([(0,1.06),(.04,1.08),(.07,1.14),(.04,1.2),(0,1.21)],PIR,ust=cd); o=tup([(1.10,4.15,1.35),(.84,4.1,1.5),(.76,4.05,1.72)],lambda q:.075-.035*q,BAK,(1,1),1,32); tup([(2.02,4.15,1.6),(2.35,4.15,1.55),(2.3,4.15,1.25),(2.0,4.15,1.22)],.045,PIR,(1,1),1,24)
for i,(x,h,c) in enumerate([(-2.35,.95,(.62,.36,.10)),(-1.62,.75,(.42,.07,.03)),(-.95,.9,(.66,.52,.26))]):
    kv=bpy.data.objects.new('kavanoz',None); COL.objects.link(kv); kv.location=(x,4.2,1.12); torna([(0,.02),(.25,.02),(.27,.08),(.27,h*.72),(0,h*.72)],mat('ic',c,Roughness=.8),ust=kv,k=30); torna([(0,0),(.27,0),(.30,.05),(.30,h*.85),(.22,h*.93),(.22,h),(.205,h),(.205,h*.93),(.285,h*.84),(.285,.06),(0,.02)],CAM,ust=kv,k=40); torna([(0,h+.12),(.2,h+.12),(.245,h+.09),(.245,h-.04),(0,h-.04)],PIR,ust=kv,k=30)
nb_=bpy.data.objects.new('nazar',None); COL.objects.link(nb_); nb_.location=(2.35,4.38,-.35); nb_.rotation_euler=(np.pi/2,0,0)
for r,h,c in((.36,.05,(.01,.035,.42)),(.24,.08,(.85,.86,.85)),(.165,.10,(.12,.45,.80)),(.085,.12,(.005,.005,.008))): torna([(0,-.05),(r,-.05),(r*1.02,h*.4),(r*.8,h),(0,h*1.05)],mat('nz',c,Roughness=.05,Coat_Weight=1),ust=nb_,k=30)
sa=bpy.data.objects.new('saat',None); COL.objects.link(sa); sa.location=(-2.25,4.42,-.42); sa.rotation_euler=(np.pi/2,0,0)
torna([(.50,-.02),(.62,-.02),(.64,.06),(.60,.14),(.54,.12),(.50,.05)],AH,ust=sa,k=30); torna([(0,.02),(.52,.02),(.52,.04),(0,.04)],mat('kadran',(.80,.75,.62),Roughness=.5),ust=sa,k=20); torna([(.485,.05),(.52,.05),(.52,.10),(.505,.11),(.485,.05)],PIR,ust=sa,k=20)
KOY=mat('koyu',(.03,.03,.035),Roughness=.4)
def cubuk(a,r0,r1,w,z,m,ust):
    o=kutu((0,0,0),(w,abs(r1-r0),.012),m,.004); o.parent=ust; o.location=(math.sin(a)*(r0+r1)/2,math.cos(a)*(r0+r1)/2,z); o.rotation_euler=(0,0,-a)
for i in range(12): cubuk(i*math.pi/6,.40,.47 if i%3 else .48,.018 if i%3 else .034,.05,KOY,sa)
cubuk(math.radians(305),-.06,.27,.034,.065,KOY,sa); cubuk(math.radians(48),-.08,.40,.024,.08,KOY,sa); torna([(0,.09),(.03,.09),(.03,.05)],PIR,ust=sa,k=8)
# ---------- ışık, kamera ----------
def alan(k,hd,g_,b,renk):
    l=bpy.data.lights.new('l','AREA'); l.energy=g_; l.shape='RECTANGLE'; l.size,l.size_y=b; l.color=renk; o=bpy.data.objects.new('l',l); COL.objects.link(o); o.location=k; o.rotation_euler=(Vector(hd)-Vector(k)).to_track_quat('-Z','Y').to_euler(); return o
alan((-5.2,-5.0,3.6),(0,-.4,-.6),820,(2.6,3.4),(1,.86,.70)); alan((5.5,-4.5,.8),(0,-.4,-.8),170,(4,5),(.62,.78,1)); alan((3.8,3.4,3.6),(0,0,-.2),620,(1.6,3),(1,.74,.48)); alan((-3.8,3.2,2.8),(0,0,-.4),260,(1.4,3),(.6,.8,1)); alan((-1.5,2.2,4.6),(0,4.5,.8),240,(3,1.2),(1,.80,.55)); alan((0,-7,-1.2),(0,0,-1.2),45,(5,2),(1,.95,.9))
W_=bpy.data.worlds.new('w'); S.world=W_; W_.use_nodes=True; W_.node_tree.nodes['Background'].inputs[0].default_value=(.16,.19,.24,1); W_.node_tree.nodes['Background'].inputs[1].default_value=.35
cm=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cm); COL.objects.link(co); S.camera=co; cm.lens=70; cm.sensor_fit='VERTICAL'; cm.sensor_height=36; kz=P.get('kamera',[.25,-13.6,-.35,0,-.3,-1.12]); co.location=kz[:3]; co.rotation_euler=(Vector(kz[3:])-Vector(kz[:3])).to_track_quat('-Z','Y').to_euler(); cm.dof.use_dof=True; cm.dof.focus_distance=(Vector((0,-.9,0))-Vector(kz[:3])).length; cm.dof.aperture_fstop=.6*P.get('f',1)
if __name__=='__main__':
    r=S.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=int(sys.argv[2]); c=S.cycles; c.device='CPU'; c.samples=int(sys.argv[3]); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.transmission_bounces=8; c.transparent_max_bounces=8; c.caustics_refractive=False; c.caustics_reflective=False; c.use_adaptive_sampling=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.15; r.filepath=sys.argv[1]; r.use_persistent_data=True
    t0=time.time(); bpy.ops.render.render(write_still=True); print('SURE',round(time.time()-t0,1))
