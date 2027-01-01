import numpy as np, os
from PIL import Image
K='w/k/'; L=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(float)
st=Image.open('w/1s.png').convert('RGB'); st.save('1.png',optimize=True)
end=np.asarray(st.resize((480,480),Image.LANCZOS)).astype(float)
y,x=np.mgrid[:480,:480]; r=np.hypot(x-239.5,y-239.5)/236.7; m=np.clip((r-.905)/.02,0,1)[...,None]; prev=None
print('Ende gerendert gegen Standbild', np.abs(L(K+'060.png')-end).mean())
for n in range(75):
    f='000' if n<5 else '%03d'%n if n<56 else '060'
    a=L(K+f+'.png')*(1-m)+end*m; k=min(max((n-44)/12,0),1); k=k*k*(3-2*k); a=a*(1-k)+end*k
    Image.fromarray(a.round().clip(0,255).astype('uint8')).save('1_f/%03d.png'%n)
    if prev is not None: print(n,'%.2f'%np.abs(a-prev).mean(),end='  ')
    prev=a
print()
S=Image.new('RGB',(6*320,2*320))
for j,n in enumerate((0,10,15,19,23,27,31,35,39,43,50,74)): S.paste(Image.open('1_f/%03d.png'%n).resize((320,320),Image.LANCZOS),(j%6*320,j//6*320))
S.save('w/s.png')
