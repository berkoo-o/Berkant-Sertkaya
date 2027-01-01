import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
import os; import final1b as q
D=__file__.rsplit('/',2)[0]; os.makedirs(D+'/w/k',exist_ok=True)
for n in [0,5,6,7]+list(range(8,56))+[60]:
    s=q.studio(480,13); s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=5; s.cycles.glossy_bounces=4; q.treppe('v',n/25); q.out(D+'/w/k/%03d.png'%n)
