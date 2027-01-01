import sys; from PIL import Image
o=sys.argv[1]; n=int(sys.argv[2]); w=int(sys.argv[3]); f=sys.argv[4:]; r=-(-len(f)//n); B=Image.new('RGB',(n*w,r*w))
for i,x in enumerate(f): B.paste(Image.open(x).convert('RGB').resize((w,w),1),((i%n)*w,(i//n)*w))
B.save(o)
