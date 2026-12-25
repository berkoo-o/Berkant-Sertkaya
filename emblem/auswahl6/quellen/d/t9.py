from t5 import *
V,F=bau('f',.027); m=maske(V); ohr=ss2(.60,.72,np.abs(V[:,0]))*ss2(-.45,-.25,V[:,2])*ss2(.6,.45,V[:,2])*(1-m); base=.05*(1-ohr)+.006*ohr
c=np.exp(np.log(base)*(1-m)+np.log(.00032)*m)
n=len(V); E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)); A=((A+A.T)>0).astype(float).tocsr(); L=sp.eye(n)-sp.diags(1/np.asarray(A.sum(1)).ravel())@A
W=sl.splu((L.T@L+sp.diags(c)).tocsc()).solve(c[:,None]*V); np.savez('fig_fein.npz',V=W,F=F); print(n); print('FERTIG')
