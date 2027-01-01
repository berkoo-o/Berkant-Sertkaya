p='w/lib.py'; s=open(p).read()
a=s.index("    im=bpy.data.images.new(name+'h'"); b=s.index("    t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; t.interpolation='Cubic'")
s=s[:a]+'''    key='h%d'%id(arr); im=bpy.data.images.get(key)   # gleiche Gravur nur einmal im Speicher
    if im is None:
        KEEP.append(arr); im=bpy.data.images.new(key,arr.shape[1],arr.shape[0],float_buffer=True); im.colorspace_settings.name='Non-Color'
        a=np.repeat(arr[:,:,None],4,2).astype(np.float32); a[...,3]=1; im.pixels.foreach_set(a[::-1].ravel()); im.update()
'''+s[b:]
s=s.replace("TAU=2*math.pi\n","TAU=2*math.pi; KEEP=[]\n",1)
open(p,'w').write(s)
for f in ('w/final1.py','w/q.py'):
    s=open(f).read()
    # nicht gebrauchte Buerstung weglassen, Gravuren einmalig berechnen
    a=s.index("    nz=np.interp"); b=s.index("    lathe('dish'",a); s=s[:a]+s[b:]
    s=s.replace("G={}\n","G={}; GRUND=.5+.5*np.sin(PH*96+5*np.sin(RR*26)); STUFE=.5+.5*np.sin(RR*170+1.5*np.sin(PH*36))\n")
    s=s.replace(".5+.5*np.sin(PH*96+5*np.sin(RR*26)),.0035","GRUND,.0035").replace("guil=.5+.5*np.sin(RR*170+1.5*np.sin(PH*36))","guil=STUFE").replace("gu=.5+.5*np.sin(RR*170+1.5*np.sin(PH*36))","gu=STUFE")
    s=s.replace("S=2048;","S=1536;"); open(f,'w').write(s)
