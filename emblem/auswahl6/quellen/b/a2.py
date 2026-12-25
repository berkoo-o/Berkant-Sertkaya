from a import *
W='/tmp/claude-0/s/292135342584/scratchpad/emblem/r/b/w/'
for k,(phi,rot,el,flip) in enumerate([(38,45,40,1),(38,22,48,1),(50,45,35,1),(38,45,40,-1),(30,0,65,1),(45,0,55,-1)]):
    s=setup(260,16)
    bg('#4a0a22','#12020a',env='#3a0818',es=.6,trans='#ff9a80',ts=1.1)
    O,V,T,P=pts(math.radians(phi),1)
    R=Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Diagonal((1,1,flip,1)); O,=[R@O]; V,T,P=[[R@p for p in L] for L in (V,T,P)]
    red=glass('red','#ff1024',9); pin=glass('pin','#ff3a80',7); ora=glass('ora','#ff6a10',7)
    for i in range(4):
        a,b=V[i],V[(i+1)%4]
        plate('i',(O,a,T[i]),.03,.05,red); plate('i',(O,T[i],b),.03,.05,pin)
        plate('o',(P[i],a,T[i]),.03,.05,ora); plate('o',(P[i],T[i],b),.03,.05,red)
    card((-4,-2,5),(0,0,0),3,3,'#ffffff',9,trans=False); card((4,1,3),(0,0,0),1.5,5,'#ffd0c0',10,trans=False); card((0,5,1),(0,0,0),6,3,'#ff4060',4,trans=False)
    z=[p.z for p in V+T+P+[O]]; ce=Vector((0,0,(min(z)+max(z))/2))
    e=math.radians(el); c=camera(60); look(c,ce+Vector((0,-math.cos(e),math.sin(e)))*5.8,ce)
    render(f'{W}a{k}.png')
