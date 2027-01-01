import re,base64,sys,glob,os
for f in glob.glob('npm/package/hdri/*.exr.js'):
    s=open(f).read(); m=re.search(r'base64,([A-Za-z0-9+/=]+)',s)
    n=os.path.basename(f)[:-3]
    if m: open('hdri/'+n,'wb').write(base64.b64decode(m.group(1)))
