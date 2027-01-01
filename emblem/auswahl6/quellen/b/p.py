from g import *
W='/tmp/claude-0/s/292135342584/scratchpad/emblem/r/b/w/'
def revol(name,prof,m,a0,a1,n=96,closed=False):
    """Rotationskoerper aus geschlossenem Profil [(r,z)], Winkel a0..a1, mit Schnittflaechen"""
    v=[];f=[];k=len(prof)
    full=abs(a1-a0-2*math.pi)<1e-6; N=n if full else n+1
    for i in range(N):
        a=a0+(a1-a0)*i/n
        for r,z in prof: v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n):
        j=(i+1)%N
        for q in range(k): f.append((i*k+q,j*k+q,j*k+(q+1)%k,i*k+(q+1)%k))
    if not full: f.append(tuple(range(k))[::-1]); f.append(tuple((N-1)*k+q for q in range(k)))
    return mesh(name,v,f,m,smooth=False)
def pack(n,R,r,seed=3,it=260):
    """gleichmaessige Kugelpackung auf Schalen durch Abstossung"""
    g=np.random.default_rng(seed); X=g.normal(size=(n,3)); X*=(g.random((n,1))**(1/3))*R/np.linalg.norm(X,axis=1)[:,None]
    for _ in range(it):
        d=X[:,None]-X[None]; L=np.linalg.norm(d,axis=2)+1e-9; o=np.clip(2*r-L,0,None); np.fill_diagonal(o,0)
        X+=(d/L[:,:,None]*o[:,:,None]).sum(1)*.35; L=np.linalg.norm(X,axis=1); k=L>R; X[k]*=(R/L[k])[:,None]
    return X
def seedmesh(m,mc,r):
    """Kern als geschliffener Tropfen, innen ein leuchtender Kern"""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r); o=bpy.context.object
    for v in o.data.vertices: v.co.z*=1.18; k=1-.22*max(0,v.co.z/r); v.co.x*=k; v.co.y*=k
    o.data.materials.append(m); me=o.data; bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=r*.36); o=bpy.context.object; o.data.materials.append(mc); mc_=o.data; bpy.data.objects.remove(o)
    return me,mc_
def build(px,spp,light=False,n=230):
    s=setup(px,spp,18)
    if light: bg('#fff3ee','#f3cfc8',env='#ffd8d0',es=1.)
    else: bg('#5a0d20','#140209',env='#5a1020',es=.7,trans='#c02a40',ts=.8)
    sh=glass('schale','#ff2038',.9,ior=1.42)
    # Profil: dicke Glaswand, oben Krone
    R=1.;t=.09;pr=[]
    for i in range(41):
        a=-math.pi/2+ (math.pi/2+math.radians(66))*i/40; pr.append((max(1e-4,R*math.cos(a)),R*.95*math.sin(a)))
    pr+=[(.27,1.0),(.27,1.08),(.33,1.2),(.42,1.34),(.39,1.36),(.28,1.22),(.2,1.1),(.19,1.0)]
    for i in range(41):
        a=math.radians(70)-(math.pi/2+math.radians(70))*i/40; pr.append((max(1e-4,(R-t)*math.cos(a)),(R-t)*.95*math.sin(a)))
    g=math.radians(62); c0=math.radians(-90+14)
    revol('schale',pr,sh,c0+g,c0+2*math.pi-g,120)
    r=.128; X=pack(n,.90-r*1.15,r*1.04)
    A,B=seedmesh(glass('kern','#ff1838',2.2,ior=1.36),emi('glut','#ff5a30',5),r); A2,B2=seedmesh(glass('gold','#ffd070',1.2),emi('glut2','#ffe9b0',16),r)
    # der goldene Kern: der sichtbarste vorn
    vd=np.array([math.cos(c0),math.sin(c0),.12]); gi=int(np.argmax(X@vd-np.abs(X[:,2]-.12)*.3))
    rg=np.random.default_rng(1)
    for i,x in enumerate(X):
        q=Vector(-x).to_track_quat('Z','Y')
        for me in ((A2,B2) if i==gi else (A,B)):
            o=link(bpy.data.objects.new('k',me)); o.location=x*np.array([1,1,.95]); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q
    card((-3.5,-3,4),(0,0,0),2.2,2.2,'#ffffff',12,trans=False); card((4,-1,1),(0,0,0),1,5,'#ffc0b0',9,trans=False); card((-1,4,3),(0,0,0),5,2,'#ff6070',6)
    c=camera(70); look(c,(0,-7,2.3),(0,0,.14))
if __name__=='__main__':
    for k,l in enumerate((0,1)):
        build(300,16,l); print(render(f'{W}p{k}.png'))
