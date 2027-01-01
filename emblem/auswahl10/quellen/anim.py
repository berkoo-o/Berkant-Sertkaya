# Teile von Nr. 74 fuer die Zeichen-Animation: volle Striche (ohne weggelassene Reste), Querzug, Mittellinien
import json; src=open('s5.py').read().split("raus('r1'")[0]; exec(src)
b=148; neig=14; ob,un=(190,120,150,225),(905,960,935,870); W=((20,800),(300,800),(680,440),(1060,190)); wq=[(0,262),(.5,205),(1,112)]
o=[S([(x+neig,ob[i]),(x-7,540),(x+neig*.4,un[i])],[(0,b*1.04),(.5,b*1.08),(1,b*.9)],(16-6*(i%2),-12-6*((i+1)%2))) for i,x in enumerate(X)]
q=S(bez(*W),wq,(-10,-16)); ganz=U([q]+[unter(x,q,60) for x in o]); rein=weg(rot(ganz,7)); ziel=setze(rein,388,.3,(540,530))
k=(ziel.area/rein.area)**.5; c0,c1=rein.centroid,ziel.centroid
def T(g): g=affinity.scale(rot(g,7),k,k,origin=(0,0)); return affinity.translate(g,c1.x-c0.x*k,c1.y-c0.y*k)
reste=U([p for p in ganz.geoms if p.area<=5200])
D=dict(voll=[pfad(T(x.difference(reste.buffer(3)))) for x in o],quer=pfad(T(q)),breit=[b*k*1.5,300*k*1.2],luecke=pfad(T(q.buffer(60,join_style=2))))
L=lambda P:[(round(a,1),round(c,1)) for a,c in T(LineString(P)).coords]
D['mitte']=[L([(x+neig+3,ob[i]-60),(x-7,540),(x+neig*.4,un[i]+60)]) for i,x in enumerate(X)]; e=kurve(bez(*W)); v=e[0]-e[3]; v=v/np.hypot(*v); w=e[-1]-e[-4]; w=w/np.hypot(*w); D['mq']=L([tuple(e[0]+v*70)]+[tuple(t) for t in e[::6]]+[tuple(e[-1]+w*70)])
print('Abweichung',round(T(ganz).difference(T(reste).buffer(2)).symmetric_difference(ziel).area/ziel.area,4)); json.dump(D,open('anim.json','w'))
