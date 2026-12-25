# Entwurf 2: Papierhut. e2.py <aus> <px> <spp> [hg1 hg2]
from fig import *
out,px,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); bg=sys.argv[4:6] or ['#c9baff','#8a63ff']
s=setup(px,spp); world(color='#e9e2ff',strength=.30); backdrop(*bg)
W=porz('w','#f5ece0',rough=.42,coat=.3,sss=0)
d=np.load('fig_f_0.0015.npz'); V0=d['V']; F0=d['F']; keep=V0[:,2]>-1.62; F0=F0[keep[F0].all(1)]; ix=np.cumsum(keep)-1; V0=V0[keep]; F0=ix[F0]
PIV=np.array((0,.22,-1.2)); R=np.array(Euler((math.radians(-3),math.radians(4),math.radians(-20))).to_matrix()); T=lambda P:(P-PIV)@R.T+PIV+np.array((0,0,-.05))
mesh('kopf',T(V0),F0,W)
# --- Hut in Kopfkoordinaten ---
A,B,H,Z0,YC=1.42,1.13,1.72,.40,.08; TI=np.array(Euler((math.radians(7),math.radians(-5),math.radians(4))).to_matrix()); HP=np.array((0,YC,Z0))
def hut(P): return T((P-HP)@TI.T+HP)
def prof(q): return (1-np.abs(q)**2.0)          # Linse: spitz an den Seiten
def blatt(x,v,o=0):                              # x in Papierkoordinaten -1..1 (Anteil an der Breite auf dieser Hoehe)
    w=(1-v); return np.stack([A*w*x*.985, -(B*w*prof(x)+o), Z0+H*v],-1)
def krempe(x,v,o=.05): return np.stack([A*x*(1+.012*v),-((B+o+.10*v**1.5)*prof(x)+.012), Z0-.02+.46*v],-1)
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
                for _ in range(int(rg.integers(4,9))):
                    if y>h-14: break
                    D_.rectangle((x0,y,int(x1-(rg.random()<.25)*(x1-x0)*rg.uniform(.1,.5)),y+3),fill=190); y+=10
                y+=8
    return np.asarray(I,np.float32)/255
def papier(name,seed,sc=1.):
    m=mat(name,'#e8202c',rough=.55,coat=.12); nt,b=nodes(m); N=nt.nodes.new; L=nt.links.new
    t=N('ShaderNodeTexImage'); t.image=img_to_blender(zeitung(seed),name,'Non-Color'); uv=N('ShaderNodeUVMap'); L(uv.outputs[0],t.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.62; L(t.outputs[0],mu.inputs[0])
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(mu.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=srgb('#ea1f2c'); mx.inputs[7].default_value=srgb('#8f0a14'); L(mx.outputs[2],b.inputs['Base Color'])
    tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=3; L(tc.outputs['Object'],n.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.08; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
def flaeche(name,f,xs,vs,m,uvf,thick=.014,seite=1):
    X,V=np.meshgrid(xs,vs); P=f(X,V); 
    if seite<0: P=P*np.array((-1,-1,1))
    P=P+np.array((0,YC,0)); o=grid(name,hut(P),m,wrap=False); a,b=X.shape
    U,VV=uvf(X,V); uv=o.data.uv_layers.new(name='UVMap'); li=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',np.stack([U.ravel()[li],VV.ravel()[li]],1).astype(np.float32).ravel())
    so=o.modifiers.new('d','SOLIDIFY'); so.thickness=thick; so.offset=0; return o
if __name__=='__main__':
    P1,P2,P3=papier('p1',4),papier('p2',9),papier('p3',12); vs=np.linspace(0,.996,60)
    for sd in (1,-1):
        flaeche(f'innen{sd}',lambda x,v:blatt(x,v,0),np.linspace(-1,1,90),vs,P2,lambda x,v:(x*(1-v)*.5+.5,v),seite=sd)
        # zwei aeussere Klappen, treffen sich in der Mitte
        for k in (0,1):
            xs=np.linspace(.0,1,50)*(1 if k else -1)
            flaeche(f'klappe{sd}{k}',lambda x,v:blatt(np.sign(x+(1e-9 if k else -1e-9))*(.012/np.maximum(1-v,.02)*(1-np.abs(x))+np.abs(x)),v,.026+.02*np.exp(-np.abs(x)*9)),xs,vs,P1,(lambda x,v:(.05+.62*np.abs(x)*(1-v)+.32*v,.02+.62*v+.30*np.abs(x)*(1-v))),seite=sd)
        flaeche(f'krempe{sd}',krempe,np.linspace(-1,1,120),np.linspace(0,1,24),P3,lambda x,v:(x*.5+.5,.05+.42*v),thick=.02,seite=sd)
    # Pruefung: Kopf innerhalb des Hutes?
    v=(V0-HP)@TI+HP; q=v[v[:,2]>Z0]; vv=(q[:,2]-Z0)/H; x=q[:,0]/(A*(1-vv)*.985); gap=B*(1-vv)*prof(np.clip(x,-1,1))-np.abs(q[:,1]-YC); print('Abstand Kopf-Hut min',gap.min(),np.abs(x).max())
    # --- Pullover, Ton in Ton ---
    col,dk='#8d68f2','#3f2496'; R1=garn('g1',col,26,dark=dk); R2=garn('g2',col,38,dark=dk)
    body=[(-1.40,.60,.70,.24),(-1.62,.85,.90,.25),(-1.78,1.22,1.0,.26),(-1.98,1.66,1.06,.27),(-2.25,2.02,1.12,.28),(-2.7,2.22,1.16,.28),(-3.5,2.3,1.16,.28)][::-1]
    op,f=strick('pulli',body,38,R2,r=.185,asp=.8)
    strick('kragen',[(-1.75,.60,.66,.30),(-1.45,.60,.68,.24),(-1.22,.62,.72,.20),(-1.12,.70,.82,.17),(-1.20,.80,.92,.16),(-1.40,.86,.97,.18),(-1.60,.88,.98,.21),(-1.74,.86,.96,.24)][::-1],24,R1,r=.185,asp=.8)
    v,u=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,128,endpoint=False),indexing='ij'); e=1e-3; Q=f(u,v); N=np.cross(f(u+e,v)-f(u-e,v),f(u,np.minimum(v+e,1))-f(u,np.maximum(v-e,0))); N/=np.linalg.norm(N,axis=-1,keepdims=True); grid('futter',Q-N*.045,mat('f','#2c1870',rough=.9))
    cam=camera(85); look(cam,(2.6,-10.9,.9),(-.02,0,-.02))
    area('key',(-5.6,-3.6,4.2),(0,0,0),2.0,560,(1,.96,.9)); area('rim',(4,3.4,3),(0,0,0),2,420,(1,.9,.95)); area('fill',(4,-5,0),(0,0,0),4,45,(.9,.85,1))
    print(render(out)); print('FERTIG')
