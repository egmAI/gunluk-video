"""Gerçek akışkan benzetimiyle alev dokusu üretir (bir kez). alev.npz: 10 sn, 30 fps, sıcaklık 0-255"""
import numpy as np,sys
from scipy.ndimage import map_coordinates,zoom,gaussian_filter
W,H=160,256; rng=np.random.default_rng(3); Y,X=np.mgrid[0:H,0:W].astype(np.float32); u=np.zeros((H,W),np.float32); v=u.copy(); T=u.copy()
kx=np.fft.fftfreq(W)*2*np.pi; ky=np.fft.fftfreq(H*2)*2*np.pi; KX,KY=np.meshgrid(kx,ky); K2=KX**2+KY**2; K2[0,0]=1
def yans(u,v,G=0):
    a=np.vstack([u,u[::-1]]); b=np.vstack([v,-v[::-1]]); A,B=np.fft.fft2(a),np.fft.fft2(b); d=(KX*A+KY*B)/K2+1j*np.fft.fft2(np.vstack([G,G[::-1]]))/K2; return np.fft.ifft2(A-KX*d).real[:H].astype(np.float32),np.fft.ifft2(B-KY*d).real[:H].astype(np.float32)
def tasi(f,u,v,dt): return map_coordinates(f,[Y-dt*v,X-dt*u],order=1,mode='constant')
ad=int(sys.argv[2]) if len(sys.argv)>2 else 300; cik=[]; x=(X[0]-W/2)/(W/2); taban=np.clip((.56-np.abs(x))/.10,0,1); fz=rng.uniform(0,6.28,(9,)); dt=1.
for k in range((ad+60)*4):
    t=k/120; n=1+.45*sum(np.sin(x*(3+2.3*i)+t*(5+2.1*i)*(1 if i%2 else -1)+fz[i]) for i in range(6))/2.2; T[:7]=np.maximum(T[:7],np.clip(taban*n,0,1.25))
    v+=dt*.085*T; w=np.gradient(v,axis=1)-np.gradient(u,axis=0); m=np.abs(w); gx,gy=np.gradient(m,axis=1),np.gradient(m,axis=0); g=np.hypot(gx,gy)+1e-5; u+=dt*.15*gy/g*w; v-=dt*.15*gx/g*w
    v[:5]=np.maximum(v[:5],1.5*taban*n); v+=.05*np.maximum(0,1.3-v)*np.clip(.62-np.abs(x),0,.3)/.3; G=.030*np.clip(T-.25,0,1)*np.exp(-Y/60); u,v=yans(u,v,G); u,v=tasi(u,u,v,dt)*.955,tasi(v,u,v,dt)*.996; T=tasi(T,u,v,dt); T=np.maximum(0,T-dt*(.0062+.006*(1-np.clip(T,0,1))**2*(T>0)+.0040*(Y/H)))
    if k%4==0 and k>=240: cik.append((np.clip(T/1.15,0,1)*255).astype(np.uint8))
A=np.array(cik); np.savez_compressed(sys.argv[1],a=A); print(A.shape,A.mean(),np.abs(v).max())
