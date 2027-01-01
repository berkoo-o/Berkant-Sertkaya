#!/bin/bash
# grid.sh aus.png q1 q2 q3 q4  (Seite=$PAGE)
o=$1; shift; n=0; L=""; for q in "$@"; do node ../../bilder.mjs "${PAGE:-kopf.html}?$q" g_$n.png ${S:-540} & L="$L g_$n.png"; n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait
python3 - $o $L <<'P'
import sys
from PIL import Image
I=[Image.open(f).convert('RGB') for f in sys.argv[2:]]; w=I[0].width; c=2 if len(I)<=4 else 3
o=Image.new('RGB',(w*c,w*((len(I)+c-1)//c)))
for i,x in enumerate(I): o.paste(x,(i%c*w,i//c*w))
o.save(sys.argv[1])
P
