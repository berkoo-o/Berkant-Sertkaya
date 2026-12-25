p='w/q.py'; s=open(p).read()
s=s.replace("n=8; gu=","n=9; gu=").replace("r=.815*(1-.83*k**.95)","r=.83*(1-.85*k**.95)").replace("math.radians(90+13.5*(n-1-i))","math.radians(90+15*i)")
s=s.replace("z=-.078+i*.075","z=-.078+i*.066")
a=s.index("        o=plate('l%d'%i,P"); b=s.index("if __name__")
s=s[:a]+'''        if i<n-1: o=plate('l%d'%i,P,[(0,z,0),(0,z+.047,0),(-.0035,z+.057,0),(-.010,z+.0615,0),(-.017,z+.0615,0),(-.022,z+.058,1),(-.034,z+.0575,1)],[CH,E],1,capb=0)
        else:
            R=[np.column_stack([P*q_,np.full(len(P),z+h)]) for q_,h in [(1,0),(1,.03)]+[(math.cos(u)*.999+.001,.03+.075*math.sin(u)) for u in np.linspace(.06,math.pi/2,16)]]; o=rings('kappe',R,[0]*(len(R)-1),[CH],cap=0)
        o.rotation_euler=(0,0,math.radians(90+15*i))
'''+s[b:]
open(p,'w').write(s)
