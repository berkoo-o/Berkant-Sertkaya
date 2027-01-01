import sys; sys.path.insert(0,'.'); from c import *
v=dict(VAR[1]); ims=[]
for m1,m2 in [(.35,.35),(.62,.62),(.72,.72),(.3,.8),(.2,1.1)]:
  for eye,ang in [((0,-.6,5.4),.785),((0,-2.6,4.7),.785),((0,-3.7,3.8),.785),((0,-3.7,3.8),.35)]:
    ims.append(render(szene(v,m1,m2,ang,-.38,eye,.34),240,12))
o=Image.new('RGB',(240*5,240*4)); [o.paste(x,(i//4*240,i%4*240)) for i,x in enumerate(ims)]; o.save('c2.png')
