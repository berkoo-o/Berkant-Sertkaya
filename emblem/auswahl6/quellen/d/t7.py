from t5 import *
V,F=bau('f')
for so in (3e-3,.03): W=glatt(V,F,maske(V),so,.3); np.savez(f'fig_f_{so}.npz',V=W,F=F)
s=setup(330,12); s.render.resolution_x=1320; world(color='#ffe6ea',strength=.22); backdrop('#ffc2d0','#ff8fae',y=9,size=40,rad=.8)
M=porz('w','#f5ece0',rough=.42,coat=.3,sss=0)
for k,(so,y) in enumerate(((3e-3,0),(3e-3,-.6),(.03,0),(.03,-.6))):
    d=np.load(f'fig_f_{so}.npz'); q=mesh('h',d['V'],d['F'],M); q.location=((k-1.5)*2.9,0,-.4); q.rotation_euler=(0,0,-.28+y)
cam=camera(85); look(cam,(0,-14,.9),(0,0,-.5)); cam.data.type='ORTHO'; cam.data.ortho_scale=3.0
area('key',(-12,-6,7),(0,0,0),3,2600,(1,.96,.9)); area('rim',(12,3.4,2.5),(0,0,0),2,1600,(1,.9,.9))
print(render('/tmp/claude-0/s/292135342584/scratchpad/emblem/r/d/q.png')); print('FERTIG')
