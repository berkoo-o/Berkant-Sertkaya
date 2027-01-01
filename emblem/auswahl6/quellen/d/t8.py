from t5 import *
V,F=bau('f'); W=glatt(V,F,maske(V),.0015,.3); np.savez('fig_f_0.0015.npz',V=W,F=F); print('FERTIG')
