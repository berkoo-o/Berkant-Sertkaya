# erzeugt kopf_<m|f>.npz: Kopf mit Hals und Schultern (CC0-Koerper von Quaternius), Gesicht glatt ausgeglichen
from fig import *
import bmesh, scipy.sparse as sp, scipy.sparse.linalg as sl
def load(nm):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'/home/user/Berkant-Sertkaya/figuren/quaternius/base/Superhero_{nm}_FullBody.gltf')
    o=next(o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>3000)
    V=np.array([o.matrix_world@v.co for v in o.data.vertices]); bm=bmesh.new(); bm.from_mesh(o.data)
    for v,c in zip(bm.verts,V): v.co=c
    zt=V[:,2].max(); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<zt-.40 or abs(v.co.x)>.23],context='VERTS')
    # Augenhoehlen usw. offen? Raender ausser dem unteren schliessen
    ed=[e for e in bm.edges if e.is_boundary and all(v.co.z>zt-.3 for v in e.verts)]; print('offene Kanten',len(ed))
    if ed: bmesh.ops.holes_fill(bm,edges=ed,sides=0)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.verts.ensure_lookup_table(); bm.verts.index_update()
    V=np.array([v.co for v in bm.verts]); F=[[v.index for v in f.verts] for f in bm.faces]
    V-=np.array((0,0,zt)); V*=10; V[:,2]+=1.15; return V,F
def fair(V,F,c):
    n=len(V); E=set()
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]): E.add((min(a,b),max(a,b)))
    E=np.array(list(E)); A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)); A=(A+A.T).tocsr(); D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1)); L=sp.eye(n)-D@A
    M=(L.T@L.T@L@L if False else L.T@L)+sp.diags(c); M=(L@L).T@(L@L)+sp.diags(c); return np.linalg.solve(M.toarray(),c[:,None]*V)
if __name__=='__main__':
    for nm in ('Male','Female'):
        V,F=load(nm); print(nm,len(V),V.min(0),V.max(0)); 
        h=V[V[:,2]>-1.15]; print('Kopf',h.min(0),h.max(0))
        Q=np.array([list(f)+([f[-1]] if len(f)==3 else []) for f in F]); np.savez(f'kopf_{nm[0].lower()}.npz',V=V,F=np.array(Q))
