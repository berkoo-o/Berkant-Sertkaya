# 3D-Fassung des Zeichens (Globus mit herausgeschnittenem Achtel). Aufruf:
#   blender --background --python modell.py -- <aus.png> <größe> <abtastungen> [json mit abweichenden Werten]
# Schreibt ein freigestelltes Bild mit Schatten; den Grund legt bau.py darunter. Maße stehen in masse.json und gelten auch für die flache Fassung.
import bpy,sys,math,json,os,numpy as np
from mathutils import Matrix,Vector
HIER=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index('--')+1:]; AUS,GR,AB=a[0],int(a[1]),int(a[2])
W=json.load(open(os.path.join(HIER,'masse.json'),encoding='utf8')); W.update(json.loads(a[3]) if len(a)>3 else {})
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(h): c=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
def mat(n,farbe,rauh,kante=0,korn=0,sheen=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=lin(farbe); b.inputs['Roughness'].default_value=rauh; b.inputs['Specular IOR Level'].default_value=.4; quelle=None
    if kante: e=N.new('ShaderNodeBevel'); e.samples=12; e.inputs['Radius'].default_value=kante; quelle=e.outputs[0]
    if korn:
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=170; t.inputs['Detail'].default_value=3; g=N.new('ShaderNodeTexCoord'); L.new(g.outputs['Object'],t.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=korn; u.inputs['Distance'].default_value=.002; L.new(t.outputs[0],u.inputs['Height'])
        if quelle: L.new(quelle,u.inputs['Normal'])
        quelle=u.outputs[0]
    if quelle: L.new(quelle,b.inputs['Normal'])
    return m
def k(la,lo,r=1): la,lo=math.radians(la),math.radians(lo); return Vector((r*math.cos(la)*math.sin(lo),-r*math.cos(la)*math.cos(lo),r*math.sin(la)))
WELT=bpy.data.objects.new('Welt',None); sc.collection.objects.link(WELT); Z=Vector((0,0,1))
def netz(name,V,F,m,scharf=30):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); me.validate(); me.materials.append(m); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.parent=WELT
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(scharf)); return o
HUELLE=mat('Huelle',W['farbe_huelle'],.62,0,.10); KERN=mat('Kern',W['farbe_schnitt'][1],.55,0,.06); WAND1,WAND2,BODEN=[mat(n,f,.55,0,.06) for n,f in zip(('Wand1','Wand2','Boden'),W['farbe_schnitt'])]; BUEGEL=mat('Buegel',W['farbe_buegel'],.5,.018,0)
LO,N,T_,G=W['schnitt_laenge'],W['laengen'],W['dicke'],W['fuge']; br=360/N; ri=1-T_
# --- Felder der Hülle: überall gleich breite Fugen, runde Ecken, gefaste Kante; am Schnitt bündig
def feld(name,la0,la1,lo0,lo1,frei):   # frei = (unten, oben, links, rechts): Fuge ja/nein
    h=G/2; r=W['ecke']; du=math.degrees(h)
    A=la0+(du if frei[0] else 0); B=la1-(du if frei[1] else 0); kl=lambda la,s,an:(math.degrees(math.asin(min(.99,h/max(.02,math.cos(math.radians(la)))))) if an else 0)*s
    # Umriss mit runden Ecken: abgerundetes Rechteck in lokalen Längen, danach auf die Kugel
    pol_o,pol_u=la1>89,la0<-89
    def ecke(la,lo,sla,slo,an):   # Viertelbogen, sla/slo = Richtung ins Feld
        P=[]; rr=r if an else W['fase']*1.5
        for w in np.linspace(0,math.pi/2,9):
            x,y=rr*(1-math.sin(w)),rr*(1-math.cos(w)); l=la+sla*math.degrees(y); P.append((l,lo,slo*x,l))
        return P
    def rand(lo_basis,la,seite,x): an=frei[2] if seite>0 else frei[3]; return lo_basis+kl(la,seite,an)+math.degrees(x/max(.02,math.cos(math.radians(la))))
    U=[]
    li=lambda la,x=0:rand(lo0,la,1,x); re=lambda la,x=0:rand(lo1,la,-1,-x)
    if pol_o or pol_u:   # Feld bis zum Pol: Spitze stumpf
        sp=(89.0 if pol_o else -89.0); fern=A if pol_o else B; s=1 if pol_o else -1; grenz=lambda la:math.cos(math.radians(la))>h*2.6 or not(frei[2] or frei[3])
        las=[l for l in np.linspace(fern+s*math.degrees(r),sp,60) if li(l)<re(l)-.5]
        e1=[(q[0],li(q[0],q[2])) for q in ecke(fern,0,s,1,frei[2] and (frei[0] if pol_o else frei[1]))]; e2=[(q[0],re(q[0],q[2])) for q in ecke(fern,0,s,1,frei[3] and (frei[0] if pol_o else frei[1]))]
        U=[(l,li(l)) for l in las[::-1]]+e1[::-1]+[(fern,x) for x in np.linspace(e1[0][1] if 0 else li(fern,r),re(fern,r),40)[1:-1]]+e2+[(l,re(l)) for l in las]
        # Reihenfolge je Ecke richtig herum: vom Rand (x=0) zur Grundlinie
        U=[(l,li(l)) for l in las[::-1]]+sorted(e1,key=lambda q:-s*q[0])+[(fern,x) for x in np.linspace(li(fern,r),re(fern,r),40)[1:-1]]+sorted(e2,key=lambda q:s*q[0])+[(l,re(l)) for l in las]
        if not pol_o: U=U[::-1]
    else:
        q=lambda la,s,f,an:[(p[0],f(p[0],p[2])) for p in ecke(la,0,s,1,an)]
        U=sorted(q(A,1,li,frei[0] and frei[2]),key=lambda p:-p[0])+[(A,x) for x in np.linspace(li(A,r),re(A,r),40)[1:-1]]+sorted(q(A,1,re,frei[0] and frei[3]),key=lambda p:p[0])+[(l,re(l)) for l in np.linspace(A+math.degrees(r),B-math.degrees(r),40)[1:-1]]+sorted(q(B,-1,re,frei[1] and frei[3]),key=lambda p:p[0])+[(B,x) for x in np.linspace(re(B,r),li(B,r),40)[1:-1]]+sorted(q(B,-1,li,frei[1] and frei[2]),key=lambda p:-p[0])+[(l,li(l)) for l in np.linspace(B-math.degrees(r),A+math.degrees(r),40)[1:-1]]
    P=[]; 
    for l,o_ in U:
        p=k(l,o_)
        if not P or (p-P[-1]).length>1e-4: P.append(p)
    if (P[0]-P[-1]).length<1e-4: P.pop()
    n=len(P); C=sum(P,Vector())/n; C.normalize(); f=W['fase']; inn=[]
    for i in range(n): t=(P[(i+1)%n]-P[i-1]).normalized(); q=P[i].cross(t); q=q if q.dot(C-P[i])>0 else -q; inn.append(q.normalized())
    ringe=[[p*ri for p in P]]+[[(p+q*f*(1-math.cos(w))).normalized()*(1-f+f*math.sin(w)) for p,q in zip(P,inn)] for w in np.linspace(0,math.pi/2,5)]; basis=[(p+q*f).normalized() for p,q in zip(P,inn)]
    m=26; ringe+=[[(p*(1-t)+C*t).normalized() for p in basis] for t in [j/m for j in range(1,m)]]; V=[v for R in ringe for v in R]+[C]; F=[]
    for j in range(len(ringe)-1): F+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    e=(len(ringe)-1)*n; F+=[(e+i,e+(i+1)%n,len(V)-1) for i in range(n)]; o=netz(name,V,F,HUELLE,180)
    NN=[-q for q in inn]+[(-q*math.cos(w)+p*math.sin(w)).normalized() for w in np.linspace(0,math.pi/2,5) for p,q in zip(P,inn)]; NN+=[v.normalized() for v in V[len(NN):]]   # genaue Richtungen statt gemittelter: keine Falten auf den Feldern
    aussen=sum(q.dot(v) for q,v in zip([f_.normal for f_ in o.data.polygons][-n:],[C]*n)); o.data.flip_normals() if aussen<0 else None; o.data.normals_split_custom_set_from_vertices(NN)
B_=[-90]+W['breiten']+[90]; J=list(zip(B_[:-1],B_[1:])); nS=round(90/br); iq=B_.index(0); nJ=len(J)
for i,(u,o) in enumerate(J):
    for j in range(N):
        if i>=iq and j<nS: continue
        s=nS if abs(u+o)>90 and max(abs(u),abs(o))==90 else 1   # Ringe um die Pole: Felder so breit wie der Schnitt, sonst enden dort lauter Splitter
        if j%s: continue
        feld(f'Feld{i}_{j}',u,o,LO+j*br,LO+(j+s)*br,(i>0,i<nJ-1 and not(i==iq-1 and j<nS),not(i>=iq and j==nS),not(i>=iq and j+s==N)))
# --- Kern mit ebenen Schnittflächen
def kern():
    n=90; q=lambda lo:[k(t,lo,ri) for t in np.linspace(0,90,n)]; O=Vector((0,0,0))
    netz('Boden',[O]+[k(0,t,ri) for t in np.linspace(LO,LO+90,n)],[tuple(range(n+1))],BODEN); netz('Wand1',[O]+q(LO),[tuple(range(n+1))],WAND1); netz('Wand2',[O]+q(LO+90),[tuple(range(n+1))[::-1]],WAND2)
    for nm,la0,la1,l0,l1 in (('u',-90,0,LO,LO+360),('o',0,90,LO+90,LO+360)):
        A=np.linspace(la0,la1,60); B=np.linspace(l0,l1,240); V=[k(x,y,ri) for x in A for y in B]; netz('Kern_'+nm,V,[(i*240+j,i*240+j+1,i*240+j+241,i*240+j+240) for i in range(59) for j in range(239)],KERN)
kern()
if W['farbe_fuge']:   # Fugengrund in eigener Farbe
    FU=mat('Fuge',W['farbe_fuge'],.7); [o.data.materials.__setitem__(0,FU) for o in list(bpy.data.objects) if o.name.startswith('Kern_')]
# --- Bügel mit runden Enden und zwei Achsstiften
B0,B1,BT,ue=W['buegel_innen'],W['buegel_aussen'],W['buegel_tiefe'],W['buegel_ueber']; rm=(B0+B1)/2; H=(B1-B0)/2; ro=H*W['buegel_rund']; ex,nz=k(0,-90),k(0,0); T=[]; e0=math.radians(90+ue)
s_=np.concatenate([ro*(1-np.cos(np.linspace(0,math.pi/2,14))),[]]); T=np.concatenate([-e0+s_/rm,np.linspace(-e0+ro/rm,e0-ro/rm,200)[1:-1],(e0-s_/rm)[::-1]]); V=[];F=[]
for t in T:
    s=(e0-abs(t))*rm; h=H-ro+math.sqrt(max(0,ro*ro-max(0,ro-s)**2)); d=ex*math.cos(t)+Z*math.sin(t)/math.cos(math.radians(W['neigung']))   # Achse gestreckt: im Bild wird der Bügel genau gleichmittig zur Kugel
    for r,z in ((rm-h,-1),(rm+h,-1),(rm+h,1),(rm-h,1)): V.append(d*r+nz*(z*BT/2))
n=len(T); F=[(4*i+q,4*i+(q+1)%4,4*i+4+(q+1)%4,4*i+4+q) for i in range(n-1) for q in range(4)]+[(3,2,1,0),(4*n-4,4*n-3,4*n-2,4*n-1)]; netz('Buegel',V,F,BUEGEL,28)
PB=B0/math.cos(math.radians(W['neigung']))+.02
for z in (-1,1): bpy.ops.mesh.primitive_cylinder_add(radius=W['stift'],depth=PB-.93,location=(0,0,z*(PB+.93)/2),vertices=64); o=bpy.context.object; o.parent=WELT; o.data.materials.append(BUEGEL); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=.6)
WELT.matrix_world=Matrix.Rotation(math.radians(W['achse']),4,'Y')@Matrix.Rotation(math.radians(W['neigung']),4,'X')
# --- Kamera (Parallelprojektion), Licht, Schattenwand
cx,cy,sk=W['bild_x'],W['bild_y'],W['bild_r']; cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=1/sk; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); co.location=((.5-cx)/sk,-10,-(.5-cy)/sk); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
def licht(n,pos,gr,st,f=(1,1,1),ziel=(0,0,0)):
    l=bpy.data.lights.new(n,'AREA'); l.shape='DISK'; l.size=gr; l.energy=st; l.color=f; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=pos; o.rotation_euler=(Vector(ziel)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
for L in W['licht']: licht(*L)
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,W['wand'],0),rotation=(math.pi/2,0,0)); bpy.context.object.is_shadow_catcher=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.985,.965,1); w.node_tree.nodes['Background'].inputs[1].default_value=W['umgebung']
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences
for art in ('OPTIX','CUDA'):
    try: p.compute_device_type=art; p.get_devices()
    except Exception: continue
    if any(d.type==art for d in p.devices): break
for d in p.devices: d.use=d.type==p.compute_device_type
sc.cycles.device='GPU'; sc.cycles.samples=AB; sc.cycles.use_denoising=True; sc.cycles.max_bounces=8; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=GR; sc.render.filepath=AUS; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'
bpy.ops.render.render(write_still=True); print('GERENDERT',p.compute_device_type)
