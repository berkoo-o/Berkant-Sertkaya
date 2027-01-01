import os,numpy as np; from PIL import Image; from post import post
os.makedirs('1_f',exist_ok=True)
for k in range(29): post(f'w/film/{k:03d}.png',f'w/pf_{k:03d}.png')
F=[np.asarray(Image.open(f'w/pf_{k:03d}.png')).astype(float) for k in range(29)]
E=np.asarray(Image.open('1.png').convert('RGB').resize((480,480),Image.LANCZOS)).astype(float) if os.path.exists('1.png') else F[28]
print('Abstand letztes Filmbild zu Standbild',np.abs(F[28]-E).mean(),np.abs(F[27]-F[28]).mean())
for i in range(75):
    k=min(i//2,27); x=min(1,max(0,(i-51)/6)); x=x*x*(3-2*x)
    Image.fromarray((F[k]*(1-x)+E*x+.5).clip(0,255).astype(np.uint8)).save(f'1_f/{i:03d}.png')
d=[np.abs(F[k+1]-F[k]).mean() for k in range(28)]; print([round(float(v),1) for v in d])
