from s6 import *
def out(n,g): svg(fit(g),f'sk7/{n}.svg')
import os;os.makedirs('sk7',exist_ok=True)
if __name__=='__main__':
    out('p1',a(180,224,55,30,170,-84,32)); out('p2',a(178,232,52,30,185,-100,34,cr=7)); out('p3',a(172,204,62,30,158,-82,30))
    out('r1',web(165,265,50,36,3,130,mode='frei',gap=22)); out('r2',web(170,245,68,40,2,132,mode='frei',gap=26));out('r3',web(165,265,50,36,3,160,-85,1,mode='frei',gap=22))
