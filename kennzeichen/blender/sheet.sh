# Kontaktbogen: sheet.sh <ordner> <ausgabe> <spalten>
cd "$(dirname "$0")"; ${PY:-python3} - "$1" "$2" "${3:-4}" <<'PY'
import sys,glob; from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'/*.png')); c=int(sys.argv[3]); w=360; ims=[Image.open(x).convert('RGB') for x in f]; h=round(ims[0].height*w/ims[0].width); r=(len(f)+c-1)//c
s=Image.new('RGB',(c*(w+6),r*(h+6)))
for i,m in enumerate(ims): s.paste(m.resize((w,h),Image.LANCZOS),((i%c)*(w+6),(i//c)*(h+6)))
s.save(sys.argv[2],quality=90)
PY
