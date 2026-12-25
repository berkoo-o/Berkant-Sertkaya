import sys
from PIL import Image
o,s,cols,*f=sys.argv[1:];s=int(s);cols=int(cols);r=-(-len(f)//cols)
c=Image.new('RGB',(cols*(s+6),r*(s+6)),'white')
for i,p in enumerate(f): c.paste(Image.open(p).convert('RGB').resize((s,s),3),(i%cols*(s+6),i//cols*(s+6)))
c.save(o)
