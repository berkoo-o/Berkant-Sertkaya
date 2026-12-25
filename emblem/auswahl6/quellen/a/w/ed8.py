for f in ('w/final1.py','w/q.py'):
    s=open(f).read()
    s=s.replace("    s=start(px,spp)\n","    s=start(px,spp); s.view_settings.exposure=.32\n",1)
    s=s.replace("R=.36+.395*k**.85","R=.365+.405*k**.85").replace("'#7a0d1a' if var=='v'","'#5e0914' if var=='v'")
    open(f,'w').write(s)
s=open('w/q.py').read()
a=s.index("    # Iris = Arena"); b=s.index("    lathe('dish',[(.846,zc,0)")
s=s[:a]+'''    # Stein im Brillantschliff, der hinter den Lamellen sichtbar wird
    sw=s5(.5,2.25,t); V=[];F=[]
    def rg(m,r,z,off): V.extend([(r*math.cos(TAU*(j+off)/m),r*math.sin(TAU*(j+off)/m),z) for j in range(m)])
    m=10; rg(m,.215,-.085,0); rg(m,.300,-.115,.5); rg(m,.415,-.215,0); rg(2*m,.470,-.290,.0); rg(2*m,.470,-.315,0); rg(2*m,.30,-.41,0)
    A,B,C,D_,E_,H_=0,m,2*m,3*m,5*m,7*m
    F.append(tuple(range(m)))
    for j in range(m):
        q=(j+1)%m; p=(j-1)%m
        F+=[(A+j,B+j,A+q),(A+j,B+p,C+j,B+j),(B+j,C+j,D_+2*j+1),(B+j,D_+2*j+1,C+q),(C+j,D_+2*j,D_+2*j+1),(C+j,D_+(2*j-1)%(2*m),D_+2*j)]
    for j in range(2*m): q=(j+1)%(2*m); F+=[(D_+j,E_+j,E_+q,D_+q),(E_+j,H_+j,H_+q,E_+q)]
    st=enamel('stein','#f01f30',None,rough=.10,metallic=.9); o=mesh('stein',V,F,[0]*len(F),[st],smooth=False); o.rotation_euler=(0,0,math.radians(9)+(1-sw)*1.2)
'''+s[b:]
s=s.replace("n=10; M=241","n=NL; M=241").replace("GRUND=","NL=8; GRUND=",1)
open('w/q.py','w').write(s)
