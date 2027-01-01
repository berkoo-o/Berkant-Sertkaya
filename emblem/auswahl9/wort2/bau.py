# Baut die überarbeitete „Wortkugel“: zeichen.svg, einfarbig.svg, klein.svg, profil.svg, profil_tiktok.svg und vergleich.png (alt gegen neu)
# Aufruf vom Hauptordner aus: python -X utf8 emblem/auswahl9/wort2/bau.py   (mit „ohne“ als Zusatz ohne Vergleichsbild)
# Drehung und Größe sind in die Koordinaten eingerechnet, die Dateien enthalten nur einen Pfad ohne transform.
import math,os,re,subprocess,sys,tempfile
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); W0=os.path.abspath(os.path.join(H,'..','..','..'))
import kugel as K
ROT,HELL='#E01E2B','#F4F2EE'
# Außen liegen alle Buchstaben auf dem Kugelrand (Kreis mit Radius 100). Rundungen als (Radius, Auslauf).
GEMEINSAM=dict(ro=(20,.25),ro_n=(12,.3),ri=(7,.2),u_h=8.5,o_h=(25,10.3,(76,74.5),(76.5,76)),
    f_ende=-82.7,f_w=6,f_wi=-7,f_dick=15.4,f_quer=-39.5,
    c_auf=-39,c_ro=(7.5,.6),c_ri=(3.1,.4),c_dick=(7.5,14.2),c_tau=.28,
    t_st=-88.5,t_tau=.36,t_ro=(62,.8),t_ri=(46,.8),
    n_ro=(14,.6),n_ri=(6.4,.3),n_rs=(5,.4),n_fuss=49,n_schnitt=38,n_dick=(14,13))
# ---------- Hauptfassung: Strich 14,4, Fuge 7,5, Äquator hängt 20 durch, Achse 13° geneigt (wie der Entwurf)
def haupt(**x): K.BAUCH,K.TAU,K.ZART=20,.20,.13; return K.buchstaben(**{**GEMEINSAM,**dict(s=14.4,q=13.8,g=7.5,oben=(-51,-.8,46.6),unten=(-48.4,-24.4,31.4),i_s=14.6),**x})
# ---------- Kleinfassung für Profilbilder: Fuge 9,6, Strich 13,8, nur 9° geneigt (Durchhang 16, damit die Querstriche von f und t waagerecht bleiben), sonst gleich
def klein(**x): K.BAUCH,K.TAU,K.ZART=16,.20,.13; return K.buchstaben(**{**GEMEINSAM,**dict(s=13.8,q=13.2,g=9.6,oben=(-51.9,-.8,47.3),unten=(-47.9,-22.8,32.8),i_s=13.9,i_punkt=16.5,c_auf=-38,c_dick=(7.2,13.4),f_ende=-81.5,f_dick=14.8,t_st=-87.5,n_fuss=46,n_schnitt=34,n_dick=(13.4,12.4)),**x})
NEIG,NEIG_K=-13,-9
def lege(o,neig,x,y,r):  # Buchstaben drehen, auf Radius r bringen und nach x, y setzen; ergibt den Pfadtext
    w=math.radians(neig); M=np.array([[math.cos(w),-math.sin(w)],[math.sin(w),math.cos(w)]])*r/100; v=np.array([x,y])
    return ''.join(K.pfadtext([[tuple(M@np.asarray(p)+v for p in S) for S in k] for k in teil]) for teil in o.values())
def punkte(o,neig,x,y,r):
    w=math.radians(neig); M=np.array([[math.cos(w),-math.sin(w)],[math.sin(w),math.cos(w)]])*r/100; P=[]
    for teil in o.values():
        for k in teil:
            for a,b,c,d in k:
                for t in np.linspace(0,1,40): u=1-t; P.append(M@(a*u**3+3*b*u*u*t+3*c*u*t*t+d*t**3)+(x,y))
    return np.array(P)
def svg(inhalt): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">{inhalt}</svg>'
def weg(d,f): return f'<path fill="{f}" fill-rule="evenodd" d="{d}"/>'
def schreib(n,s): open(os.path.join(H,n),'w',encoding='utf8').write(s+'\n')
GRUND=f'<path fill="{ROT}" d="M0 0H1000V1000H0Z"/>'
# ---------- Profilbilder. TikTok-Knopf: Mitte unten, Durchmesser 40 %, ragt 11 % hinaus → Kreis um (500, 910) mit Radius 200
PROFIL=(500,500,425); RAND,LUFT=38,8     # RAND = Abstand der Kugel vom oberen Bildkreis, LUFT = Abstand der Buchstaben vom Knopf
def tiktok(o):
    r=300
    while True:
        q=punkte(o,NEIG_K,500,RAND+r+1,r+1)
        if np.hypot(q[:,0]-500,q[:,1]-910).min()<200+LUFT: return 500,RAND+r,r
        r+=1
if __name__=='__main__':
    A,B=haupt(),klein(); TT=tiktok(B); print('profil',PROFIL,'profil_tiktok',TT,'Abstand zum Knopf',round(float(np.hypot(*(punkte(B,NEIG_K,*TT)-(500,910)).T).min()-200),1))
    schreib('zeichen.svg',svg(weg(lege(A,NEIG,500,500,500),ROT))); schreib('einfarbig.svg',svg(weg(lege(A,NEIG,500,500,500),'currentColor')))
    schreib('klein.svg',svg(weg(lege(B,NEIG_K,500,500,500),'currentColor')))
    schreib('profil.svg',svg(GRUND+weg(lege(B,NEIG_K,*PROFIL),HELL))); schreib('profil_tiktok.svg',svg(GRUND+weg(lege(B,NEIG_K,*TT),HELL)))
    if 'ohne' in sys.argv: sys.exit()
    # ---------- Vergleichsbild: alt (Ordner wort) gegen neu, groß und als runde Profilbilder in 96, 48 und 30 Pixeln, die kleinen zusätzlich vierfach
    from PIL import Image
    T=tempfile.mkdtemp(prefix='wortkugel_'); ALT=os.path.join(H,'..','wort')
    def innen(p): return re.sub(r'^\s*<svg[^>]*>|</svg>\s*$','',open(p,encoding='utf8').read())
    def bild(s,n,b): s_=os.path.join(T,n+'.svg'); a=os.path.join(T,n+'.png'); open(s_,'w',encoding='utf8').write(s); subprocess.run(['node','emblem/auswahl9/bild.mjs',s_,a,str(b),'0','#ffffff'],cwd=W0,check=True,stdout=subprocess.DEVNULL); return Image.open(a).convert('RGB')
    txt=lambda x,y,s,g=24,f='#17191C',st=600: f'<text x="{x}" y="{y}" font-family="Inter Tight,Segoe UI,Arial" font-weight="{st}" font-size="{g}" fill="{f}">{s}</text>'
    SP=[('Alt',60),('Neu',860)]; BB,HH=1660,2070; G=700; o=f'<path fill="#fff" d="M0 0H{BB}V{HH}H0Z"/><defs><clipPath id="k"><circle cx="500" cy="500" r="500"/></clipPath></defs>'
    for (n,x),q in zip(SP,(f'<g transform="scale(5)">{innen(os.path.join(ALT,"zeichen.svg"))}</g>',innen(os.path.join(H,'zeichen.svg')))): o+=txt(x,58,n,34)+f'<g transform="translate({x+20} 90) scale({G/1000})">{q}</g>'
    REIHEN=[('Profilbild',850,(os.path.join(ALT,'profil.svg'),os.path.join(H,'profil.svg')),False),('Profilbild auf TikTok mit Plus-Knopf',1460,(os.path.join(ALT,'profil.svg'),os.path.join(H,'profil_tiktok.svg')),True)]; kl=[]
    for name,y,pp,knopf in REIHEN:
        for (n,x),p in zip(SP,pp):
            o+=txt(x,y+20,f'{n}: {name}',24); xx=x
            for g in (96,48,30):
                o+=f'<g transform="translate({xx} {y+44}) scale({g/1000})"><g clip-path="url(#k)">{innen(p)}</g>'+('<circle cx="500" cy="910" r="200" fill="#FE2C55"/><path d="M500 815V1005M405 910H595" stroke="#fff" stroke-width="38"/>' if knopf else '')+'</g>'+txt(xx,y+44+128,f'{g} px',16,'#777',500); kl.append((xx,y+44,g,x)); xx+=g+30
    im=bild(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {BB} {HH}">{o}</svg>','tafel',BB); aus=im.copy()
    for x,y,g,sp in kl:
        h=round(g*1.13) if y>1400 else g; xx=sp+{96:0,48:400,30:608}[g]; aus.paste(im.crop((x,y,x+g,y+h)).resize((g*4,h*4),Image.LANCZOS),(xx,y+44+100))
    aus.save(os.path.join(H,'vergleich.png')); print('vergleich.png fertig')
