# Baut alle Vektordateien des Zeichens „Globus im Schnitt“ und legt das 3D-Bild auf den Grund.
#   python -X utf8 bau.py            SVGs neu schreiben
#   python -X utf8 bau.py profil     zusätzlich profil.png aus quellen/modell_roh.png (vorher modell.py in Blender rendern)
# Die flache Fassung wird aus denselben Maßen (masse.json) berechnet wie das 3D-Modell.
import sys,os,json; HIER=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HIER,os.path.join(HIER,'..')]
from geo import *; from pfad import pfad
ROT,HELL,TINTE,PETROL='#E01E2B','#F4F2EE','#17191C','#0F4A4C'; SCHNITT=('#A51521','#CB1B27','#EA2F3B')   # linke Wand im Schatten, rechte Wand, Boden im Licht
W=json.load(open(os.path.join(HIER,'masse.json'),encoding='utf8')); M=matrix(W['neigung'],W['achse']); L0=W['schnitt_laenge']; L1=L0+90; LMS=[L0,L0+66]
FU,BS,BD,RK,BR,SCH=.056,.09,.11,.02,30,.075   # Fuge, Abstand Bügel–Kugel, Bügelstärke, Eckenradius, Breitenkreis, Dicke der Hülle im Schnitt
class Zeichen:
    def __init__(s,g,x,y): s.g,s.x,s.y=g,x,y
    def d(s,K,r=RK,k=1): return svg(form(K,r),s.g*k,s.x,s.y)
    def felder(s):   # fünf Felder der Hülle rund um den Schnitt
        h=FU/2; A=lambda art,w,i,a:auslauf(M,art,w,i,a); K=lambda f,a,b,v=h:Kurve(f,a,b,v); R=lambda p,q:(lambda a,b:rand(a+9,(b if b<a else b-360)-9))(p%360,q%360); m=lambda lo,a,b,v=h:laenge(M,lo,a,b,v)
        el,elt,wel=A('b',0,L0,L0-170); er,ert,wer=A('b',0,L1,L1+170); ul,ult,wul=A('b',BR,L0,L0-170); ur,urt,wur=A('b',BR,L1,L1+170); U=[(lo,)+A('l',lo,0,-150) for lo in LMS]
        aeq=lambda t:el(t) if t<L0 else (er(t) if t>L1 else bild(M@kugel(0,t)))
        e=.003   # Ecken direkt am Schnitt bleiben scharf, alle anderen sind gerundet
        T=[([K(ul,L0,ult),R(wul,wur),K(ur,urt,L1),m(L1,BR,90,0),m(L0,90,BR,0)],[RK,RK,e,e,e]),([m(L0,BR,0,0),K(el,L0,elt),R(wel,wul),K(ul,ult,L0)],[e,RK,RK,e]),([K(ur,L1,urt),R(wur,wer),K(er,ert,L1),m(L1,0,BR,0)],[RK,RK,e,e])]
        for i in range(len(U)+1):
            l=U[i-1] if i else None; r=U[i] if i<len(U) else None; am=lambda x:e if x and L0-1<=x[0]<=L1 else RK
            T.append(([K(aeq,l[0] if l else elt,r[0] if r else ert)]+([K(r[1],0,r[2])] if r else [])+[R(r[3] if r else wer,l[3] if l else wel)]+([K(l[1],l[2],0)] if l else []),([am(r) if i else RK,RK] if r else [RK])+([RK,am(l)] if l else [RK])))
        return ''.join(s.d(k,r) for k,r in T)
    def buegel(s):
        a=W['achse']; ri=1+BS; ra=ri+BD; a0,a1=270-a+8,90-a-8; q=lambda r,w:f'{fz(s.x+s.g*r*np.cos(D(w)))} {fz(s.y-s.g*r*np.sin(D(w)))}'; e=BD/2*s.g; A,I=fz(ra*s.g),fz(ri*s.g)
        d=f'M{q(ra,a0)}A{A} {A} 0 1 1 {q(ra,a1)}A{fz(e)} {fz(e)} 0 0 1 {q(ri,a1)}A{I} {I} 0 1 0 {q(ri,a0)}A{fz(e)} {fz(e)} 0 0 1 {q(ra,a0)}Z' if a0-a1>180 else f'M{q(ra,a0)}A{A} {A} 0 0 1 {q(ra,a1)}A{fz(e)} {fz(e)} 0 0 1 {q(ri,a1)}A{I} {I} 0 0 0 {q(ri,a0)}A{fz(e)} {fz(e)} 0 0 1 {q(ra,a0)}Z'
        for w in (90-a,270-a): u=np.array([np.cos(D(w)),np.sin(D(w))]); n=np.array([-u[1],u[0]])*BD*.42; p=lambda v:f'{fz(s.x+s.g*v[0])} {fz(s.y-s.g*v[1])}'; d+=f'M{p(u*.985+n)}L{p(u*(ri+.03)+n)}L{p(u*(ri+.03)-n)}L{p(u*.985-n)}Z'
        return d
    def schnitt(s):   # drei Schnittflächen, dazu der Rand der Hülle
        P=lambda la,lo:bild(M@kugel(la,lo)); O=np.zeros(2); a,b,c=P(0,L0),P(0,L1),P(90,0); h=FU/2
        z=.006; lin,unt=laenge(M,L0,-8,3,h),breite(M,0,L1+8,L0-8,-h-z); u=fsolve(lambda x:lin(x[0])-unt(x[1]),[-3,L0+3]); E=lin(u[0])   # Ecke des unteren Feldes: von dort läuft der Rand gerade auf die Spitze zu; z = der Rand liegt etwas unter den Feldern, damit keine Naht durchscheint
        k=1-SCH; r=.0015; aussen=[[laenge(M,L0,0,90,-z),gerade(c,O),gerade(O,a)],[laenge(M,L1,90,0,-z),gerade(b,O),gerade(O,c)],[gerade(O,b),laenge(M,L1,0,-8),unt,gerade(E+(E-a)*.3,a),gerade(a,O)]]
        return [s.d(q,r) for q in aussen],s.d([laenge(M,L0,0,90),laenge(M,L1,90,0),breite(M,0,L1,L0)],r,k),[s.d(q,r,k) for q in ([laenge(M,L0,0,90),gerade(c,O),gerade(O,a)],[laenge(M,L1,90,0),gerade(b,O),gerade(O,c)],[gerade(O,b),breite(M,0,L1,L0),gerade(a,O)])]
    def wand(s):   # für die einfarbige Fassung: nur die Wand im Schatten, mit gleicher Fuge zur Hülle
        P=lambda la,lo:bild(M@kugel(la,lo)); O=np.zeros(2); return s.d([laenge(M,L0,0,90,FU),gerade(P(90,0),O),gerade(O,P(0,L0))],.016)
    def einfarbig(s,f): return f'<path fill="{f}" d="{s.felder()}{s.wand()}"/><path fill="{f}" d="{s.buegel()}"/>'
    def farbig(s,f,rand_f):
        R_,ganz,F=s.schnitt(); p=lambda c,d:f'<path fill="{c}" d="{d}"/>'; return ''.join(map(p,rand_f,R_))+p(SCHNITT[1],ganz)+p(SCHNITT[0],F[0])+p(SCHNITT[2],F[2])+f'<path fill="{f}" d="{s.felder()}"/><path fill="{f}" d="{s.buegel()}"/>'
def schrift(text,art,st,groesse,sperr=0,kern={}):   # Wort aus Einzelbuchstaben mit eigener Unterschneidung (in 1/1000 der Größe)
    x=0; o=[]; kasten=None
    for i,c in enumerate(text):
        q=pfad(c,art,st,groesse) if c!=' ' else None; adv=q['breite'] if q else groesse*.24
        if q and q['d']: o.append((x,q['d'])); k=[q['kasten'][0]+x,q['kasten'][1],q['kasten'][2]+x,q['kasten'][3]]; kasten=k if not kasten else [min(kasten[0],k[0]),min(kasten[1],k[1]),max(kasten[2],k[2]),max(kasten[3],k[3])]
        x+=adv+sperr*groesse/1000+kern.get(text[i:i+2],0)*groesse/1000
    return o,kasten
def dicht(text,art,st,groesse,ziel):   # Buchstaben so setzen, dass der kleinste Abstand jedes Paares dem Zielwert (in 1/1000 der Größe) entspricht
    from fontTools.svgLib.path import parse_path; from fontTools.pens.recordingPen import RecordingPen
    def punkte(d):
        r=RecordingPen(); parse_path(d,r); o=[]; z=None
        for op,a in r.value:
            if op in('moveTo','lineTo'): o+= [np.array(a[0])] if op=='moveTo' else list(np.linspace(z,a[0],24)); z=np.array(a[0])
            elif op=='qCurveTo' and len(a)==2: u=np.linspace(0,1,24)[:,None]; o+=list((1-u)**2*z+2*u*(1-u)*np.array(a[0])+u*u*np.array(a[1])); z=np.array(a[1])
            elif op=='curveTo': u=np.linspace(0,1,24)[:,None]; o+=list((1-u)**3*z+3*u*(1-u)**2*np.array(a[0])+3*u*u*(1-u)*np.array(a[1])+u**3*np.array(a[2])); z=np.array(a[2])
        return np.array(o)
    from scipy.spatial import cKDTree; o=[]; x=0; alt=None; k=None
    for i,c in enumerate(text):
        q=pfad(c,art,st,groesse); p=punkte(q['d'])
        if alt is not None:
            soll=ziel.get(text[i-1:i+1],ziel['*'])*groesse/1000; ab=lambda dx:cKDTree(alt).query(p+[dx,0])[0].min(); hi=alt[:,0].max()-p[:,0].min()+soll*1.5; lo=hi
            while ab(lo)>soll: lo-=groesse*.004
            x=brentq(lambda d:ab(d)-soll,lo,lo+groesse*.004)
        o.append((x,q['d'])); alt=p+[x,0]; kk=[q['kasten'][0]+x,q['kasten'][1],q['kasten'][2]+x,q['kasten'][3]]; k=kk if not k else [min(k[0],kk[0]),min(k[1],kk[1]),max(k[2],kk[2]),max(k[3],kk[3])]
    return o,k
def setze(o,dx,dy): return ''.join(f'<path transform="translate({fz(dx+x)} {fz(dy)})" d="{d}"/>' for x,d in o)
def svgdatei(name,b,h,inhalt,extra=''): open(os.path.join(HIER,name),'w',encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fz(b)} {fz(h)}"{extra}>{inhalt}</svg>\n')

RAND_HELL,RAND_DUNKEL=('#2F6C6D','#5C8E8C','#9CBDB8'),('#A9A59C','#C9C5BC','#E0DCD3')   # Dicke der Hülle im Schnitt: Schatten, Mitte, Licht
WORT=dict(art='unbounded',st='700',ziel={'*':48,'un':50,'nc':43,'io':43,'on':43,'ct':43,'fu':46,'ti':48,'n.':44})
def logo(name,f,rand_f,wort_f,slogan_f,B=1200):
    """Zeichen links, rechts „function.“ und darunter der Slogan in genau derselben Breite."""
    w,k=dicht('function.',WORT['art'],WORT['st'],200,WORT['ziel']); br=k[2]-k[0]
    t,kt=schrift('Die Welt klar erklärt.','inter-tight','600',100,2); q=100*br/(kt[2]-kt[0]); t,kt=schrift('Die Welt klar erklärt.','inter-tight','600',q,2)
    versal=q*.727; ab=versal*.62; hoch=-k[1]+ab+versal; R=hoch*1.22/(2*(1+BS+BD)); rand_=1+BS+BD; hh=2*R*rand_; luft=R*.42
    x0=R*rand_; X=x0+R+luft; y=R*rand_; grund=y-hoch/2-k[1]; b=X+br
    inhalt=Zeichen(R,x0,y).farbig(f,rand_f)+f'<g fill="{wort_f}">{setze(w,X-k[0],grund)}</g><g fill="{slogan_f}">{setze(t,X-kt[0],grund+ab+versal)}</g>'
    svgdatei(name,b,hh,inhalt,' role="img" aria-label="function. Die Welt klar erklärt."')
def zeichen_datei(name,inhalt):   # 1000 × 1000, optisch mittig
    svgdatei(name,1000,1000,inhalt)
if __name__=='__main__':
    Zg=Zeichen(405,519,500); zeichen_datei('zeichen.svg',Zg.farbig(PETROL,RAND_HELL)); zeichen_datei('zeichen_dunkel.svg',Zg.farbig(HELL,RAND_DUNKEL)); svgdatei('einfarbig.svg',1000,1000,Zg.einfarbig('currentColor'))
    logo('logo_hell.svg',PETROL,RAND_HELL,TINTE,TINTE); logo('logo_dunkel.svg',HELL,RAND_DUNKEL,HELL,HELL)
    if 'profil' in sys.argv:
        import subprocess; subprocess.run([sys.executable,os.path.join(HIER,'quellen','lege.py'),os.path.join(HIER,'quellen','modell_roh.png'),os.path.join(HIER,'profil.png'),*W['grund'],'1000'],check=True)
    print('fertig')
