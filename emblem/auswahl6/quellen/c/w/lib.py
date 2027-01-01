import sys, math, os
sys.path.insert(0,'/tmp/claude-0/s/292135342584/scratchpad/kz/')
from kzlib import *
import bmesh
def start(px,spp):
    s=reset(px,px,spp,25); s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    s.cycles.max_bounces=7; s.cycles.diffuse_bounces=5; s.cycles.adaptive_threshold=.01
    return s
class B:
    """Sammelt Quader und Prismen in einem Netz; M = Matrix des Bauteils"""
    def __init__(s): s.v=[]; s.f=[]
    def poly(s,vs,fs,M=None):
        n=len(s.v); s.v+=[tuple(M@Vector(p)) if M else tuple(p) for p in vs]; s.f+=[tuple(i+n for i in f) for f in fs]
    def box(s,x0,x1,y0,y1,z0,z1,M=None):
        s.poly([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],
               [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M)
    def prism(s,pts,z0,z1,M=None):
        """pts gegen den Uhrzeigersinn in der xy-Ebene"""
        n=len(pts); s.poly([(x,y,z0) for x,y in pts]+[(x,y,z1) for x,y in pts],
          [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],M)
    def cyl(s,x,y,r,z0,z1,n=32,M=None): s.prism([(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)],z0,z1,M)
    def ball(s,x,y,z,r,M=None,seg=24,ri=14):
        vs=[(x,y,z-r)]; fs=[]
        for i in range(1,ri):
            a=-math.pi/2+math.pi*i/ri
            vs+=[(x+r*math.cos(a)*math.cos(2*math.pi*j/seg),y+r*math.cos(a)*math.sin(2*math.pi*j/seg),z+r*math.sin(a)) for j in range(seg)]
        vs.append((x,y,z+r)); t=len(vs)-1
        for j in range(seg):
            k=(j+1)%seg; fs.append((0,1+k,1+j)); fs.append((t,1+(ri-2)*seg+j,1+(ri-2)*seg+k))
            for i in range(ri-2): fs.append((1+i*seg+j,1+i*seg+k,1+(i+1)*seg+k,1+(i+1)*seg+j))
        s.poly(vs,fs,M)
    def ob(s,name,m,bevel=.006,seg=2,angle=35):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); me.materials.append(m); me.update()
        o=link(bpy.data.objects.new(name,me))
        for p in me.polygons: p.use_smooth=True
        if bevel:
            b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(angle); b.harden_normals=True; b.use_clamp_overlap=True
        else:
            me.set_sharp_from_angle(angle=math.radians(angle))
        return o
def cove(col='#DAD5CC',z=0):
    m=mat('grund',col,.9); me=bpy.data.meshes.new('g'); R=60; me.from_pydata([(-R,-R,z),(R,-R,z),(R,R,z),(-R,R,z)],[],[(0,1,2,3)]); me.materials.append(m)
    return link(bpy.data.objects.new('g',me))
def weiss(): return mat('weiss','#F6F4F0',.55,bump=.03,bscale=350)
def rot(): return mat('rot','#E3101F',.42,coat=.15,coat_rough=.25)
