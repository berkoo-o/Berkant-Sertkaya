import sys,time; sys.path.insert(0,'.'); from lib import *
S,spp=[int(x) for x in (sys.argv[1:3] if len(sys.argv)>2 else (240,12))]
VAR=[dict(i1='FFEDE6',i2='FFC9BC',o='E01E2B',o2='D01828',st=['5A0A1C','7E0D20','A81025','F4E2DC']),dict(i1='F4574A',i2='E01E2B',o='FFF4EF',o2='FFF4EF',st=['4A0818','720C1E','A00F24','D41A2A']),dict(i1='E01E2B',i2='A40F25',o='FFF4EF',o2='FFF0EA',st=['E01E2B','F4574A','FF8D78','FFC4B6'])]
def szene(v,m1,m2,ang=.30,hoch=-.35,eye=(0,-1.9,5.2),fov=.36):
    L=[f'cam {eye[0]} {eye[1]} {eye[2]} 0 .02 0.1 {fov} 0 5','sun -.62 .60 1.05 .16 1.02 .97 .92','sky .20 .13 .14 .42 .37 .38']
    names=['i1','i2','o','o2']
    for n in names: L.append('mat %f %f %f .12'%tuple(hx(v[n])))
    for h in v['st']: L.append('mat %f %f %f 0'%tuple(hx(h)))
    np.stack([kreis(1.93-.14*k) for k in range(3)]).astype(np.float32).tofile('g_c.bin'); L.append('grid g_c.bin 3 512 3')
    for k in range(3): L.append(f'lay {.10-.17*k} .02 {4+k} {4+k} {k} 0 1 0 0 0')
    L.append('lay -.41 .02 7 7 -1 0 1 0 0 0')
    T,a,O2=himmel(m1,m2); lo=min(p[2] for t in T for p in t[0]); c,s=math.cos(ang),math.sin(ang); k={'i1':0,'i2':1,'o1':2,'o2':3}
    for t,n,e,q in T: L.append('tri '+' '.join('%f'%x for p in t for x in (p[0]*c-p[1]*s,p[0]*s+p[1]*c,p[2]-lo+hoch))+f' {k[n]} {k[n]} {e[0]} {e[1]} {e[2]}')
    return L
def kreis(R): y,x=(np.mgrid[0:512,0:512]+.5)/512*6-3; return R-np.hypot(x,y)
if __name__=='__main__':
    ims=[]
    for v in VAR: t=time.time(); ims.append(render(szene(v,.50,.50),S,spp)); print(time.time()-t)
    o=Image.new('RGB',(S*3,S)); [o.paste(x,(i*S,0)) for i,x in enumerate(ims)]; o.save('c.png'); [x.save(f'c{i}.png') for i,x in enumerate(ims)]
