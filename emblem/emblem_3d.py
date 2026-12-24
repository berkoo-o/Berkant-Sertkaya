# d3.py <wuerfel|verwandlung> <breite> <spp> <ausgabe.png>
import bpy, sys, math
from mathutils import Vector
art, W, SPP, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.render.threads_mode='FIXED'; S.render.threads=2
S.render.resolution_x=S.render.resolution_y=W; S.view_settings.view_transform='Standard'; S.view_settings.exposure=float(sys.argv[5]) if len(sys.argv)>5 else 0; S.render.filepath=OUT
def lin(h): return [((c/255)/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for c in (int(h[i:i+2],16) for i in (1,3,5))]+[1]
def mat(n,h,r=.38,coat=.25):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=r; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.2; return m
ROT,DK,BG=mat('rot','#D90F1B',.32,.5),mat('dunkel','#1A212D',.42,.3),mat('grund','#E9E5DE',.9,0)
def fase(o,w,seg=5):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(40); m.harden_normals=True
    for p in o.data.polygons: p.use_smooth=True
def koerper(n,umriss,z0,z1,m,f):
    umriss=[p for i,p in enumerate(umriss) if math.dist(p,umriss[i-1])>1e-4]
    N=len(umriss); v=[(x,y,z0) for x,y in umriss]+[(x,y,z1) for x,y in umriss]; q=[tuple(range(N))[::-1],tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],q); me.update(); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); me.materials.append(m); fase(o,f); return o
def kugel(p,r,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=r,location=p); o=bpy.context.object; o.data.materials.append(m)
    for q in o.data.polygons: q.use_smooth=True
    return o
bogen=lambda cx,cy,r,a,b,n=48:[(cx+r*math.cos(math.radians(a+(b-a)*i/n)),cy+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def flaeche(z=0): bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,z)); bpy.context.object.data.materials.append(BG)
def licht(p,ziel,gr,w,farbe=(1,1,1)):
    d=bpy.data.lights.new('l','AREA'); d.size=gr; d.energy=w; d.color=farbe; o=bpy.data.objects.new('l',d); o.location=p; o.rotation_euler=(Vector(ziel)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
def kamera(p,ziel,breite):
    c=bpy.data.cameras.new('k'); c.type='ORTHO'; c.ortho_scale=breite; o=bpy.data.objects.new('k',c); o.location=p; o.rotation_euler=(Vector(ziel)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o
if art=='verwandlung':
    s,g,h=2.0,.348,.62; a=g/2; koerper('q',[(-a-s,a),(-a,a),(-a,a+s),(-a-s,a+s)],0,h,DK,.07)
    koerper('v1',[(a,a)]+bogen(a,a,s,0,90),0,h,DK,.07); koerper('v2',[(-a,-a)]+bogen(-a,-a,s,180,270),0,h,DK,.07)
    kugel((a+s/2,-a-s/2,s/2),s/2,ROT); flaeche(); kamera((0,-7.2,15),(0,-.12,.3),7.0); licht((-6,6,9),(0,0,0),4,760); licht((7,-4,9),(0,0,0),7,160)
elif art=='wuerfel':
    A,T=2.4,1.49; c=A-T; U=[(0,0),(A,0),(A,c),(c,c),(c,A),(0,A)]
    # Wuerfel ohne vordere obere Ecke: Sockel und Winkel als ein Koerper
    import bmesh
    v=[(0,0,0),(A,0,0),(A,A,0),(0,A,0),(0,0,A),(A,0,A),(A,c,A),(c,c,A),(c,A,A),(0,A,A),(A,c,c),(A,A,c),(c,A,c),(c,c,c)]
    f=[(3,2,1,0),(4,5,6,7,8,9),(0,1,5,4),(3,0,4,9),(1,2,11,10,6,5),(2,3,9,8,12,11),(13,10,11,12),(7,6,10,13),(8,7,13,12)]
    me=bpy.data.meshes.new('w'); me.from_pydata([(x-A/2,y-A/2,z) for x,y,z in v],[],f); me.update(); o=bpy.data.objects.new('w',me); S.collection.objects.link(o); me.materials.append(DK); fase(o,.045)
    r=T*.52; m=c+r-A/2; kugel((m,m,c+r),r,ROT); flaeche()
    R=12; kamera((R,R,R*.816+A/2),(0,0,A/2),5.7); licht((-1,4,13),(0,0,2),4,900); licht((12,1,5),(0,0,1),5,430); licht((7,7,9),(0,0,1.5),6,130)
elif art=='kugel':
    R=1.75; k=kugel((0,0,R),R,DK); bpy.ops.mesh.primitive_cube_add(size=4,location=(2,2,R+2)); c=bpy.context.object; c.hide_render=True; IN=mat('innen','#D8D3CA',.6,.05); c.data.materials.append(IN); k.data.materials.append(IN)
    m=k.modifiers.new('x','BOOLEAN'); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'; m.material_mode='TRANSFER'
    m=k.modifiers.new('f','BEVEL'); m.width=.03; m.segments=4; m.limit_method='ANGLE'; m.angle_limit=math.radians(40)
    r=R*.35; kugel((r,r,R+r),r,ROT); flaeche(); D=12; kamera((D,D,D*.816+R),(0,0,R),4.9); licht((1,10,12),(0,0,R),4,1150); licht((11,1,7),(0,0,R),6,330); licht((7,7,13),(0,0,R),8,260)
elif art=='ecken':
    s,g,h=2.0,.216,.62; a=g/2; q=lambda x,y,tl,tr,br,bl:([(x,y+s)] if not tl else bogen(x+1,y+1,1,180,90))+([(x+s,y+s)] if not tr else bogen(x+1,y+1,1,90,0))+([(x+s,y)] if not br else bogen(x+1,y+1,1,0,-90))+([(x,y)] if not bl else bogen(x+1,y+1,1,270,180))
    for n,u in (('1',q(-a-s,a,1,0,0,0)),('2',q(a,a,1,1,0,0)),('3',q(-a-s,-a-s,1,0,1,1))): koerper(n,u[::-1],0,h,DK,.07)
    kugel((a+s/2,-a-s/2,s/2),s/2,ROT); flaeche(); kamera((0,-7.2,15),(0,-.12,.3),7.0); licht((-6,6,9),(0,0,0),4,760); licht((7,-4,9),(0,0,0),7,160)
if art=='stufe':
    F=100; X=lambda x:(x-256)/F; Y=lambda y:(344.54-y)/F; T=1.5
    U=[(91.05,344.54),(420.95,344.54),(420.95,294.85)]+[(420.95+198.73*math.cos(math.radians(w)),96.12+198.73*math.sin(math.radians(w))) for w in [90+90*i/60 for i in range(1,61)]]+[(178.49,96.12),(178.49,178.93),(134.77,178.93),(134.77,261.73),(91.05,261.73)]
    o=koerper('s',[(X(x),Y(y)) for x,y in U],-T/2,T/2,DK,.045); o.rotation_euler=(math.radians(90),0,0)
    r=.5962; kugel((X(361.33),0,Y(221.81)),r,ROT); flaeche(); kamera((5.2,-11,6.6),(.02,0,1.12),5.6); licht((-5,-7,10),(0,0,1),4,900); licht((8,-6,6),(0,0,1),6,300); licht((2,-9,9),(0,0,1),8,180)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.95,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42
bpy.ops.render.render(write_still=True)
