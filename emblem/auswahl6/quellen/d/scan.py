# Papierhut: hut.py <aus|ordner> <px> <spp> <sekunde | a-b | a,b,c> [hg1 hg2]
from fig import *
out,px,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fr=sys.argv[4]; bg=sys.argv[5:7] or ['#c9baff','#8a63ff']
s=setup(px,spp); world(color='#e9e2ff',strength=.30); backdrop(*bg)
W=porz('w','#f5ece0',rough=.42,coat=.3,sss=0)
d=np.load('fig_f_0.0015.npz'); V0=d['V']; F0=d['F']; keep=V0[:,2]>-1.62; F0=F0[keep[F0].all(1)]; ix=np.cumsum(keep)-1; V0=V0[keep]; F0=ix[F0]
PIV=np.array((0,.22,-1.2))
def pose(t):
    up=s5(0,1.36,t); st=ss(1.62,1.86,t)*(1-s5(1.86,2.28,t))      # Stoss beim Aufsetzen
    hub=.02-2.55*(1-up)-.085*st; yaw=math.radians(58)-math.radians(78)*s5(.85,2.25,t); roll=math.radians(4)*s5(1.1,2.2,t); pitch=math.radians(-3)*s5(1.1,2.2,t)+math.radians(6)*np.sin(np.pi*ss(.4,1.7,t))**2
    return hub,yaw,roll,pitch,1-s5(.03,1.1,t),st
def lage(t): h,y,r,p,_,_=pose(t); return np.array(Euler((p,r,y)).to_matrix()),PIV+np.array((0,0,h))
def T(P): return (P-PIV)@RK.T+OK
# --- Hut in Kopfkoordinaten ---
A0,B0,H,Z0,YC=1.56,1.20,1.46,.40,.08; TI=np.array(Euler((math.radians(7),math.radians(-5),math.radians(4))).to_matrix()); HP=np.array((0,YC,Z0))
def hutlage(t):
    """Oeffnung 0..1, Hoehe ueber dem Sitz, Drehung, Krempenschwung"""
    st=pose(t)[5]; return s5(.88,1.46,t),4.1*(1-s5(.72,1.80,t)),math.radians(-235)*(1-s5(.72,1.50,t)),st
def hut(P):
    c,s_=math.cos(DR),math.sin(DR); Q=P-HP; Q=np.stack([Q[...,0]*c-Q[...,1]*s_,Q[...,0]*s_+Q[...,1]*c,Q[...,2]+HO],-1); return T(Q@TI.T+HP)
def prof(q): return (1-np.abs(q)**2.0)          # Linse: spitz an den Seiten
def blatt(x,v,o=0):                              # x in Papierkoordinaten -1..1 (Anteil an der Breite auf dieser Hoehe)
    w=(1-v); return np.stack([A*w*x*.985, -(B*w*prof(x)+o), Z0+H*v],-1)
def krempe(x,v,o=.05): return np.stack([A*x*(1+.012*v),-((B+o+(.10+.16*ST)*v**1.5)*prof(x)+.012), Z0-.02+.46*v],-1)
def zeitung(seed,w=900,h=520,kopf=True):
    """Druckbild ohne Schrift: Spalten aus Linien, Balken und Bildfelder"""
    rg=np.random.default_rng(seed); I=Image.new('L',(w,h),0); D_=ImageDraw.Draw(I); n=6; cw=w/n
    for c in range(n):
        y=14; x0=int(c*cw+9); x1=int((c+1)*cw-9)
        while y<h-14:
            k=rg.random()
            if k<.16: hh=int(rg.integers(40,90)); D_.rectangle((x0,y,x1,min(y+hh,h-12)),fill=150); y+=hh+12
            elif k<.36: D_.rectangle((x0,y,int(x0+(x1-x0)*rg.uniform(.6,1)),y+11),fill=235); y+=22
            else:
                for _ in range(int(rg.integers(5,11))):
                    if y>h-14: break
                    D_.rectangle((x0,y,int(x1-(rg.random()<.25)*(x1-x0)*rg.uniform(.1,.5)),y+2),fill=215); y+=8
                y+=8
    return np.asarray(I,np.float32)/255
def papier(name,seed,sc=1.):
    m=mat(name,'#e8202c',rough=.55,coat=.12); nt,b=nodes(m); N=nt.nodes.new; L=nt.links.new
    t=N('ShaderNodeTexImage'); t.image=img_to_blender(zeitung(seed),name,'Non-Color'); uv=N('ShaderNodeUVMap'); L(uv.outputs[0],t.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.5; L(t.outputs[0],mu.inputs[0])
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(mu.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=srgb('#ea1f2c'); mx.inputs[7].default_value=srgb('#8f0a14'); L(mx.outputs[2],b.inputs['Base Color'])
    tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=3; L(tc.outputs['Object'],n.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.08; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
def flaeche(name,f,xs,vs,m,uvf,thick=.014,seite=1):
    X,V=np.meshgrid(xs,vs); P=f(X,V); 
    if seite<0: P=P*np.array((-1,-1,1))
    P=P+np.array((0,YC,0)); o=grid(name,hut(P),m,wrap=False); a,b=X.shape
    U,VV=uvf(X,V); uv=o.data.uv_layers.new(name='UVMap'); li=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',np.stack([U.ravel()[li],VV.ravel()[li]],1).astype(np.float32).ravel())
    so=o.modifiers.new('d','SOLIDIFY'); so.thickness=thick; so.offset=0; return o
P1,P2,P3=papier('p1',4),papier('p2',9),papier('p3',12); vs=np.linspace(0,.996,60)
def hutbau():
    o=[]
    for sd in (1,-1):
        o.append(flaeche(f'innen{sd}',lambda x,v:blatt(x,v,0),np.linspace(-1,1,90),vs,P2,lambda x,v:(x*(1-v)*.5+.5,v),seite=sd))
        for k in (0,1):
            xs=np.linspace(.0,1,50)*(1 if k else -1)
            o.append(flaeche(f'klappe{sd}{k}',lambda x,v:blatt(np.sign(x+(1e-9 if k else -1e-9))*(.012/np.maximum(1-v,.02)*(1-np.abs(x))+np.abs(x)),v,.026+.02*np.exp(-np.abs(x)*9)),xs,vs,P1,(lambda x,v:(.05+.62*np.abs(x)*(1-v)+.32*v,.02+.62*v+.30*np.abs(x)*(1-v))),seite=sd))
        o.append(flaeche(f'krempe{sd}',krempe,np.linspace(-1,1,120),np.linspace(0,1,24),P3,lambda x,v:(x*.5+.5,.05+.42*v),thick=.02,seite=sd))
    return o
def abstand():
    """kleinster Abstand Kopf zu Hutblatt (muss > 0 sein)"""
    h=(HP+np.array((0,0,HO))); c,s_=math.cos(-DR),math.sin(-DR); q=(V0-HP)@TI; q=np.stack([q[:,0]*c-q[:,1]*s_,q[:,0]*s_+q[:,1]*c,q[:,2]-HO],-1); q=q[q[:,2]>0]
    if not len(q): return 9
    vv=np.clip(q[:,2]/H,0,1); x=q[:,0]/np.maximum(A*(1-vv)*.985,1e-6); return (B*(1-vv)*prof(np.clip(x,-1,1))-np.abs(q[:,1])).min()
KN=24
def weit(P,z,rx,ry,yc,g,b_=.13):
    """Dehnt die Ellipse (rx,ry) um (0,yc) gerade so weit, dass der Kopf in der Hoehe z mit Abstand g hineinpasst"""
    k=np.exp(-((P[:,2]-z)/b_)**4); x=P[:,0]; y=P[:,1]-yc; h=np.hypot(x,y)+1e-9; x=x*(1+g/h); y=y*(1+g/h); m=np.max(np.hypot(x/rx,y/ry)*k); q=1+.05*np.log1p(np.exp(min((m-1)/.05,60)))-.05*np.log(2)*np.exp(-abs(m-1)*20)*0; return rx*q,ry*q
REST=[(-1.75,.60,.66,.30,0),(-1.45,.60,.68,.24,0),(-1.22,.62,.74,.18,0),(-1.10,.72,.86,.15,.5),(-1.18,.82,.97,.14,1),(-1.40,.88,1.01,.16,1),(-1.60,.90,1.01,.19,1),(-1.76,.88,.99,.22,1)]
ZUZ=[(-1.55,.50,.54,.24),(-1.20,.26,.27,.18),(-.80,.09,.09,.12),(-.52,.20,.20,.10),(-.66,.42,.43,.10),(-1.02,.62,.65,.12),(-1.38,.80,.86,.17),(-1.68,.96,1.05,.21)]
def kragen(t,P):
    zu=pose(t)[4]; o=[]
    for (z,x,y,c,a),(z1,x1,y1,c1) in zip(REST,ZUZ):
        z_=lerp(z,z1,zu); x_=lerp(x,x1,zu); y_=lerp(y,y1,zu); c_=lerp(c,c1,zu); g=.07+.26*a
        o.append((z_,*weit(P,z_,x_,y_,c_,g),c_))
    return o[::-1]
col,dk='#8d68f2','#3f2496'; R=garn('g1',col,KN,dark=dk); R2=garn('g2',col,38,dark=dk); FL=mat('flaum','#a88bff',rough=.9,sheen=.4)
body=[(-1.40,.60,.70,.24),(-1.62,.85,.90,.25),(-1.78,1.22,1.0,.26),(-1.98,1.66,1.06,.27),(-2.25,2.02,1.12,.28),(-2.7,2.22,1.16,.28),(-3.5,2.3,1.16,.28)][::-1]
def flaum(name,ob,n,seed,L=.055):
    """feine Haerchen, fest an Garnpunkten verankert"""
    rg=np.random.default_rng(seed); cu=ob.data; S=[]
    for sp in cu.splines:
        a=np.empty(len(sp.points)*4,np.float32); sp.points.foreach_get('co',a); r=np.empty(len(sp.points),np.float32); sp.points.foreach_get('radius',r); S.append((a.reshape(-1,4)[:,:3],r))
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=.0016; c.bevel_resolution=0
    for _ in range(n):
        P,r=S[rg.integers(len(S))]; i=rg.integers(len(P)-3); T=P[i+1]-P[i]; T/=np.linalg.norm(T); q=rg.normal(size=3); q2=rg.normal(size=3); l=L*rg.uniform(.5,1.4)
        N=q-T*(q@T); N/=np.linalg.norm(N); B=np.cross(T,N); k=np.linspace(0,1,5)[:,None]; p=P[i]+N*r[i]*.95+(N*.7+T*q2[0]*.6)*l*k+B*q2[1]*l*.6*k**2+T*q2[2]*l*.4*k**2
        sp=c.splines.new('POLY'); sp.points.add(4); sp.points.foreach_set('co',np.c_[p,np.ones(5)].astype(np.float32).ravel()); sp.points.foreach_set('radius',np.array((1,1,.9,.7,.3),np.float32))
    c.materials.append(FL); return link(bpy.data.objects.new(name,c))
BR=int(round(rev(body)[1]*38/.80)); FM=mat('f','#2c1870',rough=.9)
def pulli(P):
    o=[]
    for z,x,y,c in body:
        o.append((z,*weit(P,z,x,y,c,.11,.2),c))
    f,_=rev(o); NV[0]=BR; op=knit('pulli',f,38,range(1,BR-1),R2,r=.185); fl=flaum('fl2',op,2600,5)
    v,u=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,128,endpoint=False),indexing='ij'); e=1e-3; Q=f(u,v); N=np.cross(f(u+e,v)-f(u-e,v),f(u,np.minimum(v+e,1))-f(u,np.maximum(v-e,0))); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    return [op,fl,grid('futter',Q-N*SGN*.045,FM)]
SGN=1
NREIH=int(round(rev([r[:4] for r in REST][::-1])[1]*KN/.80))
cam=camera(85); look(cam,(2.65,-10.7,.92),(-.01,0,-.12))
area('key',(-5.6,-3.6,4.2),(0,0,0),2.0,560,(1,.96,.9)); area('rim',(4,3.4,3),(0,0,0),2,420,(1,.9,.95)); area('fill',(4,-5,0),(0,0,0),4,45,(.9,.85,1))
tmp=[]
def stelle(t):
    global RK,OK,A,B,HO,DR,ST
    for o in tmp: q=o.data; bpy.data.objects.remove(o); (bpy.data.meshes if isinstance(q,bpy.types.Mesh) else bpy.data.curves).remove(q)
    tmp.clear(); RK,OK=lage(t); P=T(V0); tmp.append(mesh('kopf',P,F0,W)); auf,HO,DR,ST=hutlage(t); A=lerp(1.86,A0,auf); B=lerp(.03,B0,auf)
    if HO<4: tmp.extend(hutbau())
    tmp.extend(pulli(P)); fk,_=rev(kragen(t,P),wmin=.62*pose(t)[4]); NV[0]=NREIH
    o=knit('kragen',fk,KN,range(1,NREIH-1),R,r=.185); tmp.append(o); tmp.append(flaum('fl',o,2000,3)); print('t %.2f Abstand Hut %.3f'%(t,abstand()))
if 0: pass



print('FERTIG',flush=True)
def test(o0,o1,h0,h1,d1,dg):
    global RK,OK,A,B,HO,DR,ST
    r=[]
    for i in range(14,30):
        for sub in (0,.5):
            t=(i+sub)/12.5; RK,OK=lage(t); auf=s5(o0,o1,t); HO=4.1*(1-s5(h0,h1,t)); DR=math.radians(dg)*(1-s5(h0,d1,t)); A=lerp(1.86,A0,auf); B=lerp(.03,B0,auf); r.append((round(t,2),round(HO,2),round(B,2),round(math.degrees(DR)),round(float(abstand()),3)))
    return r
for p in ((1.12,1.9,.42,2.0,1.98,-300),(1.18,1.98,.35,2.02,2.0,-330)):
    print(p); print([x for x in test(*p) if x[1]<2 and x[0]<2])
