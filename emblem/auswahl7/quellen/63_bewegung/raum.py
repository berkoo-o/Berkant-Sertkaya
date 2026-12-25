# raum.py <ordner> <breite> <spp> <bild|von-bis[:schritt]> ...   Wendeltreppe waechst hoch, von oben gesehen wird sie zum Logo 63
import sys, os, json, math, time
sys.path.insert(0,'/tmp/claude-0/s/292135342584/scratchpad/kz'); import bpy, numpy as np, kzlib as K
from mathutils import Vector
aus,B,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs(aus,exist_ok=True); FPS=50
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'teile.json'))); cx,cy=500.,513.
s=K.reset(B,B,spp,FPS); s.cycles.adaptive_threshold=float(os.environ.get('AT','.03')); s.cycles.max_bounces=3; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=0; s.cycles.adaptive_min_samples=int(os.environ.get('AM','4')); s.view_settings.view_transform='Standard'; s.view_settings.look='None'
def m2(p): return [((x-cx)/100,-(y-cy)/100) for x,y in p]      # 100 Einheiten = 1 m, y nach oben
def prisma(name,p,mt,bev=.03):
    """Koerper von z=0 bis z=1 (Hoehe ueber die Skalierung), Kante oben leicht gebrochen"""
    P=m2(p); 
    # Punkte ausduennen, damit die Fase sauber bleibt
    Q=[P[0]]
    for q in P[1:]:
        if math.hypot(q[0]-Q[-1][0],q[1]-Q[-1][1])>.035: Q.append(q)
    if math.hypot(Q[0][0]-Q[-1][0],Q[0][1]-Q[-1][1])<.035: Q.pop()
    a=sum(Q[i][0]*Q[(i+1)%len(Q)][1]-Q[(i+1)%len(Q)][0]*Q[i][1] for i in range(len(Q)))
    if a<0: Q=Q[::-1]
    n=len(Q); me=bpy.data.meshes.new(name); me.from_pydata([(x,y,0) for x,y in Q]+[(x,y,1) for x,y in Q],[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]); me.materials.append(mt)
    return K.link(bpy.data.objects.new(name,me))
rot=K.mat('grund','#E01E2B',1.); cre=K.mat('creme','#F6EFE2',1.)
for m in (rot,cre): K.nodes(m)[1].inputs['Specular IOR Level'].default_value=0.   # rein matt: Farben bleiben genau die der flachen Grafik
LK=float(os.environ.get('LK','.9445'))
bo=K.box('boden',(80,80,1),(0,0,-.5),rot)
lid=prisma('lid',D['lid'],cre); pup=prisma('pup',D['pup'],cre); ST=[prisma(f's{i}',o['p'],cre) for i,o in enumerate(D['S'])]
c=lambda x:min(1,max(0,x)); weich=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(c(x)); mix=lambda a,b,p:a+(b-a)*p
def feder(x,o=1.1): x=c(x)-1; return 1+(o+1)*x*x*x+o*x*x
# Licht: grosse weiche Flaeche als Sonne von links oben, dazu heller Himmel
su=bpy.data.lights.new('sonne','SUN'); su.energy=2.55*LK; su.angle=math.radians(9); so=K.link(bpy.data.objects.new('sonne',su))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.40*LK
kd=bpy.data.cameras.new('k'); kd.type='ORTHO'; kd.clip_end=200; ka=K.link(bpy.data.objects.new('k',kd)); s.camera=ka
def stell(f):
    t=f/FPS
    fl=mix(1,.02,weich((t-2.12)/1.02))   # am Ende sinkt alles auf Papierhoehe, von oben sieht man nur die Schatten verschwinden
    # Stufen wachsen nacheinander aus dem Boden, jede hoeher als die vorige
    for i,o in enumerate(ST):
        a=.10+i*.12; p=feder((t-a)/.62,1.0)*fl; h=.38+i*.34; o.scale.z=max(.03,h*p); o.location.z=-.02; o.hide_render=t<=a
    p=feder((t-0)/.55,1.2)*fl; pup.scale.z=max(.03,.30*p); pup.location.z=-.02; pup.hide_render=t<=0; g=max(.01,feder(t/.36,1.3)) if t<.36 else 1; pm=((D['c'][0]-cx)/100,-(490-cy)/100); pup.scale.x=pup.scale.y=g; pup.location.x=pm[0]*(1-g); pup.location.y=pm[1]*(1-g)
    # Lid schwebt von oben herein und legt sich als Dach ueber die Kante
    q=weich((t-.95)/1.3); lid.scale.z=mix(.03,.34,(fl-.02)/.98); lid.location.z=mix(9.,3.35,q)*(fl-.02)/.98; lid.location.y=mix(15,0,q); lid.hide_render=t<.95; 
    # Kamera: schraeg um die Treppe herum, dann senkrecht darueber
    k=weich((t-1.15)/1.55); el=math.radians(mix(34,90,k)); az=math.radians(mix(-128,-90,weich((t-.0)/2.7))); zi=Vector((mix(.35,0,k),mix(-1.35,0,k),mix(1.15,0,k)))
    r=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))); ka.location=zi+r*60
    ob=Vector((-math.sin(el)*math.cos(az),-math.sin(el)*math.sin(az),math.cos(el))); z=r; x=ob.cross(z).normalized(); y=z.cross(x)
    from mathutils import Matrix
    ka.rotation_euler=Matrix((x,y,z)).transposed().to_euler(); kd.ortho_scale=mix(8.6,1080/92,k)
    l=Vector((-.62,.42,1.05)).normalized(); so.rotation_euler=l.to_track_quat('Z','Y').to_euler()
if os.environ.get('DN')=='0': s.cycles.use_denoising=False
if os.environ.get('PF'): s.cycles.denoising_prefilter=os.environ['PF']
if os.environ.get('DQ'): s.cycles.denoising_quality=os.environ['DQ']
L=[]
for a in sys.argv[4:]:
    if '-' in a: v,_,st=a.partition(':'); u,o=map(int,v.split('-')); L+=range(u,o+1,int(st or 1))
    else: L.append(int(a))
for f in L:
    z=f'{aus}/{f:04d}.png'
    if os.path.exists(z): continue
    t0=time.time(); stell(f); s.render.filepath=z; bpy.ops.render.render(write_still=True); print('BILD',f,round(time.time()-t0,1),flush=True)
