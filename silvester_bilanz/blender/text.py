"""Textebene für die Stiltests: Inter Tight, Lage nach schrift/ANLEITUNG.md"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
f=lambda n,w=800: ImageFont.truetype(f'font_IT{w}.ttf',n)
def kappe(d,x,y,t,fo,fill=(255,255,255)): b=fo.getbbox('H',anchor='ls'); d.text((x,y-b[1]),t,font=fo,fill=fill,anchor='ls')     # y = Oberkante der Großbuchstaben
def bau(src,ziel,ton,titel=None,zahl=None,unter=None,sub=(),quelle='',oben=.62,unten=.66):
    I=np.asarray(Image.open(src).convert('RGB').resize((1080,1920),Image.LANCZOS),np.float32)/255; y=np.arange(1920); s=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); g=oben*(1-s(330,800,y)); h=unten*s(1180,1420,y); k=1-(1-g)*(1-h); T=np.array(ton)/255.; I=I*(1-k[:,None,None]*(1-T[None,None])); im=Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); yy=288
    if zahl: kappe(d,80,yy,zahl,f(168)); yy+=122+38
    for z in titel or []: kappe(d,82,yy,z,f(104)); yy+=108
    if titel: yy+=-108+76+38
    if unter: kappe(d,84,yy,unter,f(42,600))
    for i,z in enumerate(sub): kappe(d,84,1400+58*i,z,f(48,600))
    if quelle: kappe(d,84,1540,quelle,f(24,600),(225,225,225))
    im.save(ziel); return im
J=[('f1/t01.00.png','Stil1_Deutschland_aus_dem_All.png',(10,16,30),None,'77','verletzte Einsatzkräfte',('28 allein in Berlin,','24 in Nordrhein-Westfalen.'),'Quellen: Polizei, Feuerwehr, Stand 01.01.2027 · eigene Summe'),
('f2/t01.00.png','Stil2_77_Helme.png',(8,11,24),None,'77','verletzte Einsatzkräfte',('Jeder Helm steht für einen Menschen,','der in dieser Nacht verletzt wurde.'),'Quellen: Polizei, Feuerwehr, Stand 01.01.2027 · eigene Summe'),
('f3/t01.00.png','Stil3_Roentgenbild.png',(6,12,16),['Er ist zwölf.'],None,'Unna, 29. Dezember 2026',('Und der Böller explodiert','in seiner Hand.'),'Quelle: Rundblick Unna · Röntgenbild nachgestellt'),
('f4/t01.00.png','Stil4_Der_Morgen_danach.png',(64,54,50),None,'77','verletzte Einsatzkräfte',('Jeder Böller auf diesen Stapeln','ist eine verletzte Einsatzkraft.'),'Quellen: Polizei, Feuerwehr, Stand 01.01.2027 · eigene Summe')]
if __name__=='__main__':
    import os
    for s,z,t,ti,za,u,su,q in J:
        if os.path.exists(s): bau(s,z,t,ti,za,u,su,q); print(z)
