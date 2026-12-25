from b import *
from p import revol,pack
def krone(m):
    pass
def build2(px,spp,open_=58,n=200,yaw=10,el=16,crown=6):
    s=setup(px,spp,10); s.cycles.adaptive_threshold=.04; bg('#3c0830','#0b0212',env='#200618',es=.6,trans='#5a0a38',ts=.7)
    sh=panemat('schale',.22); R=1.; t=.075
    # Schale als Drehkoerper mit gewelltem Kronenrand
    prof=[]
    for i in range(37):
        a=-math.pi/2+(math.pi/2+math.radians(68))*i/36; prof.append((max(1e-3,R*math.cos(a)),R*.94*math.sin(a),0))
    prof+=[(.30,.99,0),(.31,1.08,.1),(.36,1.2,.5),(.46,1.34,1),(.42,1.36,1),(.31,1.22,.5),(.245,1.1,.1),(.235,.98,0)]
    for i in range(37):
        a=math.radians(72)-(math.pi/2+math.radians(72))*i/36; prof.append((max(1e-3,(R-t)*math.cos(a)),(R-t)*.94*math.sin(a),0))
    c0=math.radians(-90+yaw); g=math.radians(open_); a0=c0+g; a1=c0+2*math.pi-g; N=192; v=[];f=[];K=len(prof)
    for i in range(N+1):
        a=a0+(a1-a0)*i/N; w=abs(math.cos(a*crown/2)) # Zacken
        for r,z,k in prof: v.append((r*math.cos(a),r*math.sin(a),z-k*.30*(1-w)**1.0))
    for i in range(N):
        for q in range(K): f.append((i*K+q,(i+1)*K+q,(i+1)*K+(q+1)%K,i*K+(q+1)%K))
    f.append(tuple(range(K))[::-1]); f.append(tuple(N*K+q for q in range(K)))
    o=mesh('schale',v,f,sh); at=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,q in enumerate(o.data.vertices): at.data[i].color=ramp(min(1,max(.62,.66+.3*(q.co.z+.2)/1.5)))
    for p in o.data.polygons: p.use_smooth=len(p.vertices)<5
    o.data.set_sharp_from_angle(angle=math.radians(40))
    # Kerne
    r=.135; X=pack(n,.905-r*1.12,r*1.03); km=panemat('kern',.10); hm=panemat('herz',.6,emit=1.6)
    vd=np.array([math.cos(c0),math.sin(c0),.35]); gi=int(np.argmax(X@vd))
    for i,x in enumerate(X):
        d=np.linalg.norm(x)/.8; q=Vector(-x).to_track_quat('Z','Y')
        for R_,mm,sub,t0 in ((r,km,2,.62),(r*.42,hm,2,.12)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=R_); o=bpy.context.object; me=o.data
            for w in me.vertices: w.co.z*=1.15; h=1-.2*max(0,w.co.z/R_); w.co.x*=h; w.co.y*=h
            me.materials.append(emi('gold','#ffe9a0',5) if i==gi and mm is hm else km if mm is km else hm); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
            for j,w in enumerate(me.vertices): at.data[j].color=ramp(min(1,max(0,t0+.22*(1-d)*-1+.12*w.co.z/R_))) if i!=gi else ramp(.1)
            o.location=x*np.array([1,1,.94]); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q
    l=bpy.data.lights.new('p','POINT'); l.energy=6; l.color=(1,.7,.4); l.shadow_soft_size=.1; link(bpy.data.objects.new('p',l))
    area('l1',(-3,-4,5),(0,0,0),1.6,260,(1,.9,.86)); area('l2',(4,0,1),(0,0,0),1.5,160,(1,.4,.6)); area('l3',(0,3,-3),(0,0,0),3,160,(1,.3,.5))
    e=math.radians(el); c=camera(60); look(c,Vector((0,-math.cos(e),math.sin(e)))*4.9+Vector((0,0,.16)),(0,0,.16),math.radians(0))
if __name__=='__main__':
    build2(320,16); print(render(W+'q0.png'),flush=True)
