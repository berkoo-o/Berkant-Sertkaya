import e1,sys,os; from lib import *
from scipy.interpolate import PchipInterpolator as PI, CubicSpline as CS
F=math.acos(.285); TE=2.28
K=[(0,.035,.035),(.12,.05,.05),(.78,1.38,1.38),(1.12,.64,1.46),(1.50,1.46,.64),(1.92,1.16,1.10),(TE,F,F)]
bc=((1,0),(1,0)); px=CS([k[0] for k in K],[k[1] for k in K],bc_type=bc); py=CS([k[0] for k in K],[k[2] for k in K],bc_type=bc)
hub=PI([0,.10,.55,.95,1.5,TE-.02,TE],[.0,.0,.10,.26,.24,0,0]); 
def zustand(t):
    t=min(t,TE); a=min(.9994,math.cos(px(t))); b=min(.9994,math.cos(py(t))); ang=.24-2.05*(1-ez(cl(t,.05,TE))); tief=.012+.988*ez(cl(t,.10,1.35)); gr=.955*(1-.095*(1-ez(cl(t,.95,2.15)))); return max(.02,a),max(.02,b),ang,float(hub(t)),tief,gr
def weich(t): return .55*(1-ez(cl(t,1.0,2.0)))
if __name__=='__main__':
    if os.environ.get('V')!='0': e1.vorb()
    mode=sys.argv[1]
    if mode=='pruef':
        for i in range(0,75,2):
            a,b,g,l,d,r=zustand(i/25); 
            # anheben ueber dem Boden zaehlt ab Bodenniveau; am Anfang liegt das Blatt oben auf dem Rand
            L,(m,f)=e1.szene(a,b,g,l,d,r,weich=weich(i/25)); print(i,'%.3f %.3f ang%.2f lift%.2f tief%.2f | Quadrant %.3f Ring %.3f'%(a,b,g,l,d,m,f))
    else:
        idx=eval(sys.argv[2]); S,spp=int(sys.argv[3]),int(sys.argv[4]); out=sys.argv[5]; os.makedirs(out,exist_ok=True)
        for i in idx:
            fn=f'{out}/{i:03d}.png'
            if os.path.exists(fn): continue
            a,b,g,l,d,r=zustand(i/25); render(e1.szene(a,b,g,l,d,r,weich=weich(i/25))[0],S,spp,fn)
