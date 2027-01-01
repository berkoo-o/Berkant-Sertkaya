import lib,e1n,subprocess,sys,os,math,numpy as np; from lib import *; from PIL import Image
from anim import zustand,weich
E_=np.array([0,-1.35,5.2]); Z=np.array([0,-.045,0])-E_; Z/=np.linalg.norm(Z); X=np.cross(Z,[0,1,0]); X/=np.linalg.norm(X); Y=np.cross(X,Z)
def proj(p,S): d=np.array(p)-E_; k=d@Z*.272; return (d@X/k+1)/2*S,(1-d@Y/k)/2*S
def flick(L,S,spp,alt,neu):
    # Baumflaeche: Dreieck unmittelbar vor der pic-Zeile mit Raster 10
    n=[i for i,l in enumerate(L) if l.startswith('pic 10 ')][0]; t=[float(v) for v in L[n-1].split()[1:10]]; q=[proj(t[k:k+3],S) for k in (0,3,6)]
    x0,x1=int(min(p[0] for p in q))-2,int(max(p[0] for p in q))+3; y0,y1=int(min(p[1] for p in q))-2,int(max(p[1] for p in q))+3; b=(max(0,x0),max(0,y0),min(S,x1),min(S,y1))
    D0=lib.D; 
    s=f'img {S} {spp} 8\ncrop {b[0]} {b[1]} {b[2]} {b[3]}\n'+'\n'.join(L); r=subprocess.run([D0+'ptc'],input=s.encode(),capture_output=True); assert r.returncode==0
    a=np.frombuffer(r.stdout,np.float32).reshape(S,S,3).copy(); y,x=np.mgrid[0:S,0:S]/S*2-1; k=np.hypot(x,y); a*=(1-.14*np.clip((k-.55)/.8,0,1)**2)[...,None]; a=a*(1+a*.09)/(1+a*.30)*1.08; a=np.clip(a,0,1)**(1/2.2); a+=(np.random.default_rng(3).random((S,S,1))-.5)*.010
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); o=Image.open(alt).convert('RGB'); d=np.abs(np.asarray(im.crop(b)).astype(int)-np.asarray(o.crop(b))).max(2); o.paste(im.crop(b),b[:2]); o.save(neu); return b,round(float((d>6).mean()),3)
if __name__=='__main__':
    if sys.argv[1]=='v': e1n.vorb(); sys.exit()
    os.makedirs('e1g',exist_ok=True); T=eval(sys.argv[1])
    for i in T:
        if i=='still': a,b,g,l,d,r=zustand(9); print(flick(e1n.szene(a,b,g,l,d,r)[0],1080,170,'../1.png','1n.png'),flush=True)
        else: a,b,g,l,d,r=zustand(i/25); print(i,flick(e1n.szene(a,b,g,l,d,r,weich=weich(i/25))[0],480,60,f'e1f/{i:03d}.png',f'e1g/{i:03d}.png'),flush=True)
