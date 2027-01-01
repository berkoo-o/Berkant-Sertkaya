import sys
from PIL import Image
o,s,n,*f=sys.argv[1:]; s=int(s); n=int(n)
im=Image.new('RGB',(n*s,-(-len(f)//n)*s))
for i,q in enumerate(f): im.paste(Image.open(q).convert('RGB').resize((s,s),3),(i%n*s,i//n*s))
im.save(o)
