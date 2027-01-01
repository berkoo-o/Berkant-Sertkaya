# bogen.py <ordner> <ausgabe> <breite> <spalten> dateien…: Kontaktbogen
import sys; from PIL import Image, ImageDraw
d,o,w,c=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F=sys.argv[5:]; h=w*16//9; n=len(F); S=Image.new('RGB',(c*w,-(-n//c)*h))
for k,f in enumerate(F): i=Image.open(f'{d}/{f}.png').convert('RGB').resize((w,h),Image.LANCZOS); ImageDraw.Draw(i).text((6,4),f,fill=(255,0,0)); S.paste(i,(k%c*w,k//c*h))
S.save(o)
