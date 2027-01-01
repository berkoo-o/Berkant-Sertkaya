from lib import *
# Haus mit Schublade
def bau(px,spp,k=1.,out=None):
    s=start(px,spp); W,Rm=weiss(),rot(); cove()
    G=mat('glas','#A9A59E',.25)
    w,d=1.0,1.32; h=.62; t=.05   # halbe Breite, halbe Tiefe, Geschosshoehe
    wb=B(); gl=B(); rb=B(); rg=B()
    def fassade(b,g,x0,x1,z0,z1,n,M,door=None,top=.13,bot=.17,p=.11):
        """Wand in der lokalen xz-Ebene (y=0 aussen, +y innen) mit n Fenstern und Sprossen"""
        b.box(x0,x1,0,t,z0,z0+bot,M); b.box(x0,x1,0,t,z1-top,z1,M)
        cw=(x1-x0-p)/n
        for i in range(n+1): b.box(x0+i*cw,x0+i*cw+p,0,t,z0+bot,z1-top,M)
        for i in range(n):
            a,c=x0+i*cw+p,x0+(i+1)*cw; g.box(a,c,t*.72,t*.9,z0+bot,z1-top,M)
            m=(a+c)/2; b.box(m-.011,m+.011,t*.45,t*.7,z0+bot,z1-top,M); b.box(a,m-.011,t*.45,t*.7,z1-top-.13,z1-top-.11,M); b.box(m+.011,c,t*.45,t*.7,z1-top-.13,z1-top-.11,M)
            b.box(a-.02,c+.02,-.03,0,z0+bot-.03,z0+bot,M)
    F=Matrix.Translation((0,-d,0)); S=Matrix.Translation((w,0,0))@Matrix.Rotation(math.pi/2,4,'Z')
    wb.box(-w-.1,w+.1,-d-.1,d+.1,0,.07)
    z=.07
    for e in range(3):
        if e==1: continue
        z0=z+e*h
        fassade(wb,gl,-w,w,z0,z0+h,3,F); fassade(wb,gl,-d+t,d,z0,z0+h,4,S)
        wb.box(-w,-w+t,-d+t,d,z0,z0+h); wb.box(-w+t,w-t,d-t,d,z0,z0+h)
    # Mittelgeschoss: Seitenwand bleibt weiss stehen? nein: Hohlraum mit Rueckwand
    z1=z+h; fassade(wb,gl,-d+t,d,z1,z1+h,4,S); wb.box(-w,-w+t,-d,d,z1,z1+h); wb.box(w-t,w,-d,-d+t,z1,z1+h)
    wb.box(-w+t,w-t,-d+t,d-t,z1-.05,z1-.005); wb.box(-w+t,w-t,-d,d-t,z1+h+.004,z1+h+.05)
    # Dach
    zt=z+3*h; rh=.92; ov=.09
    prof=[(-w,zt),(w,zt),(0,zt+rh)]
    M=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
    gi=B(); wb.prism(prof,-d+.0,d,M)
    sl=math.atan2(rh,w); L=math.hypot(rh,w)
    for sg in (1,-1):
        T=Matrix.Translation((0,0,zt+rh+.045))@Matrix.Rotation(sg*sl,4,'Y')
        a,b=(0,L+.12) if sg>0 else (-L-.12,0)
        wb.box(a,b,-d-ov,d+ov,-.0,.05,T)
        for i in range(1,9):
            q=(L+.12)*i/9; wb.box(sg*q-.008,sg*q+.008,-d-ov+.01,d+ov-.01,.05,.066,T)
    wb.box(.3,.52,.5,.72,zt+.4,zt+rh+.22); wb.box(.28,.54,.48,.74,zt+rh+.22,zt+rh+.26)
    # Schublade
    ex=1.28*k; D=Matrix.Translation((0,-ex,0)); g=.012; x=w-t-g; zz=z1+.012; H=h-.03
    fassade(rb,rg,-w+.0,w-.0,z1+.008,z1+h-.008,3,D@Matrix.Translation((0,-d-.0-t-.005,0)))
    dd=d-t-.05
    rb.box(-x,x,-d-.004,dd,zz,zz+.045,D); rb.box(-x,-x+.05,-d-.004,dd,zz+.045,zz+H-.1,D); rb.box(x-.05,x,-d-.004,dd,zz+.045,zz+H-.1,D)
    wb.ob('w',W,.008); gl.ob('gl',G,0); rb.ob('r',Rm,.008); rg.ob('rg',mat('rg','#8E0A14',.3),0)
    c=camera(85); look(c,(7.2,-8.2,7.6),(.0,-.55,1.12))
    world(strength=.55,color='#FFFDF8')
    area('k',(-5,-6,8),(0,0,1),3.2,620,(1,.96,.9)); area('f',(8,-3,5),(0,0,1),5,120,(.9,.95,1))
    if out: print(render(out))
if __name__=='__main__': bau(400,20,1,sys.argv[1])
