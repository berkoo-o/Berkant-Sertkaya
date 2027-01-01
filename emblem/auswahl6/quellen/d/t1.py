from fig import *
import sys
mode=sys.argv[1]; out=sys.argv[2]; px=int(sys.argv[3]); spp=int(sys.argv[4])
s=setup(px,spp)
if mode=='A':
    world(color='#cbb8ff',strength=.35); backdrop('#b9a2ff','#7a55f0')
    W=porz('w','#f3ece4'); ax=(-.10,-1,.02)
    cols=['#ff8f7a','#f2404a','#e01e2b']
    def edge(k,cx=0): return lambda ph: k*(.86+.0*np.cos(ph)+.22*np.abs(np.sin(ph))**1.6)
    shell('s0',W,0,.055,ax,edge(.60))
    for i,c in enumerate(cols): shell(f's{i+1}',porz(f'c{i}',c,rough=.4,sss=.1),.16+.15*i,.05,ax,edge(.60-.085*(i+1)),neck=False)
    e=mat('glow','#ff5a2a',emit=6)
    full('core',e,.62,neck=False)
    cam=camera(85); look(cam,(1.6,-9.4,.5),(0,0,-.12))
    area('key',(-4,-5,4),(0,0,0),3,420,(1,.93,.85)); area('rim',(4,3,3),(0,0,0),2,500,(1,.75,.7)); area('fill',(4,-5,0),(0,0,0),4,90,(.8,.75,1))
if mode=='B':
    world(color='#ffd0d8',strength=.4); backdrop('#ffb3c4','#f77f9f')
    full('head',porz('w','#f6efe6'))
    R=mat('garn','#e01e2b',rough=.75,sheen=.5,bump=.25,bscale=60)
    # Kragen: innen hoch, ueber die Lippe, aussen herunter
    prof=[(-1.45,.56,.62,.22),(-.95,.62,.72,.10),(-.62,.68,.86,.02),(-.50,.75,.93,.02),(-.60,.83,1.01,.02),(-.95,.86,1.02,.08),(-1.30,.84,.98,.14),(-1.55,.80,.92,.18)]
    from scipy.interpolate import CubicSpline
    def S(prof):
        q=np.array(prof,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; cs=CubicSpline(L/L[-1],q)
        def f(u,v): g=cs(v); a=2*np.pi*u; return np.stack([g[...,1]*np.sin(a),-g[...,2]*np.cos(a)+g[...,3],g[...,0]],-1)
        return f,L[-1]
    f,L=S(prof); NV[0]=17
    knit('kragen',lambda u,v:f(u,1-v),44,range(17),R,r=.235)
    body=[(-1.05,.60,.68,.16),(-1.35,.72,.78,.18),(-1.62,1.02,.88,.2),(-1.80,1.45,.95,.22),(-2.05,1.82,1.0,.24),(-2.5,2.0,1.02,.25),(-3.2,2.05,1.0,.25)]
    f2,L=S(body); NV[0]=20
    knit('pulli',lambda u,v:f2(u,1-v),64,range(20),R,r=.235)
    grid('futter',np.array([f2(np.linspace(0,1,128,endpoint=False),np.full(128,v))*np.array((.95,.93,1))-np.array((0,0,.05)) for v in np.linspace(0,1,40)]),mat('f','#7d0d16',rough=.9))
    cam=camera(85); look(cam,(1.8,-10,.3),(0,0,-.42))
    area('key',(-4,-5,4),(0,0,0),3,480,(1,.95,.88)); area('rim',(4,3,3),(0,0,0),2,500,(1,.85,.8)); area('fill',(4,-5,0),(0,0,0),4,90,(1,.8,.85))
print(mode,render(out))
