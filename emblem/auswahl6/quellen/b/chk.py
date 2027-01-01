from b import *
from mathutils.bvhtree import BVHTree
# Spreizung der Spitzen und kleinste Oeffnungswinkel an den Falzen
for d in (0,5,10,15,20,25,30,35,40,45,50,55,60,70,80):
    O,V,T,P=pts(math.radians(d),1)
    def dih(p,q,a,b):
        e=(q-p).normalized(); x=(a-p)-e*(a-p).dot(e); y=(b-p)-e*(b-p).dot(e); return round(math.degrees(x.angle(y)))
    print(d,'P r %.2f z %.2f'%(P[0].xy.length,P[0].z),'T r %.2f z %.2f'%(T[0].xy.length,T[0].z),'V r %.2f z %.2f'%(V[0].xy.length,V[0].z),'Falz V-T',dih(V[0],T[0],O,P[0]),'C-T',dih(O,T[0],V[0],V[1]),'C-V',dih(O,V[0],T[0],T[3]),'P-T',dih(P[0],T[0],V[0],V[1]))
