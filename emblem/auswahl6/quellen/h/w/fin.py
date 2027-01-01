from PIL import Image,ImageChops
import os,numpy as np
O='..'; os.makedirs(O+'/1_f',exist_ok=True)
L=Image.LANCZOS
Image.open('s1/e.png').convert('RGB').resize((1080,1080),L).save(O+'/1.png'); Image.open('s2/e.png').convert('RGB').resize((1080,1080),L).save(O+'/2.png')
E2=Image.open('fr/e.png').convert('RGB').resize((480,480),L); pr=None; d=[]
for i in range(75):
    f=f'fr/{i}.png'; im=Image.open(f).convert('RGB').resize((480,480),L) if i<58 else E2
    im.save(f'{O}/1_f/{i:03d}.png'); a=np.asarray(im).astype(float); d.append(0 if pr is None else np.abs(a-pr).mean()); pr=a
print([round(x,1) for x in d])
S=Image.new('RGB',(1500,1200))
for k,i in enumerate([0,3,7,11,15,19,23,27,31,35,38,41,44,47,50,53,56,58,64,74]): S.paste(Image.open(f'{O}/1_f/{i:03d}.png').resize((300,300),L),(k%5*300,k//5*300))
S.save('kb.png')
