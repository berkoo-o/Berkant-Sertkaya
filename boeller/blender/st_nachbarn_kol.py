from st_basis import *; import st_nachbarn as S, numpy as np
from mathutils.bvhtree import BVHTree
reset(100,100,1); st=S.Nachbarn(); N=[o.name for _,o,_,_ in st.leute]
print('Flaechen Grundnetz', sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
def fl():
    dg=bpy.context.evaluated_depsgraph_get(); r=[]
    for _,o,_,_ in st.leute: e=o.evaluated_get(dg); m=e.to_mesh(); r.append(len(m.polygons)); e.to_mesh_clear()
    return sum(r)
print('Flaechen fertig', fl())
for t in (0,.8,1.1,1.3,1.5,1.7,1.9,2.2,2.65,3.6,4.7):
    st.setze(**st.probe(t)); st.zeit(t); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); B=[]
    for _,o,_,_ in st.leute:
        e=o.evaluated_get(dg); m=e.to_mesh(); M=e.matrix_world; V=[M@v.co for v in m.vertices]; B.append((BVHTree.FromPolygons(V,[tuple(p.vertices) for p in m.polygons]),V)); e.to_mesh_clear()
    out=[]
    for i in range(7):
        for j in range(i+1,7):
            p=B[i][0].overlap(B[j][0])
            if p:
                # Eindringtiefe: Punkte von i in j und umgekehrt
                tief=0; ort=None
                for a,b in ((i,j),(j,i)):
                    for v in B[a][1]:
                        q,n,_,d=B[b][0].find_nearest(v,.09)
                        if q and (v-q).dot(n)<0 and d>tief: tief=d; ort=tuple(round(x,2) for x in v)
                out.append(f'{N[i]}/{N[j]} {len(p)} {tief*1000:.0f}mm {ort}')
    print(t,out)
