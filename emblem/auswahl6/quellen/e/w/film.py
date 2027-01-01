import sys
from PIL import Image
d=sys.argv[1];ix=list(map(int,sys.argv[3:]));w=300;n=6;im=Image.new('RGB',(w*n,w*-(-len(ix)//n)))
for i,k in enumerate(ix): im.paste(Image.open(f'{d}/{k:03d}.png').convert('RGB').resize((w,w),3),((i%n)*w,(i//n)*w))
im.save(sys.argv[2])
