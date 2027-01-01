import numpy as np; from PIL import Image
L=lambda f:np.asarray(Image.open(f).convert('RGB')).astype(float)
a,b=L('w/pf_027.png'),L('w/pf_028.png'); print((b-a).mean((0,1)),np.abs(b-a).max(),np.percentile(np.abs(b-a),[50,90,99]))
Image.fromarray((np.abs(b-a)*4).clip(0,255).astype(np.uint8)).save('w/d.png')
print([round(L(f'w/pf_{k:03d}.png').mean(),2) for k in range(29)])
