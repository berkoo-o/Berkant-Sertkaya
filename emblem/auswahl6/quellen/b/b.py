from a import pts
from g import *
W='/tmp/claude-0/s/292135342584/scratchpad/emblem/r/b/w/'
RAMP=[(0,'#ffe04a'),(.3,'#ffa01c'),(.52,'#ff4a1e'),(.76,'#f5122e'),(.88,'#ee0c62'),(1,'#a01090')]
def ramp(x,R=RAMP):
    for (a,ca),(b,cb) in zip(R,R[1:]):
        if x<=b:
            k=max(0,(x-a)/(b-a)); A,B=srgb(ca),srgb(cb); return tuple(A[i]+(B[i]-A[i])*k for i in range(3))+(1,)
    return srgb(R[-1][1])
def panemat(name,opal=.45,rough=.02,emit=.0,sheet=1.):
    """farbiges Glas: klar brechend plus ein Anteil Opalglas, der das Licht von innen auffaengt"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    o=N('ShaderNodeOutputMaterial'); at=N('ShaderNodeAttribute'); at.attribute_name='Col'
    g=N('ShaderNodeBsdfPrincipled'); g.inputs['Transmission Weight'].default_value=1; g.inputs['Roughness'].default_value=rough; g.inputs['IOR'].default_value=1.45; L(at.outputs[0],g.inputs['Base Color'])
    tl=N('ShaderNodeBsdfTranslucent'); L(at.outputs[0],tl.inputs[0]); df=N('ShaderNodeBsdfDiffuse'); L(at.outputs[0],df.inputs[0]); md=N('ShaderNodeMixShader'); md.inputs[0].default_value=.35; L(tl.outputs[0],md.inputs[1]); L(df.outputs[0],md.inputs[2])
    a=N('ShaderNodeMixShader'); a.inputs[0].default_value=opal; L(g.outputs[0],a.inputs[1]); L(md.outputs[0],a.inputs[2])
    gl=N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.03; fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.5; c=N('ShaderNodeMixShader'); L(fr.outputs[0],c.inputs[0]); L(a.outputs[0],c.inputs[1]); L(gl.outputs[0],c.inputs[2])
    sh=c.outputs[0]
    if emit:
        e=N('ShaderNodeEmission'); L(at.outputs[0],e.inputs[0]); e.inputs[1].default_value=emit; ad=N('ShaderNodeAddShader'); L(sh,ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); sh=ad.outputs[0]
    lp=N('ShaderNodeLightPath'); tr=N('ShaderNodeBsdfTransparent'); L(at.outputs[0],tr.inputs[0]); mx=N('ShaderNodeMixShader'); L(lp.outputs['Is Shadow Ray'],mx.inputs[0]); L(sh,mx.inputs[1]); L(tr.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); return m
IN=[(0,'#ffd21a'),(.35,'#ff9a0a'),(.62,'#ff4a10'),(1,'#f01428')]
OUT=[(0,'#ff5a28'),(.6,'#ff2038'),(.82,'#ff1450'),(1,'#ff2f9a')]
FO=0
FL=[[(0,'#ff2a30'),(1,'#ff1030')],[(0,'#ffb020'),(1,'#ff8a10')],[(0,'#ff2050'),(1,'#e0083c')],[(0,'#ff78c0'),(1,'#ff4aa8')]]
def paint(o,tri,vals,R=RAMP):
    """Farbe je Eckpunkt nach dem Ort auf dem Papier (baryzentrisch), bleibt beim Falten gleich"""
    me=o.data; at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); A,B,C=[Vector(p) for p in tri]; n=(B-A).cross(C-A); d=n.dot(n)
    for i,v in enumerate(me.vertices):
        p=v.co; w0=(C-B).cross(p-B).dot(n)/d; w1=(A-C).cross(p-C).dot(n)/d; x=w0*vals[0]+w1*vals[1]+(1-w0-w1)*vals[2]
        at.data[i].color=ramp(min(1,max(0,x)),R)
def subdiv(o,n=3):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.1],cuts=n,use_grid_fill=True); bm.to_mesh(o.data); bm.free()
def model(phi,M,mats,th=.042,ins=.009,gap=.004):
    O,V,T,P=pts(phi,1); O=M@O; V,T,P=[[M@p for p in L] for L in (V,T,P)]; ob=[]
    for i in range(4):
        a,b=V[i],V[(i+1)%4]
        # Scheiben liegen immer auf der Aussenseite der Tasche: innere nach unten, aeussere nach oben, so stecken sie bei keinem Winkel ineinander
        for tri,vals,mt,sd in (((O,a,T[i]),(0,.5,.8),0,1),((O,T[i],b),(0,.8,.5),0,1),((P[i],a,T[i]),(1,.62,.82),1,1),((P[i],T[i],b),(1,.82,.62),1,1)):
            A,B,C=[Vector(p) for p in tri]; n=(B-A).cross(C-A).normalized()
            ref=P[i] if mt==0 else O; q=-1 if (ref-A).dot(n)>1e-5 else 1
            if phi<1e-3: q=(-1 if mt==0 else 1)*(1 if n.z>0 else -1)
            tr=[p+n*q*gap for p in (A,B,C)]
            o=plate('s',tr,ins,th,mats[mt],0,side=q); subdiv(o); paint(o,tri,vals,IN if mt==0 else FL[(i+FO)%4])
            m=o.modifiers.new('b','BEVEL'); m.width=.011; m.segments=2; m.limit_method='ANGLE'; m.harden_normals=True
            for p in o.data.polygons: p.use_smooth=True
            o.data.materials.append(mats[2])
            for p in o.data.polygons:
                if abs(p.normal.dot(n))<.5: p.material_index=1
            ob.append(o)
    return O,V,T,P,ob
L0=dict(inn=.5,out=.10,kante=.3,le=9,key=110,rim=90,low=60,cz=.62)
def scene(px,spp,phi=35,rot=45,el=52,dist=4.6,core=1.,**kw):
    q={**L0,**kw}
    s=setup(px,spp,9); s.cycles.adaptive_threshold=.04
    if q.get('light'): bg('#fff8f2','#f7ddd2',env='#ffffff',es=.8,trans='#fff4ee',ts=1.0)
    else: bg(q.get('b1','#4a0c3a'),q.get('b2','#0d0218'),env='#200618',es=.6,trans=q.get('tr','#7a1040'),ts=.8)
    m=[panemat('in',q['inn']),panemat('out',q['out']),panemat('kante',.5,emit=q['kante'])]
    O,V,T,P,ob=model(math.radians(phi),Matrix.Rotation(math.radians(rot),4,'Z'),m)
    if core>.01:
        k=Vector((0,0,.42*core))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=q.get('kr',.15)*core,location=k); c=bpy.context.object; c.data.materials.append(emi('h','#ffe9a0',6)); c.visible_shadow=False; ob.append(c)
        l=bpy.data.lights.new('p','POINT'); l.energy=q['le']*core**2; l.color=(1,.70,.36); l.shadow_soft_size=.13; z=link(bpy.data.objects.new('p',l)); z.location=k; z.visible_camera=False;z.visible_glossy=False;z.visible_transmission=False
    area('l1',(-3,-3,5),(0,0,.5),1.6,q['key'],(1,.9,.86)); area('l2',(4,2,1),(0,0,.5),1.5,q['rim'],(1,.30,.62)); area('l4',(-4.5,-.6,1.4),(0,0,.5),1.5,q['rim']*2,(1,.62,.25)); area('l5',(4.5,-.8,1.4),(0,0,.5),1.5,q['rim']*1.3,(1,.35,.75)); area('l3',(0,2,-4),(0,0,0),3,q['low'],(1,.3,.5))
    
    for a in [o for o in bpy.context.scene.objects if o.type=='LIGHT' and o.data.type=='AREA']: a.visible_camera=False; a.visible_transmission=False
    for n_ in ('l4','l5'): bpy.data.objects[n_].visible_glossy=False
    ce=Vector((0,0,q['cz'])); e=math.radians(el); c=camera(60); look(c,ce+Vector((0,-math.cos(e),math.sin(e)))*dist,ce)
    return ob
if __name__=='__main__' and 1:
    B=dict(phi=36,el=52,dist=5.05,cz=.45,inn=.5,out=.2,le=22,key=130,rim=130,low=50,kante=.35,kr=.19)
    A=[B,{**B,'rot':0,'el':50},{**B,'rot':20,'el':56,'phi':34}]
    n,sp=int(sys.argv[1]),int(sys.argv[2]); scene(n,sp,**B); print(render(f'{W}F2_{n}.png'),flush=True)
