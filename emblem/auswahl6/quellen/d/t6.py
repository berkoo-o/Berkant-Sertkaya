from fig import *
import bmesh
out,px,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); var=sys.argv[4]; bg=sys.argv[5:7] or ['#cbbcff','#8f6cff']
s=setup(px,spp); world(color='#ece6ff',strength=.30); backdrop(*bg)
W=porz('w','#f5ece0',rough=.42,coat=.3,sss=0)
def ring():
    """Schnittflaeche: rote Schichten, die der Kopfform folgen (Abstand zum Rand als Farbattribut)"""
    m=mat('schnitt','#e01e2b',rough=.3,coat=.6); nt,b=nodes(m); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='rand'
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
    I,Rr='#fff1e4','#e8202c'; st=[(0,I),(.05,Rr),(.185,I),(.20,Rr),(.325,I),(.34,Rr),(.465,I),(.48,Rr),(.605,I),(.62,Rr)]
    e[0].color=srgb(st[0][1]); e[1].position=st[1][0]; e[1].color=srgb(st[1][1])
    for p,c in st[2:]: q=e.new(p); q.color=srgb(c)
    nt.links.new(a.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); return m
S=ring()
d=np.load('fig_f_0.0015.npz'); V0=d['V']; F0=d['F']
def scheibe(name,planes):
    """Kopf zwischen zwei Ebenen [(punkt,normale,behalte +1/-1)], Schnittflaechen als feines Netz mit Randabstand"""
    me=bpy.data.meshes.new(name); me.from_pydata(V0.tolist(),[],F0.tolist()); bm=bmesh.new(); bm.from_mesh(me); caps=[]
    for p,n,k in planes:
        g=bm.verts[:]+bm.edges[:]+bm.faces[:]; r=bmesh.ops.bisect_plane(bm,geom=g,dist=1e-5,plane_co=p,plane_no=n,clear_inner=k>0,clear_outer=k<0)
        ed=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]; caps.append((ed,p,n,k))
        # Randschleife ordnen
        nb={}
        for e in ed:
            a,b=e.verts; nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
        loops=[]; seen=set()
        for v in nb:
            if v in seen: continue
            L=[v]; seen.add(v); c=v
            while True:
                nx=[q for q in nb[c] if q not in seen]
                if not nx: break
                c=nx[0]; seen.add(c); L.append(c)
            loops.append(L)
        for L in loops: caps[-1]=(ed,p,n,k); KAP.append((name,np.array([v.co for v in L]),np.array(n)*(-k)))
    bm.to_mesh(me); bm.free(); me.materials.append(W)
    for q in me.polygons: q.use_smooth=True
    return link(bpy.data.objects.new(name,me))
def kappe(name,L,n):
    """Deckel ueber einer Randschleife: Ringe zum Schwerpunkt, Attribut = Abstand zum Rand"""
    from scipy.spatial import cKDTree
    k=300; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[L,L[:1]],axis=0),axis=1))]; t=np.linspace(0,l[-1],k,endpoint=False); B=np.stack([np.interp(t,l,np.r_[L[:,i],L[:1,i]]) for i in range(3)],1); B[:]=B
    c=B.mean(0); s=np.linspace(1,0.002,50); P=c+(B-c)[None]*s[:,None,None]; D=cKDTree(B).query(P.reshape(-1,3))[0]; D[:k]=0
    a=B[1]-B[0]; nn=np.cross(B[0]-c,B[1]-c); o=grid(name,P,S)
    if nn@n<0: o.data.flip_normals()
    at=o.data.attributes.new('rand','FLOAT','POINT'); at.data.foreach_set('value',D.astype(np.float32)); return o
KAP=[]
ZZ={'a':[-.74,-.34,.46,.78],'b':[-.60,-.02,.50],'c':[-.62,-.22,.18,.58]}[var]
# Schnittebenen, zur Kamera geneigt
n=Vector((-.10,-.34,1)).normalized()
z=ZZ
obs=[]
for i in range(len(z)+1):
    pl=[]; KAP=[]
    if i>0: pl.append((Vector((0,0,z[i-1])),n,1))
    if i<len(z): pl.append((Vector((0,0,z[i])),n,-1))
    o=scheibe(f't{i}',pl); grp=[o]+[kappe(f'k{i}{j}',L,nn) for j,(_,L,nn) in enumerate(KAP)]
    em=link(bpy.data.objects.new(f'e{i}',None))
    for g in grp: g.parent=em
    g,sl,ro={'a':(.20,(0,.07,-.07,.08,-.04),(0,8,-6,10,-8)),'b':(.24,(0,.10,-.10,.08),(0,14,-10,12)),'c':(.20,(0,.05,.10,.15,.20),(0,10,20,30,40))}[var]
    em.location=n*g*i+Vector((sl[i],0,0)); em.rotation_euler=(0,0,math.radians(ro[i]-20))
    obs.append(em)
cam=camera(85); look(cam,(2.8,-10.0,2.4),(.02,0,.12))
area('key',(-5.6,-3.6,4.2),(0,0,0),2.0,560,(1,.96,.9)); area('rim',(4,3.4,2.5),(0,0,0),2,420,(1,.9,.95)); area('fill',(4,-5,0),(0,0,0),4,45,(.9,.85,1))
print(render(out))
print('FERTIG')
