import sys, os
from PIL import Image, ImageDraw, ImageFont
FD='/home/user/Berkant-Sertkaya/node_modules/@fontsource/inter-tight/files/inter-tight-latin-%d-normal.woff2'
F=lambda s,w=800: ImageFont.truetype(FD%w,s)
T='/tmp/claude-0/s/292135342584/scratchpad/emblem/t/'
BG=(244,242,238); TX=(26,26,30); GR=(120,117,112); RT=(224,30,43)
from liste import L
def kreis(n):
    m=Image.new('L',(n*4,n*4),0); ImageDraw.Draw(m).ellipse((0,0,n*4-1,n*4-1),fill=255); return m.resize((n,n),Image.LANCZOS)
def plus(B,cx,cy,r):
    d=ImageDraw.Draw(B); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(254,44,85)); k=r*.5; w=max(2,round(r*.26))
    d.line((cx-k,cy,cx+k,cy),fill='white',width=w); d.line((cx,cy-k,cx,cy+k),fill='white',width=w)
def zeichen(n,w,c):
    a=Image.open(f'{T}{n[0]}/{n[1]}_maske.png').convert('RGBA').split()[3].resize((w,w),Image.LANCZOS); return Image.new('RGB',(w,w),c),a
def profil(n,w): return Image.open(f'{T}{n[0]}/{n[1]}_profil.png').convert('RGB').resize((w,w),Image.LANCZOS)
def tafel(nr,n,name,satz):
    B=Image.new('RGB',(1200,1884),BG); d=ImageDraw.Draw(B)
    d.text((44,28),str(nr),font=F(122),fill=RT); x=44+d.textlength(str(nr),font=F(122))+28
    d.text((x,44),name,font=F(56),fill=TX); d.text((x,113),satz,font=F(31,600),fill=GR)
    B.paste(profil(n,140),(1016,24),kreis(140))
    s=Image.open(f'{T}kl/{n}_shirt.png').convert('RGB'); assert s.width==1200,(n,s.width); B.paste(s.crop((0,78,1200,1168)),(0,190))
    y=190+1090+8
    for i,q in enumerate(('stick','label')):
        im=Image.open(f'{T}kl/{n}_{q}.png').convert('RGB'); e=690; o=(im.width-e)//2; t=im.height-e-16 if q=='stick' else o; im=im.crop((o,t,o+e,t+e)).resize((596,596),Image.LANCZOS); B.paste(im,(i*604,y))
    B.crop((0,0,1200,y+596)).save(f'{T}aus/Logo_{nr}.png')
def extra():
    B=Image.new('RGB',(1200,190+2*1098-8),BG); d=ImageDraw.Draw(B); d.text((44,28),'58',font=F(122),fill=RT); x=44+d.textlength('58',font=F(122))+28
    d.text((x,44),'als Muster und in Rot',font=F(56),fill=TX); d.text((x,113),'die Kurven laufen endlos weiter',font=F(31,600),fill=GR)
    for i,q in enumerate(('b1_kette','b1_rot')): B.paste(Image.open(f'{T}kl/{q}.png').convert('RGB').crop((0,78,1200,1168)),(0,190+i*1098))
    B.save(f'{T}aus/Logo_58_Muster_und_Rot.png')
def bogen():
    # 2 Spalten: links Zeichen schwarz auf hell, rechts Profilbild, klein
    n=len(L); sp=2; z=(n+1)//2; W=2160; H=190+z*640; B=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(B)
    t='Neue Logos für Kanal und Kleidung'; d.text(((W-d.textlength(t,font=F(72)))/2,52),t,font=F(72),fill=TX)
    for i,(nr,o,name,satz) in enumerate(L):
        x=(i%sp)*1080; y=190+(i//sp)*640
        c,a=zeichen(o,440,TX); B.paste(c,(x+60,y),a)
        B.paste(profil(o,400),(x+560,y+20),kreis(400)); B.paste(profil(o,100),(x+960,y+300),kreis(100)); plus(B,x+1010,y+400,19)
        d.text((x+60,y+468),str(nr),font=F(84),fill=RT); w=d.textlength(str(nr),font=F(84)); d.text((x+60+w+22,y+478),name,font=F(40),fill=TX); d.text((x+60+w+22,y+526),satz,font=F(27,600),fill=GR)
    B.save(f'{T}aus/Uebersicht.png')
if __name__=='__main__':
    if sys.argv[1:]==['extra']: extra()
    elif len(sys.argv)>1: 
        for nr,o,name,satz in L:
            if o in sys.argv[1:]: tafel(nr,o,name,satz)
    else: bogen()
