# weicher Lichthof und etwas Saettigung, fuer Standbild und alle Filmbilder gleich
import sys; import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
def post(a,b,size=None):
    I=np.asarray(Image.open(a).convert('RGB')).astype(np.float32)/255; L=I**2.2; n=I.shape[0]
    y=(L*[.25,.6,.15]).sum(-1,keepdims=True); k=np.clip((y-.22)/.4,0,1); h=L*k*k*(3-2*k); g=sum(w*np.stack([gaussian_filter(h[...,c],n*s) for c in range(3)],-1) for s,w in ((.008,.30),(.035,.35),(.10,.22)))*np.array([1,.72,.55],np.float32)
    L=1-(1-np.clip(L,0,1))*(1-np.clip(g,0,1)); m=L.mean(-1,keepdims=True); L=np.clip(m+(L-m)*1.05,0,1)
    o=L**(1/2.2); rng=np.random.default_rng(1); o+=(rng.random(o.shape)-.5)/255
    im=Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)); 
    if size: im=im.resize((size,size),Image.LANCZOS)
    im.save(b)
if __name__=='__main__': post(sys.argv[1],sys.argv[2])
