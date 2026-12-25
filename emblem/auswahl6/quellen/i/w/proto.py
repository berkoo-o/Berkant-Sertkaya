from lib import *; import sys
S=int(sys.argv[1]); spp=int(sys.argv[2]); H=4.2; pi=math.pi
def layers(G,cols,edge,dz,th=.018,z0=0,name='g_p.bin',bg='FFF6F2',bgz=.3,sun=SONNE,fov=1/4.2):
    L=[f'cam 0 0 {H} 0 0 0 {fov} 0 4',sun,HIMMEL]+mats(cols+edge+[bg]); L.append(grid(name,G)); n=len(G)
    for k in range(n): z=z0-k*dz; L.append(f'lay {z} {th} {k} {n+k} {k} 0 {(H-z)/H} 0 0 0')
    z=z0-(n-1)*dz-bgz; L.append(f'lay {z} .02 {2*n} {2*n} -1 0 1 0 0 0'); return L
def P():
    n=6; G=[]
    for k in range(n):
        m=9; Rk=1.02-.115*k
        def dr(p,k=k,Rk=Rk):
            p(ALL); p(ring(Rk),0)
            for i in range(m):
                a=2*pi*(i+.5*(k%2))/m+pi/2; w=.60*Rk*2*pi/m*.62; h=.17
                p(dreh([(-w/2,-.4),(-w/2,h*.55),(0,h*.55+w*.55),(w/2,h*.55),(w/2,-.4)],a+pi/2,Rk*math.cos(a),Rk*math.sin(a)))
                for xx in (-1,1): 
                    c=.09*w; p(dreh([(xx*w*.22-c,h*.12),(xx*w*.22+c,h*.12),(xx*w*.22+c,h*.42),(xx*w*.22-c,h*.42)],a+pi/2,Rk*math.cos(a),Rk*math.sin(a)),0)
        G.append(maske(dr))
    c=[ramp(.10+.80*k/(n-1)) for k in range(n)]; return layers(G,c,[ramp(.25+.75*k/(n-1)) for k in range(n)],.20,bgz=.25)
def Q():
    rnd=np.random.default_rng(5); n=7; G=[]
    for k in range(n):
        def dr(p,k=k):
            if k==0: p(ALL); p(ring(.90),0); return
            f=(k-1)/(n-2); p([(-2,-2),(2,-2),(2,-.62+.30*f),(-2,-.62+.30*f)])
            x=-1.5
            while x<1.5:
                w=(.30-.14*f)*(.75+.5*rnd.random()); c=x+w/2; v=min(1,abs(c)/.95); base=-.62+.30*f; h=base+.05+(.12+1.05*(1-f)*v**1.6+.30*f*v)*(.72+.5*rnd.random()); t=rnd.integers(0,5)
                q=[(x,-2),(x,h)]+([(c,h+w*.5)] if t in(0,1) else [(x+w*.3,h),(x+w*.3,h+w*.35),(x+w*.7,h+w*.35),(x+w*.7,h)] if t==2 else [(x+w,h+w*.35)] if t==3 else [])+[(x+w,h),(x+w,-2)]; p(q)
                ww=w*.13
                for yy in np.arange(h-w*.3,base-.1,-w*.42):
                    for xx in (.2,.5,.8):
                        if rnd.random()<.62: p([(x+w*xx-ww/2,yy),(x+w*xx+ww/2,yy),(x+w*xx+ww/2,yy-w*.2),(x+w*xx-ww/2,yy-w*.2)],0)
                x+=w*1.02
        G.append(maske(dr))
    G.append(maske(lambda p:p(ring(.40))) if 0 else maske(lambda p:p([(x,y+.10) for x,y in ring(.46)])))
    c=[ramp(.08+.74*k/(n-1)) for k in range(n)]+['FFFFFF']; return layers(G,c,[ramp(.25+.6*k/(n-1)) for k in range(n)]+['FFFFFF'],.17,bg='FFB3A2',bgz=.10)
def K():
    n=5 # Treppe aus einem Blatt: Wand z-y-Ebene; isometrisch
    L=['cam 3.4 -3.4 2.9 0 0 .42 .27 0 4','sun .25 -.75 1.0 .12 1.10 1.04 .985',HIMMEL]
    return L
ims=[render(f(),S,spp) for f in (P,Q)]
o=Image.new('RGB',(S*2,S)); [o.paste(x,(i*S,0)) for i,x in enumerate(ims)]; o.save('p.png'); [x.save(f'p{i}.png') for i,x in enumerate(ims)]
