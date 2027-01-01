import sys
from PIL import Image
o,h,*f=sys.argv[1:]; h=int(h); W=Image.new('RGB',(h*len(f),h))
for i,k in enumerate(f): W.paste(Image.open(k).convert('RGB').resize((h,h),Image.LANCZOS),(i*h,0))
W.save(o)
