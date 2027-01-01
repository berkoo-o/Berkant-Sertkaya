import sys; from PIL import Image
o,n,*F=sys.argv[1:]; n=int(n); I=[Image.open(f).convert('RGB') for f in F]; w=max(i.width for i in I)
S=Image.new('RGB',(n*w,(len(I)+n-1)//n*w))
for k,i in enumerate(I): S.paste(i,(k%n*w,k//n*w))
S.save(o)
