import sys, numpy as np
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image
r=[]
for f in sys.argv[2:]:
    z=np.load(f); Z=zoom(np.where(z['m'],z['d'][...,2],0),4,order=1)[::-1]; Z=gaussian_filter(Z,2); gy,gx=np.gradient(Z,.175); l=np.array([-.8,.25,.42]); l/=np.linalg.norm(l); s=(-gx*l[0]+gy*l[1]+l[2])/np.sqrt(gx**2+gy**2+1); r.append(np.clip(s,0,1))
Image.fromarray((np.concatenate(r,1)*255).astype(np.uint8)).save(sys.argv[1])
