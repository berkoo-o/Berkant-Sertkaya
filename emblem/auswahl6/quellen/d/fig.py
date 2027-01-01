# Gemeinsame Bausteine: gesichtsloser Kopf (Distanzfeld), Schalen, Strickgewebe, Licht
import sys; sys.path.insert(0,'/tmp/claude-0/s/292135342584/scratchpad/kz/')
from kzlib import *
import numpy as np
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ell(p,c,r):
    q=(p-np.array(c)); r=np.array(r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1); return k0*(k0-1)/np.maximum(k1,1e-9)
def cap(p,a,b,ra,rb):
    a=np.array(a,float); b=np.array(b,float); pa=p-a; ba=b-a; h=np.clip((pa@ba)/(ba@ba),0,1); return np.linalg.norm(pa-h[...,None]*ba,axis=-1)-(ra+(rb-ra)*h)
def smax(a,b,k): return -smin(-a,-b,k)
def head_sdf(p,neck=True):
    p=p.copy(); p[...,0]=np.sqrt(p[...,0]**2+1e-5)
    d=ell(p,(0,.14,.30),(.715,.90,.80))
    d=smin(d,ell(p,(0,-.22,-.28),(.53,.62,.78)),.30)
    d=smin(d,ell(p,(.33,-.38,-.20),(.22,.26,.22)),.24)       # Wangenknochen
    d=smin(d,ell(p,(.32,-.10,-.58),(.24,.42,.28)),.24)       # Kiefer
    d=smin(d,ell(p,(0,-.62,-.86),(.25,.22,.17)),.24)         # Kinn
    d=smax(d,-ell(p,(.30,-1.04,.02),(.21,.20,.13)),.26)      # flache Augenmulde
    d=smin(d,cap(p,(0,-.80,.10),(0,-1.00,-.27),.045,.085),.13) # Nase, nur angedeutet
    if EAR: d=smin(d,ell(p,(.70,.16,-.08),(.075,.17,.25)),.07)
    if neck: d=smin(d,cap(p,(0,.16,-.7),(0,.34,-3.4),.43,.50),.16)
    return d
EAR=True
C0=np.array((0,.02,.10))
def root(dirs,level,neck=True,rmax=3.2,c=C0):
    lo=np.zeros(dirs.shape[:-1]); hi=np.full(dirs.shape[:-1],rmax)
    # von innen nach aussen: erster Nulldurchgang
    n=40; r=np.linspace(.15,rmax,n); done=np.zeros(lo.shape,bool); prev=np.full(lo.shape,.05)
    for x in r:
        f=head_sdf(c+dirs*x,neck)+level; k=(f>0)&~done; hi[k]=x; lo[k]=prev[k]; done|=k; prev[:]=np.where(done,prev,x)
    for _ in range(26):
        m=(lo+hi)/2; f=head_sdf(c+dirs*m[...,None],neck)+level; s=f>0; hi=np.where(s,m,hi); lo=np.where(s,lo,m)
    return (lo+hi)/2
def mesh(name,V,F,m,smooth=True):
    me=bpy.data.meshes.new(name); V=np.asarray(V,np.float32); F=np.asarray(F,np.int32)
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F))*F.shape[1]); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth))
    me.materials.append(m); me.update(calc_edges=True); return link(bpy.data.objects.new(name,me))
def grid(name,P,m,wrap=True):
    a,b=P.shape[:2]; i=np.arange(a*b).reshape(a,b); j=np.roll(i,-1,1) if wrap else i[:,1:]; i2=i if wrap else i[:,:-1]
    F=np.stack([i2[:-1],j[:-1],j[1:],i2[1:]],-1).reshape(-1,4); return mesh(name,P.reshape(-1,3),F,m)
def frame(e):
    e=np.array(e,float); e/=np.linalg.norm(e); x=np.cross(e,(0,0,1)); x/=np.linalg.norm(x); y=np.cross(x,e); return e,x,y
def dirs(axis,th,ph):
    e,x,y=frame(axis); return np.cos(th)[...,None]*e+np.sin(th)[...,None]*(np.cos(ph)[...,None]*x+np.sin(ph)[...,None]*y)
def shell(name,m,level,thick,axis,edge,neck=True,nph=256,nth=150):
    """Schale zwischen level und level+thick, offen im Kegel um axis; edge(ph)=Oeffnungswinkel. Runde Kante."""
    ph=np.linspace(0,2*np.pi,nph,endpoint=False); a=edge(ph)
    s=np.linspace(0,1,nth)**1.25; TH=a[None]+(np.pi-1e-3-a[None])*s[:,None]; PH=np.broadcast_to(ph,TH.shape)
    d=dirs(axis,TH,PH); ro=root(d,level,neck); ri=root(d,level+thick,neck)
    Po=C0+d*ro[...,None]; Pi=C0+d*ri[...,None]
    # Kante: Halbkreis von innen nach aussen
    mid=(Po[0]+Pi[0])/2; half=(Po[0]-Pi[0])/2; tan=dirs(axis,a-.02,ph)-dirs(axis,a,ph); tan/=np.linalg.norm(tan,axis=-1,keepdims=True); h=np.linalg.norm(half,axis=-1,keepdims=True)
    rim=[mid+half*np.cos(t)+tan*h*np.sin(t) for t in np.linspace(np.pi,0,9)[1:-1]]
    return grid(name,np.concatenate([Pi[::-1],np.array(rim),Po]),m)
def full(name,m,level=0,neck=True,axis=(0,-1,0.001)): 
    ph=np.linspace(0,2*np.pi,256,endpoint=False); th=np.linspace(1e-3,np.pi-1e-3,180); TH,PH=np.meshgrid(th,ph,indexing='ij'); d=dirs((0,0.001,1),TH,PH); return grid(name,C0+d*root(d,level,neck)[...,None],m)
def porz(name,col,rough=.32,sss=.15,coat=.4,rad=.12):
    m=mat(name,col,rough=rough,coat=coat,coat_rough=.12); b=nodes(m)[1]
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(1,.6,.45); b.inputs['Subsurface Scale'].default_value=rad
    return m
def backdrop(c1,c2,y=5.,size=16,center=(.5,.55),rad=.55):
    """Hintergrundflaeche mit weichem Verlauf, leuchtet selbst (unabhaengig vom Licht)"""
    m=bpy.data.materials.new('bg'); nt,b=nodes(m); tc=nt.nodes.new('ShaderNodeTexCoord'); vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='DISTANCE'; vm.inputs[1].default_value=(*center,0)
    nt.links.new(tc.outputs['Window'],vm.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='EASE'; r.color_ramp.elements[0].color=srgb(c1); r.color_ramp.elements[1].color=srgb(c2); r.color_ramp.elements[1].position=rad
    nt.links.new(vm.outputs['Value'],r.inputs[0]); em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(r.outputs[0],em.inputs[0]); o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); nt.links.new(em.outputs[0],o.inputs[0])
    ob=box('bg',(size,.02,size),(0,y,0),m); return ob
def setup(px,spp):
    s=reset(px,px,spp,25); s.render.threads_mode='FIXED'; s.render.threads=2; s.view_settings.look='None'; s.view_settings.view_transform='Khronos PBR Neutral'; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=4; return s
# ---------- Strick ----------
def knit(name,surf,nu,rows,m,r=.021,A=1.25,h=.95,c=.26,res=None,sides=None,ply=True,phase=0.):
    """surf(u,v)->Punkte (u 0..1 rund, v 0..1); echte Maschen: jede Reihe eine geschlossene Garnkurve"""
    out=[]; e=1e-3; fein=bpy.context.scene.render.resolution_x>600; res=res or (40 if fein else 24); sides=sides or (5 if fein else 3)
    for k in rows:
        t=np.linspace(0,2*np.pi*nu,nu*res,endpoint=False); x=(t+A*np.sin(2*t))/(2*np.pi*nu)+phase; y=-np.cos(t)*h*1.0
        nv=NV[0]; v=(k+.5+y)/nv
        P=surf(x,v); Pu=(surf(x+e,v)-surf(x-e,v)); Pv=(surf(x,v+e)-surf(x,v-e)); N=np.cross(Pu,Pv); N/=np.linalg.norm(N,axis=-1,keepdims=True)
        w=np.linalg.norm(Pu,axis=-1,keepdims=True)/(2*e)/nu
        out.append((P+N*(-np.cos(2*t)[:,None]*c*w),w[:,0]))
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=sides; cu.use_fill_caps=False
    for P,w in out:
        sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); co=np.concatenate([P,np.ones((len(P),1))],1); sp.points.foreach_set('co',co.astype(np.float32).ravel()); sp.points.foreach_set('radius',(w*r).astype(np.float32)); sp.use_cyclic_u=True; sp.use_smooth=True
    cu.materials.append(m); return link(bpy.data.objects.new(name,cu))
NV=[1]

from scipy.interpolate import CubicSpline
def rev(prof,flip=False,wmin=0):
    """Umlaufende Flaeche aus Profil (z,rx,ry,cy); v so verteilt, dass die Maschen ueberall gleich hoch wie breit bleiben"""
    q=np.array(prof,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; cs=CubicSpline(L,q); l=np.linspace(0,L[-1],600); g=cs(l); w=2*np.pi*(g[:,1]+g[:,2])/2; w=np.maximum(w,wmin*w.max())
    k=np.r_[0,np.cumsum((1/w[1:]+1/w[:-1])/2*np.diff(l))]; R=k[-1]   # Reihen je Masche im Umfang
    def f(u,v):
        g=cs(np.interp(np.clip(v,0,1)*R,k,l)); a=2*np.pi*u; sg=-1 if flip else 1; return np.stack([sg*g[...,1]*np.sin(a),-g[...,2]*np.cos(a)+g[...,3],g[...,0]],-1)
    return f,R
def garn(name,col,nu,dark='#7d0d16',tw=6.5,bump=.6):
    m=mat(name,col,rough=.80,sheen=.35); nt,b=nodes(m); b.inputs['Sheen Tint'].default_value=srgb(col); b.inputs['Sheen Roughness'].default_value=.4; N=nt.nodes.new; Lk=nt.links.new
    uv=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); Lk(uv.outputs['UV'],sx.inputs[0])
    a=N('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; Lk(sx.outputs[0],a.inputs[0]); a.inputs[1].default_value=nu*tw; c=N('ShaderNodeMath'); c.operation='MULTIPLY'; c.inputs[1].default_value=3; Lk(sx.outputs[1],c.inputs[0]); Lk(c.outputs[0],a.inputs[2])
    f=N('ShaderNodeMath'); f.operation='PINGPONG'; f.inputs[1].default_value=.5; Lk(a.outputs[0],f.inputs[0])   # 0..0.5
    r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs['From Max'].default_value=.3; Lk(f.outputs[0],r.inputs['Value'])
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=45; n.inputs['Detail'].default_value=5; Lk(uv.outputs['Object'],n.inputs['Vector'])
    h=N('ShaderNodeMath'); h.operation='MULTIPLY_ADD'; h.inputs[1].default_value=.35; Lk(n.outputs[0],h.inputs[0]); Lk(r.outputs[0],h.inputs[2])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; Lk(h.outputs[0],bp.inputs['Height']); Lk(bp.outputs[0],b.inputs['Normal'])
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; Lk(r.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=srgb(dark); mx.inputs[7].default_value=srgb(col); Lk(mx.outputs[2],b.inputs['Base Color'])
    return m
def strick(name,prof,nu,m,flip=False,r=.185,asp=.80,**kw):
    f,R=rev(prof,flip); n=int(round(R*nu/asp)); NV[0]=n; o=knit(name,f,nu,range(1,n-1),m,r=r,**kw); print(name,nu,'x',n); return o,f
def kopf(name,m,nm='f_0.0001'):
    d=np.load(f'fig_{nm}.npz'); V=d['V'].copy(); V[:,0]=(V[:,0]); return mesh(name,V,d['F'],m)
