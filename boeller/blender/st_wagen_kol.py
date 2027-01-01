from st_basis import *; import st_wagen as S, bmesh
reset(100,100,1); st=S.Lieferwagen()
print('Flaechen', sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
o=bpy.data.objects['karosserie']; b=bmesh.new(); b.from_mesh(o.data); 
E=[e for e in b.edges if len(e.link_faces)!=2]; L,r,sg=S.umriss(); n=S.normal(L); S0=L-n*r[:,None]
from scipy.spatial import cKDTree
T=cKDTree(S0); Q=[]
for e in E:
    c=(e.verts[0].co+e.verts[1].co)/2
    if T.query((c.x,c.z))[0]<.004 and c.y<0: Q.append((round(c.x,3),round(c.y,3),round(c.z,3),len(e.link_faces)))
print(len(E),len(Q),Q[:20])
A=[(f.calc_center_median(),f.calc_area(),f.normal) for f in b.faces]
print([ (tuple(round(v,3) for v in c),round(a*1e6,1),tuple(round(v,2) for v in n)) for c,a,n in A if c.y<-.7 and c.z>2.1 and abs(n.y)<.75 and c.z<2.27 and -2<c.x<.8][:20])
S0m=np.min(np.linalg.norm(np.roll(S0,-1,0)-S0,axis=1)); print('min Kante',S0m)
# Tür gegen Karosserie/Rad: Abstand nach außen
for k in np.linspace(0,1,41):
    st.setze(tuer=k); print(round(k,3), [round(v,3) for v in st.tuer_.location], end=' | ')
