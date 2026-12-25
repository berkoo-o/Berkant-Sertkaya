import sys, math, bpy, numpy as np
sys.path.insert(0,'/tmp/claude-0/s/292135342584/scratchpad/kz/')
from kzlib import *
import kzlib as K
TAU=2*math.pi; KEEP=[]
def start(px=300,spp=16):
    s=reset(px,px,spp); s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='Khronos PBR Neutral'; s.view_settings.look='None'
    s.cycles.max_bounces=8; s.cycles.glossy_bounces=6; s.cycles.sample_clamp_indirect=8; s.cycles.adaptive_threshold=.012
    return s
def env(cards,base=(.02,.004,.006),horizon=None,strength=1.):
    """Studio als Umgebungsbild: weiche Lichtflaechen (Richtung, halbe Breite, halbe Hoehe, Drehung, Weichheit, Farbe, Staerke)"""
    H,W=512,1024; v=(np.arange(H)+.5)/H; u=(np.arange(W)+.5)/W
    th=(.5-v)*math.pi; ph=(.5-u)*TAU; th,ph=np.meshgrid(th,ph,indexing='ij')
    d=np.stack([np.cos(th)*np.cos(ph),np.cos(th)*np.sin(ph),np.sin(th)],-1)
    im=np.zeros((H,W,3))+np.array(base)
    if horizon is not None: im+=np.array(horizon)*(np.exp(-(th/.35)**2))[...,None]
    for c,a,b,rot,soft,col,pw in cards:
        c=np.array(c,float); c/=np.linalg.norm(c); up=np.array([0,1.,0]) if abs(c[1])<.9 else np.array([0,0,1.])
        x=np.cross(up,c); x/=np.linalg.norm(x); y=np.cross(c,x); r=math.radians(rot); x,y=x*math.cos(r)+y*math.sin(r),y*math.cos(r)-x*math.sin(r)
        k=d@c; X=(d@x)/np.maximum(k,1e-4); Y=(d@y)/np.maximum(k,1e-4)
        sm=lambda q,h: np.clip((h+soft-np.abs(q))/(2*soft),0,1)
        m=sm(X,a)*sm(Y,b); m=m*m*(3-2*m)*(k>0); m*= .75+.25*np.clip(Y/b,-1,1)
        im+=m[...,None]*np.array(col)*pw
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree
    bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); bg.inputs[1].default_value=strength
    a=np.concatenate([im,np.ones((H,W,1))],2)
    I=bpy.data.images.new('env',W,H,float_buffer=True); I.colorspace_settings.name='Linear Rec.709'; I.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); I.pack()
    e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=I; nt.links.new(e.outputs[0],bg.inputs[0])
    return bg
def metal(name,col='#d9d4cf',rough=.12,bump=None,dist=.004,aniso=0):
    m=bpy.data.materials.new(name); nt,b=nodes(m); b.inputs['Metallic'].default_value=1; b.inputs['Base Color'].default_value=srgb(col); b.inputs['Roughness'].default_value=rough
    if bump is not None: addbump(nt,b,bump,dist,name)
    return m
def addbump(nt,b,arr,dist,name):
    key='h%d'%id(arr); im=bpy.data.images.get(key)   # gleiche Gravur nur einmal im Speicher
    if im is None:
        KEEP.append(arr); im=bpy.data.images.new(key,arr.shape[1],arr.shape[0],float_buffer=True); im.colorspace_settings.name='Non-Color'
        a=np.repeat(arr[:,:,None],4,2).astype(np.float32); a[...,3]=1; im.pixels.foreach_set(a[::-1].ravel()); im.update()
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; t.interpolation='Cubic'; t.extension='EXTEND'
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=dist
    nt.links.new(t.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
def enamel(name,col='#E01E2B',bump=None,dist=.006,rough=.22,metallic=.85,coat=1.):
    """durchscheinende Emaille: gravierter Metallgrund in Farbe, darueber glatter Glasfluss"""
    m=bpy.data.materials.new(name); nt,b=nodes(m); b.inputs['Metallic'].default_value=metallic; b.inputs['Base Color'].default_value=srgb(col); b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.02; b.inputs['Coat IOR'].default_value=1.5
    if bump is not None: addbump(nt,b,bump,dist,name)
    return m
def mesh(name,V,F,mi,mats,uv=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F])
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(mi,np.int32)); me.polygons.foreach_set('use_smooth',[len(f)<=4 and smooth for f in F])
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); li=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.asarray(uv,np.float32)[li].ravel())
    me.update(); return link(bpy.data.objects.new(name,me))
def rings(name,R,bands,mats,uv=None,closed=True,cap=None,capb=None):
    """R: Liste von Ringen (N x 3); bands[i]: Material zwischen Ring i und i+1"""
    n=len(R[0]); V=np.concatenate(R); F=[];M=[]
    for i,b in enumerate(bands):
        for j in range(n if closed else n-1):
            k=(j+1)%n; F.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j)); M.append(b)
    if cap is not None: F.append(tuple(range((len(R)-1)*n,len(R)*n))); M.append(cap)
    if capb is not None: F.append(tuple(range(n))[::-1]); M.append(capb)
    return mesh(name,V,F,M,mats,uv)
def lathe(name,prof,mats,N=256,uvs=1.,cap=None):
    """prof: [(r,z,Material bis zum naechsten)]"""
    a=np.arange(N)/N*TAU; R=[np.stack([r*np.cos(a),r*np.sin(a),np.full(N,z)],1) for r,z,_ in prof]
    V=np.concatenate(R); return rings(name,R,[p[2] for p in prof[:-1]],mats,V[:,:2]/uvs/2+.5,cap=cap)
def arc(cx,cz,r,a0,a1,n,m):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n)),m) for i in range(n+1)]
def offset(P,d):
    t=np.roll(P,-1,0)-np.roll(P,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; nrm=np.stack([t[:,1],-t[:,0]],1); return P+nrm*d
def plate(name,P,prof,mats,cap,uvs=1.,capb=None):
    """Umriss P (gegen Uhrzeigersinn), prof: [(Versatz,z,Material)]"""
    R=[np.column_stack([offset(P,o),np.full(len(P),z)]) for o,z,_ in prof]; V=np.concatenate(R)
    return rings(name,R,[p[2] for p in prof[:-1]],mats,V[:,:2]/uvs/2+.5,cap=cap,capb=capb)
def polyr(phi,n,k,p=2.):
    """weiches n-Eck: Radius ueber Winkel; k = Eckigkeit 0..1"""
    c=np.zeros_like(phi)
    for i in range(n): c+=np.maximum(np.cos(phi-TAU*i/n),0)**p if False else np.exp(p*(np.cos(phi-TAU*i/n)))
    r=1/(np.log(c)/p); r/=r.max(); return 1-(1-r)*k
def out(path):
    print(path,'%.1f s'%K.render(path),flush=True)
