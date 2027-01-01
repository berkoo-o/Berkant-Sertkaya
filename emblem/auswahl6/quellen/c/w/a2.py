from lib import *
import random
# Haus mit Schublade, darin eine ganze Stadt. Zeit t in s; t>=2.3 = Endzustand
w,d=1.0,1.14; h=.74; t=.055; EX=1.24; Z0=.07; Z1=Z0+h; ZT=Z0+2*h; RH=.94; SL=math.atan2(RH,w); OV=.09
def fassade(b,g,x0,x1,z0,z1,n,M,top=.12,bot=.17,p=.11,tuer=None):
    b.box(x0,x1,0,t,z1-top,z1,M); cw=(x1-x0-p)/n
    if tuer is None: b.box(x0,x1,0,t,z0,z0+bot,M)
    else:
        a,c=x0+tuer*cw+p,x0+(tuer+1)*cw; b.box(x0,a-p,0,t,z0,z0+bot,M); b.box(c+p,x1,0,t,z0,z0+bot,M)
    for i in range(n+1):
        lo=z0 if tuer is not None and i in (tuer,tuer+1) else z0+bot
        b.box(x0+i*cw,x0+i*cw+p,0,t,lo,z1-top,M)
    for i in range(n):
        a,c=x0+i*cw+p,x0+(i+1)*cw; m=(a+c)/2; zb=z0+bot
        if i==tuer: b.box(a,c,t*.5,t*.95,z0,z1-top,M); b.box(a+.06,c-.06,t*.36,t*.5,z0+.05,z0+.2,M); b.box(a+.06,c-.06,t*.36,t*.5,z0+.25,z1-top-.05,M); continue
        g.box(a,c,t*.72,t*.95,zb,z1-top,M)
        b.box(m-.011,m+.011,t*.42,t*.7,zb,z1-top,M)
        zq=z1-top-.12; b.box(a,m-.011,t*.42,t*.7,zq,zq+.02,M); b.box(m+.011,c,t*.42,t*.7,zq,zq+.02,M)
        b.box(a-.02,c+.02,-.03,-.0005,zb-.03,zb-.002,M)
def haeuschen(b,x,y,z,a,c,hh,dh,rz):
    """Mini-Haus Grundriss 2a x 2c, Wandhoehe hh, Dachhoehe dh; First laeuft entlang lokal y"""
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')
    P=M@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
    b.prism([(-a,0),(a,0),(a,hh),(0,hh+dh),(-a,hh)],-c,c,P); o=.018; q=math.hypot(a,dh); al=math.atan2(dh,a)
    for sg in (1,-1):
        T=M@Matrix.Translation((0,0,hh+dh+.012))@Matrix.Rotation(sg*al,4,'Y')
        b.box(*((0,q+.03) if sg>0 else (-q-.03,0)),-c-o,c+o,0,.016,T)
    return M
class Haus:
    def __init__(s,px,spp):
        s.s=start(px,spp); W,Rm=weiss(),rot(); cove('#D8CDBF'); G=mat('glas','#857F78',.18); GR=mat('rg','#7E0812',.2)
        F=Matrix.Translation((0,-d,0)); S=Matrix.Translation((w,0,0))@Matrix.Rotation(math.pi/2,4,'Z')
        def geschoss(z0,front,tuer=None):
            b,g=B(),B()
            if front: fassade(b,g,-w,w,z0,z0+h-.004,3,F,tuer=tuer)
            else: b.box(w-t,w,-d,-d+t,z0,z0+h-.004)
            fassade(b,g,-d+t,d,z0,z0+h-.004,3,S); b.box(-w,-w+t,-d+(t if front else 0),d,z0,z0+h-.004); b.box(-w+t,w-t,d-t,d,z0,z0+h-.004)
            b.box(-w+t,w-t,-d+(t if front else 0),d-t,z0,z0+.03) if front else None
            return b,g
        s.teile=[]                                            # (Objekte, Startzeit)
        b,g=geschoss(Z0,True,1); b.box(-w-.1,w+.1,-d-.1,d+.1,0,Z0-.0005); b.box(-w+t,w-t,-d+t,d-t,Z1-.04,Z1-.004)
        # Sims
        s.g0=[b.ob('eg',W,.007),g.ob('eg_g',G,0)]
        b,g=geschoss(Z1,False); s.g1=[b.ob('og',W,.007),g.ob('og_g',G,0)]
        # Dach
        b,g=B(),B(); M=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
        b.prism([(-w,ZT),(w,ZT),(0,ZT+RH)],-d,d,M); b.box(-.945,.945,-d-.03,-d-.0005,ZT,ZT+.045); L=math.hypot(RH,w)
        # rundes Giebelfenster
        rg=Matrix.Translation((0,-d-.0005,ZT+.42))@Matrix.Rotation(math.pi/2,4,'X')
        n=64; ra,rb_=.2,.145
        vs=[(q*math.cos(2*math.pi*i/n),q*math.sin(2*math.pi*i/n),z) for i in range(n) for q,z in ((rb_,0),(ra,0),(ra,.035),(rb_,.035))]
        b.poly(vs,[(i*4+k,(i*4+4)%(4*n)+k,(i*4+4)%(4*n)+(k+1)%4,i*4+(k+1)%4)[::-1] for i in range(n) for k in range(4)],rg)
        g.cyl(0,0,rb_-.0005,0,.012,64,rg); b.box(-.01,.01,-rb_+.004,rb_-.004,.013,.027,rg); b.box(-rb_+.004,-.0105,-.01,.01,.013,.027,rg); b.box(.0105,rb_-.004,-.01,.01,.013,.027,rg)
        for sg in (1,-1):
            T=Matrix.Translation((0,0,ZT+RH+.0055))@Matrix.Rotation(sg*SL,4,'Y'); q=L+.12
            b.box(*((0.0,q) if sg>0 else (-q,0.0)),-d-OV,d+OV,-.0,.05,T)
            nn=13
            for i in range(nn):                               # Stehfalze vom First zur Traufe
                y=-d-OV+.012+(2*d+2*OV-.024)*i/(nn-1); a,c=(.02,q-.01) if sg>0 else (-q+.01,-.02); b.box(a,c,y-.009,y+.009,.0505,.078,T)
        b.box(-.04,.04,-d-OV,d+OV,ZT+RH+.035,ZT+RH+.098)       # Firstkappe
        # Gauben auf der rechten Dachseite
        for y in (-.5,.36):
            xg=.62; gw=.2; zf=ZT+RH*(1-xg/w)
            Mg=Matrix.Translation((xg,y,zf))@Matrix.Rotation(math.pi/2,4,'Z')  # lokal: x=entlang y, y=nach innen(-x)
            P=Mg@Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))@Matrix.Scale(-1,4,(1,0,0))
            top=.34; b.prism([(-gw,0),(gw,0),(gw,top),(0,top+.13),(-gw,top)][::-1],0,.62,P)
            g.box(-.115,.115,-.006,-.0005,.1,.3,Mg)
            for a_,c_,e_,f_ in ((-.145,-.115,.07,.33),(.115,.145,.07,.33),(-.115,.115,.07,.1),(-.115,.115,.3,.33)): b.box(a_,c_,-.022,-.0005,e_,f_,Mg)
            b.box(-.008,.008,-.016,-.0065,.1,.3,Mg)
            for sg in (1,-1):
                al=math.atan2(.13,gw); T=Mg@Matrix.Translation((0,0,top+.13+.004))@Matrix.Rotation(sg*al,4,'Y'); q=math.hypot(.13,gw)+.05
                b.box(*((0,q) if sg>0 else (-q,0)),-.045,.6,0,.028,T)
        b.box(-.42,-.2,.45,.67,ZT+.4,ZT+RH+.19); b.box(-.45,-.17,.42,.7,ZT+RH+.1905,ZT+RH+.24); b.cyl(-.31,.56,.05,ZT+RH+.2405,ZT+RH+.31,20)
        s.g3=[b.ob('dach',W,.007),g.ob('dach_g',G,0)]
        # Schublade
        b,g=B(),B(); x=w-t-.014; zz=Z1+.012; H=h-.03; s.zf=zz+.045; s.s.cycles.adaptive_threshold=.02 if spp<100 else .01
        fassade(b,g,-w,w,Z1+.008,Z1+h-.012,3,Matrix.Translation((0,-d-t-.004,0)))
        b.box(-x,x,-d-.004,d-t-.03,zz,zz+.045); b.box(-x,-x+.05,-d-.004,d-t-.03,zz+.0455,zz+H-.13); b.box(x-.05,x,-d-.004,d-t-.03,zz+.0455,zz+H-.13); b.box(-x+.0505,x-.0505,d-t-.08,d-t-.03,zz+.0455,zz+H-.13)
        s.lade=[b.ob('lade',Rm,.007),g.ob('lade_g',GR,0)]
        # Stadt in der Schublade: jedes Teil waechst einzeln aus dem Boden
        s.stadt=[]; yy=lambda v:-d+v
        H_=[(-.64,.27,.15,.17,.36,.14,0,0),(.63,.26,.15,.17,.33,.14,0,3),(-.64,.72,.15,.18,.47,.14,0,4),(-.24,.8,.14,.2,.38,.13,0,6),(.66,.74,.14,.2,.44,.14,0,7)]
        for (cx,v,a,c,hh,dh,rz,i) in H_:
            b,g=B(),B(); haeuschen(b,0,0,0,a,c,hh,dh,rz)
            for k in range(2 if hh>.24 else 1):
                for dx in (-.055,.055): g.box(dx-.026,dx+.026,-c-.003,-c+.01,.06+.12*k,.13+.12*k)
                for dy in (-.09,0,.09): g.box(a-.01,a+.003,dy-.026,dy+.026,.06+.12*k,.13+.12*k)
            s.stadt.append(([b.ob('m',W,.003),g.ob('mg',G,0)],(cx,yy(v)),i))
        # das Haus im Haus: Mini-Ausgabe mit eigener roter Schublade
        b,r=B(),B(); a,c=.19,.2
        haeuschen(b,0,0,.40,a,c,.09,.17,0); b.box(-a,a,-c,c,0,.2495); b.box(-a,a,-c+.05,c,.25,.3995); b.box(.07,.12,.03,.08,.5,.72)
        r.box(-a,a,-c-.22,-c-.2,.255,.395); r.box(-a+.012,a-.012,-c-.1995,-c+.045,.255,.275); r.box(-a+.012,-a+.034,-c-.1995,-c+.045,.2755,.365); r.box(a-.034,a-.012,-c-.1995,-c+.045,.2755,.365)
        s.stadt.append(([b.ob('m',W,.003),r.ob('mr',Rm,.003)],(.19,yy(.66)),5))
        random.seed(3)
        for i,(tx,v,r) in enumerate([(-.36,.36,.085),(-.12,.2,.07),(.36,.17,.07),(-.8,.5,.055),(-.44,.52,.06),(.14,.14,.055),(-.08,.5,.06),(.79,.5,.055),(-.38,.12,.055)]):
            b=B(); b.cyl(0,0,.012,0,.12,12); b.ball(0,0,.12+r*.8,r); s.stadt.append(([b.ob('b',W,0)],(tx,yy(v)),i%6+1.5))
        s.cam=camera(102.5); look(s.cam,(7.4,-9.3,8.7),(-.055,-.525,1.05))
        world(strength=.42,color='#FFFDF8')
        area('k',(-5.5,-5,8),(0,-.3,1),2.6,820,(1,.965,.91)); area('f',(8.5,-1.5,6.5),(0,0,1),3.5,230,(.96,.97,1)); area('r',(2,7,6),(0,0,1.5),3,160)
    def set(s,T):
        for g,a,dz in ((s.g1+s.lade,.0,4.1),(s.g3,.22,4.3)):
            z=dz*(1-s5(a-.36,a+.88,T))
            for o in g: o.location.z=z
        ex=EX*s5(.92,2.06,T)
        for o in s.lade: o.location.y=-ex
        for obs,(x,y),i in s.stadt:
            k=s5(1.3+i*.055,1.85+i*.06,T)
            for o in obs: o.location=(x,y-ex,s.zf+.0008); o.scale=(.55+.45*k,.55+.45*k,max(k,1e-4)); o.hide_render=k<=.002
if __name__=='__main__':
    if sys.argv[1]=='anim':
        px,spp,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; fr=[float(x) for x in sys.argv[5:]]
        H=Haus(px,spp)
        bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
        for i in range(-1,31):
            H.set(i*.08)
            for o in H.g1+H.lade+H.g3+[o for q in H.stadt for o in q[0]]:
                for k in ('location','scale','hide_render'): o.keyframe_insert(k,frame=i+1)
        H.s.render.use_motion_blur=True; H.s.render.motion_blur_shutter=.55; H.s.render.motion_blur_position='CENTER'
        for i in range(int(fr[0]),int(fr[1]),int(fr[2])):
            p=f'{out}/{i:03d}.png'
            if os.path.exists(p): continue
            H.s.frame_set(i+1); print(i,render(p),flush=True)
    else:
        px,spp,T,out=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        H=Haus(px,spp); H.set(T)
        if len(sys.argv)>5:
            x0,y0,x1,y1=[int(q)/px for q in sys.argv[5:9]]; r=H.s.render; r.use_border=True; r.border_min_x=x0; r.border_max_x=x1; r.border_min_y=1-y1; r.border_max_y=1-y0
        print(render(out))
