from g import *
# Himmel und Hoelle: starr faltbares Modell
def pts(phi,branch):
    c,s=math.cos(phi),math.sin(phi); base=math.atan2(math.sqrt(2)*s,c); d=math.atan(s); th=base-d if branch==1 else base+d
    V=[Vector((c*math.cos(math.pi/2*i),c*math.sin(math.pi/2*i),s)) for i in range(4)]
    r=math.sqrt(2); T=[Vector((r*math.cos(th)*math.cos(math.pi/4+math.pi/2*i),r*math.cos(th)*math.sin(math.pi/4+math.pi/2*i),r*math.sin(th))) for i in range(4)]
    O=Vector((0,0,0)); P=[]
    for i in range(4):
        a,b,t=V[i],V[(i+1)%4],T[i]; n=(b-a).cross(t-a); n.normalize(); P.append(O-2*(O-a).dot(n)*n)
    return O,V,T,P
if __name__=='__main__':
    for k,(phi,br,cam) in enumerate([(35,1,(0,-3.2,5)),(55,1,(0,-3.2,5)),(40,2,(0,-3.2,5)),(35,1,(1.5,-5,-3.5)),(60,1,(1.5,-5,-3.5)),(60,1,(1.2,-5.5,2.4))]):
        s=setup(260,16)
        bg('#3a0a18','#0c0207',env='#2a0610',es=.6)
        O,V,T,P=pts(math.radians(phi),br)
        red=glass('red','#ff1a2c',3.2); pin=glass('pin','#ff5a8a',3); ora=glass('ora','#ff7a1e',3)
        for i in range(4):
            a,b=V[i],V[(i+1)%4]
            plate('i',(O,a,T[i]),.03,.05,red); plate('i',(O,T[i],b),.03,.05,pin)
            plate('o',(P[i],a,T[i]),.03,.05,ora); plate('o',(P[i],T[i],b),.03,.05,red)
        card((-4,-2,5),(0,0,0),3,3,'#ffffff',9); card((4,1,3),(0,0,0),1.5,5,'#ffb0a0',10); card((0,5,1),(0,0,0),6,3,'#ff4060',5); card((0,0,-5),(0,0,0),6,6,'#ff7040',3)
        ce=(V[0]+V[2])/2*.7+Vector((0,0,.0)); 
        c=camera(60); q=Vector(cam); look(c,ce+q.normalized()*7.2,ce)
        print(k,render(f'/tmp/claude-0/s/292135342584/scratchpad/emblem/r/b/w/a{k}.png'))
