from fig import *
out,px,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); bg=sys.argv[4:6] or ['#ffc2d0','#ff7d9f']
s=setup(px,spp); world(color='#ffe6ea',strength=.40); backdrop(*bg)
h=kopf('head',porz('w','#f5ece0',rough=.42,coat=.3,sss=0)); h.location=(0,0,0)
R=garn('garn','#e0202c',26); R2=garn('garn2','#e0202c',38)
strick('kragen',[(-1.62,.56,.60,.30),(-1.25,.62,.72,.12),(-.86,.70,.90,-.02),(-.72,.82,1.02,-.03),(-.80,.95,1.14,-.02),(-1.10,1.02,1.18,.03),(-1.42,1.00,1.13,.10),(-1.68,.92,1.04,.16)][::-1],26,R)
body=[(-1.40,.60,.70,.24),(-1.62,.85,.90,.25),(-1.78,1.22,1.0,.26),(-1.98,1.66,1.06,.27),(-2.25,2.02,1.12,.28),(-2.7,2.22,1.16,.28),(-3.5,2.3,1.16,.28)][::-1]
_,f=strick('pulli',body,38,R2)
v,u=np.meshgrid(np.linspace(0,1,50),np.linspace(0,1,128,endpoint=False),indexing='ij'); P=f(u,v); P=P*np.array((.96,.94,1))-np.array((0,-.01,.05)); grid('futter',P,mat('f','#6d0b13',rough=.9))
cam=camera(85); look(cam,(2.6,-9.2,.45),(.02,0,-.72))
area('key',(-4.5,-4.5,4),(0,0,-.5),2.2,430,(1,.96,.9)); area('rim',(4,3.4,2.5),(0,0,-.5),2,420,(1,.9,.9)); area('fill',(4,-5,0),(0,0,0),4,45,(1,.8,.85))
print(render(out))
