import os,sys; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0,H+'/../a2')
import importlib.util as iu; sp=iu.spec_from_file_location('a2bau',H+'/../a2/bau.py'); b=iu.module_from_spec(sp); sp.loader.exec_module(b)
S=b.strich
def raus(n,g,bg,fg,win,R=378):
    g=b.rot(g,win); b.svg(b.setze(g,430),f'../m/{n}.svg',b.DK); b.svg(b.setze(g,R,540,526),f'../m/{n}_profil.svg',fg,bg); print(n,round(b.dicht(b.teile(b.setze(g,R)))))
# u1: vier Striche, der zweite hoert auf, der dritte und vierte ruecken nach und werden dabei breit
raus('u1',[S([(300,120),(560,96),(850,130)],[130,158,132]),S([(130,336),(300,322),(470,334)],[150,170,140]),S([(110,556),(330,556),(560,470),(740,372),(1030,346)],[150,170,186,176,140]),S([(210,800),(440,800),(690,690),(860,608),(1010,584)],[140,168,180,168,130])],b.RT,b.CR,-100)
# u2: drei Lagen, alle biegen an derselben Stelle ab, jede etwas spaeter
raus('u2',[S([(150,230+i*225),(430+i*60,214+i*225),(640+i*40,250+i*225),(760+i*20,400+i*200),(800-i*10,560+i*170)][:5-i],[140,166,170,160,130][:5-i]) for i in range(3)],b.RT,b.CR,-12)
# u3: Strichfeld, ein Strich dick und quer durch die Luecke der anderen (kein Ueberkreuzen)
raus('u3',[S([(180,150),(420,136),(640,168)],[128,150,120]),S([(110,370),(330,356),(520,392)],[128,150,120]),S([(120,900),(420,840),(660,560),(960,190)],[120,170,215,250]),S([(640,830),(800,800),(960,812)],[120,146,120]),S([(760,610),(880,594),(1000,604)],[110,130,110])],b.CR,b.RT,0)
