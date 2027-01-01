# Endfassungen: Farben, Groesse im Kreis, Masken. python bau.py
import re,subprocess,cv2,numpy as np,json,os
U='/tmp/claude-0/s/292135342584/scratchpad/emblem/u/'; W=U+'w/'
K='#14110F';C='#F6EFE2'
# Kuerzel: (Profil-SVG, Zeichen-SVG, Grund, Farben der Pfade, Radius oder None)
L={'h1':('h/1_profil','h/1','#FF5A1F',[K,C,K],440),
'f1':('f/neup1Ca','f/neuC1','#2FBF71',None,440),
'b1':('b/1_profil','b/1','#FFC629',[C,K],452),
'd1':('d/1_profil','d/1','#B9A2FF',None,440),
'e1':('e/1_profil','e/1',None,None,440),
'i2':('i/2_profil','i/2',None,None,470),
'b2':('b/2_profil','b/2','#0B7A4B',{'#2340FF':'#0B7A4B','#FF5A1F':'#FF8FC2'},None),
'e2':('e/2_profil','e/2','#5B2BE0',{'#E01E2B':'#5B2BE0'},440),
'a1':('a/neu1_profil','a/1','#0B7A4B',None,None),
'd2':('d/2_profil','d/2','#8FCBFF',{'#F6EFE2':'#1F35E0','#FFA6CF':'#F6EFE2'},440),
'g1':('g/1_profil','g/1',None,None,440),
'a2':('a/2_profil','a/2',None,None,440)}
def png(jobs): json.dump(jobs,open(W+'j.json','w')); subprocess.run(['node',W+'png.mjs',W+'j.json'],check=True)
png([[U+v[0]+'.svg',W+k+'_alt.png',1080] for k,v in L.items()])
jobs=[]
for k,(p,z,bg,far,R) in L.items():
    s=open(U+p+'.svg').read(); im=cv2.imread(W+k+'_alt.png').astype(int); m=(np.abs(im-im[2,2]).max(2)>40).astype(np.uint8)
    pf=re.findall(r'<path[^>]*/>',s); alt=re.search(r'<rect[^>]*fill="([^"]+)"',s).group(1); bg=bg or alt
    if isinstance(far,list): pf=[re.sub(r'fill="[^"]+"',f'fill="{c}"',q,1) for q,c in zip(pf,far)]; assert len(far)==len(pf)
    if isinstance(far,dict): pf=[re.sub(r'fill="([^"]+)"',lambda g:f'fill="{far.get(g.group(1),g.group(1))}"',q,1) for q in pf]
    t=''
    if R:
        (x,y),r=cv2.minEnclosingCircle(cv2.findNonZero(m)); q=R/r; t=f' transform="translate(540 {535 if R>440 else 530}) scale({q:.4f}) translate({-x:.2f} {-y:.2f})"'; print(k,round(x),round(y),round(r),'x',round(q,3))
    open(W+k+'_profil.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080"><rect width="1080" height="1080" fill="{bg}"/><g{t}>'+''.join(pf)+'</g></svg>')
    open(W+k+'.svg','w').write(open(U+z+'.svg').read()); jobs+=[[W+k+'_profil.svg',W+k+'_profil.png',1080],[W+k+'.svg',W+k+'_maske.png',2000]]
png(jobs)
