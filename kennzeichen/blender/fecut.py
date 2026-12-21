# FE-Schrift in einzelne Zeichen zerlegen (je Zeile Lücken suchen)
import numpy as np, os; from PIL import Image; from scipy.ndimage import label, find_objects
Image.MAX_IMAGE_PIXELS=None; a=255-np.asarray(Image.open('ref/fe12.png').convert('L')); os.makedirs('fe',exist_ok=True)
rows=a.max(1)>128; r=[];s=None
for i,v in enumerate(rows):
    if v and s is None: s=i
    if not v and s is not None: r.append((s,i)); s=None
lines=['ABCDEFGHIJKLM','NOPQRSTUVWXYZ','0123456789ÄÖÜ']; print(len(r),r)
for (y0,y1),L in zip(r,lines):
    lab,n=label(a[y0:y1]>128, structure=np.ones((3,3))); ob=sorted(find_objects(lab),key=lambda o:o[1].start); mg=[]
    for o in ob:
        x0,x1=o[1].start,o[1].stop
        if mg and x0<mg[-1][1]-4: mg[-1][1]=max(mg[-1][1],x1)
        else: mg.append([x0,x1])
    print(L,len(mg))
    for c,(x0,x1) in zip(L,mg): Image.fromarray(a[y0:y1,x0:x1]).save(f'fe/{ord(c)}.png')
