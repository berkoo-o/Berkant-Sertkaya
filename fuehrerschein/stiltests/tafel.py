# tafel.py <ziel.jpg> <titel> <png>=<name> …: drei Stile nebeneinander, nummeriert
import sys
from PIL import Image, ImageDraw, ImageFont
F=lambda f,s: ImageFont.truetype(f'/home/user/Berkant-Sertkaya/silvester_bilanz/blender/{f}',s)
W,H,G=810,1440,30; L=[a.split('=') for a in sys.argv[3:]]; n=len(L); im=Image.new('RGB',(n*W+(n+1)*G,H+250),'#15171a'); d=ImageDraw.Draw(im)
d.text((G+6,92),sys.argv[2],font=F('font_IT800.ttf',62),fill='#ffffff',anchor='ls')
for i,(p,name) in enumerate(L):
    x=G+i*(W+G); im.paste(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS),(x,130)); d.ellipse([x+2,H+146,x+82,H+226],fill='#E01E2B'); d.text((x+42,H+187),str(i+int(__import__('os').environ.get('AB','1'))),font=F('font_IT800.ttf',48),fill='#ffffff',anchor='mm'); d.text((x+102,H+204),name,font=F('font_IT800.ttf',48),fill='#ffffff',anchor='ls')
im.save(sys.argv[1],quality=93)
