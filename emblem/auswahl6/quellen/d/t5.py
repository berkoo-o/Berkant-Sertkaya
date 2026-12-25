# Kopf neu vernetzen und Gesicht glaetten -> figur.npz
from kopf import *
import time
def ss2(a,b,x): k=np.clip((x-a)/(b-a),0,1); return k*k*(3-2*k)
def bau(nm,vox=.04):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d=np.load(f'kopf_{nm}.npz'); V=d['V']; F=[list(dict.fromkeys(f)) for f in d['F'].tolist()]
    me=bpy.data.meshes.new('h'); me.from_pydata(V.tolist(),[],F); o=link(bpy.data.objects.new('h',me))
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me)
    m=o.modifiers.new('s','SUBSURF'); m.levels=1; m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V=np.array([v.co for v in e.vertices]); F=np.array([p.vertices for p in e.polygons]); return V,F
def glatt(V,F,mask,soft,base):
    n=len(V); E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)); A=((A+A.T)>0).astype(float).tocsr(); L=sp.eye(n)-sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    c=np.exp(np.log(base)*(1-mask)+np.log(soft)*mask); lu=sl.splu((L.T@L+sp.diags(c)).tocsc()); return lu.solve(c[:,None]*V)
def maske(V): return ss2(-.02,-.42,V[:,1])*ss2(-1.12,-.80,V[:,2])*ss2(.78,.35,V[:,2])*ss2(.80,.60,np.abs(V[:,0]))
if __name__=='__main__':
    res=[]
    for nm,so in (('f',1e-4),('f',1e-6),('m',1e-6)):
        t=time.time(); V,F=bau(nm); W=glatt(V,F,maske(V),so,.3); print(nm,len(V),time.time()-t,flush=True); res.append((W,F)); np.savez(f'fig_{nm}_{so}.npz',V=W,F=F)
    s=setup(300,16); s.render.resolution_x=900; world(color='#ffe6ea',strength=.45); backdrop('#ffc2d0','#ff8fae',y=9,size=40,rad=.8)
    M=porz('w','#f4ece2',rough=.45,coat=.25,sss=0)
    for k,(V,F) in enumerate(res): q=mesh('h',V,F,M); q.location=((k-1)*2.9,0,-.4); q.rotation_euler=(0,0,-.35)
    cam=camera(85); look(cam,(0,-14,.5),(0,0,-.5)); cam.data.type='ORTHO'; cam.data.ortho_scale=3.4
    area('key',(-9,-8,6),(0,0,0),3,2000,(1,.96,.9)); area('rim',(8,3.4,2.5),(0,0,0),2,1200,(1,.9,.9))
    print(render('/tmp/claude-0/s/292135342584/scratchpad/emblem/r/d/q.png'))
