# Baut alle Dateien des Logos „Wortkugel“: profil.svg, zeichen.svg, einfarbig.svg, logo_hell.svg, logo_dunkel.svg
# Aufruf: python -X utf8 emblem/auswahl9/wort/bau.py   danach: node emblem/auswahl9/bild.mjs tafel emblem/auswahl9/wort emblem/auswahl9/wort/tafel.png
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.join(H,'..')]
import kugel as K; from zeile import wort; from pfad import pfad
ROT,HELL,TINTE='#E01E2B','#F4F2EE','#17191C'
# ---------- Kugel: Radius 100, Strich 14,5, Fuge 6,5, Äquator hängt 20 durch, Achse 13° geneigt
K.BAUCH=20; K.TAU=.20; NEIG=-13
MASS=dict(s=14.5,q=14,g=6.5,ro=18,ri=6,rn=16,rund=9,oben=(-57,-8,41),unten=(-48.5,-25.5,27),fq=(-49,None),tq=(26,None),n_ende=53,c_oben=-42)
KUGEL=''.join(K.pfadtext(v) for v in K.buchstaben(**MASS).values())
def kugel(x,y,r,f): return f'<path fill="{f}" fill-rule="evenodd" transform="translate({x:g} {y:g}) rotate({NEIG}) scale({r/100:g})" d="{KUGEL}"/>'
def svg(b,h,inhalt,extra=''): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {b:g} {h:g}"{extra}>{inhalt}</svg>'
def schreib(n,s): open(os.path.join(H,n),'w',encoding='utf8').write(s+'\n')
# ---------- Zeile und Slogan: beide genau BR breit, linke Kante und Punkt stehen bündig
BR=1000; Z=wort(); kz=BR/Z['breite']; A=140*kz
def slogan(name='archivo',st=600,sp=.8,kern={'We':-3.2,'rt':.6,'t.':-.8}):
    # Slogan Zeichen für Zeichen mit eigener Unterschneidung (Einheiten je 100 Schriftgröße)
    t='Die Welt klar erklärt.'; x=0; o=[]; leer=pfad('n n',name,st,100)['breite']-pfad('nn',name,st,100)['breite']
    for i,c in enumerate(t):
        if c==' ': x+=leer; continue
        g=pfad(c,name,st,100); o.append((x,g['d'])); x+=g['breite']+sp+kern.get(t[i:i+2],0)
    l=pfad(t[0],name,st,100)['kasten'][0]; r=o[-1][0]+pfad('.',name,st,100)['kasten'][2]
    return o,l,r,-pfad('D',name,st,100)['kasten'][1]
S,sx0,sx1,cap=slogan(); ks=BR/(sx1-sx0); VH=cap*ks         # VH = Versalhöhe des Slogans
LUFT=64                                                # Abstand Grundlinie Zeile → Versalien Slogan
BLOCK=A+LUFT+VH; RK=BLOCK/2*1.12; AB=92                # Kugel ragt oben und unten gleich weit über den Textblock
def logo(fk,fz,fs):
    h=2*RK; x=2*RK+AB; o=RK-BLOCK/2
    return svg(x+BR,h,kugel(RK,RK,RK,fk)+f'<path fill="{fz}" fill-rule="evenodd" transform="translate({x:.2f} {o+A:.2f}) scale({kz:.4f})" d="{Z["d"]}"/><g fill="{fs}" transform="translate({x-sx0*ks:.2f} {o+A+LUFT+VH:.2f}) scale({ks:.4f})">'+''.join(f'<path transform="translate({u:.2f} 0)" d="{d}"/>' for u,d in S)+'</g>')
if __name__=='__main__':
    schreib('profil.svg',svg(1000,1000,f'<path fill="{ROT}" d="M0 0H1000V1000H0Z"/>'+kugel(500,432,338,HELL)))
    schreib('zeichen.svg',svg(200,200,kugel(100,100,100,ROT)))
    schreib('einfarbig.svg',svg(200,200,kugel(100,100,100,'currentColor')))
    schreib('logo_hell.svg',logo(ROT,TINTE,TINTE)); schreib('logo_dunkel.svg',logo(ROT,HELL,HELL))
