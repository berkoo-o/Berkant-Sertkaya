import sys
from PIL import Image
i=[Image.open(f).convert('RGB').resize((700,700)) for f in sys.argv[2:]]; o=Image.new('RGB',(700*len(i),700)); [o.paste(x,(700*k,0)) for k,x in enumerate(i)]; o.save(sys.argv[1])
