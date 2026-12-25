import re
p='w/q.py'; s=open(p).read()
s=s.replace("w=np.abs(np.sin(a*42))**.7","w=np.abs(np.sin(a*80))**.8")
s=re.sub(r"R=\[\];pr=.*?\n","R=[];pr=[(.9295,-.02,0),(.9290,.058,.2),(.925,.066,1),(.890,.050,1),(.8805,.040,1),(.8800,-.02,0)]\n",s)
s=s.replace("z-.015*k*(1-w)","z-.011*k*(1-w)").replace("rings('riffel',R,[0]*(len(R)-1),[CH])","rings('riffel',R,[0]*(len(R)-1),[metal('riff','#ded8d4',.13)])")
s=s.replace("'#4a0710' if var=='v'","'#620a15' if var=='v'").replace("'#e9dfd9',.17","'#e9e5e4',.12")
i=s.index("    # Iris:"); j=s.index("    lathe('dish',[(.846,zc,0)")
s=s[:i]+'''    # Iris = Arena von oben: Sitzreihen aus Emaille mit Metallkanten, zur Buehne hin absteigend, durch Gaenge geteilt
    sw=s5(.5,2.25,t); rows=[(.455,.385),(.380,.310),(.305,.235),(.230,.160)]
    for ri,(ro,rin) in enumerate(rows):
        zt=-.13-.07*ri; E=enamel('rang%d'%ri,['#ff3340','#ee2230','#d21826','#b01020'][ri],.5+.5*np.sin(RR*240),.002,rough=.2)
        m=12; gap=.020; tw=(1-sw)*(1.5 if ri%2 else -1.5)
        for q in range(m):
            h0=math.pi/m; ao=h0-gap/2/ro; ai=h0-gap/2/rin; A=np.linspace(-ao,ao,16); B=np.linspace(ai,-ai,16)
            Q=smooth(np.concatenate([np.stack([ro*np.cos(A),ro*np.sin(A)],1),np.stack([rin*np.cos(B),rin*np.sin(B)],1)]),.004,14)
            o=plate('sitz%d_%d'%(ri,q),Q,[(0,zc,0),(0,zt-.012,0),(-.003,zt-.003,0),(-.0065,zt,0),(-.0095,zt,0),(-.0125,zt-.003,1),(-.02,zt-.003,1)],[CH,E],1,capb=0); o.rotation_euler=(0,0,TAU*q/m+tw+ri*0)
    lathe('buehne',[(.150,zc,0),(.150,-.395,0)]+arc(.138,-.395,.012,0,90,6,0)+[(.125,-.386,0),(.0001,-.36,0)],[CH],N=128)
'''+s[j:]
s=s.replace("if __name__=='__main__':",'''def turm(t=9.):
    CH=G['CH']; lathe('dish',[(.846,-.08,0),(.0001,-.08,0)],[enamel('grund','#620a15',.5+.5*np.sin(PH*96+5*np.sin(RR*26)),.0035)]); bezel()
    N=480; ph=np.arange(N)/N*TAU; n=9; gu=.5+.5*np.sin(RR*170+1.5*np.sin(PH*36))
    for i in range(n):
        k=i/(n-1); r=.82*(1-.86*k**.9); q=polyr(ph,3,1.,4.)*r; P=np.stack([q*np.cos(ph),q*np.sin(ph)],1); z=-.078+i*.075
        E=enamel('e%d'%i,ramp(k,[(0,'#a30f1e'),(.35,'#d8182a'),(.75,'#ff2b3a'),(1,'#ff4a48')]),gu,.003)
        o=plate('l%d'%i,P,[(0,z,0),(0,z+.055,0),(-.0035,z+.066,0),(-.010,z+.0705,0),(-.017,z+.0705,0),(-.022,z+.067,1),(-.034,z+.0665,1)],[CH,E],1,capb=0); o.rotation_euler=(0,0,math.radians(90-13*i))
if __name__=='__main__':''')
s=s.replace("treppe(var,t) if m=='A' else blick(t)","{'A':lambda:treppe(var,t),'E':lambda:blick(t),'F':lambda:turm(t)}[m]()")
open(p,'w').write(s)
