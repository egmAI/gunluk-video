# Örnek kimlik kartı: elde tutulur, 'kimlik' sahnesinde alanları tek tek işaretlenir.
def kimlik_tex():
    W,H=1600,1008; g=np.linspace(0,1,H)[:,None,None]; a=np.broadcast_to((A((232,240,236))*(1-g)+A((196,218,214))*g),(H,W,3)).copy(); yy,xx=np.mgrid[0:H,0:W]
    for q in range(5): a-=((np.abs(np.sin(xx/ (61+q*9)+np.sin(yy/(83+q*13)+q)*2.2+q))<.035)*9)[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); d.rectangle([0,0,W,150],fill=(24,82,84)); d.text((70,76),'KİMLİK KARTI',font=yz(82),fill=KREM,anchor='lm'); d.text((W-70,76),'ÖRNEK',font=yz(60),fill=SARI,anchor='rm')
    d.rounded_rectangle([70,300,520,860],24,fill=(176,196,196)); d.ellipse([190,390,400,630],fill=(92,116,118)); d.pieslice([110,640,480,1080],180,360,fill=(92,116,118)); d.rectangle([60,861,530,1007],fill=im.getpixel((W-20,940)))
    for x,y,b,c in((580,215,'Kimlik No','000 000 000 00'),(580,385,'Adı Soyadı','ÖRNEK VATANDAŞ'),(580,555,'Doğum Tarihi','01.01.1960'),(580,735,'Seri No','X00X00000')): d.text((x,y),b,font=yz(40),fill=(80,104,104)); d.text((x,y+48),c,font=yz(74),fill=KOYU)
    p=[(1130+i*2.6,820+46*math.sin(i*.13)*math.cos(i*.045)-i*.16) for i in range(125)]; d.line(p,fill=(24,40,110),width=9,joint='curve'); d.text((1130,905),'İmza',font=yz(40),fill=(80,104,104)); return np.asarray(im)/255.
def kart_kimlik(ad,ust=None):
    g=bos(ad,(0,0,0)); o=kutu((0,.012,0),(1.72,.024,1.09),mat(ad+'k',(.62,.70,.68),Roughness=.3,Coat_Weight=.6),.011); o.parent=g; levha(baski(ad,KTEX,.28,.8),1.705,1.075,g,(0,-.0012,0)); return g
KTEX=kimlik_tex(); KML=kart_kimlik('kml'); PROP.append(KML); ISR=[]; im_=mat('isaretk',(1,.36,.01),Roughness=.25,Coat_Weight=.6)
def isaretler():
    for kel,x0,y0,x1,y1 in(('fotoğraf',55,285,535,875),('imza',1105,745,1500,965),('seri',560,720,1060,870)):
        fx_=lambda x:(x/1600-.5)*1.705; fz_=lambda y:(.5-y/1008)*1.075; g=bos('isr',(0,0,0)); g.parent=KML; cx,cz=fx_((x0+x1)/2),fz_((y0+y1)/2); g.location=(cx,-.022,cz); w,h=fx_(x1)-fx_(x0),fz_(y0)-fz_(y1)
        for a,b in(((0,0,h/2),(w+.022,.03,.022)),((0,0,-h/2),(w+.022,.03,.022)),((-w/2,0,0),(.022,.03,h)),((w/2,0,0),(.022,.03,h))): o=kutu(a,b,im_,.006); o.parent=g
        ISR.append((g,kel))
isaretler()
def kimlik_kur(u,L,s):
    goster(KML,True); KML.scale=(1.16,)*3; KML.location=(0,-2.75,Z0+.66); KML.rotation_euler=(-.10,0,.32*(1-yum(u,0,.9))-.06*math.sin(u*.8))
    for q,(g,k) in enumerate(ISR): t0=next((a-s['bas'] for w,a,b in s['kelime'] if w.lower().startswith(k)),.8+q*.6); y=yay(u-t0); goster(g,u>t0); g.scale=(max(.01,1.35-.35*y),1,max(.01,1.35-.35*y))
    kamera(ara((-1.3,-11.,-1.7),(.4,-9.6,-2.3),yum(u/L)),(0,-2.75,Z0+.78),(0,-2.8,Z0+.8),1.2)
