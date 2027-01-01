from c import *
ims=[]
A=dict(i1='F4574A',i2='C81525',o='FFF4EF',o2='FFF4EF',st=['4A0818','8A0E22','B81226','E01E2B'])
B=dict(i1='FFF0EA',i2='FFC2B2',o='E01E2B',o2='E01E2B',st=['3B0615','5A0A1C','7A0C20','96102A'])
C=dict(i1='FFF0EA',i2='FF9A86',o='E01E2B',o2='E01E2B',st=['E01E2B','F4574A','FF9A86','FFE4DB'])
for v in (A,B,C):
  for m,ang in [(.50,.0),(.55,.22),(.60,.22),(.55,.50),(.46,.6)]:
    ims.append(render(szene(v,m,m,ang,-.38,(0,-1.0,5.3),.30),260,16))
o=Image.new('RGB',(260*5,260*3)); [o.paste(x,(i%5*260,i//5*260)) for i,x in enumerate(ims)]; o.save('c2.png')
