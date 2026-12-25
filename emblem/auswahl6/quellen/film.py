import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
FD='/home/user/Berkant-Sertkaya/node_modules/@fontsource/inter-tight/files/inter-tight-latin-%d-normal.woff2'
F=lambda s,w=800: ImageFont.truetype(FD%w,s)
BG=(244,242,238); TX=(34,34,38); GR=(120,117,112); RT=(224,30,43)
A=[('h','Kopf aus einem Pinselstrich'),('c','Haus mit Schublade'),('f','Endlose Treppe'),('d','Kopf mit Zeitungshut'),('g','Dach ab'),('e','Kern der Sache'),('i','Himmel oder Hölle'),('b','Goldener Kern'),('a','Rote Wendeltreppe')]
S=[('b','Faltspiel aus Glas'),('c','Kugelhaus'),('d','Roter Rollkragen'),('e','Vorhang auf'),('f','Menschen zwischen Säulen'),('h','Hand aus Farbe'),('i','Tür in der Sonne'),('g','Auge des Parlaments'),('a','Rubin hinter Lamellen')]
def kreis(n):
    m=Image.new('L',(n*4,n*4),0); ImageDraw.Draw(m).ellipse((0,0,n*4-1,n*4-1),fill=255); return m.resize((n,n),Image.LANCZOS)
def mitte(d,x,y,t,f,c): d.text((x-d.textlength(t,font=f)/2,y),t,font=f,fill=c)
def plus(B,cx,cy,r):
    d=ImageDraw.Draw(B); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(254,44,85)); k=r*.5; w=max(2,round(r*.26))
    d.line((cx-k,cy,cx+k,cy),fill='white',width=w); d.line((cx,cy-k,cx,cy+k),fill='white',width=w)
def bogen(L,start,typ,titel,out):
    W=2160; z=720; B=Image.new('RGB',(W,170+3*(z+190)),BG); d=ImageDraw.Draw(B); mitte(d,W/2,52,titel,F(64),TX)
    M=kreis(600); K=kreis(132)
    for i,(o,n) in enumerate(L):
        cx=(i%3)*z+z//2; y=170+(i//3)*(z+190); im=Image.open(f'{o}/{typ}.png').convert('RGB')
        B.paste(im.resize((600,600),Image.LANCZOS),(cx-300,y+10),M)
        # daneben so klein wie in der App
        kx,ky=cx-300,y+640; B.paste(im.resize((132,132),Image.LANCZOS),(kx,ky),K); plus(B,kx+66,ky+134,25)
        d.text((kx+168,ky-4),str(start+i),font=F(76),fill=RT); 
        f=F(34,600); w=n.split(' '); z1=n; z2=''
        while d.textlength(z1,font=f)>400: z2=(z1.split(' ')[-1]+' '+z2).strip(); z1=' '.join(z1.split(' ')[:-1])
        d.text((kx+168,ky+80),z1,font=f,fill=TX); 
        if z2: d.text((kx+168,ky+118),z2,font=f,fill=TX)
    B.save(out)
if __name__=='__main__':
    bogen(A,40,1,'Neue Logos 40 bis 48 (diese bewegen sich im Video)','aus/Uebersicht_40-48.png')
    bogen(S,49,2,'Neue Logos 49 bis 57 (Standbilder)','aus/Uebersicht_49-57.png')
    W,H=1080,1920
    fr={o:[Image.open(f'{o}/1_f/{k:03d}.png').convert('RGB') for k in range(75)] for o,_ in A}
    st={o:Image.open(f'{o}/1.png').convert('RGB') for o,_ in A}
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','aus/Logos_40-48_animiert.mp4'],stdin=subprocess.PIPE)
    n=320; Mk=kreis(n); Ms={o:st[o].resize((n,n),Image.LANCZOS) for o,_ in A}
    base=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(base); mitte(d,W/2,150,'Neue Logos',F(84),TX); mitte(d,W/2,258,'neun Stile, alle bewegt',F(40,600),GR)
    for i,(o,nm) in enumerate(A): mitte(d,190+350*(i%3),400+(i//3)*455+n+14,str(40+i),F(60),RT)
    def gitter(k,zu):
        B=base.copy()
        for i,(o,nm) in enumerate(A):
            im=fr[o][min(k,74)].resize((n,n),Image.LANCZOS)
            if zu>0: im=Image.blend(im,Ms[o],zu)
            B.paste(im,(30+350*(i%3),400+(i//3)*455),Mk)
        return B
    G=[gitter(k,min(1,max(0,(k-60)/8))) for k in range(76)]
    def raus(B,x=1): ff.stdin.write(B.tobytes())
    for k in range(75): raus(G[k])
    for k in range(15): raus(G[75])
    N=900; MN=kreis(N); vor=G[75]
    for i,(o,nm) in enumerate(A):
        b=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(b); mitte(d,W/2,150,str(40+i),F(170),RT); mitte(d,W/2,1420,nm,F(62),TX)
        gs=st[o].resize((N,N),Image.LANCZOS)
        q=150; b.paste(st[o].resize((q,q),Image.LANCZOS),(W//2-q//2,1580),kreis(q)); plus(b,W//2,1580+q+2,27); mitte(d,W/2,1775,'so klein in der App',F(32,600),GR)
        for k in range(82):
            im=fr[o][min(k,74)].resize((N,N),Image.LANCZOS); zu=min(1,max(0,(k-58)/8))
            if zu>0: im=Image.blend(im,gs,zu)
            B=b.copy(); B.paste(im,(W//2-N//2,440),MN)
            if k<5: B=Image.blend(vor,B,(k+1)/6)
            raus(B)
        vor=B
    for k in range(6): raus(Image.blend(vor,G[0],(k+1)/7))
    for k in range(75): raus(G[k])
    for k in range(50): raus(G[75])
    ff.stdin.close(); print('fertig',ff.wait())
