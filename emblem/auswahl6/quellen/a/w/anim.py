import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
import shutil,os; import final1 as q
D=__file__.rsplit('/',2)[0]; os.makedirs(D+'/w/k',exist_ok=True)
for i in range(30):
    p=D+'/w/k/%02d.png'%i
    if os.path.exists(p) or i in (1,2): continue
    s=q.studio(480,11); s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=5; s.cycles.glossy_bounces=4; q.treppe('v',i/12.5); q.out(p)
