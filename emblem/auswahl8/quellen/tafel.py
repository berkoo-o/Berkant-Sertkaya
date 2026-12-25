# python tafel.py : Uebersicht.png (Profilbilder) und Kleidung.png (T-Shirts)
import os,sys
from PIL import Image, ImageDraw, ImageFont
W=os.path.dirname(os.path.abspath(__file__))+'/'; A=W+'aus/'; os.makedirs(A,exist_ok=True)
F=lambda s,w=800: ImageFont.truetype('/home/user/Berkant-Sertkaya/node_modules/@fontsource/inter-tight/files/inter-tight-latin-%d-normal.woff2'%w,s)
from liste import L
BG=(244,242,238); TX=(26,26,30); GR=(110,107,102); RT=(224,30,43)
def kreis(n): m=Image.new('L',(n*4,n*4),0); ImageDraw.Draw(m).ellipse((0,0,n*4-1,n*4-1),fill=255); return m.resize((n,n),Image.LANCZOS)
def plus(d,cx,cy,r):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(254,44,85)); k=r*.5; w=max(2,round(r*.26)); d.line((cx-k,cy,cx+k,cy),fill='white',width=w); d.line((cx,cy-k,cx,cy+k),fill='white',width=w)
def text(d,x,y,nr,name,satz):
    d.text((x,y),str(nr),font=F(88),fill=RT); w=d.textlength(str(nr),font=F(88))+24; d.text((x+w,y+12),name,font=F(44),fill=TX); d.text((x+w,y+62),satz,font=F(29,600),fill=GR)
    assert x%1080+w+max(d.textlength(satz,font=F(29,600)),d.textlength(name,font=F(44)))<1060,(name,satz)
def kopf(H,t):
    B=Image.new('RGB',(2160,H),BG); d=ImageDraw.Draw(B); d.text(((2160-d.textlength(t,font=F(76)))/2,48),t,font=F(76),fill=TX); return B,d
def profil(k,n): return Image.open(W+k+'_profil.png').convert('RGB').resize((n,n),Image.LANCZOS)
def uebersicht():
    B,d=kopf(190+5*780,'Zehn neue Logos für function.')
    for i,(nr,k,name,satz) in enumerate(L):
        x,y=(i%2)*1080,190+(i//2)*780; B.paste(profil(k,590),(x+60,y),kreis(590))
        B.paste(profil(k,130),(x+790,y+20),kreis(130)); plus(d,x+855,y+150,25)
        for c,g,yy in ((TX,None,205),((185,162,255) if k=='d1' else (255,255,255),(17,17,17),400)):
            m=Image.open(W+k+'_maske.png').convert('RGBA').split()[3].resize((170,170),Image.LANCZOS)
            if g: d.rounded_rectangle((x+750,y+yy-6,x+750+210,y+yy+200),18,fill=g)
            B.paste(Image.new('RGB',(170,170),c),(x+770,y+yy+12),m)
        text(d,x+60,y+612,nr,name,satz)
    B.save(A+'Uebersicht.png')
def kleidung():
    B,d=kopf(190+5*1120,'So sehen sie auf Kleidung aus')
    for i,(nr,k,name,satz) in enumerate(L):
        x,y=(i%2)*1080,190+(i//2)*1120; s=Image.open(W+f's_{k}.png').convert('RGB'); assert s.width==1200
        B.paste(s.crop((0,78,1200,1168)).resize((1056,959),Image.LANCZOS),(x+12,y)); text(d,x+40,y+972,nr,name,satz)
    B.save(A+'Kleidung.png')
for f in (sys.argv[1:] or ['uebersicht','kleidung']): globals()[f]()
