from b import *
from p import pack
E_=lambda a,b,x: s5(a,b,x)
GLUT=[(0,'#ffc21e'),(.2,'#ff8a12'),(.40,'#ff3a14'),(.60,'#fa0f2c'),(.80,'#e8085c'),(1,'#b01496')]
def shell(open_,crown,yaw,mat_,q):
    """Glasschale mit mandelfoermigem Fenster: Aussen- und Innenwand mit gleichen Breitengraden, Schnittkanten geschlossen"""
    R=1.; t=.075; hz=.95; a_=math.radians; lo,hi=a_(-66),a_(54); out=[];inn=[]
    lat=[-math.pi/2+(math.pi/2+a_(66))*i/56 for i in range(57)]
    for a in lat:
        h=(a-(lo+hi)/2)/((hi-lo)/2); g=max(0,1-abs(h)**2.3)**(1/2.1) if abs(h)<1 else 0
        out.append((max(2e-3,R*math.cos(a)),R*hz*math.sin(a),0,g)); inn.append((max(1e-3,(R-t)*math.cos(a)),(R-t)*hz*math.sin(a),0,g))
    cr=[(.335,.955,0,0),(.315,1.02,0,0),(.33,1.09,.1,0),(.385,1.20,.5,0),(.47,1.335,1,0),(.435,1.35,1,0),(.34,1.225,.5,0),(.275,1.10,.1,0),(.255,1.01,0,0),(.28,.90,0,0)]
    prof=out+cr+inn[::-1]; K=len(prof); n0=len(out); c0=a_(-90+yaw); N=240; v=[];f=[];cut=[]
    for i in range(N+1):
        for r,z,k,g in prof:
            gg=a_(open_)*g; a=c0+gg+(2*math.pi-2*gg)*i/N; x=((a-c0)*crown/(2*math.pi)+q.get('cph',0.))%1; w=abs(2*x-1) # Zacken als Dreieckswelle
            v.append((r*math.cos(a),r*math.sin(a),z-k*.34*(1-w)**1.15))
    for i in range(N):
        for p in range(K): f.append((i*K+p,(i+1)*K+p,(i+1)*K+(p+1)%K,i*K+(p+1)%K))
    nf=len(f)
    if open_>0:
        for i in (0,N):
            for p in range(n0-1):
                if prof[p][3]>0 or prof[p+1][3]>0:
                    q1=(i*K+p,i*K+p+1,i*K+K-1-(p+1),i*K+K-1-p); f.append(q1 if i==0 else q1[::-1])
    me=bpy.data.meshes.new('schale'); me.from_pydata(v,[],f); me.materials.append(mat_); me.materials.append(q['kante']); me.update()
    for p in me.polygons: p.use_smooth=True; p.material_index=1 if p.index>=nf else 0
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    print('offene Kanten',sum(1 for e in bm.edges if not e.is_manifold)); bm.to_mesh(me); bm.free()
    o=link(bpy.data.objects.new('schale',me)); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); A,B=srgb('#ff1a3c'),srgb('#ff3a9a')
    for i,p in enumerate(me.vertices):
        k=cl((p.co.z-.35)/.9); at.data[i].color=tuple(A[j]+(B[j]-A[j])*k for j in range(4))
    me.set_sharp_from_angle(angle=a_(38)); return o
P0=dict(r=.152,n=116,open=62,yaw=0,el=15,dist=4.95,cz=.135,cx=0,spin=0,grow=9.,gx=(-.05,-1,.30),shine=.75,op=.08,key=260,rim=170,low=110,sh=.10)
def scene2(px,spp,**kw):
    q={**P0,**kw}; s=setup(px,spp,7); s.cycles.adaptive_threshold=.03
    bg('#560c40','#0e0218',env='#1c0514',es=.6,trans='#54083a',ts=.6)
    q['kante']=panemat('kante',.55,emit=.16)
    shell(q['open'],6,q['yaw'],panemat('schale',q['sh'],emit=.05),q)
    r=q['r']; X=pack(q['n'],.915-r*1.1,r*1.02,it=1500); X=X*np.array([1,1,.95])
    gd=np.array(q['gx']); gd=gd/np.linalg.norm(gd); gi=int(np.argmax(X@gd)); w_=math.atan2(X[gi][1],X[gi][0])+math.pi/2; X=X@np.array([[math.cos(w_),-math.sin(w_),0],[math.sin(w_),math.cos(w_),0],[0,0,1]]); G=X[gi]
    km=panemat('kern',q['op']); hm=panemat('herz',.6,emit=q['shine'])
    for i,x in enumerate(X):
        if np.linalg.norm(x/np.array([1,1,.95]))<.42 or x[1]>.2: continue   # innen und hinten unsichtbar
        d=np.linalg.norm(x-G); sc=1. if i==gi else cl(q['grow']-d*1.0); sc=sc*sc*(3-2*sc)
        if sc<.02: continue
        c=min(1,d/.98)
        for R_,mm,sub in ((r*.955,km,2),(r*.56,hm,2)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=R_*sc); o=bpy.context.object; me=o.data; rr=R_*sc
            for w in me.vertices: w.co.z*=1.05; h=1-.18*max(0,w.co.z/rr); w.co.x*=h; w.co.y*=h
            me.materials.append(emi('gold','#ffdc78',4.5) if i==gi and mm is hm else mm); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
            col=ramp(max(0,c-(.10 if mm is hm else 0)),GLUT)
            if mm is km: col=tuple(v*.55+.45*v**.5 for v in col[:3])+(1,)
            qq=Vector(-x).to_track_quat('Z','Y'); LD=Vector((-.45,-.45,.77))
            for j,w in enumerate(me.vertices):
                h=.5+.5*(qq@w.co.normalized()).dot(LD); f_=(.22+1.2*h**1.8) if mm is hm else 1.
                at.data[j].color=tuple(min(1.5,(u**1.25 if mm is hm else u)*f_) for u in col[:3])+(1,)
            o.location=x; o.rotation_mode='QUATERNION'; o.rotation_quaternion=qq
    l=bpy.data.lights.new('p','POINT'); l.energy=5; l.color=(1,.7,.35); l.shadow_soft_size=.05; z=link(bpy.data.objects.new('p',l)); z.location=Vector(G*1.0)+Vector((0,-.28,.05)); z.visible_camera=False;z.visible_glossy=False;z.visible_transmission=False
    for a in (area('l1',(-4.6,-3.2,4.6),(0,0,0),2.2,q['key'],(1,.92,.88)),area('l2',(4,.3,1),(0,0,0),1.4,q['rim'],(1,.25,.6)),area('l4',(-4,1.5,.6),(0,0,0),1.4,q['rim'],(1,.25,.6)),area('l3',(0,3,-3),(0,0,0),3,q['low'],(1,.2,.45))): a.visible_camera=False; a.visible_transmission=False
    card((3.6,-2.6,2.2),(0,0,.2),.35,2.6,'#ffd8e4',5,trans=False); card((-3.9,-2.2,.2),(0,0,.1),.25,2.2,'#ffb0d0',4,trans=False)
    z.name='punkt'; bpy.data.objects['l3'].visible_glossy=False
    for a in ('l1','l2','l4'): bpy.data.objects[a].data.shape='DISK'
    bpy.context.view_layer.update()
    if q['spin']:
        R=Matrix.Rotation(math.radians(q['spin']),4,'Z')
        for o in bpy.context.scene.objects:
            if (o.type=='MESH' and not o.name.startswith('card')) or o.name=='punkt': o.matrix_world=R@o.matrix_world
    e=math.radians(q['el']); c=camera(60); t=Vector((q['cx'],0,q['cz'])); look(c,t+Vector((0,-math.cos(e),math.sin(e)))*q['dist'],t)
def zeit(t):
    return dict(spin=-75*(1-s5(-.35,2.15,t))/(1-s5(-.35,2.15,0)),open=62*s5(.02,1.65,t),grow=.02+2.75*(.35*ss(.35,2.25,t)+.65*s5(.45,2.25,t)),dist=4.95+.35*(1-s5(0,2.1,t)))
if __name__=='__main__':
    if sys.argv[1]=='final':
        n,sp=int(sys.argv[2]),int(sys.argv[3]); scene2(n,sp,**zeit(3)); print(render(f'{W}F1_{n}.png'),flush=True)
    elif sys.argv[1]=='film':
        for k in [int(x) for x in sys.argv[2:]] or range(30):
            if os.path.exists(f'{W}film/{k:03d}.png'): continue
            scene2(480,8,**zeit(k*.08)); bpy.context.scene.cycles.adaptive_threshold=.08; print(k,render(f'{W}film/{k:03d}.png'),flush=True)
    else:
        for a in sys.argv[1:]:
            scene2(300,16,**zeit(float(a))); print(a,render(f'{W}t{a}.png'),flush=True)
