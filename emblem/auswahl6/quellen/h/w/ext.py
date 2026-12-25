import json,numpy as np,sys
B='/home/user/Berkant-Sertkaya/figuren/quaternius/base/'
def load(n):
    g=json.load(open(B+n+'.gltf')); b=open(B+n+'.bin','rb').read()
    def acc(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; T={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.frombuffer(b,T,a['count']*k,o).reshape(-1,k)
    out=[]
    for m in g['meshes']:
        for p in m['primitives']:
            out.append((m['name'],g['materials'][p['material']]['name'],acc(p['attributes']['POSITION']).astype(float),acc(p['indices']).reshape(-1,3).astype(int)))
    return out
def weld(P,F):
    _,i,inv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); F=inv[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; return P[i],F
def loop(P,F):
    E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); O=np.concatenate([F[:,2],F[:,0],F[:,1]])
    U,inv,c=np.unique(E,axis=0,return_inverse=True,return_counts=True); inv=inv.reshape(-1)
    so=np.zeros((len(U),3)); np.add.at(so,inv,P[O]); mid=P[U].sum(1)
    ed=np.where((c==2)[:,None],mid*3/8+so/8,mid/2)
    n=np.zeros(len(P)); s=np.zeros_like(P); np.add.at(n,U[:,0],1);np.add.at(n,U[:,1],1);np.add.at(s,U[:,0],P[U[:,1]]);np.add.at(s,U[:,1],P[U[:,0]])
    b=np.where(n==3,3/16,3/(8*np.maximum(n,1)))[:,None]; V=P*(1-n[:,None]*b)+b*s
    bd=np.zeros(len(P),bool); be=U[c!=2]; bd[be.ravel()]=True; V[bd]=P[bd]
    k=len(P); m=len(F); a,b2,c2=inv[:m]+k,inv[m:2*m]+k,inv[2*m:]+k
    return np.concatenate([V,ed]),np.concatenate([np.c_[F[:,0],a,c2],np.c_[F[:,1],b2,a],np.c_[F[:,2],c2,b2],np.c_[a,b2,c2]])
if __name__=='__main__':
    for n in ['Superhero_Male_FullBody','Superhero_Female_FullBody']:
        for q in load(n): print(n,q[0],q[1],q[2].shape,q[3].shape,q[2].min(0),q[2].max(0))
