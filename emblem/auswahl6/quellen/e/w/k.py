import sys
from PIL import Image
fs=sys.argv[2:];n=min(len(fs),3);w=540;im=Image.new('RGB',(w*n,w*-(-len(fs)//n)))
for i,f in enumerate(fs): im.paste(Image.open(f).convert('RGB').resize((w,w),3),((i%n)*w,(i//n)*w))
im.save(sys.argv[1])
