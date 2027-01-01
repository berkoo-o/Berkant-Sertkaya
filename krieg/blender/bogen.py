# Kontaktbogen: python bogen.py <ordner> <ziel.jpg> <spalten> <breite je bild>
import sys, glob; from PIL import Image, ImageDraw
P = sorted(glob.glob(sys.argv[1] + '/*.png')); c, w = int(sys.argv[3]), int(sys.argv[4]); I = [Image.open(p).convert('RGB') for p in P]; h = round(w * I[0].height / I[0].width); r = (len(I) + c - 1) // c; W = Image.new('RGB', (c * w, r * h))
for k, (p, i) in enumerate(zip(P, I)): i = i.resize((w, h), Image.LANCZOS); ImageDraw.Draw(i).text((6, 4), p.split('/')[-1][:-4], fill='yellow'); W.paste(i, (k % c * w, k // c * h))
W.save(sys.argv[2], quality=90)
