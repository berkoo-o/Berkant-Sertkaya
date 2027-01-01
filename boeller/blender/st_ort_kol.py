from st_basis import *; import st_ort as S
reset(100,100,1); st=S.OrtsschildAT(); mi=9
O=[o for o in bpy.data.objects if o.parent in (st.stp,st.gummi)]
for i in range(0,401):
    u=i/200; st.setze(stempel=u); bpy.context.view_layer.update()
    y=max(max((o.matrix_world@Vector(c)).y for c in o.bound_box) for o in O)   # größtes y = nächster Punkt am Papier (Rahmen vorn bei YF-.028)
    X=[(o.matrix_world@Vector(c)) for o in O for c in o.bound_box]; x=max(abs(p.x) for p in X)
    if i%20==0 or 190<i<222: print(u, round(S.YF-y,4), round(min(p.z for p in X),3), round(x,2))
print('Flaechen', sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
