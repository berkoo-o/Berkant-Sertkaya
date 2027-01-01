p='w/q.py'; s=open(p).read()
s=s.replace("z-.030*k*(1-w)","z-.015*k*(1-w)").replace("w=np.abs(np.sin(a*45))**.8","w=np.abs(np.sin(a*42))**.7")
s=s.replace("HZ=.066","HZ=.060").replace("R=.36+.455*k**.85","R=.37+.425*k**.85")
s=s.replace("[(0,'#7a0c18'),(.45,'#d8182a'),(.8,'#ff3040'),(1,'#ff5a55')]","[(0,'#a30f1e'),(.35,'#d8182a'),(.75,'#ff2b3a'),(1,'#ff4a48')]")
s=s.replace("'#6d0a14' if var=='v'","'#4a0710' if var=='v'")
# Emaille der Stufen: feinere Gravur
s=s.replace("guil=.5+.5*np.sin(RR*150+2.2*np.sin(PH*24))","guil=.5+.5*np.sin(RR*170+1.5*np.sin(PH*36))")
i=s.index("# ---------------- 2:"); j=s.index("if __name__")
s=s[:i]+'''# ---------------- 2: Blick durch die Lamellen ----------------
def blick(t=9.):
    CH=G['CH']; LM=metal('lam','#e9dfd9',.17); zc=-.42; R0=.56; hh=.40
    f=lambda r: zc+hh*math.sqrt(max(0,1-(r/R0)**2))
    # Iris: gravierte Strahlen, darin Sitzreihen eines Plenums als kleine Metallperlen, Mitte tiefrot
    E=enamel('kuppel','#ea1f2e',.5+.5*np.sin(PH*90),.0045,rough=.22)
    lathe('kuppel',[(R0*math.sin(a),zc+hh*math.cos(a),0) for a in np.linspace(math.pi/2,1e-4,70)],[E],uvs=R0)
    lathe('ring',[(.150,f(.150)-.01,0),(.150,f(.150)+.012,0)]+[(.140+.010*math.cos(a),f(.14)+.014+.010*math.sin(a),0) for a in np.linspace(0,math.pi,8)]+[(.130,f(.13)-.01,1),(.128,f(.13)-.005,1)]+[(.128*math.cos(a),f(.13)-.005+.055*math.sin(a),1) for a in np.linspace(.1,math.pi/2-.001,14)],[CH,enamel('mitte','#8c0a16',None,rough=.15)],N=128)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=20,ring_count=12); proto=bpy.context.object; bpy.ops.object.shade_smooth(); proto.data.materials.append(CH); pm=proto.data; bpy.data.objects.remove(proto)
    sw=s5(.5,2.25,t)
    for ri,(r,n) in enumerate(((.205,18),(.258,24),(.311,30),(.364,36))):
        for j in range(n):
            a=TAU*j/n+(1-sw)*(1.1 if ri%2 else -1.1); o=link(bpy.data.objects.new('p',pm)); q=.0155+.0012*ri; o.scale=(q,q,q); o.location=(r*math.cos(a),r*math.sin(a),f(r)+q*.45)
    lathe('dish',[(.846,zc,0),(.0001,zc,0)],[enamel('grund','#a81320',.5+.5*np.sin(PH*96+5*np.sin(RR*26)),.0035)]); lathe('wand',[(.846,-.1,0),(.846,zc,0)],[CH]); bezel()
    op=s5(.30,2.2,t); n=10; M=241; xs=np.linspace(-1,1,M); Rm=.843; d0=2*Rm/n
    for i in range(n):
        y0=(i-(n-1)/2)*d0*.985; hw=d0*.455; cs=[(-1,.0),(-1,.03),(-.93,.055),(-.70,.09),(-.35,.112),(0,.12),(.35,.112),(.70,.09),(.93,.055),(1,.03),(1,.0)]
        sg=1 if y0>0 else -1; V=[]
        for c,z in cs:
            yy=y0+c*hw; L=math.sqrt(max(Rm**2-yy*yy,1e-4)); x=xs*L; a=.43*op*np.exp(-(np.abs(x)/.47)**2.6)
            V.append(np.stack([x,sg*(abs(yy)+a*(1-abs(yy)/Rm)),np.full(M,z-.045)],1))
        rings('lam%d'%i,V[::-1],[0]*(len(cs)-1),[LM],closed=False)
'''+s[j:]
open(p,'w').write(s)
