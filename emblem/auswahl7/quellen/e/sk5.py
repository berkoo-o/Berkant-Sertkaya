from lib import *
import os; os.makedirs('sk5',exist_ok=True)
S={}
def stufen(n,a0,sweep,ri,ros,g0,g1,grow,dirn=1,plus=0,plusn=0):
    # Winkel so, dass die sichtbare Stufe (nach Abzug der Fuge) stetig waechst; Fugen wachsen mit
    w=np.array([grow**i for i in range(n)]); w=w/w.sum()*(sweep-plus-plusn); w[0]+=plus; w[-1]+=plusn; a=a0;o=[]
    fug=[g0+(g1-g0)*i/(n-1) for i in range(n+1)]
    for i in range(n):
        b=a+dirn*w[i]; W=wedge(min(a,b),max(a,b))
        # Fuge vor und nach der Stufe getrennt abziehen
        def halb(ang,g): return LineString([(0,0),P(3000,ang)]).buffer(g/2,cap_style=2)
        s=disc(ros[i]).difference(disc(ri)).intersection(W).difference(U([halb(a,fug[i]),halb(b,fug[i+1])]))
        o.append(s); a=b
    return o
def lin(a,b,n,pw=1): return [a+(b-a)*(i/(n-1))**pw for i in range(n)]
def linse2(W,h,cx=0,q=.5,tip=0):
    # Oberlid als zwei kubische Boegen, Scheitel bei cx
    def bz(p0,p1,p2,p3): 
        t=np.linspace(0,1,120)[:,None]; p0,p1,p2,p3=map(np.array,(p0,p1,p2,p3)); return (1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3
    L,R=-W/2,W/2
    a=bz((L,0),(L+(cx-L)*.33,-h*.62),(cx-(cx-L)*q,-h),(cx,-h)); b=bz((cx,-h),(cx+(R-cx)*q,-h),(R-(R-cx)*.33,-h*.62),(R,0))
    return Polygon(np.r_[a,b[1:]])
def E(n,r0,r1,ri,pup,lid_h,g,grow=1.13,px=0,g0=18,g1=30,pw=1.1,W=1000,cx=0,tip=7,cut=0):
    f=U(stufen(n,180,180,ri,lin(r0,r1,n,pw),0+g0,g1,grow,1)).union(disc(pup))
    f=A.translate(f,px,0).intersection(box(-3000,0,3000,3000))
    f=A.translate(f.difference(box(-3000,-10,3000,g0/2)),0,-g0/2)   # erste Kante buendig
    lid=A.translate(rund(linse2(W,lid_h,cx),tip),0,-g); return U([lid,f])
S['E20']=E(9,250,500,165,130,255,32)
S['E21']=E(9,262,545,170,134,250,32,px=-45,pw=1.2)
S['E22']=E(9,262,545,170,134,285,32,px=-45,pw=1.2,cx=60)
S['E23']=E(10,250,520,180,142,240,32,px=-20,grow=1.12,g0=17,g1=28,cx=-60)
S['E24_dickpup']=E(9,285,500,205,165,250,34)
def D(n,start,sweep,ri,r0,r1,g0,g1,grow,ho,hu,dirn=-1,tip=8,mand=None,last=None,pw=1,cy=0):
    ros=lin(r0,r1,n,pw); 
    if last: ros[-1]=last
    f=A.translate(U(stufen(n,start,sweep,ri,ros,g0,g1,grow,dirn)),0,cy)
    m=mand if mand is not None else U([linse2(1000,ho),A.scale(linse2(1000,hu),1,-1,origin=(0,0))])
    return rund(m,tip).difference(f)
S['D20']=D(9,58,296,128,195,300,18,28,1.13,345,345)
S['D21_tief']=D(9,30,300,130,200,318,18,28,1.13,320,350)
S['D22_bricht']=D(9,58,290,128,195,296,18,28,1.13,345,345,last=700)
S['D23_oben']=D(9,75,300,128,198,304,18,28,1.13,345,345)
S['D24_spitz']=D(9,58,296,120,185,290,18,28,1.13,335,335,mand=U([A.scale(U([linse2(1000,335,q=.42)]),1,s,origin=(0,0)) for s in(1,-1)]))
if __name__=='__main__':
    for k,g in S.items(): svg(fit(g),f'sk5/{k}.svg')
