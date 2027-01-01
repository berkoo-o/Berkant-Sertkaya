from lib import *
import glob,os
for f in glob.glob('sk2/*'): os.remove(f)
os.makedirs('sk2',exist_ok=True)
def out(n,g,raw=False): svg(g if raw else fit(g),f'sk2/{n}.svg')
X=lambda a,b,n=1600: np.linspace(a,b,n)
L=box(-2999,-2999,0,2999);RR=box(0,-2999,2999,2999);m=lambda g:AF.scale(g,1,-1,origin=(0,0))
def geflecht(S,A,ws,gaps,gap,ph=2.3*pi):
    """ws Breiten von innen nach aussen, gaps Abstaende dazwischen; A = Scheitel Innenkante"""
    x=X(-ph,ph); c=np.cos(x); q=[];o=0
    for w,gp in zip(ws,gaps+[0]):
        q.append(band(x*S,-A*c-o-w/2,w)); o+=w+gp
    up=U(q); full=under(x*S,-A*c-o,-A*c)
    dn=m(up);fd=m(full)
    return U([up.difference(fd.buffer(gap).intersection(L)),dn.difference(full.buffer(gap).intersection(RR))]),o
D=ell(0,0,450)
def lens(S,A): x=X(-pi/2,pi/2);return under(x*S,-A*np.cos(x),A*np.cos(x))
# a: 4 Linien Scheibe
g,o=geflecht(185,165,[44,44,44,44],[26]*3,26); out('a4',U([g,ell(0,0,98)]).intersection(D))
g,o=geflecht(195,185,[62,62,62],[32]*2,32); out('a3',U([g,ell(0,0,108)]).intersection(D))
g,o=geflecht(190,170,[24,34,46,60,80],[24]*4,24); out('a5grad',U([g,ell(0,0,100)]).intersection(D))
g,o=geflecht(190,175,[74,54,40,28],[24]*3,24); out('a4inv',U([g,ell(0,-14,115)]).intersection(D))
# ohne Scheibe: senkrecht gekappt
g,o=geflecht(190,190,[46]*4,[26]*3,26); out('b4',U([g,ell(0,0,108)]).intersection(box(-460,-999,460,999)))
g,o=geflecht(170,230,[58]*3,[30]*2,30); out('b3hoch',U([g,ell(0,0,115)]).intersection(box(-430,-999,430,999)))
# haengende Iris
g,o=geflecht(195,185,[62,62,62],[32]*2,32); ir=ell(0,-60,135).intersection(lens(195,186).union(box(-60,-260,60,-150))); out('c3lid',U([g,ir]).intersection(D))
# Vereinigung statt Verflechtung -> Netz
x=X(-2.3*pi,2.3*pi);
def netz(S,A,w,gp,n):
    up=U([band(x*S,-A*np.cos(x)-w/2-k*(w+gp),w) for k in range(n)]);return U([up,m(up)])
out('d_netz',U([netz(185,165,42,30,5),ell(0,0,98)]).intersection(D))
# 16 sauber
def echo(S,A,w,gp,n):
    up=U([band(x*S,-A*np.cos(x)-w/2-k*(w+gp),w) for k in range(n)]).intersection(box(-999,-999,999,0));return U([up,m(up)])
out('e_echo',U([echo(150,235,44,34,4),ell(0,0,112)]).intersection(box(-440,-999,440,999)))
# 02 schwer: Lider massiv, Kreuzung verwebt
def kont(S,A,w0,w1,p,ph): 
    t=X(-ph,ph);return band(t*S,-A*np.cos(t),w0+w1*np.abs(np.cos(t))**p)
u_=kont(200,265,54,120,1.6,2.75);d_=m(u_)
g=U([u_.difference(d_.buffer(24).intersection(L)),d_.difference(u_.buffer(24).intersection(RR))]);out('f_schwer',U([g,ell(0,0,112)]))
# Scheibe massiv + Lid
s1=band(x*175,-205*np.cos(x),46);s2=m(s1);e=lens(175,205)
g=ell(0,0,450).difference(s1).difference(s2).difference(e); ir=ell(0,-50,150).intersection(e); out('g_lid',U([g,ir]))
# Scheibe massiv, Wechsel ueber/unter
g=ell(0,0,450).difference(e.buffer(14)); c1=band(x*175,-228*np.cos(x),40)
u1=band(x*175,-205*np.cos(x)-10,40);b1=band(x*175,-205*np.cos(x)-10,40+44)
out('h',U([g.difference(b1).difference(m(b1)),u1.intersection(D),m(u1).intersection(D),ell(0,0,105)]))
# Wellenpaket senkrecht gestapelt: Augen in Reihe schrumpfend, Kontur um alle
def paket(S0,A,fs,w):
    P=[lens(S0,A).difference(lens(S0,A).buffer(-w))];p=S0*pi/2
    for f in fs:
        l=lens(S0*f,A*f);W=S0*f*pi/2
        for s in(-1,1): P.append(AF.translate(l,s*(p+W+20)))
        p+=2*W+20
    return U(P)
out('i_paket',U([paket(180,330,[.34],64),ell(0,0,125)]))
# phasenversetzte Schar: Auge als Moire
q=[]
for k in range(-6,7): q.append(band(x*170,-k*74+150*np.cos(x)*np.sign(k+.01)*-1*(0.62**abs(k) *1.9),40))
out('j',U([U(q[:6]+q[7:]),ell(0,0,95)]).intersection(D))
# doppelte Frequenz aussen: zwei kleine Augen rechts/links im Kreis voll
t=X(-3*pi,3*pi,3000); y=lambda A:A*np.cos(t)
S=112;g=ell(0,0,450).difference(U([under(t*S,-np.abs(y(215)),np.abs(y(215)))]));out('k',U([g,ell(0,0,100)]+[AF.translate(ell(0,0,38),s*pi*S) for s in(-1,1)]).intersection(D))
